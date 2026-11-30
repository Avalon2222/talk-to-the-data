"""
Tes untuk src/katalog.py, src/alat.py, src/grafik.py, dan scripts/sinkron_data.py dengan
snapshot data di data/. Tanpa internet dan tanpa API key.
"""

import json

import pandas as pd
import plotly.graph_objects as go
import pytest

from scripts import sinkron_data
from src import alat, grafik, katalog, query


# --- katalog ----------------------------------------------------------------

@pytest.mark.parametrize("id", list(katalog.DATASET))
def test_semua_dataset_bisa_dimuat(id):
    d = katalog.DATASET[id]
    df = katalog.muat(id)
    assert len(df) > 0
    assert set(df.columns) <= set(d.kolom), "ada kolom yang tidak dijelaskan di katalog"
    for k in d.waktu:
        assert pd.api.types.is_datetime64_any_dtype(df[k]) and df[k].dt.tz is None
        assert df[k].notna().all()


def test_id_dataset_unik_dan_prompt_ringkas():
    assert len(katalog.DATASET) == sum(len(p.dataset) for p in katalog.PROYEK.values())
    skema = katalog.skema_ringkas()
    for id in katalog.DATASET:
        assert f"`{id}`" in skema
    prompt = alat.prompt_sistem()
    assert "query_data" in prompt and len(prompt) < 21500  # ≈ 5.400 token untuk 26 proyek; tier gratis dibatasi per menit


def test_turunan_pesawat():
    df = katalog.muat("pesawat")
    assert {"maskapai", "negara_maskapai", "waktu"} <= set(df.columns)
    assert df.loc[df["callsign"].astype(str).str.startswith("GIA"), "maskapai"].eq("Garuda Indonesia").all()


def test_gempa_dari_json():
    usgs, bmkg = katalog.muat("gempa_usgs"), katalog.muat("gempa_bmkg")
    assert usgs["magnitudo"].between(2.5, 10).all() and usgs["lat"].between(-12, 7).all()
    assert bmkg["kedalaman_km"].gt(0).all() and bmkg["lon"].between(94, 142).all()


def test_turunan_proyek_baru():
    api = katalog.muat("titik_api")
    assert api["provinsi"].notna().all()
    assert 0.3 < (api["provinsi"] != katalog.DI_LUAR_PROVINSI).mean() < 1  # sebagian titik memang di laut
    assert "Kalimantan Tengah" in set(api["provinsi"].dropna())
    kapal = katalog.muat("posisi_kapal")
    assert {"bendera", "kategori", "status_navigasi"} <= set(kapal.columns)
    assert kapal.loc[kapal["mmsi"].astype(str).str.startswith("525"), "bendera"].eq("Indonesia").all()
    sat = katalog.muat("katalog_satelit")
    assert sat["militer"].dtype == bool and sat["militer"].sum() > 1000
    assert not sat["kategori"].str.contains(r"[?*]").any()
    assert "Indonesia" in set(sat["negara"])
    udara = katalog.muat("udara_per_jam")
    assert udara["kategori_ispu"].notna().all()


@pytest.mark.parametrize("pm25,kategori", [(10, "Baik"), (15.5, "Baik"), (15.6, "Sedang"), (60, "Tidak Sehat"),
                                           (200, "Sangat Tidak Sehat"), (300, "Berbahaya"), (float("nan"), None)])
def test_kategori_ispu(pm25, kategori):
    assert katalog.kategori_ispu(pm25) == kategori


def test_penentu_provinsi_cincin_sederhana(tmp_path):
    import json

    from src import wilayah
    kotak = {"type": "Polygon", "coordinates": [[[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]],
                                                 [[4, 4], [6, 4], [6, 6], [4, 6], [4, 4]]]}
    path = tmp_path / "p.geojson"
    path.write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"provinsi": "Kotak"}, "geometry": kotak}]}))
    hasil = wilayah.PenentuProvinsi(path).tentukan([1, 5, 11], [1, 5, 1])
    assert list(hasil) == ["Kotak", None, None]  # titik di lubang dan di luar tidak dihitung


