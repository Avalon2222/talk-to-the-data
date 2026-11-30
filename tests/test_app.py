"""
Tes asap untuk app.py lewat streamlit.testing: tiap halaman harus bisa digambar di kedua bahasa
tanpa galat, tanpa internet dan tanpa API key.
"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src import bahasa, katalog

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _jalankan(lang: str | None = None, **status) -> AppTest:
    app = AppTest.from_file(APP, default_timeout=60)
    if lang:
        app.query_params["lang"] = lang
    for kunci, nilai in status.items():
        app.session_state[kunci] = nilai
    app.run()
    assert not app.exception, app.exception
    return app


def test_kunjungan_pertama_bawaan_inggris_dan_menawarkan_pilihan():
    app = _jalankan()
    assert app.session_state["bahasa"] == "en" and app.session_state["bahasa_dipilih"] is False
    assert {"pilih_en", "pilih_id"} <= {b.key for b in app.button}      # tombol di dialog pilih bahasa
    assert app.chat_input[0].placeholder == bahasa.t("en", "input")


def test_pilih_indonesia_di_dialog_tersimpan_di_sesi_dan_url():
    app = _jalankan()
    app.button(key="pilih_id").click().run()
    assert not app.exception
    assert app.session_state["bahasa"] == "id" and app.session_state["bahasa_dipilih"] is True
    assert app.query_params["lang"] in ("id", ["id"])
    assert "pilih_id" not in {b.key for b in app.button}                # dialog tidak muncul lagi
    assert app.chat_input[0].placeholder == bahasa.t("id", "input")


@pytest.mark.parametrize("lang", bahasa.KODE)
def test_url_lang_melewati_dialog(lang):
    app = _jalankan(lang)
    assert app.session_state["bahasa"] == lang and app.session_state["bahasa_dipilih"] is True
    assert "pilih_en" not in {b.key for b in app.button}
    assert app.toggle(key="mode_belajar").label == bahasa.t(lang, "mode_belajar")
    assert [b.label for b in app.button if str(b.key).startswith("contoh_")] == bahasa.contoh(lang)


def test_url_lang_tak_dikenal_jatuh_ke_inggris():
    app = _jalankan("fr")
    assert app.session_state["bahasa"] == "en" and app.session_state["bahasa_dipilih"] is False


@pytest.mark.parametrize("lang", bahasa.KODE)
@pytest.mark.parametrize("halaman", ["data", "cara"])
def test_halaman_lain_bisa_digambar(lang, halaman):
    app = _jalankan(lang, halaman=halaman, halaman_aktif=halaman)
    assert app.title[0].value == bahasa.t(lang, "nav_" + halaman)
    if halaman == "data":
        assert len(app.dataframe[0].value) == len(katalog.DATASET)
    else:
        assert any(katalog.deskripsi_proyek("eye-of-garuda", lang) in m.value for m in app.markdown)


def test_bertanya_tanpa_api_key_memberi_petunjuk_bukan_galat():
    app = _jalankan("en")
    app.button(key="mulai_0").click().run()
    assert not app.exception
    assert app.session_state["tampil"] == []                            # pertanyaan dibatalkan, tidak ada jawaban palsu
    assert any("API key" in e.value for e in app.error)
