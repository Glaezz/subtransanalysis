# Panduan Proyek dan Konvensi

## 1. Gambaran proyek

Proyek UAS mata kuliah Sistem Informasi Geografis (SIG) dengan judul
*"Pengembangan Peta Digital Interaktif Berbasis SIG dengan Analisis Spasial dan
Visualisasi Data"*.

Studi kasus: analisis *first-mile/last-mile blindspot* halte angkutan umum
Surabaya (Suroboyo Bus, Trans Semanggi, dan Feeder Wira-Wiri) terhadap
permukiman dan kampus. Analisis mengukur area permukiman dan kampus yang berada
di luar jarak jalan kaki ideal (**400 m** dan **800 m**) dari halte terdekat,
kemudian menampilkannya pada peta web interaktif.

Dokumen pendamping: `PRD.md` (kebutuhan produk), `PLAN.md` (rencana
pelaksanaan), dan `specs/*.spec.md` (spesifikasi teknis per tahap).
Batas waktu pengumpulan: **15 Desember 2026, 23.59 WIB**. Prioritas diberikan
pada luaran wajib.

## 2. Prinsip kerja

1. **Data dan angka harus dapat ditelusuri.** Angka pada laporan dan peta berasal
   dari hasil pengolahan data. Jika data tidak tersedia, pekerjaan dihentikan
   dan kondisi tersebut dilaporkan.
2. **Kode harus dapat dipahami dan dijelaskan.** Kode ditulis sederhana, linear,
   dengan komentar bahasa Indonesia yang menjelaskan alasan langkah, bukan hanya
   tindakannya. Abstraksi berlebihan, metaprogramming, dan dependensi yang tidak
   diperlukan dihindari.
3. **Reprodusibel.** Setiap program dapat dijalankan ulang dari awal dan
   menghasilkan output yang sama (idempoten). `Raw_Data/` tidak ditimpa tanpa
   flag `--refresh`.
4. **Pekerjaan QGIS dan laporan final dipertahankan.** `07_Project_QGIS/`,
   `03_Layout_Peta/`, `06_Laporan/`, dan layer hasil digitasi (`*_digitasi` pada
   `layers.gpkg`) tidak diubah oleh proses otomatis.
5. **Tidak ada kredensial di repo.** Kredensial database hanya disimpan di
   `.env` yang di-.gitignore. Contoh konfigurasi tersedia di `.env.example`.
6. **Perubahan sistem dan riwayat git dilakukan secara hati-hati.** Instalasi
   paket sistem, perubahan konfigurasi global, dan `git push --force` memerlukan
   persetujuan pemilik proyek.
7. **Atribusi data OSM.** Teks "© OpenStreetMap contributors (ODbL)" dicantumkan
   pada metadata, popup/footer peta web, dan laporan.

## 3. Teknologi

- Python 3.11+: `geopandas`, `shapely`, `pyogrio`, `osmnx`, `networkx`, `pandas`,
  `sqlalchemy`, `geoalchemy2`, `psycopg2-binary`, `python-dotenv`
- PostgreSQL + PostGIS (database `sig_uas`, schema `sig_uas`)
- QGIS 3.x untuk digitasi, layout peta, dan file `.qgz`
- Web: HTML + CSS + JavaScript murni, **Leaflet 1.9.x** dan **Turf.js**, tanpa
  build step/npm. Hosting: GitHub Pages.

Panduan setup lingkungan tersedia di `specs/00-setup.spec.md`.

## 4. Sistem koordinat

- **Penyimpanan dan web:** EPSG:4326 (WGS 84).
- **Operasi jarak, luas, dan buffer:** EPSG:32749 (WGS 84 / UTM zona 49S, satuan
  meter). Surabaya berada pada zona ini.
- Buffer dalam derajat menghasilkan nilai yang salah. Setiap operasi analisis
  memeriksa `gdf.crs.to_epsg() == 32749` sebelum buffer, overlay, atau
  pengukuran luas.
- Konstanta disimpan di `scripts/config.py` dan tidak ditulis ulang di dalam
  program.

## 5. Struktur folder

```
.
├── AGENTS.md  PRD.md  PLAN.md  .env.example  requirements.txt  .gitignore
├── specs/                      # spesifikasi teknis
├── scripts/                    # config.py, 01_..., 02_..., 03_...
├── sql/                        # skema dan query PostGIS
├── 01_Data/{Raw_Data,Processed_Data,Metadata}/
├── 02_Geodatabase/
├── 03_Layout_Peta/
├── 04_Hasil_Analisis/{Analisis_Buffer,Analisis_Overlay,Analisis_Lainnya}/
├── 05_WebGIS/{source_code,screenshot}/
├── 06_Laporan/                 # naskah sumber .md dan PDF final
└── 07_Project_QGIS/
```

Nama folder tidak diubah karena struktur ini menjadi bagian dari paket tugas.

## 6. Konvensi kode dan data

- Satu program per tahap, dijalankan melalui `python scripts/NN_nama.py` dari root
  repo. Path dibangun dari `config.py` menggunakan `pathlib`.
- Setiap program mencetak **ringkasan verifikasi** pada akhir proses: nama layer,
  jumlah fitur, CRS, bbox, total luas untuk poligon, dan jumlah geometri tidak
  valid yang diperbaiki.
- Geometri tidak valid diperbaiki dengan `make_valid`; jumlahnya dicatat.
- Nama kolom menggunakan `snake_case` tanpa spasi. Kunci kelurahan:
  `kelurahan_id` (integer berurutan) dan `kelurahan` (nama).
- Format file: GeoPackage (`.gpkg`) untuk data olahan, GeoJSON untuk data web,
  dan CSV untuk tabel.
- Commit dilakukan per tahap dengan pesan konvensional (`feat: ...`,
  `data: ...`, `docs: ...`). File lebih dari 50 MB tidak di-commit.

## 7. Kriteria penyelesaian

1. Program berjalan dari awal tanpa error.
2. Seluruh kriteria verifikasi pada spesifikasi terpenuhi dan hasilnya
   ditampilkan.
3. Output berada pada path yang ditetapkan.
4. Ringkasan akhir memuat: luaran yang dibuat, hasil setiap kriteria
   verifikasi, asumsi yang diambil, dan bagian yang perlu diperiksa di QGIS.

## 8. Kondisi yang memerlukan konfirmasi

Pekerjaan dihentikan dan kondisi dilaporkan kepada pemilik proyek jika:

- Data utama kosong, sangat sedikit, atau tidak lengkap menurut ambang pada
  spesifikasi.
- Terdapat pilihan yang mengubah makna analisis, misalnya memfilter halte hanya
  untuk satu operator atau memakai semua halte bus.
- Proses membutuhkan koneksi database atau kredensial yang belum tersedia.
- Spesifikasi bertentangan dengan panduan proyek atau ketentuan tugas.

## 9. Ketentuan luaran

- Minimal 3 layer spasial dengan metadata yang jelas.
- Geodatabase: PostGIS atau `.gdb`, minimal 2 join (attribute join dan spatial
  join), serta minimal 1 query spasial.
- Minimal 3 operasi geoprocessing: buffer, overlay, dan network service area.
- Web GIS: basemap, minimal 3 layer yang dapat di-toggle, popup atribut, legenda,
  zoom/pan, responsif, hosting online, source code lengkap, dan README.
- Laporan Bab I–V, minimal 15 halaman, dan minimal 5 referensi.