def test_deskripsi_dataset():
    teks = katalog.deskripsi_dataset("magma_level")
    assert "69 baris" in teks and "status" in teks and "Siaga" in teks
    with pytest.raises(ValueError, match="tidak ada"):
        katalog.deskripsi_dataset("rahasia")
    with pytest.raises(ValueError, match="tidak ada"):
        katalog.muat("rahasia")


def test_info_snapshot_lengkap():
    info = katalog.info_snapshot()
    assert len(info) == len(katalog.DATASET)
    assert all(i["baris"] > 0 for i in info)


# --- alat -------------------------------------------------------------------

def test_definisi_alat_valid_json():
    json.dumps(alat.DEFINISI)
    nama = {t["function"]["name"] for t in alat.DEFINISI}
    assert nama == {"query_data", "describe_dataset"}
    enum = alat.DEFINISI[1]["function"]["parameters"]["properties"]["dataset"]["enum"]
    assert set(enum) == set(katalog.DATASET)


def test_query_data_belanja_terbesar():
    a = alat.Alat()
    teks, lamp = a.jalankan("query_data", {
        "dataset": "apbd_provinsi",
        "filter": [{"kolom": "akun", "op": "==", "nilai": "Belanja Daerah"}, {"kolom": "tahun", "op": "==", "nilai": 2024}],
        "kolom": ["provinsi", "realisasi"], "urut": {"kolom": "realisasi", "turun": True}, "limit": 3,
        "grafik": {"jenis": "bar", "x": "provinsi", "y": "realisasi"},
    })
    assert teks.startswith("Dataset apbd_provinsi (proyek Follow the Money): 3 baris")
    assert lamp.hasil["provinsi"].iloc[0] == "Jawa Barat"
    assert lamp.grafik["jenis"] == "bar" and lamp.url_repo.endswith("/follow-the-money")
    assert isinstance(grafik.buat(lamp.hasil, lamp.grafik), go.Figure)


def test_query_data_galat_untuk_llm():
    a = alat.Alat()
    with pytest.raises(ValueError, match="Dataset 'x' tidak ada"):
        a.jalankan("query_data", {"dataset": "x"})
    with pytest.raises(query.GalatQuery, match="Kolom 'mag'"):
        a.jalankan("query_data", {"dataset": "gempa_usgs", "filter": [{"kolom": "mag", "op": ">", "nilai": 5}]})
    with pytest.raises(grafik.GalatGrafik, match="tidak ada di hasil"):
        a.jalankan("query_data", {"dataset": "gunung_api", "grafik": {"jenis": "bar", "x": "nama", "y": "tinggi"}})
    with pytest.raises(ValueError, match="tidak dikenal"):
        a.jalankan("hapus_semua", {})


def test_query_data_kosong_memberi_petunjuk():
    teks, lamp = alat.Alat().jalankan("query_data", {
        "dataset": "data_center", "filter": [{"kolom": "provinsi", "op": "==", "nilai": "Atlantis"}],
        "grafik": {"jenis": "peta"},
    })
    assert "Tidak ada baris" in teks and lamp.hasil.empty and lamp.grafik is None


def test_describe_lewat_alat():
    teks, lamp = alat.Alat().jalankan("describe_dataset", {"dataset": "anggaran_kawasan"})
    assert "Indonesia" in teks and lamp is None


# --- grafik -----------------------------------------------------------------

def test_grafik_semua_jenis():
    df = pd.DataFrame({"kat": list("abcdefghij"), "nilai": range(10, 0, -1), "lain": range(10),
                       "lat": [-6.0 + i * 0.1 for i in range(10)], "lon": [106.0 + i for i in range(10)],
                       "waktu": pd.date_range("2024-01-01", periods=10, freq="D")})
    assert isinstance(grafik.buat(df, {"jenis": "bar", "x": "kat", "y": "nilai", "judul": "t"}), go.Figure)
    assert isinstance(grafik.buat(df, {"jenis": "bar", "x": "kat", "y": ["nilai", "lain"]}), go.Figure)
    assert isinstance(grafik.buat(df, {"jenis": "line", "x": "waktu", "y": "nilai"}), go.Figure)
    assert isinstance(grafik.buat(df, {"jenis": "scatter", "x": "nilai", "y": "lain", "ukuran": "nilai", "label": "kat"}), go.Figure)
    pie = grafik.buat(df, {"jenis": "pie", "x": "kat", "y": "nilai"})
    assert "Lainnya" in list(pie.data[0].labels)  # kategori ke-9 dst. dilipat
    assert len(pie.data[0].labels) == grafik.MAKS_KATEGORI_PIE
    peta = grafik.buat(df, {"jenis": "peta", "ukuran": "nilai", "label": "kat"})
    assert peta.data[0].type == "scattermap"


