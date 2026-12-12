---
type: Spec
id: SPEC-04
title: Web GIS interaktif (Leaflet) dan ekspor data web
status: draft
depends_on: [SPEC-02]
sources: [scripts/04_export_web.py, 05_WebGIS/source_code/index.html, 05_WebGIS/source_code/style.css, 05_WebGIS/source_code/app.js]
---

## Tujuan
Membuat peta web statis (tanpa backend) yang menampilkan layer dan hasil analisis blindspot, memenuhi seluruh fitur minimal rubrik, siap di-hosting di GitHub Pages.

## Konteks
Baca `AGENTS.md`. Tumpukan: HTML + CSS + JS murni, Leaflet 1.9.x, Turf.js; **tanpa npm/build**. Angka di peta harus berasal dari `stat_ringkasan.csv` (jangan diketik manual).

## Input
`01_Data/Processed_Data/layers.gpkg`, `analysis.gpkg`, `04_Hasil_Analisis/Analisis_Lainnya/stat_ringkasan.csv`.

## Output (path persis)
- `scripts/04_export_web.py` → `05_WebGIS/source_code/data/*.geojson` (EPSG:4326, koordinat dibulatkan 6 desimal, geometri disederhanakan seperlunya, **tiap file < 2 MB**, hanya atribut yang dipakai popup)
- `05_WebGIS/source_code/index.html`, `style.css`, `app.js`
- `05_WebGIS/README.md`: deskripsi proyek, daftar layer & sumber, cara menjalankan lokal (`python -m http.server` di folder `source_code`), cara deploy ke GitHub Pages langkah demi langkah, atribusi (© OpenStreetMap contributors), tanda "URL web map: [ISI SETELAH DEPLOY]"

## Fitur wajib
| Fitur | Rincian |
|---|---|
| Basemap | OSM standar + satu basemap terang (mis. Carto Positron) yang bisa dipilih, atribusi tampil |
| Layer toggle (≥3; target 7) | halte, kampus (status berwarna), permukiman, buffer 400 m, buffer 800 m, blindspot (jalan kaki 800 m), service area; dikelompokkan di layer control |
| Popup | Atribut tiap fitur dalam bahasa Indonesia (mis. halte: nama, operator, kelurahan; kampus: nama, jarak ke halte terdekat, status) |
| Legenda | Mengikuti layer yang aktif; warna konsisten dengan peta; tidak hanya mengandalkan warna (gunakan label teks) |
| Zoom & pan | Bawaan Leaflet; tombol "kembali ke wilayah studi" |
| Search | Kolom pencarian nama halte/kampus dengan saran otomatis, `flyTo` + buka popup |
| Panel info | Ringkasan angka kunci (dari `stat_ringkasan.csv` → JSON) |
| Responsif | Layar 360 px: panel info bisa dilipat, kontrol tidak menutupi peta, popup terbaca |

## Fitur opsional (kerjakan HANYA jika semua TC wajib lulus)
Klik peta → hitung halte terdekat dengan `turf.nearestPoint`, tampilkan jarak (m) dan status "Terlayani ≤400 m", "Terlayani 400–800 m", atau "Blindspot >800 m", gambar garis ke halte. Tulis jelas di UI bahwa jarak dihitung **garis lurus**.

## Kriteria penerimaan
- [TC-1] Halaman terbuka dari `python -m http.server` tanpa error di console browser.
- [TC-2] ≥3 layer dapat di-toggle on/off dan legenda mengikuti.
- [TC-3] Setiap fitur layer interaktif memiliki popup dengan atribut yang benar (uji sampel 3 fitur per layer dan tunjukkan).
- [TC-4] Pencarian menemukan satu halte dan satu kampus yang ada di data (tunjukkan contoh).
- [TC-5] Tidak ada dependensi selain Leaflet, Turf.js (dan plugin ringan opsional) dari CDN dengan versi dipin; tidak ada API key.
- [TC-6] Tiap file GeoJSON < 2 MB; total muat awal wajar.
- [TC-7] Layout tidak overflow horizontal pada lebar 360 px (periksa dengan emulasi perangkat atau tes otomatis sederhana).
- [TC-8] Angka di panel info sama dengan `stat_ringkasan.csv`.
- [TC-9] README memuat langkah deploy yang bisa diikuti pemula.

## Di luar cakupan
Hosting/deploy (mahasiswa mendorong ke GitHub), screenshot desktop dan mobile (manual), backend/API, framework (React/Vue), basemap berbayar atau yang memerlukan API key.

## Berhenti dan tanya jika
- Satu GeoJSON tidak bisa dibuat < 2 MB tanpa merusak makna data (usulkan: sederhanakan lebih agresif atau perkecil wilayah).
- Ada kebutuhan library yang tidak tersedia dari CDN umum.

## Prompt pembuka (salin ke opencode)
> Baca `AGENTS.md`, `PRD.md`, lalu kerjakan `specs/04-webgis.spec.md`. Hasil analisis dari SPEC-02 sudah ada. Buat skrip ekspor dan web map, jalankan server lokal, dan tampilkan hasil TC-1 sampai TC-9. Fitur opsional hanya jika semua TC wajib lulus. Kodenya harus sederhana dan berkomentar bahasa Indonesia supaya aku bisa menjelaskannya.
