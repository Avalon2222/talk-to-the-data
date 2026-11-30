"""
tampilan.py - Gaya visual aplikasi: CSS tema gelap dan potongan HTML kecil (bilah atas, pembuka chat).

Warna dasar ada di .streamlit/config.toml; file ini hanya menambah hal yang tidak bisa diatur dari
sana: bilah status bergaya konsol, kartu pertanyaan, gelembung chat, dan animasi dialog bahasa.
Semua fungsi mengembalikan string, tanpa Streamlit, supaya mudah dites. Teks yang berasal dari
luar selalu di-escape sebelum masuk HTML.
"""

from __future__ import annotations

from html import escape

CSS = """
<style>
:root {
  --ttd-bg: #0a0e16;
  --ttd-panel: #0f1522;
  --ttd-panel-2: #121928;
  --ttd-garis: rgba(255, 255, 255, 0.08);
  --ttd-garis-kuat: rgba(255, 255, 255, 0.16);
  --ttd-teks: #d9dee7;
  --ttd-redup: #8b95a7;
  --ttd-samar: #5b6475;
  --ttd-emas: #e0b25a;
  --ttd-emas-lembut: rgba(224, 178, 90, 0.14);
  --ttd-aksen: #ff5a3c;
  --ttd-hijau: #4ade80;
  --ttd-mono: "JetBrains Mono", ui-monospace, "SF Mono", Menlo, Consolas, monospace;
}

/* latar: satu pendar halus di atas, tanpa pola yang ramai */
[data-testid="stApp"] {
  background:
    radial-gradient(1100px 420px at 78% -8%, rgba(64, 112, 184, 0.13), transparent 70%),
    radial-gradient(700px 320px at 8% -12%, rgba(224, 178, 90, 0.05), transparent 70%),
    var(--ttd-bg);
}
[data-testid="stHeader"] { background: rgba(10, 14, 22, 0.78); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); }
[data-testid="stMainBlockContainer"] { max-width: 1160px; padding-top: 4.5rem; padding-bottom: 7rem; }
::selection { background: var(--ttd-emas-lembut); }

h1, h2, h3 { letter-spacing: -0.01em; }
h1 { font-size: 1.7rem !important; }
h2 { font-size: 1.25rem !important; }
h3 { font-size: 1.05rem !important; }

/* --- bilah status ------------------------------------------------------- */
.ttd-hud {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.5rem 1.25rem;
  padding: 0 0 0.8rem; border-bottom: 1px solid var(--ttd-garis);
  font-family: var(--ttd-mono); font-size: 0.72rem; letter-spacing: 0.12em; text-transform: uppercase;
  color: var(--ttd-redup);
}
.ttd-merek { display: flex; align-items: center; gap: 0.6rem; color: var(--ttd-teks); font-weight: 700; font-size: 0.82rem; }
.ttd-merek small { color: var(--ttd-samar); font-weight: 400; font-size: 0.7rem; letter-spacing: 0.1em; }
.ttd-tanda {
  width: 10px; height: 10px; border: 1.5px solid var(--ttd-emas); transform: rotate(45deg); position: relative; flex: none;
}
.ttd-tanda::after { content: ""; position: absolute; inset: 2px; background: var(--ttd-emas); }
.ttd-status { display: flex; flex-wrap: wrap; align-items: center; gap: 0.35rem 1.1rem; }
.ttd-status span { white-space: nowrap; }
.ttd-lampu { display: inline-flex; align-items: center; gap: 0.45rem; }
.ttd-lampu i { width: 6px; height: 6px; border-radius: 50%; background: var(--ttd-samar); }
.ttd-lampu.hidup i { background: var(--ttd-hijau); box-shadow: 0 0 0 3px rgba(74, 222, 128, 0.14); animation: ttd-denyut 2.6s ease-in-out infinite; }
.ttd-lampu.mati i { background: var(--ttd-aksen); }
@keyframes ttd-denyut { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }

/* --- navigasi + bahasa -------------------------------------------------- */
.st-key-bilah { margin-top: -0.35rem; }
.st-key-bilah [data-testid="stButtonGroup"] button { font-family: var(--ttd-mono); font-size: 0.8rem; letter-spacing: 0.03em; }

/* --- pembuka chat ------------------------------------------------------- */
.ttd-pembuka { position: relative; padding: 1.6rem 0 0.4rem; animation: ttd-naik 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) both; }
.ttd-label {
  font-family: var(--ttd-mono); font-size: 0.72rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--ttd-emas);
  display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.9rem;
}
.ttd-label::before { content: ""; width: 22px; height: 1px; background: var(--ttd-emas); opacity: 0.7; }
.ttd-pembuka h1 {
  font-family: var(--ttd-mono); font-weight: 700; font-size: clamp(1.7rem, 4.6vw, 2.7rem) !important; line-height: 1.12;
  margin: 0 0 0.9rem; padding: 0; color: #f1f4f9; letter-spacing: -0.02em;
}
.ttd-pembuka h1 span { color: var(--ttd-redup); display: block; }
.ttd-pembuka p { max-width: 46rem; color: var(--ttd-redup); font-size: 1rem; line-height: 1.65; margin: 0; }
.ttd-pembuka p b { color: var(--ttd-teks); font-weight: 600; }
.ttd-sub {
  font-family: var(--ttd-mono); font-size: 0.72rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--ttd-samar);
  margin: 1.4rem 0 0.1rem;
}
@keyframes ttd-naik { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }

/* kotak tanya di halaman pembuka (di tengah halaman, bukan menempel di bawah) */
.st-key-tanya_pembuka_wadah { margin-top: 0.5rem; }
.st-key-tanya_pembuka_wadah [data-testid="stChatInput"] > div { box-shadow: 0 10px 40px rgba(0, 0, 0, 0.35); }

/* --- tombol ------------------------------------------------------------- */
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"], [data-testid="stDownloadButton"] button {
  background: var(--ttd-panel); border: 1px solid var(--ttd-garis); color: var(--ttd-teks);
  transition: border-color 0.18s ease, background 0.18s ease, transform 0.18s ease;
}
[data-testid="stBaseButton-secondary"]:hover, [data-testid="stDownloadButton"] button:hover {
  border-color: rgba(224, 178, 90, 0.55); background: var(--ttd-panel-2); color: #fff;
}
[data-testid="stBaseButton-secondary"]:focus-visible { outline: 2px solid var(--ttd-emas); outline-offset: 2px; }
[data-testid="stBaseButton-primary"] { color: #10131a; font-weight: 600; border: 1px solid var(--ttd-emas); }
[data-testid="stBaseButton-primary"]:hover { filter: brightness(1.08); color: #10131a; }

/* kartu pertanyaan (pembuka + sidebar): rata kiri, boleh beberapa baris */
[class*="st-key-mulai_"] button, [class*="st-key-contoh_"] button {
  justify-content: flex-start; text-align: left; align-items: flex-start; height: 100%; min-height: 3.4rem;
  padding: 0.7rem 0.9rem; line-height: 1.4;
}
[class*="st-key-mulai_"] button [data-testid="stMarkdownContainer"], [class*="st-key-contoh_"] button [data-testid="stMarkdownContainer"],
[class*="st-key-mulai_"] button p, [class*="st-key-contoh_"] button p { white-space: normal !important; overflow: visible !important; text-overflow: clip; }
[class*="st-key-mulai_"] button p, [class*="st-key-contoh_"] button p { text-align: left; font-size: 0.9rem; }
[class*="st-key-mulai_"] button { min-height: 4.6rem; border-left: 2px solid rgba(224, 178, 90, 0.45); border-radius: 4px 8px 8px 4px; }
[class*="st-key-mulai_"] button:hover { transform: translateY(-1px); border-left-color: var(--ttd-emas); }
[class*="st-key-mulai_"], [class*="st-key-mulai_"] [data-testid="stButton"] { height: 100%; }
[class*="st-key-contoh_"] button { min-height: 0; padding: 0.5rem 0.7rem; background: transparent; }
[class*="st-key-contoh_"] button p { font-size: 0.82rem; color: var(--ttd-redup); }
[class*="st-key-contoh_"] button:hover p { color: var(--ttd-teks); }

/* --- chat --------------------------------------------------------------- */
[data-testid="stChatMessage"] { padding: 0.9rem 1rem; border-radius: 10px; gap: 0.8rem; }
[class*="st-key-pesan_user_"] [data-testid="stChatMessage"] { background: var(--ttd-panel-2); border: 1px solid var(--ttd-garis); }
[class*="st-key-pesan_assistant_"] [data-testid="stChatMessage"] {
  background: transparent; border-left: 2px solid rgba(224, 178, 90, 0.4); border-radius: 0; padding-left: 1rem;
}
[data-testid^="stChatMessageAvatar"] {
  background: var(--ttd-panel); border: 1px solid var(--ttd-garis-kuat); color: var(--ttd-emas); border-radius: 8px;
}
[class*="st-key-pesan_user_"] [data-testid^="stChatMessageAvatar"] { color: var(--ttd-redup); }
[data-testid="stChatInput"] > div { background: var(--ttd-panel); border: 1px solid var(--ttd-garis-kuat); }
[data-testid="stChatInput"] > div:focus-within { border-color: rgba(224, 178, 90, 0.7); }
[data-testid="stBottomBlockContainer"] { max-width: 1160px; padding-bottom: 1.4rem; }
[data-testid="stBottom"] > div { background: linear-gradient(to top, var(--ttd-bg) 72%, transparent); }

/* --- panel, expander, tabel -------------------------------------------- */
[data-testid="stExpander"] details { background: rgba(15, 21, 34, 0.7); border: 1px solid var(--ttd-garis); }
[data-testid="stExpander"] summary { font-size: 0.9rem; color: var(--ttd-redup); }
[data-testid="stExpander"] summary:hover { color: var(--ttd-teks); }
[data-testid="stCaptionContainer"] { color: var(--ttd-redup); }
[data-testid="stPlotlyChart"] { border: 1px solid var(--ttd-garis); border-radius: 10px; padding: 0.4rem 0.3rem 0; background: rgba(15, 21, 34, 0.55); }
.ttd-judul-grafik { font-family: var(--ttd-mono); font-size: 0.86rem; font-weight: 500; color: var(--ttd-teks); margin: 0.5rem 0 -0.4rem; line-height: 1.45; }
hr { border-color: var(--ttd-garis) !important; }

/* --- sidebar ------------------------------------------------------------ */
[data-testid="stSidebar"] { border-right: 1px solid var(--ttd-garis); }
.ttd-sisi { font-family: var(--ttd-mono); }
.ttd-sisi .ttd-merek { font-size: 0.86rem; letter-spacing: 0.12em; text-transform: uppercase; }
.ttd-sisi p { font-family: inherit; font-size: 0.74rem; color: var(--ttd-samar); margin: 0.45rem 0 0; letter-spacing: 0.02em; }
.ttd-judul-sisi {
  font-family: var(--ttd-mono); font-size: 0.7rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--ttd-samar);
  margin: 0.2rem 0 0;
}

/* --- dialog pilih bahasa ------------------------------------------------ */
div[data-testid="stDialog"] {
  background: rgba(4, 6, 11, 0.62) !important; backdrop-filter: blur(7px) saturate(120%); -webkit-backdrop-filter: blur(7px) saturate(120%);
  align-items: center !important; animation: ttd-pudar 0.35s ease both;
}
div[data-testid="stDialog"] > div { background: transparent !important; }
[data-testid="stDialog"] [role="dialog"] {
  background: #0c111c; border: 1px solid var(--ttd-garis-kuat); border-radius: 14px;
  box-shadow: 0 30px 80px rgba(0, 0, 0, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.04);
  animation: ttd-muncul 0.5s cubic-bezier(0.2, 0.8, 0.2, 1) both;
}
.ttd-dialog .ttd-label { margin-bottom: 0.7rem; }
.ttd-dialog p { margin: 0; color: var(--ttd-teks); font-size: 0.98rem; line-height: 1.6; }
.ttd-dialog p + p { margin-top: 0.45rem; color: var(--ttd-redup); font-size: 0.9rem; }
[class*="st-key-pilih_"] button { min-height: 3.1rem; font-size: 1rem; }
@keyframes ttd-pudar { from { opacity: 0; } to { opacity: 1; } }
@keyframes ttd-muncul { from { opacity: 0; transform: translateY(14px) scale(0.97); } to { opacity: 1; transform: none; } }

/* --- layar kecil -------------------------------------------------------- */
@media (max-width: 640px) {
  [data-testid="stMainBlockContainer"] { padding: 4.4rem 1rem 6.5rem; }
  .ttd-hud { font-size: 0.66rem; letter-spacing: 0.1em; }
  .ttd-merek small { display: none; }
  .ttd-pembuka { padding-top: 1rem; }
  .ttd-label { letter-spacing: 0.1em; font-size: 0.68rem; }
  .ttd-pembuka p { font-size: 0.95rem; }
  [class*="st-key-mulai_"] button { min-height: 3.4rem; }
  [data-testid="stChatMessage"] { padding: 0.75rem 0.8rem; gap: 0.6rem; }
  /* avatar disembunyikan supaya teks dan grafik memakai lebar penuh */
  [data-testid^="stChatMessageAvatar"] { display: none; }
  [data-testid="stBottomBlockContainer"] { padding: 0 1rem 1rem; }
}

@media (prefers-reduced-motion: reduce) {
  .ttd-pembuka, [data-testid="stDialog"], [data-testid="stDialog"] [role="dialog"], .ttd-lampu.hidup i { animation: none; }
  [data-testid="stBaseButton-secondary"] { transition: none; }
}
</style>
"""


