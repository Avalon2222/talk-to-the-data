"""
app.py - Talk to the Data (Streamlit).

Jalankan:  streamlit run app.py

File ini hanya mengurus TAMPILAN dan status percakapan. Logika ada di src/:
katalog.py (data), query.py (query terstruktur), grafik.py (Plotly), alat.py (tools + prompt),
llm.py (klien API + loop tool calling), bahasa.py (teks dua bahasa), tampilan.py (CSS + HTML kecil).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

import src

# Streamlit Cloud menahan modul src/ versi lama di memori setelah push, padahal app.py dan data/ sudah versi baru.
# Modul yang basi dibuang di sini supaya diimpor ulang, tanpa perlu menyalakan ulang aplikasinya.
if getattr(src, "CAP", None) != max(p.stat().st_mtime_ns for p in (Path(__file__).parent / "src").glob("*.py")):
    for nama in [n for n in sys.modules if n == "src" or n.startswith("src.")]:
        del sys.modules[nama]

from src import alat, bahasa, grafik, katalog, llm, query, tampilan  # noqa: E402

st.set_page_config(page_title="Talk to the Data", page_icon="🛰️", layout="wide")

HALAMAN = ("chat", "data", "cara")
IKON_HALAMAN = {"chat": ":material/forum:", "data": ":material/database:", "cara": ":material/account_tree:"}
AVATAR = {"user": ":material/person:", "assistant": ":material/radar:"}
KONFIG_PLOTLY = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}


def layar_sempit() -> bool:
    """Tebakan dari User-Agent: Streamlit tidak memberi tahu lebar layar ke Python, padahal zoom peta bergantung padanya."""
    try:
        agen = st.context.headers.get("User-Agent", "")
    except Exception:  # di luar sesi browser (mis. saat dites)
        return False
    return "Mobi" in agen or "Android" in agen


# ---------------------------------------------------------------------------
# Bahasa: URL (?lang=en|id) → session_state. Bawaan English, dialog pilih bahasa di kunjungan pertama.
# ---------------------------------------------------------------------------

if "bahasa" not in st.session_state:
    dari_url = bahasa.normalkan(st.query_params.get("lang"))
    st.session_state["bahasa"] = dari_url or bahasa.BAWAAN
    st.session_state["bahasa_dipilih"] = dari_url is not None
# Nilai widget pemilih bahasa selalu mengikuti status, termasuk setelah dipilih lewat dialog.
st.session_state["pilihan_bahasa"] = st.session_state["bahasa"]
bhs: str = st.session_state["bahasa"]


def t(kunci: str, **nilai) -> str:
    return bahasa.t(bhs, kunci, **nilai)


def tetapkan_bahasa(kode: str) -> None:
    st.session_state["bahasa"] = kode
    st.session_state["bahasa_dipilih"] = True
    st.query_params["lang"] = kode


def ganti_bahasa() -> None:
    # Callback pemilih bahasa di bilah atas. Klik pada pilihan yang sedang aktif mengosongkan widget; abaikan.
    kode = bahasa.normalkan(st.session_state.get("pilihan_bahasa"))
    if kode:
        tetapkan_bahasa(kode)


def tutup_dialog_bahasa() -> None:
    # Dialog ditutup tanpa memilih: pakai bahasa bawaan dan jangan tampilkan lagi di sesi ini.
    st.session_state["bahasa_dipilih"] = True


@st.dialog(bahasa.t(bahasa.BAWAAN, "dialog_judul"), width="small", on_dismiss=tutup_dialog_bahasa)
def dialog_bahasa() -> None:
    st.html(tampilan.isi_dialog("Language · Bahasa", bahasa.t("en", "dialog_isi"), bahasa.t("id", "dialog_isi_id")))
    k1, k2 = st.columns(2)
    if k1.button(bahasa.NAMA["en"], key="pilih_en", type="primary", width="stretch"):
        tetapkan_bahasa("en")
        st.rerun()
    if k2.button(bahasa.NAMA["id"], key="pilih_id", width="stretch"):
        tetapkan_bahasa("id")
        st.rerun()


# ---------------------------------------------------------------------------
# Konfigurasi LLM: secrets → override di sidebar (hanya untuk sesi ini)
# ---------------------------------------------------------------------------

def konfigurasi_secrets() -> dict:
    try:
        bagian = st.secrets.get("llm", {})
        return {"provider": bagian.get("provider", "groq"), "api_key": bagian.get("api_key", ""),
                "model": bagian.get("model", "") or None}
    except Exception:  # tidak ada secrets.toml sama sekali
        return {"provider": "groq", "api_key": "", "model": None}


def buat_klien(konf: dict) -> llm.Klien | None:
    if not konf["api_key"]:
        return None
    return llm.Klien(provider=konf["provider"], api_key=konf["api_key"], model=konf["model"])


# ---------------------------------------------------------------------------
# Status percakapan
# ---------------------------------------------------------------------------

st.session_state.setdefault("tampil", [])        # pesan untuk layar: {"role", "content", "lampiran", "langkah"}
st.session_state.setdefault("riwayat_llm", [])   # pesan teks saja untuk konteks LLM
st.session_state.setdefault("pertanyaan_tertunda", None)
st.session_state.setdefault("kunci_sesi", "")
st.session_state.setdefault("halaman", "chat")
st.session_state.setdefault("halaman_aktif", "chat")


def bersihkan_percakapan() -> None:
    st.session_state["tampil"] = []
    st.session_state["riwayat_llm"] = []
    st.session_state["pertanyaan_tertunda"] = None


def pilih_contoh(teks: str) -> None:
    # Callback: dijalankan sebelum skrip diulang, jadi boleh mengubah nilai widget halaman.
    st.session_state["pertanyaan_tertunda"] = teks
    st.session_state["halaman"] = "chat"
    st.session_state["halaman_aktif"] = "chat"


def kirim_dari_pembuka() -> None:
    # Kotak tanya di halaman pembuka: simpan pertanyaannya, lalu skrip diulang dalam tampilan percakapan.
    teks = st.session_state.get("tanya_pembuka")
    if isinstance(teks, str) and teks.strip():
        st.session_state["pertanyaan_tertunda"] = teks.strip()


def ganti_halaman() -> None:
    # Klik pada halaman yang sedang aktif mengosongkan widget; kembalikan ke halaman terakhir.
    if st.session_state.get("halaman") in HALAMAN:
        st.session_state["halaman_aktif"] = st.session_state["halaman"]
    else:
        st.session_state["halaman"] = st.session_state["halaman_aktif"]


st.html(tampilan.CSS)
if not st.session_state["bahasa_dipilih"]:
    dialog_bahasa()

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

konf = konfigurasi_secrets()
daftar_contoh = bahasa.contoh(bhs)

with st.sidebar:
    st.html(tampilan.merek_sisi(t("tagline")))
    mode_belajar = st.toggle(t("mode_belajar"), value=False, key="mode_belajar", help=t("mode_belajar_bantuan"))

    with st.expander(t("pengaturan"), expanded=not konf["api_key"], icon=":material/tune:"):
        if konf["api_key"]:
            st.success(t("kunci_dari_secrets", provider=llm.PROVIDER[konf["provider"]]["nama"],
                         model=konf["model"] or llm.PROVIDER[konf["provider"]]["model"]))
        else:
            st.warning(t("kunci_belum_ada"))
        provider_sesi = st.selectbox(t("provider"), list(llm.PROVIDER), index=list(llm.PROVIDER).index(konf["provider"]),
                                     format_func=lambda p: llm.PROVIDER[p]["nama"])
        kunci_sesi = st.text_input(t("kunci_sesi"), type="password", value=st.session_state["kunci_sesi"],
                                   help=t("kunci_sesi_bantuan", url=llm.PROVIDER[provider_sesi]["url_kunci"]))
        st.session_state["kunci_sesi"] = kunci_sesi
        model_sesi = st.text_input(t("model_opsional"), value="", placeholder=llm.PROVIDER[provider_sesi]["model"])
        if kunci_sesi:
            konf = {"provider": provider_sesi, "api_key": kunci_sesi, "model": model_sesi or None}
        elif provider_sesi != konf["provider"]:
            st.caption(t("provider_beda"))
        st.caption(t("kunci_gratis", groq=llm.PROVIDER["groq"]["url_kunci"], gemini=llm.PROVIDER["gemini"]["url_kunci"]))

    if st.button(t("bersihkan"), width="stretch", icon=":material/delete_sweep:"):
        bersihkan_percakapan()
        st.rerun()

    st.divider()
    st.html(tampilan.judul_sisi(t("contoh_judul")))
    for i, contoh in enumerate(daftar_contoh):
        st.button(contoh, key=f"contoh_{i}", width="stretch", on_click=pilih_contoh, args=(contoh,))

    st.divider()
    st.caption(t("kaki_sidebar", dataset=len(katalog.DATASET), proyek=len(katalog.PROYEK)))
    st.caption(t("kaki_portofolio", url="https://adammucoffa.com"))

klien = buat_klien(konf)
penyedia_alat = alat.Alat()

# ---------------------------------------------------------------------------
# Bilah atas: status, navigasi halaman, pemilih bahasa
# ---------------------------------------------------------------------------

st.html(tampilan.bilah_status(
    t("hud_peran"),
    [t("hud_proyek", n=len(katalog.PROYEK)), t("hud_dataset", n=len(katalog.DATASET))],
    f"{klien.nama_provider} · {klien.model}" if klien else None,
    t("hud_model_mati"),
))

with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center", key="bilah"):
    st.segmented_control(
        "Page", HALAMAN, key="halaman", label_visibility="collapsed", on_change=ganti_halaman,
        format_func=lambda h: f"{IKON_HALAMAN[h]} {t('nav_' + h)}",
    )
    st.segmented_control(
        "Language", bahasa.KODE, key="pilihan_bahasa", label_visibility="collapsed", on_change=ganti_bahasa,
        format_func=str.upper, help=" · ".join(bahasa.NAMA.values()),
    )
halaman = st.session_state["halaman"] if st.session_state["halaman"] in HALAMAN else st.session_state["halaman_aktif"]


# ---------------------------------------------------------------------------
# Komponen tampilan
# ---------------------------------------------------------------------------

def tampilkan_grafik(hasil: pd.DataFrame, spek: dict, kunci: str | None = None) -> None:
    # Judul ditulis di luar Plotly supaya melipat rapi di layar sempit; gambarnya memakai gaya dari src/grafik.py.
    try:
        gambar = grafik.buat(hasil, {k: v for k, v in spek.items() if k != "judul"}, lainnya=t("lainnya"),
                             sempit=layar_sempit())
    except grafik.GalatGrafik as e:
        st.caption(t("grafik_gagal", galat=e))
        return
    if spek.get("judul"):
        st.html(tampilan.judul_grafik(str(spek["judul"])))
    st.plotly_chart(gambar, width="stretch", key=kunci, theme=None, config=KONFIG_PLOTLY)


def tampilkan_lampiran(daftar: list[alat.Lampiran], kunci: str) -> None:
    for i, lamp in enumerate(daftar):
        if lamp.grafik:
            tampilkan_grafik(lamp.hasil, lamp.grafik, f"{kunci}_grafik_{i}")
    if not daftar:
        return
    with st.expander(t("sumber_data"), expanded=False, icon=":material/attach_file:"):
        for i, lamp in enumerate(daftar):
            st.markdown(
                f"**{lamp.judul_proyek}** · dataset `{lamp.dataset}` · "
                f"[{t('aplikasi')}]({lamp.url_app}) · [{t('kode')}]({lamp.url_repo})"
            )
            if lamp.hasil.empty:
                st.caption(t("tanpa_baris"))
                continue
            st.dataframe(lamp.hasil, width="stretch", hide_index=True, height=min(400, 40 + 35 * len(lamp.hasil)))
            st.download_button(
                t("unduh_csv"), lamp.hasil.to_csv(index=False).encode("utf-8"), icon=":material/download:",
                file_name=f"{lamp.dataset}_hasil.csv", mime="text/csv", key=f"{kunci}_unduh_{i}",
            )


def tampilkan_langkah(langkah: list[llm.Langkah], kunci: str) -> None:
    if not mode_belajar or not langkah:
        return
    with st.expander(t("langkah_judul"), expanded=False, icon=":material/school:"):
        st.markdown(t("langkah_isi"))
        for i, l in enumerate(langkah, 1):
            st.markdown(f"**{t('langkah_ke', n=i, alat=l.alat)}**" + (f" · {t('langkah_gagal')}" if l.galat else ""))
            st.code(json.dumps(l.argumen, ensure_ascii=False, indent=2), language="json")
            st.caption(t("langkah_balik"))
            st.code(l.teks_hasil[:600] + ("…" if len(l.teks_hasil) > 600 else ""), language="text")


def gelembung(peran: str, kunci: str):
    """Satu pesan chat. Wadah berkunci memberi kelas CSS `st-key-pesan_<peran>_...` untuk gaya per peran."""
    return st.container(key=f"pesan_{peran}_{kunci}").chat_message(peran, avatar=AVATAR[peran])


def tampilkan_pesan(pesan: dict, kunci: str) -> None:
    with gelembung(pesan["role"], kunci):
        st.markdown(pesan["content"])
        if pesan["role"] == "assistant":
            tampilkan_lampiran(pesan.get("lampiran", []), kunci)
            tampilkan_langkah(pesan.get("langkah", []), kunci)


def pesan_galat(e: Exception) -> str:
    provider = llm.PROVIDER[konf["provider"]]
    if isinstance(e, llm.KunciTidakValid):
        return t("galat_kunci", url=provider["url_kunci"])
    if isinstance(e, llm.BatasLaju):
        if e.detik:
            return t("galat_laju_detik", provider=provider["nama"], detik=f"{e.detik:.0f}")
        return t("galat_laju", provider=provider["nama"])
    if isinstance(e, llm.GalatLLM):
        if isinstance(e.__cause__, requests.RequestException):
            return t("galat_jaringan", provider=provider["nama"])
        return t("galat_llm", kode=e.kode, galat=e)
    return t("galat_lain", jenis=type(e).__name__, galat=e)


def proses_pertanyaan(pertanyaan: str) -> None:
    st.session_state["tampil"].append({"role": "user", "content": pertanyaan})
    tampilkan_pesan(st.session_state["tampil"][-1], f"p{len(st.session_state['tampil'])}")

    with gelembung("assistant", f"j{len(st.session_state['tampil'])}"):
        if klien is None:
            st.error(pesan_galat(llm.KunciTidakValid("API key kosong.")))
            st.session_state["tampil"].pop()
            return
        with st.spinner(t("membaca")):
            try:
                jawaban = llm.jawab(klien, alat.prompt_sistem(bahasa=bhs), st.session_state["riwayat_llm"], pertanyaan,
                                    penyedia_alat)
            except Exception as e:  # noqa: BLE001 - semua galat ditampilkan ke pengguna, app tidak boleh mati
                st.error(pesan_galat(e))
                st.session_state["tampil"].pop()
                return
        lampiran = [l.lampiran for l in jawaban.langkah if isinstance(l.lampiran, alat.Lampiran)]
        teks = jawaban.teks.strip() or t("jawaban_kosong")
        kunci = f"j{len(st.session_state['tampil'])}"
        st.markdown(teks)
        tampilkan_lampiran(lampiran, kunci)
        tampilkan_langkah(jawaban.langkah, kunci)

    st.session_state["tampil"].append({"role": "assistant", "content": teks, "lampiran": lampiran, "langkah": jawaban.langkah})
    st.session_state["riwayat_llm"] += [{"role": "user", "content": pertanyaan}, {"role": "assistant", "content": teks}]


# ---------------------------------------------------------------------------
# Halaman: Chat
# ---------------------------------------------------------------------------

if halaman == "chat":
    tertunda = st.session_state["pertanyaan_tertunda"]
    if not st.session_state["tampil"] and not tertunda:
        # Halaman pembuka. Kotak tanya sengaja diletakkan di dalam halaman: kotak yang menempel di bawah
        # membuat Streamlit menggulung ke dasar, sehingga di HP judulnya tidak terlihat.
        st.html(tampilan.pembuka(
            t("hero_label", proyek=len(katalog.PROYEK), dataset=len(katalog.DATASET)),
            t("hero_judul"), t("hero_judul_2"), t("hero_isi"),
        ))
        with st.container(key="tanya_pembuka_wadah"):
            st.chat_input(t("input"), key="tanya_pembuka", on_submit=kirim_dari_pembuka)
        st.html(tampilan.sub_judul(t("mulai_label")))
        pembuka = [i for i in bahasa.CONTOH_PEMBUKA if i < len(daftar_contoh)]
        for awal in range(0, len(pembuka), 3):
            for kolom, i in zip(st.columns(3), pembuka[awal:awal + 3]):
                kolom.button(daftar_contoh[i], key=f"mulai_{i}", width="stretch", on_click=pilih_contoh,
                             args=(daftar_contoh[i],))
        st.caption(t("mulai_catatan"))
    else:
        for i, pesan in enumerate(st.session_state["tampil"]):
            tampilkan_pesan(pesan, f"r{i}")

        pertanyaan = st.chat_input(t("input"))
        if tertunda:
            pertanyaan = st.session_state.pop("pertanyaan_tertunda")
        if pertanyaan:
            proses_pertanyaan(pertanyaan)

# ---------------------------------------------------------------------------
# Halaman: Datasets (bisa dipakai tanpa API key)
# ---------------------------------------------------------------------------

elif halaman == "data":
    st.title(t("nav_data"))
    st.markdown(t("data_isi"))
    info = pd.DataFrame(katalog.info_snapshot(bhs))
    st.dataframe(info, width="stretch", hide_index=True, column_config={
        "proyek": st.column_config.TextColumn(t("kol_proyek")),
        "dataset": st.column_config.TextColumn(t("kol_dataset")),
        "baris": st.column_config.NumberColumn(t("kol_baris"), format="%d"),
        "kolom": st.column_config.NumberColumn(t("kol_kolom")),
        "rentang_waktu": st.column_config.TextColumn(t("kol_rentang")),
        "deskripsi": st.column_config.TextColumn(t("kol_deskripsi"), width="large"),
    })

    st.subheader(t("qb_judul"))
    k1, k2 = st.columns([1, 2])
    id_dataset = k1.selectbox("Dataset", list(katalog.DATASET), format_func=lambda d: f"{d} · {katalog.PROYEK[katalog.DATASET[d].proyek].judul}")
    df = katalog.muat(id_dataset)
    k2.markdown(f"**{katalog.deskripsi_data(id_dataset, bhs)}**  \n"
                + " · ".join(f"`{k}` {katalog.arti_kolom(id_dataset, k, bhs)}" for k in df.columns))

    kolom_teks = [k for k in df.columns if not pd.api.types.is_numeric_dtype(df[k]) and not pd.api.types.is_datetime64_any_dtype(df[k])]
    kolom_waktu = [k for k in df.columns if pd.api.types.is_datetime64_any_dtype(df[k])]
    kolom_angka = [k for k in df.columns if pd.api.types.is_numeric_dtype(df[k]) and not pd.api.types.is_bool_dtype(df[k])]
    pilihan_kelompok = kolom_teks + [f"{k}:{b}" for k in kolom_waktu for b in ("tahun", "bulan", "hari")]

    q1, q2, q3, q4 = st.columns(4)
    kelompok = q1.multiselect(t("qb_kelompok"), pilihan_kelompok, max_selections=2)
    fungsi = q2.selectbox(t("qb_agregat"), list(query.FUNGSI), index=0)
    kolom_agg = q3.selectbox(t("qb_kolom"), kolom_angka or list(df.columns)) if fungsi != "count" else None
    limit = q4.slider(t("qb_baris"), 5, 200, 20)
    f1, f2, f3 = st.columns([1, 1, 2])
    kolom_filter = f1.selectbox(t("qb_filter"), [None] + list(df.columns), format_func=lambda k: k or t("qb_tanpa"))
    op_filter = f2.selectbox(t("qb_operator"), list(query.OPERATOR), index=0)
    nilai_filter = f3.text_input(t("qb_nilai"), placeholder=t("qb_contoh"))

    spek: dict = {"limit": limit}
    if kolom_filter and nilai_filter:
        nilai = [v.strip() for v in nilai_filter.split(",")] if op_filter in ("in", "not_in", "between") else nilai_filter
        spek["filter"] = [{"kolom": kolom_filter, "op": op_filter, "nilai": nilai}]
    if kelompok:
        spek["kelompok"] = kelompok
        spek["agregasi"] = [{"fungsi": fungsi, "kolom": kolom_agg, "alias": "nilai"}] if fungsi != "count" else [{"fungsi": "count", "alias": "nilai"}]
        spek["urut"] = {"kolom": "nilai", "turun": True}
    try:
        hasil = query.jalankan(df, spek)
        if kelompok:
            nama_x = kelompok[0].split(":")[1] if ":" in kelompok[0] else kelompok[0]
            jenis = "line" if ":" in kelompok[0] else "bar"
            warna = (kelompok[1].split(":")[1] if ":" in kelompok[1] else kelompok[1]) if len(kelompok) > 1 else None
            tampilkan_grafik(hasil, {"jenis": jenis, "x": nama_x, "y": "nilai", "warna": warna})
        elif {"lat", "lon"} <= set(hasil.columns):
            label = next((k for k in ("nama", "lokasi", "wilayah", "callsign") if k in hasil.columns), None)
            tampilkan_grafik(hasil, {"jenis": "peta", "label": label})
        st.dataframe(hasil, width="stretch", hide_index=True)
        if mode_belajar:
            st.caption(t("qb_spek"))
            st.code(json.dumps(spek, ensure_ascii=False, indent=2), language="json")
    except query.GalatQuery as e:
        st.error(str(e))

# ---------------------------------------------------------------------------
# Halaman: How it works
# ---------------------------------------------------------------------------

else:
    st.title(t("nav_cara"))
    st.markdown(t("cara_isi"))
    st.subheader(t("cara_proyek"))
    for p in katalog.PROYEK.values():
        st.markdown(f"- **[{p.judul}]({p.url_repo})** — *{p.hook}* {katalog.deskripsi_proyek(p.id, bhs)} "
                    f"({', '.join(f'`{d.id}`' for d in p.dataset)}) · [{t('aplikasi')}]({p.url_app})")
