# Web GIS Blindspot Halte Surabaya Timur

Peta web interaktif berbasis HTML, CSS, dan JavaScript murni tanpa proses build.
Peta menampilkan hasil analisis **first-mile/last-mile blindspot** halte
angkutan umum terhadap permukiman dan kampus di Kecamatan Sukolilo dan
Mulyorejo, Surabaya.

- **URL publik:** `https://glaezz.github.io/subtransanalysis/`
- **Stack:** Leaflet 1.9.4 dan Turf.js 7.1.0 dari CDN dengan versi dipin, tanpa API key.
- **Data:** © OpenStreetMap contributors (**ODbL**).

## Struktur folder

```
source_code/
├── index.html          # struktur halaman
├── style.css           # tata letak responsif hingga 360 px
├── app.js              # logika peta
└── data/               # dihasilkan oleh scripts/04_export_web.py
    ├── halte.geojson
    ├── kampus.geojson
    ├── permukiman.geojson
    ├── kelurahan.geojson
    ├── buffer_400.geojson
    ├── buffer_800.geojson
    ├── service_area_800.geojson
    ├── blindspot_jalan_800.geojson
    └── ringkasan.json  # panel angka, disalin dari stat_ringkasan.csv
```

## Layer pada peta

| Layer | Sumber | Keterangan |
|---|---|---|
| Halte | `halte` (OSM) | Titik halte; popup berisi nama, operator, dan kelurahan |
| Kampus | `kampus_status` | Warna mengikuti status: hijau ≤400 m, oranye 400–800 m, merah >800 m |
| Permukiman | `permukiman` + `permukiman_digitasi` | Dua kelompok: OSM dan hasil digitasi |
| Buffer 400 m / 800 m | `buffer_400/800` | Lingkaran garis lurus dari seluruh halte |
| Service area 800 m | `service_area_800` | Area yang dapat dicapai dengan berjalan kaki mengikuti jaringan jalan |
| Blindspot jalan kaki 800 m | `blindspot_jalan_800` | Permukiman di luar service area 800 m |
| Batas kelurahan | `kelurahan` (OSM) | 13 kelurahan wilayah studi |

Angka pada panel informasi berasal dari
`04_Hasil_Analisis/Analisis_Lainnya/stat_ringkasan.csv` melalui
`data/ringkasan.json`. Nilai tersebut tidak diketik ulang ke dalam kode peta.

## Menjalankan secara lokal

Peta memerlukan server lokal karena browser memblokir `fetch()` pada protokol
`file://`.

```powershell
cd 05_WebGIS/source_code
python -m http.server 8000
```

Buka <http://localhost:8000> di browser, lalu hentikan server dengan `Ctrl + C`.

Untuk membuat ulang `data/*.geojson` setelah analisis berubah:

```powershell
# dari root repo
.\.venv\Scripts\python.exe scripts/04_export_web.py
```

## Deployment ke GitHub Pages

1. Pastikan repositori tersedia di GitHub dan branch utama bernama `master`.
2. Buka **Settings → Pages**.
3. Pada **Build and deployment → Source**, pilih **GitHub Actions**.
4. Buat file `.github/workflows/pages.yml` dengan isi berikut.

   ```yaml
   name: Deploy WebGIS ke GitHub Pages

   on:
     push:
       branches: [master]
     workflow_dispatch:

   permissions:
     contents: read
     pages: write
     id-token: write

   concurrency:
     group: pages
     cancel-in-progress: true

   jobs:
     deploy:
       runs-on: ubuntu-latest
       environment:
         name: github-pages
         url: ${{ steps.deployment.outputs.page_url }}
       steps:
         - uses: actions/checkout@v4
         - uses: actions/configure-pages@v5
           with:
             enablement: true
         - uses: actions/upload-pages-artifact@v3
           with:
             path: 05_WebGIS/source_code
         - id: deployment
           uses: actions/deploy-pages@v4
   ```

   Nilai `path` menunjuk ke folder yang berisi `index.html` sehingga situs
   menggunakan isi `05_WebGIS/source_code` tanpa mengubah struktur folder proyek.

5. Commit dan push file workflow ke branch utama:

   ```powershell
   git add .github/workflows/pages.yml
   git commit -m "ci: deploy web map ke GitHub Pages"
   git push origin master
   ```

6. Tunggu 1–3 menit. Pada tab **Actions**, status deployment akan terlihat.
   Alamat situs muncul di **Settings → Pages** dengan format
   `https://<username>.github.io/<nama-repo>/`.

7. Buka alamat tersebut di desktop dan ponsel. Screenshot desktop dan seluler
   disimpan di folder `05_WebGIS/screenshot/`.

Catatan: apabila repositori menggunakan branch `main`, ganti nilai `master`
pada bagian `on.push.branches` dan sesuaikan instruksi push.

## Fitur

- Dua basemap: OpenStreetMap dan Carto Positron.
- Delapan layer yang dapat dinyalakan dan dimatikan melalui layer control.
- Legenda otomatis mengikuti layer aktif, dengan warna dan label teks.
- Popup atribut untuk setiap layer.
- Pencarian halte dan kampus dengan saran otomatis, `flyTo`, dan pembukaan popup.
- Panel ringkasan angka yang dapat dilipat pada layar kecil.
- Tombol kembali ke wilayah studi.
- Klik peta opsional untuk menampilkan halte terdekat, jarak **garis lurus**,
  dan status terlayani/blindspot.

## Batasan analisis

- Analisis memakai **semua 226 halte** di OSM. Hanya 8 halte yang menyebut
  operator tertentu, sehingga hasil mengukur akses ke halte angkutan umum secara
  umum, bukan akses ke satu operator.
- Persentase terlayani jalan kaki merupakan **batas bawah** karena service area
  hanya mencakup buffer 50 m di kiri dan kanan ruas jalan. Blindspot jalan kaki
  merupakan **batas atas**.

## Atribusi

Data peta: © OpenStreetMap contributors, tersedia di bawah
[Open Database License (ODbL)](https://www.openstreetmap.org/copyright).
Basemap terang: © CARTO. Pustaka: Leaflet (BSD-2-Clause) dan Turf.js (MIT).
