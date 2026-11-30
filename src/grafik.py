"""
grafik.py - Membuat grafik Plotly dari hasil query + spesifikasi kecil yang dikirim LLM.

Spesifikasi grafik:

    {"jenis": "bar" | "line" | "scatter" | "pie" | "peta",
     "x": "kolom", "y": "kolom" atau ["kolom1", "kolom2"],
     "warna": "kolom kategori (opsional)", "ukuran": "kolom angka (opsional)",
     "label": "kolom teks untuk hover (opsional)", "judul": "judul grafik",
     "lat": "kolom lintang", "lon": "kolom bujur"}            # hanya untuk jenis "peta"

LLM hanya memilih kolom dan jenis; warna, ukuran marka, dan tata letak ditentukan di sini
supaya semua grafik di aplikasi terlihat satu keluarga (dan aman untuk buta warna). Warnanya
dipilih untuk tema gelap aplikasi: latar grafik transparan di atas PERMUKAAN.
"""

from __future__ import annotations

import math

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

JENIS = ("bar", "line", "scatter", "pie", "peta")

# Urutan warna kategori tetap (bukan diputar), sudah divalidasi untuk buta warna di atas latar gelap:
# beda antar-warna bersebelahan tetap terbaca untuk deutan/protan/tritan, dan semuanya ≥ 3:1 terhadap PERMUKAAN.
PALET = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"]
WARNA_TUNGGAL = PALET[0]
PERMUKAAN = "#0a0e16"      # sama dengan backgroundColor di .streamlit/config.toml
TINTA = "#d9dee7"          # teks utama
TINTA_REDUP = "#8b95a7"    # judul sumbu, legenda
GARIS_GRID = "#1c2433"
GARIS_SUMBU = "#2c3649"
GAYA_PETA = "carto-darkmatter"
LAINNYA = "Lainnya"
MAKS_KATEGORI_PIE = 8
MAKS_SERI = 8


LEBAR_PETA = 860           # perkiraan lebar area peta di layar lebar (px)
LEBAR_PETA_SEMPIT = 300    # ... dan di layar HP


def zoom_peta(lat: pd.Series, lon: pd.Series, lebar_px: int = LEBAR_PETA) -> float:
    """Zoom peta supaya semua titik muat di lebar tertentu (ubin 512 px, proyeksi Mercator web).

    Rentang lintang dikali 1,6 karena area peta lebih lebar daripada tinggi. Hasil dibatasi 1-9
    supaya satu titik tunggal tidak membuat peta menukik ke level jalan.
    """
    rentang = max(float(lon.max() - lon.min()), float(lat.max() - lat.min()) * 1.6, 0.0)
    if not math.isfinite(rentang) or rentang <= 0:
        return 6.0
    zoom = math.log2(lebar_px * 360 / (512 * rentang)) - 0.35   # sedikit ruang di tepi
    return round(min(9.0, max(1.0, zoom)), 2)


class GalatGrafik(ValueError):
    """Spesifikasi grafik tidak cocok dengan hasil query. Pesannya untuk LLM."""


def _kolom_y(spek: dict) -> list[str]:
    y = spek.get("y")
    if y is None:
        return []
    return [y] if isinstance(y, str) else list(y)


