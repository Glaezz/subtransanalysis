# Spesifikasi Geodatabase PostGIS: Skema, Join, dan Query Spasial

## Tujuan

Memuat data ke PostGIS dengan struktur terorganisasi, menerapkan **attribute
join** dan **spatial join**, serta membuat minimal satu query spasial dengan
target tiga query, lengkap dengan dokumentasi struktur dan relasi.

## Konteks

PostgreSQL dan PostGIS tersedia pada database `sig_uas`. Kredensial disimpan di
`.env` dan tidak ditampilkan pada output atau log. Seluruh geometri menggunakan
EPSG:32749.

## Input

- `01_Data/Processed_Data/layers.gpkg` dan `analysis.gpkg`
- `01_Data/Raw_Data/penduduk_kelurahan.csv` dengan kolom
  `kelurahan,jumlah_penduduk,luas_km2,tahun,sumber`, diisi dari publikasi BPS.

## Luaran

- `sql/01_schema.sql`: `CREATE SCHEMA sig_uas`, tabel, primary key, foreign key,
  indeks GIST, dan komentar tabel.
- `sql/02_joins.sql`: attribute join dan spatial join.
- `sql/03_queries.sql`: query spasial dengan komentar penjelasan.
- `scripts/03_load_postgis.py`: memuat layer GeoPackage dan CSV ke PostGIS
  menggunakan `geoalchemy2`/`to_postgis`; idempoten dengan `if_exists="replace"`
  hanya untuk tabel milik skema proyek.
- `02_Geodatabase/dokumentasi_database.md`: daftar tabel dan kolom, ERD Mermaid,
  penjelasan relasi, dan prosedur pemulihan database.
- `02_Geodatabase/sig_uas_dump.sql` dari `pg_dump --schema=sig_uas` jika
  `pg_dump` tersedia.

## Skema minimum

Tabel: `kelurahan(kelurahan_id PK, kelurahan, geom)`,
`penduduk_kelurahan(kelurahan_id FK, jumlah_penduduk, luas_km2, tahun, sumber)`,
`halte(halte_id PK, nama, operator, dalam_wilayah, kelurahan_id FK, geom)`,
`kampus(kampus_id PK, nama, kelurahan_id FK, geom)`,
`permukiman(permukiman_id PK, geom)`, tabel hasil analisis `stat_kelurahan`, dan
layer hasil `blindspot_*` yang relevan. Seluruh geometri menggunakan EPSG:32749
dengan indeks GIST.

## Join dan query

1. **Attribute join:** `kelurahan ⟕ penduduk_kelurahan` pada `kelurahan_id`,
   menghasilkan view `v_kelurahan_penduduk` termasuk kepadatan
   (`penduduk / luas_km2`).
2. **Spatial join:** halte ke kelurahan menggunakan
   `ST_Within(halte.geom, kelurahan.geom)`; kampus ke kelurahan menggunakan
   `ST_Within` pada centroid. Hasilnya disimpan pada kolom `kelurahan_id`.
3. **Query spasial A:** permukiman yang berjarak lebih dari 800 m dari halte
   terdekat menggunakan `NOT EXISTS ... ST_DWithin(..., 800)`, dengan luas
   dalam hektare per kelurahan.
4. **Query spasial B:** lima kampus dengan jarak terbesar ke halte terdekat
   menggunakan `ORDER BY ST_Distance` dan `LATERAL`/KNN `<->`.
5. **Query spasial C:** kelurahan dengan penduduk terbanyak yang memiliki
   persentase blindspot tertinggi, menggabungkan attribute join dan hasil
   analisis.

## Kriteria verifikasi

- `python scripts/03_load_postgis.py` berjalan dari database kosong tanpa error
  dan dapat dijalankan ulang.
- Seluruh tabel geometri memiliki indeks GIST dan SRID 32749.
- Jumlah baris di PostGIS sama dengan jumlah fitur di GeoPackage untuk setiap
  layer.
- Tidak ada halte atau kampus dengan `kelurahan_id` NULL, kecuali yang berada di
  luar wilayah studi (`dalam_wilayah = false`); jumlahnya dilaporkan.
- Hasil Query A konsisten dengan blindspot garis lurus 800 m dari analisis,
  dengan selisih luas maksimal 1%.
- `dokumentasi_database.md` memuat ERD Mermaid, daftar tabel/kolom, dan setiap
  query SQL beserta penjelasannya.
- Jika `penduduk_kelurahan.csv` belum tersedia atau kosong, program tetap
  memuat data lain, melewati attribute join dengan peringatan, dan tidak mengisi
  angka penduduk secara otomatis.
- Tidak ada kredensial pada repo, log, atau dump.

## Di luar cakupan

Tangkapan layar hasil query, hosting database online, dan autentikasi pengguna.
Tangkapan layar dibuat dari pgAdmin atau QGIS DB Manager.

## Kondisi yang memerlukan konfirmasi

- Koneksi database gagal. Pesan error ditampilkan tanpa kredensial dan
  konfigurasi `.env` serta ekstensi PostGIS diperiksa.
- Nama kelurahan pada CSV BPS tidak cocok dengan data OSM. Daftar nama yang tidak
  cocok ditampilkan dan pemetaan nama tidak dilakukan secara otomatis.