def test_grafik_tema_gelap():
    df = pd.DataFrame({"kat": list("abcdefghij"), "nilai": range(10, 0, -1)})
    batang = grafik.buat(df, {"jenis": "bar", "x": "kat", "y": "nilai"})
    assert batang.layout.paper_bgcolor == "rgba(0,0,0,0)" and batang.layout.font.color == grafik.TINTA
    assert batang.data[0].marker.color == grafik.WARNA_TUNGGAL == grafik.PALET[0]
    assert len(grafik.PALET) == len(set(grafik.PALET)) == grafik.MAKS_SERI
    pie = grafik.buat(df, {"jenis": "pie", "x": "kat", "y": "nilai"}, lainnya="Other")
    assert "Other" in list(pie.data[0].labels) and "Lainnya" not in list(pie.data[0].labels)


def test_ukuran_titik_peta():
    df = pd.DataFrame({"lat": [-6.0, -7.0, 1.0], "lon": [106.0, 110.0, 120.0], "mag": [5.0, 5.5, 6.1]})
    rata = grafik.buat(df, {"jenis": "peta"})
    assert rata.data[0].marker.size == 10 and rata.layout.map.style == grafik.GAYA_PETA
    # Dengan kolom ukuran, ukuran per titik dari Plotly tidak boleh tertimpa (dulu semua titik mengecil ke bawaan).
    skala = grafik.buat(df, {"jenis": "peta", "ukuran": "mag"})
    assert list(skala.data[0].marker.size) == [5.0, 5.5, 6.1]


def test_zoom_peta_mengikuti_sebaran():
    lebar = pd.Series([95.0, 141.0]), pd.Series([-11.0, 6.0])        # (lon, lat) seluruh Indonesia
    sempit = pd.Series([106.6, 107.1]), pd.Series([-6.4, -6.1])      # Jabodetabek
    z_lebar, z_sempit = grafik.zoom_peta(lebar[1], lebar[0]), grafik.zoom_peta(sempit[1], sempit[0])
    assert 2.5 < z_lebar < 4 < z_sempit <= 9
    assert grafik.zoom_peta(lebar[1], lebar[0], grafik.LEBAR_PETA_SEMPIT) < z_lebar      # layar HP: zoom lebih jauh
    satu = pd.Series([106.8]), pd.Series([-6.2])
    assert grafik.zoom_peta(satu[1], satu[0]) == 6.0                                      # satu titik: zoom tetap
    assert grafik.zoom_peta(pd.Series([-80.0, 80.0]), pd.Series([-179.0, 179.0])) == 1.0  # seluruh dunia: batas bawah
    indonesia = pd.DataFrame({"lat": lebar[1], "lon": lebar[0]})
    assert grafik.buat(indonesia, {"jenis": "peta"}, sempit=True).layout.map.zoom < grafik.buat(indonesia, {"jenis": "peta"}).layout.map.zoom


def test_grafik_periksa_galat():
    df = pd.DataFrame({"a": [1], "b": [2]})
    with pytest.raises(grafik.GalatGrafik, match="Jenis"):
        grafik.periksa(df, {"jenis": "radar", "x": "a", "y": "b"})
    with pytest.raises(grafik.GalatGrafik, match="butuh 'x' dan 'y'"):
        grafik.periksa(df, {"jenis": "bar", "x": "a"})
    with pytest.raises(grafik.GalatGrafik, match="untuk lat"):
        grafik.periksa(df, {"jenis": "peta"})
    with pytest.raises(grafik.GalatGrafik, match="kosong"):
        grafik.buat(df.iloc[0:0], {"jenis": "bar", "x": "a", "y": "b"})


