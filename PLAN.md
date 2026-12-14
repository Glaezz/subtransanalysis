# Rencana Pelaksanaan Proyek

Dokumen ini menguraikan urutan pekerjaan, luaran, dan cara verifikasi pada
setiap tahap. Batas waktu pengumpulan adalah **15 Desember 2026, 23.59 WIB**.
Prioritas diberikan pada luaran wajib; fitur opsional dikerjakan setelah seluruh
kebutuhan wajib selesai.

## Tahapan

| # | Tahap | Luaran | Verifikasi |
|---|---|---|---|
| 0 | Instalasi QGIS, PostgreSQL, dan PostGIS; pembuatan database `sig_uas`; penyalinan `.env.example` menjadi `.env` | Basis data siap | `SELECT postgis_version();` berhasil |
| 1 | Setup lingkungan Python dan konfigurasi proyek | `config.py`, `requirements.txt`, `check_env.py` | Pemeriksaan lingkungan selesai tanpa error; koneksi database berhasil |
| 2 | Pengambilan dan pembersihan data OSM, metadata, dan laporan kualitas | `layers.gpkg`, metadata, template CSV | `layers.gpkg` dibuka di QGIS; posisi halte, kelengkapan kampus, dan cakupan permukiman diperiksa |
| 3 | Pengisian data penduduk dan luas wilayah dari BPS Kota Surabaya | `penduduk_kelurahan.csv` | Nama kelurahan cocok dengan data spasial; tahun dan sumber dicatat |
| 4 | Digitasi layer permukiman di QGIS dengan basemap citra | Layer `permukiman_digitasi` | Atribut terisi, CRS 32749, dan tidak ada poligon tumpang tindih |
| 5 | Analisis buffer, overlay, network service area, dan statistik | `analysis.gpkg`, CSV, `dokumentasi_analisis.md` | Buffer 400 m/800 m diuji ulang di QGIS dan luasnya dibandingkan |
| 6 | Pemuatan data ke PostGIS, join, query, dan dokumentasi | SQL, dokumentasi database, dump | Setiap query dijalankan di pgAdmin atau QGIS DB Manager; hasil join dan query disimpan sebagai tangkapan layar |
| 7 | Ekspor GeoJSON dan pembuatan peta web | `05_WebGIS/source_code/` | Peta dijalankan lokal; layer toggle, popup, pencarian, dan tampilan ponsel diuji |
| 8 | Deployment ke GitHub Pages | URL publik dan tangkapan layar | URL dibuka dari perangkat lain; tautan dicantumkan di README |
| 9 | Layout peta di QGIS | `03_Layout_Peta/` dan `07_Project_QGIS/` | Judul, legenda, skala, panah utara, sumber, dan atribusi lengkap; PDF dan PNG 300 DPI dihasilkan |
| 10 | Penyusunan laporan akhir | `06_Laporan/` | Angka dan referensi ditelusuri; format dan isi diperiksa dengan daftar periksa |
| 11 | Pemeriksaan akhir dan pengumpulan | Paket tugas di Google Drive | Struktur folder, tautan, dan izin akses diperiksa |

## Urutan verifikasi

1. Data mentah dan data olahan OSM diperiksa sebelum analisis.
2. Hasil buffer, overlay, dan network service area diverifikasi di QGIS.
3. Join dan query PostGIS dijalankan ulang serta dibandingkan dengan hasil
   analisis.
4. Angka pada peta web dibandingkan dengan `stat_ringkasan.csv`.
5. Laporan diperiksa terhadap `checklist_laporan.md`.

## Jadwal kerja

| Hari | Target |
|---|---|
| Rabu 9 Desember | Tahap 0, 1, konfirmasi awal, dan tahap 2; mulai pengisian data penduduk |
| Kamis 10 Desember | Data penduduk selesai, digitasi, analisis, dan verifikasi |
| Jumat 11 Desember | Pemuatan PostGIS dan tangkapan layar; mulai peta web; sesi konsultasi 15.00–16.00 |
| Sabtu 12 Desember | Peta web selesai, deployment, dan layout peta |
| Minggu 13 Desember | Penyusunan laporan |
| Senin 14 Desember | Laporan selesai, pemeriksaan akhir, dan pengunggahan malam |
| Selasa 15 Desember | Cadangan |

Keterlambatan pengumpulan dikenai pengurangan 10 poin. Target internal
penyelesaian adalah 14 Desember 2026.

## Ketentuan pelaksanaan

- Penggunaan PostGIS, wilayah studi, dan tenggat dikonfirmasi sebelum pekerjaan
  dimulai.
- Digitasi dan layout peta dilakukan di QGIS.
- Data penduduk dan luas wilayah diisi dari publikasi BPS, bukan dari perkiraan.
- Seluruh angka pada laporan dan peta harus memiliki sumber file yang jelas.
- Fitur opsional seperti klik peta untuk jarak ke halte terdekat dan *kernel
  density* hanya dikerjakan setelah kebutuhan wajib selesai.
- Perubahan wilayah studi atau konstanta dilakukan di `scripts/config.py`,
  kemudian tahap pengolahan dijalankan ulang.
