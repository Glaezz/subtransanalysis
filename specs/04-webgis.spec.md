# Spesifikasi Web GIS Interaktif dan Ekspor Data Web

## Tujuan

Membuat peta web statis tanpa backend yang menampilkan layer dan hasil analisis
blindspot, memenuhi kebutuhan web map, dan siap dipublikasikan melalui GitHub
Pages.

## Konteks

Web map dibangun dengan HTML, CSS, dan JavaScript murni; Leaflet 1.9.x dan
Turf.js dari CDN dengan versi dipin; tanpa npm atau proses build. Angka pada
peta berasal dari `stat_ringkasan.csv` dan tidak ditulis ulang di dalam kode.

## Input

`01_Data/Processed_Data/layers.gpkg`, `analysis.gpkg`, dan
`04_Hasil_Analisis/Analisis_Lainnya/stat_ringkasan.csv`.

## Luaran

- `scripts/04_export_web.py` menghasilkan `05_WebGIS/source_code/data/*.geojson`
  dalam EPSG:4326, koordinat dibulatkan 6 desimal, geometri disederhanakan
  seperlunya, setiap file kurang dari 2 MB, dan hanya memuat atribut yang dipakai
  popup.
- `05_WebGIS/source_code/index.html`, `style.css`, dan `app.js`.
- `05_WebGIS/README.md` memuat deskripsi proyek, daftar layer dan sumber, cara
  menjalankan secara lokal, panduan deployment ke GitHub Pages, URL publik, dan
  atribusi © OpenStreetMap contributors.

## Fitur wajib

| Fitur | Rincian |
|---|---|
| Basemap | OSM standar dan satu basemap terang, misalnya Carto Positron; atribusi tampil |
| Layer toggle | Minimal 3 layer, target 7: halte, kampus berstatus warna, permukiman, buffer 400 m, buffer 800 m, blindspot jalan kaki 800 m, dan service area; dikelompokkan pada layer control |
| Popup | Atribut setiap fitur dalam bahasa Indonesia, misalnya halte: nama, operator, kelurahan; kampus: nama, jarak ke halte terdekat, status |
| Legenda | Mengikuti layer aktif, warna konsisten, dan menggunakan label teks selain warna |
| Zoom dan pan | Bawaan Leaflet, dengan tombol kembali ke wilayah studi |
| Pencarian | Pencarian nama halte/kampus dengan saran otomatis, `flyTo`, dan pembukaan popup |
| Panel informasi | Ringkasan angka kunci dari `stat_ringkasan.csv` melalui JSON |
| Responsif | Pada lebar 360 px, panel informasi dapat dilipat, kontrol tidak menutupi peta, dan popup terbaca |

## Fitur opsional

Klik peta untuk menghitung halte terdekat dengan `turf.nearestPoint`,
menampilkan jarak dalam meter dan status "Terlayani ≤400 m", "Terlayani
400–800 m", atau "Blindspot >800 m", serta menggambar garis ke halte. Antarmuka
menjelaskan bahwa jarak dihitung **garis lurus**. Fitur ini dikerjakan setelah
seluruh kriteria wajib terpenuhi.

## Kriteria verifikasi

- Halaman terbuka melalui `python -m http.server` tanpa error pada console
  browser.
- Minimal 3 layer dapat dinyalakan dan dimatikan; legenda mengikuti layer aktif.
- Setiap layer interaktif memiliki popup dengan atribut yang benar; minimal tiga
  fitur per layer diuji.
- Pencarian menemukan satu halte dan satu kampus yang ada pada data.
- Tidak ada dependensi selain Leaflet dan Turf.js (serta plugin ringan opsional)
  dari CDN dengan versi dipin; tidak ada API key.
- Setiap file GeoJSON kurang dari 2 MB dan total muat awal wajar.
- Layout tidak mengalami overflow horizontal pada lebar 360 px.
- Angka pada panel informasi sama dengan `stat_ringkasan.csv`.
- README memuat langkah deployment yang dapat diikuti.

## Di luar cakupan

Deployment dan tangkapan layar desktop/mobile, backend/API, framework React/Vue,
serta basemap berbayar atau yang memerlukan API key. Deployment dilakukan melalui
GitHub Pages; tangkapan layar disimpan di `05_WebGIS/screenshot/`.

## Kondisi yang memerlukan konfirmasi

- Satu GeoJSON tidak dapat dibuat kurang dari 2 MB tanpa merusak makna data.
  Pilihan yang dipertimbangkan: penyederhanaan lebih agresif atau pengecilan
  wilayah studi.
- Terdapat kebutuhan pustaka yang tidak tersedia dari CDN umum.