def periksa(df: pd.DataFrame, spek: dict) -> dict:
    """Validasi spesifikasi terhadap kolom hasil. Mengembalikan spesifikasi yang sudah dirapikan."""
    if not isinstance(spek, dict):
        raise GalatGrafik("Spesifikasi grafik harus objek JSON.")
    jenis = spek.get("jenis", "bar")
    if jenis not in JENIS:
        raise GalatGrafik(f"Jenis grafik '{jenis}' tidak dikenal. Pilihan: {', '.join(JENIS)}.")
    kolom = list(map(str, df.columns))

    def ada(nama: str | None, peran: str) -> None:
        if nama and nama not in kolom:
            raise GalatGrafik(f"Kolom '{nama}' untuk {peran} grafik tidak ada di hasil query. Kolom hasil: {', '.join(kolom)}.")

    if jenis == "peta":
        lat, lon = spek.get("lat", "lat"), spek.get("lon", "lon")
        ada(lat, "lat"), ada(lon, "lon")
        spek = {**spek, "lat": lat, "lon": lon}
    else:
        if not spek.get("x") or not _kolom_y(spek):
            raise GalatGrafik("Grafik butuh 'x' dan 'y'.")
        ada(spek["x"], "x")
        for y in _kolom_y(spek):
            ada(y, "y")
    for peran in ("warna", "ukuran", "label"):
        ada(spek.get(peran), peran)
    if len(_kolom_y(spek)) > MAKS_SERI:
        raise GalatGrafik(f"Maksimal {MAKS_SERI} kolom y.")
    return {**spek, "jenis": jenis}


def _rapikan(fig: go.Figure, judul: str | None, tinggi: int = 420, atas: int = 34) -> go.Figure:
    fig.update_layout(
        template="plotly_dark", title_text=judul or None, height=tinggi, colorway=PALET,
        # Judul dan legenda sama-sama di atas area gambar; margin atas dilebarkan supaya tidak bertumpuk.
        margin=dict(l=10, r=10, t=78 if judul else atas, b=22), hovermode="closest",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None,
                    font=dict(color=TINTA_REDUP)),
        font=dict(family="Inter, Segoe UI, sans-serif", size=13, color=TINTA),
        title=dict(font=dict(size=15, color=TINTA), x=0, xanchor="left", y=0.97, yanchor="top", pad=dict(l=10)),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", barcornerradius=4,
        hoverlabel=dict(bgcolor="#121928", bordercolor=GARIS_SUMBU, font=dict(color=TINTA)),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=GARIS_SUMBU, tickfont=dict(color=TINTA_REDUP),
                     title_font=dict(color=TINTA_REDUP))
    fig.update_yaxes(gridcolor=GARIS_GRID, zeroline=False, linecolor=GARIS_SUMBU, tickfont=dict(color=TINTA_REDUP),
                     title_font=dict(color=TINTA_REDUP))
    return fig


