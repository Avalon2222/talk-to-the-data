"""
bahasa.py - Semua teks antarmuka dalam dua bahasa (English dan Bahasa Indonesia).

app.py tidak menulis teks tampilan sendiri; ia memanggil `t(bahasa, kunci, **nilai)`. Dengan begitu
menambah atau mengubah kalimat cukup di satu tempat, dan tes bisa memastikan kedua bahasa selalu
punya kunci dan placeholder yang sama (tests/test_bahasa.py).

Bahasa bawaan adalah English. Pilihan pengguna disimpan di session_state dan di parameter URL
`?lang=en|id` oleh app.py; modul ini murni data + fungsi kecil, tanpa Streamlit.
"""

from __future__ import annotations

KODE = ("en", "id")
BAWAAN = "en"
NAMA = {"en": "English", "id": "Bahasa Indonesia"}


def normalkan(kode: str | None) -> str | None:
    """Kode bahasa dari URL atau widget → 'en'/'id', atau None bila tidak dikenal."""
    if not isinstance(kode, str):
        return None
    kode = kode.strip().lower()[:2]
    return kode if kode in KODE else None


TEKS: dict[str, dict[str, str]] = {
    # --- bilah atas dan navigasi --------------------------------------------
    "nav_chat": {"en": "Chat", "id": "Chat"},
    "nav_data": {"en": "Datasets", "id": "Dataset"},
    "nav_cara": {"en": "How it works", "id": "Cara kerja"},
    "hud_peran": {"en": "data assistant", "id": "asisten data"},
    "hud_proyek": {"en": "{n} projects", "id": "{n} proyek"},
    "hud_dataset": {"en": "{n} datasets", "id": "{n} dataset"},
    "hud_model_mati": {"en": "no API key", "id": "belum ada API key"},

    # --- dialog pilih bahasa (dua bahasa sekaligus, karena belum ada pilihan) -
    "dialog_judul": {"en": "Choose your language", "id": "Choose your language"},
    "dialog_isi": {
        "en": "Pick the language for the interface and the answers. You can switch anytime from the top bar.",
        "id": "Pick the language for the interface and the answers. You can switch anytime from the top bar.",
    },
    "dialog_isi_id": {
        "en": "Pilih bahasa untuk tampilan dan jawaban. Bisa diganti kapan saja lewat bilah atas.",
        "id": "Pilih bahasa untuk tampilan dan jawaban. Bisa diganti kapan saja lewat bilah atas.",
    },

    # --- sidebar ------------------------------------------------------------
    "tagline": {"en": "The data finally talks back.", "id": "The data finally talks back."},
    "mode_belajar": {"en": "Learning mode", "id": "Mode belajar"},
    "mode_belajar_bantuan": {
        "en": "Show the tool calls and a short explanation under each answer",
        "id": "Tampilkan panggilan alat dan penjelasan singkat di bawah tiap jawaban",
    },
    "contoh_judul": {"en": "Example questions", "id": "Contoh pertanyaan"},
    "pengaturan": {"en": "Settings", "id": "Pengaturan"},
    "kunci_dari_secrets": {
        "en": "API key loaded from secrets: {provider}, model `{model}`.",
        "id": "API key dari secrets: {provider}, model `{model}`.",
    },
    "kunci_belum_ada": {
        "en": "No API key in `.streamlit/secrets.toml` yet. Enter one below for this session only.",
        "id": "Belum ada API key di `.streamlit/secrets.toml`. Isi di bawah untuk sesi ini saja.",
    },
    "provider": {"en": "Provider", "id": "Provider"},
    "kunci_sesi": {"en": "API key (session only)", "id": "API key (hanya sesi ini)"},
    "kunci_sesi_bantuan": {
        "en": "Never stored anywhere; gone when the tab closes. Get a free key at {url}",
        "id": "Tidak disimpan di mana pun; hilang saat tab ditutup. Buat gratis di {url}",
    },
    "model_opsional": {"en": "Model (optional)", "id": "Model (opsional)"},
    "provider_beda": {
        "en": "This provider differs from the one in secrets; enter its API key to use it.",
        "id": "Provider berbeda dari secrets; isi API key-nya untuk memakainya.",
    },
    "kunci_gratis": {"en": "Free keys: [Groq]({groq}) · [Gemini]({gemini})", "id": "Key gratis: [Groq]({groq}) · [Gemini]({gemini})"},
    "bersihkan": {"en": "Clear chat", "id": "Bersihkan chat"},
    "kaki_sidebar": {
        "en": "{dataset} datasets from {proyek} projects. Every answer is computed from the data, not recalled by the model.",
        "id": "{dataset} dataset dari {proyek} proyek. Semua jawaban dihitung dari data, bukan dari ingatan model.",
    },
    "kaki_portofolio": {"en": "More of my work: [adammucoffa.com]({url})", "id": "Karya saya yang lain: [adammucoffa.com]({url})"},

    # --- halaman chat -------------------------------------------------------
    "hero_label": {"en": "Public data · {proyek} projects · {dataset} datasets", "id": "Data publik · {proyek} proyek · {dataset} dataset"},
    "hero_judul": {"en": "Ask the data.", "id": "Tanya datanya."},
    "hero_judul_2": {"en": "It answers with numbers.", "id": "Jawabannya berupa angka."},
    "hero_isi": {
        "en": "Provincial budgets, Bitcoin and its whales, earthquakes and volcanoes, ships in the Malacca Strait, satellites, "
              "fire hotspots, air quality, armed conflicts, data centers, cyber attacks, and Indonesia's defense geography. "
              "Every answer is <b>computed from the data</b> through a structured query, with a chart and its source.",
        "id": "APBD provinsi, Bitcoin dan paus-nya, gempa dan gunung api, kapal di Selat Malaka, satelit, titik api, kualitas "
              "udara, konflik bersenjata, pusat data, serangan siber, dan geografi pertahanan Indonesia. "
              "Setiap jawaban <b>dihitung dari data</b> lewat query terstruktur, lengkap dengan grafik dan sumbernya.",
    },
    "mulai_label": {"en": "Start with one of these", "id": "Mulai dari salah satu ini"},
    "mulai_catatan": {
        "en": "More examples are in the sidebar. You can ask in English or Indonesian.",
        "id": "Contoh lain ada di sidebar. Bahasa Indonesia atau Inggris sama-sama bisa.",
    },
    "input": {"en": "Ask about the data…", "id": "Tanya tentang datanya…"},
    "membaca": {"en": "Reading the data…", "id": "Membaca data…"},
    "jawaban_kosong": {"en": "(The model returned no text.)", "id": "(Model tidak memberi jawaban teks.)"},
    "sumber_data": {"en": "Sources & data", "id": "Sumber & data"},
    "aplikasi": {"en": "Live app", "id": "Aplikasi"},
    "kode": {"en": "Code", "id": "Kode"},
    "tanpa_baris": {"en": "The query returned no rows.", "id": "Query tidak menghasilkan baris."},
    "unduh_csv": {"en": "Download CSV", "id": "Unduh CSV"},
    "grafik_gagal": {"en": "The chart could not be drawn: {galat}", "id": "Grafik tidak bisa digambar: {galat}"},
    "lainnya": {"en": "Other", "id": "Lainnya"},
    "langkah_judul": {"en": "Behind the scenes: what the model asked the data", "id": "Di balik layar: apa yang diminta model ke data"},
    "langkah_isi": {
        "en": "The model never reads the CSV files. It only knows the **dataset and column names** (from the system prompt), "
              "then sends a small JSON spec to the `query_data` tool. pandas does the math; the model only writes the "
              "sentences around the result. This is what people call *tool calling* or *structured RAG*. "
              "Tool messages stay in Indonesian because that is the language of the catalog.",
        "id": "Model tidak membaca CSV. Ia hanya tahu **nama dataset dan kolom** (dari prompt sistem), lalu mengirim "
              "spesifikasi JSON kecil ke alat `query_data`. pandas yang menghitung; model hanya merangkai kalimat dari "
              "hasilnya. Ini yang biasa disebut *tool calling* atau *RAG terstruktur*.",
    },
    "langkah_ke": {"en": "Step {n}: `{alat}`", "id": "Langkah {n}: `{alat}`"},
    "langkah_gagal": {"en": "failed, the model tried again", "id": "gagal, model mencoba lagi"},
    "langkah_balik": {"en": "What was sent back to the model (truncated):", "id": "Yang dikirim balik ke model (dipotong):"},

    # --- pesan galat --------------------------------------------------------
    "galat_kunci": {
        "en": "The API key is missing or was rejected. Create a free key at {url}, then enter it in Settings (sidebar) "
              "or in `.streamlit/secrets.toml`.",
        "id": "API key ditolak atau kosong. Buat key gratis di {url} lalu isi di Pengaturan (sidebar) atau di "
              "`.streamlit/secrets.toml`.",
    },
    "galat_laju": {
        "en": "{provider} is at its quota right now (HTTP 429). Free tiers are limited per minute and per day; "
              "wait a moment and send it again.",
        "id": "Kuota {provider} sedang penuh (HTTP 429). Tier gratis dibatasi per menit dan per hari; tunggu sebentar "
              "lalu kirim ulang.",
    },
    "galat_laju_detik": {
        "en": "{provider} is at its quota right now (HTTP 429). Try again in about {detik} seconds.",
        "id": "Kuota {provider} sedang penuh (HTTP 429). Coba lagi dalam ±{detik} detik.",
    },
    "galat_jaringan": {"en": "Could not reach {provider}. Check the connection and try again.",
                       "id": "Tidak bisa menghubungi {provider}. Periksa koneksi lalu coba lagi."},
    "galat_llm": {"en": "The request to the model failed (HTTP {kode}): {galat}", "id": "Permintaan ke model gagal (HTTP {kode}): {galat}"},
    "galat_lain": {"en": "Something unexpected went wrong ({jenis}): {galat}", "id": "Terjadi kesalahan tak terduga ({jenis}): {galat}"},

    # --- halaman dataset ----------------------------------------------------
    "data_isi": {
        "en": "Every dataset is a **snapshot** copied from its project repo (refresh with `python scripts/sinkron_data.py`). "
              "This page also has a *query builder* that runs on the same engine as the chatbot, no API key needed. "
              "Column names and values stay in Indonesian, as in the source repos.",
        "id": "Semua data adalah **snapshot** yang disalin dari repo masing-masing proyek (perbarui dengan "
              "`python scripts/sinkron_data.py`). Halaman ini juga berisi *query builder* yang memakai mesin yang sama "
              "dengan chatbot, tanpa perlu API key.",
    },
    "kol_proyek": {"en": "Project", "id": "Proyek"},
    "kol_dataset": {"en": "Dataset", "id": "Dataset"},
    "kol_baris": {"en": "Rows", "id": "Baris"},
    "kol_kolom": {"en": "Columns", "id": "Kolom"},
    "kol_rentang": {"en": "Time range", "id": "Rentang waktu"},
    "kol_deskripsi": {"en": "Description", "id": "Deskripsi"},
    "qb_judul": {"en": "Query builder", "id": "Query builder"},
    "qb_kelompok": {"en": "Group by", "id": "Kelompokkan"},
    "qb_agregat": {"en": "Aggregate", "id": "Agregasi"},
    "qb_kolom": {"en": "Column", "id": "Kolom"},
    "qb_baris": {"en": "Rows", "id": "Baris"},
    "qb_filter": {"en": "Filter column (optional)", "id": "Kolom filter (opsional)"},
    "qb_tanpa": {"en": "(none)", "id": "(tidak ada)"},
    "qb_operator": {"en": "Operator", "id": "Operator"},
    "qb_nilai": {"en": "Value", "id": "Nilai"},
    "qb_contoh": {"en": "e.g. Jawa Barat, 2024, 2026-10-01", "id": "contoh: Jawa Barat, 2024, 2026-10-01"},
    "qb_spek": {
        "en": "The spec sent to `query.jalankan` (exactly what the chatbot sends):",
        "id": "Spesifikasi yang dikirim ke `query.jalankan` (sama persis dengan yang dikirim chatbot):",
    },

    # --- halaman cara kerja -------------------------------------------------
    "cara_proyek": {"en": "Projects in the index", "id": "Proyek di dalam indeks"},
    "cara_isi": {
        "en": """
This chatbot **does not memorize data** and is not allowed to make things up. For one question, the flow is:

1. The **system prompt** lists the projects, datasets, and column names (about 5,000 tokens), not the data itself.
2. The model decides which dataset is relevant, then calls the **`query_data`** tool with a JSON spec:
   filter → computed columns → group + aggregate → sort → limit, plus a chart spec when it helps.
3. **pandas** runs that spec (`src/query.py`). No free-form code from the model is ever executed; only registered
   operations. If the spec is wrong, the error message goes back and the model fixes it.
4. The query result (at most 40 rows, as JSON) is sent back to the model. The model writes the answer and cites the source.
5. The app draws the chart with **Plotly** (`src/grafik.py`) from the result DataFrame, then shows the source table.

```python
# the core loop in src/llm.py
for putaran in range(MAKS_PUTARAN):
    pesan = klien.chat(messages, tools=alat.definisi)      # model: text, or a request to call a tool
    if not pesan.get("tool_calls"):
        return Jawaban(pesan["content"], langkah)          # final answer
    for p in pesan["tool_calls"]:
        teks, lampiran = alat.jalankan(p["function"]["name"], json.loads(p["function"]["arguments"]))
        messages.append({"role": "tool", "tool_call_id": p["id"], "content": teks})
```

**Model and cost.** It talks to an OpenAI-compatible API, so the provider can be swapped through secrets:
Groq (`llama-3.3-70b-versatile`) or Google Gemini (`gemini-3.5-flash-lite`). Both have a free tier with
per-minute and per-day request limits; when a limit is hit, the app suggests how long to wait.

**Guardrails.** The API key lives only in secrets or in session memory and never reaches the repo.
The tools are read-only; the model cannot write files or reach the internet. The history sent to the model
is capped at the last eight messages to save tokens.

**Limitations.**
- The data is a snapshot taken when it was copied from each project; "latest" means latest in that snapshot.
- The model can pick the wrong column or filter. Open **Sources & data** to check the query that actually ran.
- Structured queries do not cover everything (joins across datasets, regression, and so on). The exercises in
  `docs/LATIHAN.md` discuss how to extend them.
- Column names and values are in Indonesian, as in the source repos; the model translates when it answers.
- Answers about Bitcoin are not investment advice.

A full step-by-step walkthrough (in Indonesian) is in
[docs/BELAJAR.md](https://github.com/Avalon2222/talk-to-the-data/blob/main/docs/BELAJAR.md).
""",
        "id": """
Chatbot ini **tidak menghafal data** dan tidak boleh mengarang. Alurnya untuk satu pertanyaan:

1. **Prompt sistem** berisi daftar proyek, dataset, dan nama kolom (sekitar 5.000 token), bukan isi datanya.
2. Model memutuskan dataset mana yang relevan, lalu memanggil alat **`query_data`** dengan spesifikasi JSON:
   filter → kolom hitung → kelompok + agregasi → urut → limit, plus spesifikasi grafik bila perlu.
3. **pandas** menjalankan spesifikasi itu (`src/query.py`). Tidak ada kode bebas dari model yang dieksekusi;
   hanya operasi yang sudah didaftarkan. Kalau spesifikasinya salah, pesan galat dikirim balik dan model memperbaiki.
4. Hasil query (maksimal 40 baris, sebagai JSON) dikirim balik ke model. Model merangkai jawaban dan mencantumkan sumber.
5. Aplikasi menggambar grafiknya dengan **Plotly** (`src/grafik.py`) dari DataFrame hasil, lalu menampilkan tabel sumbernya.

```python
# inti loop di src/llm.py
for putaran in range(MAKS_PUTARAN):
    pesan = klien.chat(messages, tools=alat.definisi)      # model: teks, atau permintaan memanggil alat
    if not pesan.get("tool_calls"):
        return Jawaban(pesan["content"], langkah)          # jawaban akhir
    for p in pesan["tool_calls"]:
        teks, lampiran = alat.jalankan(p["function"]["name"], json.loads(p["function"]["arguments"]))
        messages.append({"role": "tool", "tool_call_id": p["id"], "content": teks})
```

**Model dan biaya.** Memakai API yang kompatibel OpenAI, jadi provider bisa diganti lewat secrets:
Groq (`llama-3.3-70b-versatile`) atau Google Gemini (`gemini-3.5-flash-lite`). Keduanya punya tier gratis
dengan batas permintaan per menit dan per hari; kalau kena batas, aplikasi menampilkan saran tunggu.

**Yang dijaga.** Kunci API hanya hidup di secrets atau di memori sesi, tidak pernah ikut ke repo.
Alat hanya membaca; tidak ada tulis ke file atau internet dari sisi model. Riwayat yang dikirim ke model
dibatasi delapan pesan terakhir supaya hemat token.

**Keterbatasan.**
- Data adalah snapshot saat disalin dari tiap proyek; angka "terkini" berarti terkini di snapshot itu.
- Model bisa salah memilih kolom atau filter. Buka **Sumber & data** untuk mengecek query yang benar-benar dijalankan.
- Query terstruktur tidak mencakup semuanya (join antar dataset, regresi, dsb.). Latihan di `docs/LATIHAN.md` membahas perluasannya.
- Jawaban soal Bitcoin bukan saran investasi.

Penjelasan lengkap, langkah demi langkah, ada di
[docs/BELAJAR.md](https://github.com/Avalon2222/talk-to-the-data/blob/main/docs/BELAJAR.md).
""",
    },
}