# --- sinkron ----------------------------------------------------------------

def test_url_sumber():
    d = katalog.DATASET["gempa_usgs"]
    assert sinkron_data.url_sumber(d) == "https://raw.githubusercontent.com/Avalon2222/ring-of-fire-pulse/main/data/sample/usgs.json"
    assert sinkron_data.url_sumber(katalog.DATASET["apbd_provinsi"]).endswith("/follow-the-money/main/data/apbd_provinsi.csv")


def test_berkas_pendukung_ikut_disinkron():
    d = katalog.DATASET["titik_api"]
    daftar = sinkron_data.berkas(d)
    assert daftar[0] == (d.path, "data/sample/titik_api_7hari.csv.gz")
    assert daftar[1][1] == "data/provinsi.geojson" and daftar[1][0].name == "provinsi.geojson"
    assert sinkron_data.url_sumber(d, asal=daftar[1][1]).endswith("/burning-archipelago/main/data/provinsi.geojson")


def test_salin_lokal(tmp_path, monkeypatch):
    d = katalog.DATASET["alki"]
    akar = tmp_path / "clones"
    (akar / d.proyek / "data").mkdir(parents=True)
    (akar / d.proyek / d.asal).write_text("alki,urutan,lat,lon,keterangan\nX,1,0,0,uji\n")
    tujuan = tmp_path / "data" / d.proyek / d.file
    monkeypatch.setattr(katalog.Dataset, "path", property(lambda self: tujuan))
    assert sinkron_data.salin_lokal(d, akar) > 0
    assert tujuan.read_text().startswith("alki,")
    with pytest.raises(FileNotFoundError):
        sinkron_data.salin_lokal(d, tmp_path / "kosong")


def test_turunan_palantir_nilai_usd():
    df = katalog.muat("lembaga_palantir")
    assert "nilai_juta_usd" in df.columns
    nhs = df[df["lembaga"].str.contains("Federated Data Platform")].iloc[0]
    assert nhs["nilai_juta_usd"] == 429.0  # £330 juta x 1,30
    assert df["nilai_juta_usd"].isna().sum() > 0  # kontrak tanpa nilai tetap kosong, tidak dijadikan 0


def test_kontrak_palantir():
    trx = katalog.muat("kontrak_palantir_as")
    assert trx["nilai_usd"].sum() > 5e9
    assert trx.loc[trx["instansi"] == "Department of Defense", "nilai_usd"].sum() / trx["nilai_usd"].sum() > 0.5
    idv = katalog.muat("kontrak_payung_palantir")
    assert set(idv["tipe_award"].dropna()) == {"SINGLE AWARD", "MULTIPLE AWARD"}
    uk = katalog.muat("kontrak_palantir_uk")
    assert uk["framework"].dtype == bool and uk["framework"].sum() >= 1


def test_bar_kategori_berulang_dijumlahkan():
    """Kategori yang berulang tanpa kolom warna digabung menjadi satu batang, diurutkan dari yang terbesar."""
    df = pd.DataFrame({
        "provinsi": ["Jawa Timur", "Jawa Timur", "Aceh", "Papua", "Aceh"],
        "jenis": ["Yonif", "Kodim", "Kodim", "Yonif", "Yonif"],
        "jumlah": [49, 31, 21, 10, 14],
    })
    fig = grafik.buat(df, {"jenis": "bar", "x": "provinsi", "y": "jumlah"})
    assert len(fig.data) == 1
    assert list(fig.data[0].x) == ["Jawa Timur", "Aceh", "Papua"]
    assert list(fig.data[0].y) == [80, 35, 10]

    # Dengan kolom warna, data dibiarkan apa adanya: tiap jenis menjadi seri sendiri.
    fig = grafik.buat(df, {"jenis": "bar", "x": "provinsi", "y": "jumlah", "warna": "jenis"})
    assert len(fig.data) == 2