def buat(df: pd.DataFrame, spek: dict, lainnya: str = LAINNYA, sempit: bool = False) -> go.Figure:
    """Hasil query + spesifikasi → go.Figure. Melempar GalatGrafik bila tidak cocok.

    `lainnya` = nama irisan gabungan di grafik pie (diganti app sesuai bahasa antarmuka).
    `sempit` = True untuk layar HP: peta di-zoom supaya semua titik tetap terlihat.
    """
    spek = periksa(df, spek)
    jenis, judul = spek["jenis"], spek.get("judul")
    warna, label = spek.get("warna"), spek.get("label")
    if df.empty:
        raise GalatGrafik("Hasil query kosong, tidak ada yang bisa digambar.")

    if jenis == "peta":
        hover = {k: True for k in df.columns if k not in (spek["lat"], spek["lon"])}
        fig = px.scatter_map(
            df, lat=spek["lat"], lon=spek["lon"], color=warna, size=spek.get("ukuran"), hover_name=label,
            hover_data=hover, color_discrete_sequence=PALET, size_max=13,
            zoom=zoom_peta(df[spek["lat"]], df[spek["lon"]], LEBAR_PETA_SEMPIT if sempit else LEBAR_PETA),
            center=dict(lat=float((df[spek["lat"]].max() + df[spek["lat"]].min()) / 2),
                        lon=float((df[spek["lon"]].max() + df[spek["lon"]].min()) / 2)),
            map_style=GAYA_PETA,
        )
        fig.update_traces(marker=dict(opacity=0.8))
        if not warna:
            fig.update_traces(marker_color=WARNA_TUNGGAL)
        if not spek.get("ukuran"):   # tanpa kolom ukuran semua titik sama besar; dengan kolom ukuran biarkan Plotly menskalakan
            fig.update_traces(marker_size=10)
        return _rapikan(fig, judul, 520 if not sempit else 420, atas=10)

    x, ys = spek["x"], _kolom_y(spek)
    data = df.copy()

    if jenis == "pie":
        y = ys[0]
        data = data.sort_values(y, ascending=False)
        if len(data) > MAKS_KATEGORI_PIE:  # kategori ke-9 dst. dilipat menjadi "Lainnya", warnanya tidak pernah diputar
            sisa = data.iloc[MAKS_KATEGORI_PIE - 1:][y].sum()
            data = pd.concat([data.iloc[: MAKS_KATEGORI_PIE - 1], pd.DataFrame({x: [lainnya], y: [sisa]})])
        fig = px.pie(data, names=x, values=y, hole=0.45, color_discrete_sequence=PALET)
        fig.update_traces(textposition="inside", textinfo="percent+label", marker=dict(line=dict(color=PERMUKAAN, width=2)))
        return _rapikan(fig, judul)

    if jenis == "line" and pd.api.types.is_numeric_dtype(data[x]) or pd.api.types.is_datetime64_any_dtype(data[x]):
        data = data.sort_values(x)

    if len(ys) > 1:
        # Beberapa kolom y → format panjang supaya tiap kolom jadi satu seri berwarna tetap.
        nama_seri, nama_nilai = "seri", "nilai"
        while nama_seri in data.columns or nama_nilai in data.columns:  # hindari bentrok dengan kolom hasil
            nama_seri, nama_nilai = nama_seri + "_", nama_nilai + "_"
        data = data.melt(id_vars=[x] + [k for k in (warna, label) if k], value_vars=ys,
                         var_name=nama_seri, value_name=nama_nilai)
        y, warna = nama_nilai, nama_seri
    else:
        y = ys[0]

    hover = {k: True for k in (label,) if k}
    if jenis == "bar" and not warna and data[x].duplicated().any() and pd.api.types.is_numeric_dtype(data[y]):
        # Kategori yang muncul berkali-kali tanpa kolom warna akan bertumpuk dengan warna yang sama dan
        # sulit dibaca. Jumlahkan per kategori supaya satu kategori = satu batang.
        data = data.groupby(x, as_index=False, sort=False)[y].sum()
        if not (pd.api.types.is_numeric_dtype(data[x]) or pd.api.types.is_datetime64_any_dtype(data[x])):
            data = data.sort_values(y, ascending=False, kind="stable")
        label = None
    if jenis == "bar":
        banyak = data[x].nunique() > 12 and not warna
        fig = px.bar(data, x=y if banyak else x, y=x if banyak else y, color=warna, hover_name=label,
                     color_discrete_sequence=PALET, orientation="h" if banyak else "v", barmode="group")
        fig.update_traces(marker=dict(line=dict(color=PERMUKAAN, width=1)))
        if banyak:
            fig.update_yaxes(autorange="reversed")
        if not warna:
            fig.update_traces(marker_color=WARNA_TUNGGAL)
    elif jenis == "line":
        fig = px.line(data, x=x, y=y, color=warna, hover_name=label, color_discrete_sequence=PALET, markers=len(data) <= 60)
        fig.update_traces(line=dict(width=2))
        if not warna:
            fig.update_traces(line_color=WARNA_TUNGGAL)
    else:  # scatter
        fig = px.scatter(data, x=x, y=y, color=warna, size=spek.get("ukuran"), hover_name=label, hover_data=hover,
                         color_discrete_sequence=PALET, size_max=24)
        fig.update_traces(marker=dict(opacity=0.8, line=dict(color=PERMUKAAN, width=1)))
        if not warna:
            fig.update_traces(marker_color=WARNA_TUNGGAL)
    return _rapikan(fig, judul)
