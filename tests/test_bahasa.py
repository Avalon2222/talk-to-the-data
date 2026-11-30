"""
Tes untuk src/bahasa.py, src/katalog_en.py, dan src/tampilan.py: kedua bahasa harus selalu lengkap,
supaya tidak ada teks yang diam-diam jatuh ke bahasa lain di layar.
"""

import re
from string import Formatter

import pytest

from src import alat, bahasa, katalog, katalog_en, tampilan


def _placeholder(teks: str) -> set[str]:
    return {nama for _, nama, _, _ in Formatter().parse(teks) if nama}


@pytest.mark.parametrize("kunci", list(bahasa.TEKS))
def test_tiap_teks_ada_di_dua_bahasa(kunci):
    entri = bahasa.TEKS[kunci]
    assert set(entri) == set(bahasa.KODE)
    assert all(isinstance(v, str) and v.strip() for v in entri.values())
    assert _placeholder(entri["en"]) == _placeholder(entri["id"]), "placeholder kedua bahasa harus sama"


def test_t_mengisi_placeholder_dan_jatuh_ke_bawaan():
    assert bahasa.t("en", "hud_proyek", n=26) == "26 projects"
    assert bahasa.t("id", "hud_proyek", n=26) == "26 proyek"
    assert bahasa.t("fr", "nav_cara") == bahasa.t(bahasa.BAWAAN, "nav_cara")
    with pytest.raises(KeyError):
        bahasa.t("en", "kunci_yang_tidak_ada")


def test_bawaan_inggris():
    assert bahasa.BAWAAN == "en" and bahasa.KODE[0] == "en"


@pytest.mark.parametrize("masukan,hasil", [("id", "id"), ("EN", "en"), (" id ", "id"), ("en-US", "en"), ("id_ID", "id"),
                                           ("fr", None), ("", None), (None, None), (["id"], None), (7, None)])
def test_normalkan_kode_bahasa(masukan, hasil):
    assert bahasa.normalkan(masukan) == hasil


def test_contoh_pertanyaan_sejajar():
    en, id = bahasa.contoh("en"), bahasa.contoh("id")
    assert len(en) == len(id) >= 20
    assert len(set(en)) == len(en) and len(set(id)) == len(id)
    assert all(i < len(en) for i in bahasa.CONTOH_PEMBUKA) and len(set(bahasa.CONTOH_PEMBUKA)) == len(bahasa.CONTOH_PEMBUKA)
    assert bahasa.contoh("fr") == en
    # Angka dan nama diri yang sama harus muncul di kedua versi (2024, 2019, M≥5, Palantir, ...)
    for a, b in zip(en, id):
        assert set(re.findall(r"\d{4}", a)) == set(re.findall(r"\d{4}", b)), (a, b)


# --- katalog versi Inggris --------------------------------------------------

def test_katalog_inggris_lengkap():
    assert set(katalog_en.PROYEK) == set(katalog.PROYEK)
    assert set(katalog_en.DATASET) == set(katalog.DATASET)
    arti = {a for d in katalog.DATASET.values() for a in d.kolom.values()}
    assert arti - set(katalog_en.KOLOM) == set(), "arti kolom yang belum punya versi Inggris"
    assert set(katalog_en.KOLOM) - arti == set(), "entri Inggris yang sudah tidak dipakai katalog"
    assert all(v.strip() for v in [*katalog_en.PROYEK.values(), *katalog_en.DATASET.values(), *katalog_en.KOLOM.values()])


def test_teks_katalog_mengikuti_bahasa():
    assert katalog.deskripsi_proyek("eye-of-garuda", "id") == katalog.PROYEK["eye-of-garuda"].deskripsi
    assert katalog.deskripsi_proyek("eye-of-garuda", "en") == katalog_en.PROYEK["eye-of-garuda"]
    assert katalog.deskripsi_data("satuan_ad", "en").startswith("716 lower-level army units")
    assert katalog.arti_kolom("data_center", "lat", "en") == "latitude"
    assert katalog.arti_kolom("data_center", "lat", "id") == "lintang"
    assert katalog.arti_kolom("data_center", "kolom_asing", "en") == ""
    info_id, info_en = katalog.info_snapshot("id"), katalog.info_snapshot("en")
    assert [b["dataset"] for b in info_id] == [b["dataset"] for b in info_en]
    assert info_id[0]["deskripsi"] != info_en[0]["deskripsi"]


def test_prompt_menyebut_bahasa_antarmuka():
    assert "Bahasa antarmuka pengguna: Inggris" in alat.prompt_sistem(bahasa="en")
    assert "Bahasa antarmuka pengguna: Indonesia" in alat.prompt_sistem(bahasa="id")
    assert "Bahasa antarmuka pengguna: Indonesia" in alat.prompt_sistem(bahasa="xx")
    assert '"Source:"' in alat.prompt_sistem()


# --- potongan HTML ----------------------------------------------------------

def test_bilah_status_meng_escape_dan_menandai_model():
    hidup = tampilan.bilah_status("data assistant", ["26 projects", "73 datasets"], "Groq · <b>model</b>", "no API key")
    assert "ttd-lampu hidup" in hidup and "&lt;b&gt;model&lt;/b&gt;" in hidup and "<b>model" not in hidup
    assert hidup.count("<span>") == 2
    mati = tampilan.bilah_status("asisten data", [], None, "belum ada API key")
    assert "ttd-lampu mati" in mati and "belum ada API key" in mati


def test_html_lain_meng_escape_teks():
    jahat = '<script>alert("x")</script>'
    for html in (tampilan.judul_grafik(jahat), tampilan.sub_judul(jahat), tampilan.merek_sisi(jahat), tampilan.judul_sisi(jahat),
                 tampilan.isi_dialog(jahat, jahat, jahat), tampilan.pembuka(jahat, jahat, jahat, "isi <b>tebal</b>")):
        assert "<script>" not in html and "&lt;script&gt;" in html
    assert "<b>tebal</b>" in tampilan.pembuka("a", "b", "c", "isi <b>tebal</b>")  # isi berasal dari bahasa.py, boleh HTML


def test_css_punya_aturan_layar_kecil_dan_gerak_minimal():
    assert tampilan.CSS.strip().startswith("<style>") and tampilan.CSS.strip().endswith("</style>")
    assert "@media (max-width: 640px)" in tampilan.CSS and "prefers-reduced-motion" in tampilan.CSS
    assert tampilan.CSS.count("{") == tampilan.CSS.count("}")