def t(bahasa: str, kunci: str, **nilai) -> str:
    """Teks antarmuka untuk satu kunci. Bahasa tak dikenal jatuh ke bahasa bawaan; kunci tak dikenal = KeyError."""
    teks = TEKS[kunci]
    hasil = teks.get(bahasa) or teks[BAWAAN]
    return hasil.format(**nilai) if nilai else hasil


# Contoh pertanyaan: urutan kedua daftar harus sama (indeks ke-i adalah pertanyaan yang sama).
CONTOH: dict[str, list[str]] = {
    "en": [
        "Which provinces spent the most in 2024? Show the top 10.",
        "How has the average Bitcoin price changed per year since 2020?",
        "How many M≥5 earthquakes hit in the last month, and where? Show them on a map.",
        "Which airlines own the sky over Indonesia right now?",
        "Which countries have the most data center power running, and what share of their electricity does it take?",
        "Which volcanoes are at Siaga or Awas alert level?",
        "Compare Indonesia's military spending with its neighbors.",
        "How much BTC do whales move per day, split by transaction pattern?",
        "In which city does a minimum-wage worker need the longest to buy a resale house, saving 30% of pay?",
        "Which provinces have the most fire hotspots this week?",
        "Which countries had the most conflict deaths in 2025?",
        "What is the monthly trend of ships crossing the Malacca Strait since 2019?",
        "Which countries have the most military satellites?",
        "Which part of Greater Jakarta has the highest average PM2.5?",
        "Which countries have shut down the internet most often since 2016, and what triggered it?",
        "When was the internet in Indonesia shut down or throttled, and why?",
        "How many fact-check articles were labeled PENIPUAN (scam) per year since 2020?",
        "Which countries have the most institutions using Palantir, and which are backing away?",
        "Which US agencies have paid Palantir the most since 2020?",
        "Which flags do sanctioned vessels fly most, and what share are tankers?",
        "Where do web attacks on Indonesia come from this week, and which cities host the most malicious hosts?",
        "Which provinces brightened the most at night since 2012, and how bright is IKN now?",
        "Top ten vendors by tender value at the national police, and their median winning price versus the owner estimate?",
        "On which date did the 2019 forest-fire hotspots peak, and which river has the largest median discharge?",
        "How many Kodim and Yonif does each province have? Show the top 10.",
        "Which air base gives Indonesian fighters the longest combat radius, and with which aircraft?",
    ],
    "id": [
        "Provinsi mana yang belanja daerahnya paling besar di 2024? Tampilkan 10 teratas.",
        "Bagaimana tren rata-rata harga Bitcoin per tahun sejak 2020?",
        "Gempa M≥5 sebulan terakhir ada berapa, dan di mana saja? Tampilkan petanya.",
        "Maskapai mana yang paling banyak pesawatnya di langit Indonesia saat ini?",
        "Negara mana yang daya data centernya paling besar, dan berapa persen listrik negaranya yang terpakai?",
        "Gunung api mana saja yang statusnya Siaga atau Awas?",
        "Bandingkan belanja militer Indonesia dengan negara-negara tetangga.",
        "Berapa BTC yang dipindahkan paus per hari, dibagi menurut pola transaksi?",
        "Di kota mana pekerja upah minimum paling lama menabung untuk rumah seken, kalau menyisihkan 30% gaji?",
        "Provinsi mana yang paling banyak titik apinya minggu ini?",
        "Negara mana yang korban jiwa konfliknya paling banyak di 2025?",
        "Bagaimana tren kapal yang melintasi Selat Malaka per bulan sejak 2019?",
        "Negara mana yang punya satelit militer paling banyak?",
        "Kawasan mana di Jabodetabek yang rata-rata PM2.5-nya paling tinggi?",
        "Negara mana yang paling sering memutus internet sejak 2016, dan apa pemicu utamanya?",
        "Kapan saja internet di Indonesia pernah diputus atau dibatasi, dan karena apa?",
        "Berapa artikel cek fakta berlabel PENIPUAN per tahun sejak 2020?",
        "Negara mana yang paling banyak lembaganya memakai Palantir, dan mana yang sedang mundur?",
        "Instansi AS mana yang paling banyak membayar Palantir sejak 2020?",
        "Bendera apa yang paling banyak dipakai kapal tersanksi, dan berapa persen yang tanker?",
        "Dari negara mana saja serangan web ke Indonesia minggu ini, dan kota mana yang paling banyak host jahatnya?",
        "Provinsi mana yang cahaya malamnya naik paling tajam sejak 2012, dan seberapa terang IKN sekarang?",
        "Sepuluh vendor dengan nilai tender terbesar di Polri, dan berapa median harga menangnya terhadap HPS?",
        "Tanggal berapa titik panas karhutla 2019 memuncak, dan sungai mana yang debit mediannya paling besar?",
        "Berapa jumlah Kodim dan Yonif di tiap provinsi? Tampilkan 10 teratas.",
        "Lanud mana yang memberi radius tempur terjauh bagi pesawat tempur TNI AU, dan dengan pesawat apa?",
    ],
}

# Indeks contoh yang tampil sebagai kartu pembuka di halaman chat (sisanya ada di sidebar).
CONTOH_PEMBUKA = (0, 2, 6, 11, 20, 21)


def contoh(bahasa: str) -> list[str]:
    return CONTOH.get(bahasa) or CONTOH[BAWAAN]