def bilah_status(peran: str, butir: list[str], model: str | None, tanpa_model: str) -> str:
    """Bilah atas: merek di kiri, angka ringkas dan status model di kanan. `model` None = belum ada API key."""
    status = "".join(f"<span>{escape(b)}</span>" for b in butir)
    if model:
        lampu = f'<span class="ttd-lampu hidup"><i></i>{escape(model)}</span>'
    else:
        lampu = f'<span class="ttd-lampu mati"><i></i>{escape(tanpa_model)}</span>'
    return (
        '<div class="ttd-hud">'
        f'<div class="ttd-merek"><span class="ttd-tanda"></span>Talk to the Data<small>// {escape(peran)}</small></div>'
        f'<div class="ttd-status">{status}{lampu}</div>'
        "</div>"
    )


def pembuka(label: str, judul: str, judul_2: str, isi_html: str) -> str:
    """Blok pembuka halaman chat. `isi_html` berasal dari bahasa.py (boleh berisi <b>), sisanya di-escape."""
    return (
        '<div class="ttd-pembuka">'
        f'<div class="ttd-label">{escape(label)}</div>'
        f"<h1>{escape(judul)} <span>{escape(judul_2)}</span></h1>"
        f"<p>{isi_html}</p>"
        "</div>"
    )


def judul_grafik(teks: str) -> str:
    """Judul grafik sebagai HTML biasa: di layar sempit ia melipat ke baris berikutnya, tidak terpotong seperti judul Plotly."""
    return f'<div class="ttd-judul-grafik">{escape(teks)}</div>'


def sub_judul(teks: str) -> str:
    return f'<div class="ttd-sub">{escape(teks)}</div>'


def merek_sisi(tagline: str) -> str:
    return (
        '<div class="ttd-sisi">'
        '<div class="ttd-merek"><span class="ttd-tanda"></span>Talk to the Data</div>'
        f"<p>{escape(tagline)}</p>"
        "</div>"
    )


def judul_sisi(teks: str) -> str:
    return f'<div class="ttd-judul-sisi">{escape(teks)}</div>'


def isi_dialog(label: str, isi: str, isi_kedua: str) -> str:
    return (
        '<div class="ttd-dialog">'
        f'<div class="ttd-label">{escape(label)}</div>'
        f"<p>{escape(isi)}</p><p>{escape(isi_kedua)}</p>"
        "</div>"
    )
