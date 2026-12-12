# Web GIS Blindspot Halte Surabaya Timur

Peta web interaktif (HTML + CSS + JavaScript murni, tanpa build step) yang
menampilkan hasil analisis **first-mile/last-mile blindspot** halte angkutan
umum terhadap permukiman dan kampus di Kecamatan Sukolilo & Mulyorejo,
Surabaya.

- **URL web map:** `[ISI SETELAH DEPLOY]`
- Stack: Leaflet 1.9.4 + Turf.js 7.1.0 (CDN, versi dipin), tanpa API key.
- Data: © OpenStreetMap contributors (**ODbL**).

## Isi folder

```
source_code/
├── index.html          # struktur halaman
├── style.css           # tata letak (responsif sampai 360 px)
├── app.js              # logika peta (komentar bahasa Indonesia)
└── data/               # dibuat oleh scripts/04_export_web.py
    ├── halte.geojson
    ├── kampus.geojson
    ├── permukiman.geojson
    ├── kelurahan.geojson
    ├── buffer_400.geojson
    ├── buffer_800.geojson
    ├── service_area_800.geojson
    ├── blindspot_jalan_800.geojson
    └── ringkasan.json  # angka panel info, disalin dari stat_ringkasan.csv
```

## Layer di peta

| Layer | Sumber | Keterangan |
|---|---|---|
| Halte | `halte` (OSM) | Titik halte; popup nama, operator, kelurahan |
| Kampus | `kampus_status` (SPEC-02) | Warna mengikuti status: hijau ≤400 m, oranye 400–800 m, merah >800 m |
| Permukiman | `permukiman` + `permukiman_digitasi` | Dua kelompok: OSM dan digitasi manual |
| Buffer 400 m / 800 m | `buffer_400/800` (SPEC-02) | Lingkaran garis lurus dari semua halte |
| Service area 800 m | `service_area_800` (SPEC-02) | Area yang dapat dicapai berjalan kaki mengikuti jaringan jalan |
| Blindspot jalan kaki 800 m | `blindspot_jalan_800` (SPEC-02) | Permukiman di luar service area 800 m |
| Batas kelurahan | `kelurahan` (OSM) | 13 kelurahan wilayah studi |

Angka di panel info seluruhnya berasal dari
`04_Hasil_Analisis/Analisis_Lainnya/stat_ringkasan.csv` (lewat
`data/ringkasan.json`). Angka tidak diketik manual.

## Menjalankan di komputer sendiri

Peta memerlukan server lokal karena browser memblokir `fetch()` pada file
`file://`.

```powershell
cd 05_WebGIS/source_code
python -m http.server 8000
```

Lalu buka <http://localhost:8000> di browser. Hentikan server dengan
`Ctrl + C`.

Untuk membuat ulang `data/*.geojson` setelah analisis berubah:

```powershell
# dari root repo
.\.venv\Scripts\python.exe scripts/04_export_web.py
```

## Cara deploy ke GitHub Pages (untuk pemula)

1. **Pastikan repo sudah ada di GitHub** dan branch utamanya bernama `main`.

2. Di GitHub, buka **Settings → Pages**.

3. Pada **Build and deployment → Source**, pilih **GitHub Actions**
   (bukan "Deploy from a branch").

4. Buat file `.github/workflows/pages.yml` di repo (folder `.github` mungkin
   belum ada — buat folder baru). Isinya:

   ```yaml
   name: Deploy WebGIS ke GitHub Pages

   on:
     push:
       branches: [main]
     workflow_dispatch:

   permissions:
     contents: read
     pages: write
     id-token: write

   jobs:
     deploy:
       runs-on: ubuntu-latest
       environment:
         name: github-pages
         url: ${{ steps.deployment.outputs.page_url }}
       steps:
         - uses: actions/checkout@v4
         - uses: actions/configure-pages@v5
         - uses: actions/upload-pages-artifact@v3
           with:
             path: 05_WebGIS/source_code
         - id: deployment
           uses: actions/deploy-pages@v4
   ```

   `path:` menunjuk ke folder yang berisi `index.html`. Jadi struktur folder
   tugas tetap sesuai permintaan dosen.

5. Commit dan push file tersebut ke branch `main`:

   ```powershell
   git add .github/workflows/pages.yml
   git commit -m "ci: deploy web map ke GitHub Pages"
   git push
   ```

6. Tunggu 1–3 menit. Buka tab **Actions** di repo; kalau centang hijau,
   alamat peta muncul di **Settings → Pages** dengan bentuk:

   `https://<username>.github.io/<nama-repo>/`

7. Salin alamat itu ke bagian atas README ini (ganti `[ISI SETELAH DEPLOY]`).

8. Buka alamat tersebut di ponsel dan desktop. Ambil screenshot untuk folder
   `screenshot/` (manual).

Catatan: kalau repository memakai branch `master`, ganti `main` pada bagian
`on: push: branches:` menjadi `master`.

## Fitur

- Dua basemap: OpenStreetMap dan Carto Positron (terang).
- 8 layer yang bisa dinyalakan/dimatikan lewat layer control.
- Legenda otomatis mengikuti layer yang aktif (warna + label teks).
- Popup atribut untuk setiap layer.
- Pencarian halte/kampus dengan saran otomatis, `flyTo`, dan buka popup.
- Panel ringkasan angka (dari CSV) yang bisa dilipat di layar kecil.
- Tombol "Kembali ke wilayah studi".
- Klik peta (opsional): menampilkan halte terdekat dan jarak **garis lurus**
  beserta status terlayani/blindspot.

## Catatan analisis yang perlu disebut di laporan

- Analisis memakai **semua 226 halte** di OSM (hanya 8 yang menyebut operator
  tertentu), jadi ini mengukur akses ke halte angkutan umum, bukan satu
  operator.
- Persentase "terlayani jalan kaki" adalah **batas bawah** karena service area
  hanya buffer 50 m di kiri-kanan ruas jalan; blindspot jalan kaki adalah
  **batas atas**.

## Atribusi

Data peta: © OpenStreetMap contributors, tersedia di bawah
[Open Database License (ODbL)](https://www.openstreetmap.org/copyright).
Basemap terang: © CARTO. Pustaka: Leaflet (BSD-2-Clause), Turf.js (MIT).
