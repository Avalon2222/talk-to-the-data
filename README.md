# 💬 Talk to the Data

[![Tes](https://github.com/Avalon2222/talk-to-the-data/actions/workflows/tes.yml/badge.svg)](https://github.com/Avalon2222/talk-to-the-data/actions/workflows/tes.yml) [![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://talk-to-the-data.streamlit.app)

> **The data finally talks back.**
> Chatbot yang menjawab pertanyaan bahasa sehari-hari dari data 26 proyek portofolio ini: APBD 38 provinsi,
> harga Bitcoin dan transaksi paus-nya, gempa dan gunung api, pesawat di langit Indonesia, kapal di Selat
> Malaka, satelit yang melintas, titik api dan hutan yang hilang, cahaya malam Indonesia dari orbit, tender pertahanan dan keamanan, karhutla 2019 dan debit sungai, polusi udara Jabodetabek, upah minimum vs
> harga rumah, konflik bersenjata dunia, pemutusan internet di seluruh dunia, hoaks yang dibantah pemeriksa fakta, siapa saja pemakai Palantir di dunia dan berapa kontrak pemerintah yang mereka menangkan, saham Palantir saat perang pecah, jaringan orang-perusahaan-kapal di balik daftar sanksi, pusat data, kabel internet bawah laut, geografi pertahanan sampai tingkat Kodim dan Yonif, radius tempur, insiden, impor senjata, dan pangkalan kapal selam di konsol Eye of Garuda, asal serangan siber ke Indonesia dan host jahat di jaringannya, dan pelayaran dalam ontologi ala Palantir. Setiap jawaban dihitung dari
> data lewat query terstruktur, lalu disajikan
> sebagai teks, grafik Plotly, dan tabel sumbernya. Dibangun dengan Python, pandas, Plotly, dan Streamlit di
> atas API LLM tier gratis (Groq atau Gemini).

## 🇬🇧 In English

**The data finally talks back.** One chatbot over twenty-five other open-data projects. Ask in plain English or Indonesian; a large language model turns the question into a small structured query, pandas runs it, Plotly draws it, and the answer comes back with the exact rows it was built from. No made-up numbers: if the data can't answer, it says so.

- **Ask** about budgets, Bitcoin, earthquakes, ships, satellites, air quality, conflicts, hoaxes, Palantir's customers, contracts, and war-time stock moves, and more.
- **Verify** every answer: the source project, dataset, and result table are one click away.
- **Query** 73 datasets without any API key using the built-in query builder.
- **Switch** between English and Indonesian: a language picker greets first-time visitors, the choice sticks for the session and lives in the URL (`?lang=en` or `?lang=id`).
- **Inspect** the tool-calling loop in learning mode, including failed attempts and how they were fixed.

**Built with:** Python, pandas, Plotly, Folium, Streamlit, LLM tool calling (Groq or Gemini free tier)  
**Data:** The 73 datasets of the other portfolio projects  
**Portfolio:** [adammucoffa.com](https://adammucoffa.com)  
**Engineering:** Answers are computed by a structured pandas query engine, never by the model itself. Every interface string and catalog description exists in both languages, enforced by tests. pytest suite (233 tests, including app smoke tests) with CI on GitHub Actions

*The rest of this README is in Indonesian.*

**🚀 Coba langsung di browser:** [talk-to-the-data.streamlit.app](https://talk-to-the-data.streamlit.app)

![Halaman pembuka](docs/screenshots/06_beranda.png)
![Chat](docs/screenshots/01_chat.png)

## Kenapa project ini ada?

Enam dashboard sebelumnya punya satu kelemahan yang sama: pengunjung harus tahu di mana tombolnya. Pertanyaan
sederhana seperti "provinsi mana yang belanjanya paling besar?" butuh membuka aplikasi yang tepat, memilih tab
yang tepat, lalu menggeser slider yang tepat. Project ini membalik arahnya: pengunjung bertanya, aplikasi yang
mencari.

Tantangan teknisnya menarik justru karena model bahasa **tidak boleh dipercaya begitu saja**:

1. Model tidak boleh mengarang angka. Semua angka harus datang dari pandas, bukan dari ingatan model.
2. Model tidak boleh menjalankan kode bebas di server publik. Ia hanya boleh mengisi formulir JSON yang
   sudah dibatasi (filter, kelompok, agregasi), dan aplikasi yang menjalankannya.
3. Semuanya harus muat di tier gratis: prompt sistem ringkas, riwayat dibatasi, hasil query dipotong.

## Fitur

| Bagian | Isi |
|---|---|
| Chat | Tanya dalam bahasa Inggris atau Indonesia. Jawaban = teks + grafik (bar, line, scatter, pie, peta) + expander **Sources & data** berisi proyek asal, dataset, tabel hasil query, dan tombol unduh CSV |
| Datasets | Ringkasan 73 dataset dari 26 proyek (baris, kolom, rentang waktu) dan **query builder** yang memakai mesin yang sama dengan chatbot, tanpa API key |
| How it works | Alur tool calling, potongan kode intinya, dan daftar keterbatasan |
| Learning mode | Toggle di sidebar: tiap jawaban menampilkan JSON yang dikirim model ke alat, hasil yang dikirim balik, dan percobaan yang gagal lalu diperbaiki |
| Dua bahasa | Dialog pilih bahasa di kunjungan pertama (bawaan English), pemilih EN/ID di bilah atas, dan pilihan yang ikut tersimpan di URL (`?lang=en` atau `?lang=id`) |

Sidebar: dua puluh enam pertanyaan contoh sekali klik, pilihan provider (Groq atau Gemini), API key untuk sesi
saat ini bila secrets kosong, dan tombol Clear chat. Enam pertanyaan pembuka juga tampil sebagai kartu di halaman
depan, jadi di HP tidak perlu membuka sidebar dulu.

![Sumber dan data](docs/screenshots/02_sumber.png)
![Learning mode](docs/screenshots/03_learning_mode.png)

### Dua bahasa

Antarmuka tersedia dalam English dan Bahasa Indonesia. Saat pertama dibuka, sebuah dialog menanyakan bahasa yang
diinginkan; kalau ditutup begitu saja, aplikasi memakai English. Pilihan disimpan selama sesi dan ditulis ke URL,
jadi tautan `https://talk-to-the-data.streamlit.app/?lang=id` langsung membuka versi Indonesia tanpa dialog.

Yang ikut berganti: semua teks antarmuka, contoh pertanyaan, deskripsi proyek dan dataset, arti tiap kolom di
query builder, dan bahasa jawaban saat pertanyaannya ambigu. Yang tidak diterjemahkan: nama kolom dan isi data,
karena itulah yang dipakai untuk memfilter. Semua teks ada di `src/bahasa.py` dan `src/katalog_en.py`, dan tes
menolak kalimat yang hanya ada di satu bahasa.

![Dialog pilih bahasa](docs/screenshots/00_bahasa.png)
![Versi Indonesia](docs/screenshots/07_indonesia.png)

### Tampilan

Tema gelap bergaya konsol, sejalan dengan [Eye of Garuda](https://github.com/Avalon2222/eye-of-garuda): bilah
status di atas (jumlah proyek, dataset, dan model yang sedang aktif), satu warna aksen, dan huruf monospace hanya
untuk judul dan label supaya teks panjang tetap nyaman dibaca. Palet grafik dipilih ulang untuk latar gelap dan
tetap bisa dibedakan oleh pembaca buta warna. Tampilannya dites di lebar 390, 412, dan 1440 px.

<p>
  <img src="docs/screenshots/08_hp_bahasa.png" width="32%" alt="Dialog pilih bahasa di HP" />
  <img src="docs/screenshots/09_hp_beranda.png" width="32%" alt="Halaman pembuka di HP" />
  <img src="docs/screenshots/10_hp_peta.png" width="32%" alt="Jawaban dengan peta di HP" />
</p>

## Cara menjalankan

```bash
git clone https://github.com/Avalon2222/talk-to-the-data.git
cd talk-to-the-data
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # lalu isi api_key
streamlit run app.py
```

API key gratis, tanpa kartu kredit: [Groq](https://console.groq.com/keys) (bawaan, model
`llama-3.3-70b-versatile`) atau [Google Gemini](https://aistudio.google.com/apikey) (`gemini-3.5-flash-lite`).
Tanpa secrets, key juga bisa diisi di sidebar untuk satu sesi. Halaman Datasets jalan tanpa key sama sekali.

Buka `http://localhost:8501`. Jalankan tes dengan `python -m pytest tests/ -v` (233 tes, tanpa internet,
tanpa API key; otomatis jalan di GitHub Actions setiap push dan pull request).

Memperbarui snapshot data dari semua repo (butuh internet):

```bash
python scripts/sinkron_data.py                 # unduh dari GitHub
python scripts/sinkron_data.py --lokal ..      # atau salin dari clone lokal di folder induk
```

## Cara kerja (ringkas)

```mermaid
flowchart LR
    U[Pertanyaan] --> L[LLM<br/>Groq / Gemini]
    K[src/katalog.py<br/>daftar dataset + kolom] -. prompt sistem .-> L
    L -->|tool call: JSON| Q[src/query.py<br/>filter → hitung → agregasi → urut]
    D[data/*.csv, *.json<br/>snapshot 26 proyek] --> Q
    Q -->|40 baris JSON| L
    L --> J[Jawaban teks + sumber]
    Q --> G[src/grafik.py<br/>Plotly]
    J --> S[app.py<br/>Streamlit chat]
    G --> S
```

Inti loop-nya ada di `src/llm.py`:

```python
for putaran in range(MAKS_PUTARAN):
    pesan = klien.chat(messages, tools=alat.definisi)       # model: teks, atau minta memanggil alat
    if not pesan.get("tool_calls"):
        return Jawaban(pesan["content"], langkah)           # jawaban akhir
    for p in pesan["tool_calls"]:
        teks, lampiran = alat.jalankan(p["function"]["name"], json.loads(p["function"]["arguments"]))
        messages.append({"role": "tool", "tool_call_id": p["id"], "content": teks})
```

Dan satu contoh "formulir" yang diisi model untuk pertanyaan *provinsi mana yang belanja daerahnya paling
besar di 2024*:

```json
{"dataset": "apbd_provinsi",
 "filter": [{"kolom": "akun", "op": "==", "nilai": "Belanja Daerah"}, {"kolom": "tahun", "op": "==", "nilai": 2024}],
 "kolom": ["provinsi", "realisasi"], "urut": {"kolom": "realisasi", "turun": true}, "limit": 10,
 "grafik": {"jenis": "bar", "x": "provinsi", "y": "realisasi", "judul": "Realisasi belanja daerah 2024"}}
```

Kalau formulirnya salah (kolom tidak ada, rumus ditolak), pesan galatnya dikirim balik ke model dan model
memperbaiki sendiri. Penjelasan lengkap di [docs/BELAJAR.md](docs/BELAJAR.md).

## Contoh pertanyaan

- Provinsi mana yang belanja daerahnya paling besar di 2024? Tampilkan 10 teratas.
- Bagaimana tren rata-rata harga Bitcoin per tahun sejak 2020?
- Gempa M≥5 sebulan terakhir ada berapa, dan di mana saja? Tampilkan petanya.
- Which airlines own the sky over Indonesia right now?
- How many Kodim and Yonif does each province have? Show the top 10.
- Lanud mana yang memberi radius tempur terjauh bagi pesawat tempur TNI AU, dan dengan pesawat apa?
- Gunung api mana saja yang statusnya Siaga atau Awas?
- Berapa BTC yang dipindahkan paus per hari, dibagi menurut pola transaksi?
- Berita kategori apa yang paling sering muncul di hari-hari Bitcoin paling liar?
- Di kota mana upah minimum paling lama untuk beli rumah seken, kalau nabung 30% gaji?
- Provinsi mana yang paling banyak titik apinya minggu ini?
- Which countries had the most conflict deaths in 2025?
- Bagaimana tren kapal yang melintasi Selat Malaka per bulan sejak 2019?
- Negara mana yang punya satelit militer paling banyak?
- Kawasan mana di Jabodetabek yang rata-rata PM2.5-nya paling tinggi?

## Struktur folder

```
talk-to-the-data/
├── app.py                     # tampilan Streamlit: chat, Datasets, How it works, pilih bahasa
├── src/
│   ├── katalog.py             # daftar proyek, dataset, arti kolom, pemuat data
│   ├── katalog_en.py          # deskripsi proyek, dataset, dan arti kolom versi Inggris
│   ├── bahasa.py              # semua teks antarmuka dalam dua bahasa + contoh pertanyaan
│   ├── tampilan.py            # CSS tema gelap dan potongan HTML (bilah status, pembuka)
│   ├── query.py               # query terstruktur di atas pandas (filter, hitung, agregasi, urut)
│   ├── grafik.py              # spesifikasi grafik → Plotly
│   ├── alat.py                # definisi tool (JSON schema) + prompt sistem
│   ├── llm.py                 # klien API kompatibel OpenAI + loop tool calling
│   ├── maskapai.py            # callsign → maskapai (dari who-owns-the-sky)
│   ├── mmsi.py                # MMSI → negara bendera, kode tipe kapal (dari strait-watch)
│   └── wilayah.py             # titik → provinsi, ray casting numpy (dari burning-archipelago)
├── data/<id-proyek>/          # snapshot CSV/JSON dari tiap repo (lihat data/SUMBER_DATA.md)
├── scripts/sinkron_data.py    # perbarui snapshot dari GitHub atau clone lokal
├── tests/                     # pytest, tanpa internet, tanpa API key
└── docs/
    ├── BELAJAR.md             # panduan 10 langkah: tool calling dari nol
    ├── LATIHAN.md             # 9 latihan bertingkat
    └── screenshots/
```

## Keterbatasan

- **Snapshot, bukan data langsung.** Gempa, pesawat, dan paus Bitcoin adalah potret saat data disalin dari
  repo asalnya. Untuk data langsung, buka aplikasi masing-masing proyek.
- **Model bisa salah memilih kolom atau filter.** Expander *Sumber & data* ada supaya pembaca bisa mengecek
  query yang benar-benar dijalankan, bukan hanya kalimat jawabannya.
- **Query terstruktur punya batas.** Tidak ada join antar dataset, regresi, atau teks bebas. Latihan 7 di
  [docs/LATIHAN.md](docs/LATIHAN.md) membahas cara menambahnya.
- **Tier gratis dibatasi** per menit dan per hari. Saat kena batas, aplikasi menampilkan saran tunggu.
- **Bukan saran investasi.** Jawaban soal Bitcoin hanya membaca data historis.

## Lisensi

MIT. Data mengikuti lisensi sumber masing-masing proyek (lihat [data/SUMBER_DATA.md](data/SUMBER_DATA.md)).
