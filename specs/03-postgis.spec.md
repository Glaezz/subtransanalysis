---
type: Spec
id: SPEC-03
title: Geodatabase PostGIS — skema, join, dan query spasial
status: draft
depends_on: [SPEC-01, SPEC-02]
sources: [scripts/03_load_postgis.py, sql/01_schema.sql, sql/02_joins.sql, sql/03_queries.sql]
---

## Tujuan
Memuat data ke PostGIS dengan struktur terorganisir, mengimplementasikan **attribute join** dan **spatial join**, dan membuat minimal satu (target: tiga) **query spasial**, lengkap dengan dokumentasi struktur dan relasi.

## Konteks
Baca `AGENTS.md`. Mahasiswa sudah memasang PostgreSQL+PostGIS dan membuat database `sig_uas` dengan `CREATE EXTENSION postgis;`. Kredensial ada di `.env` (jangan dibaca ke output/log).

## Input
- `01_Data/Processed_Data/layers.gpkg` dan `analysis.gpkg`
- `01_Data/Raw_Data/penduduk_kelurahan.csv` — **diisi manual dari BPS** (salinan dari file `_TEMPLATE`). Kolom: `kelurahan,jumlah_penduduk,luas_km2,tahun,sumber`.

## Output (path persis)
- `sql/01_schema.sql` — `CREATE SCHEMA sig_uas`, tabel, PK, FK, indeks GIST, komentar tabel
- `sql/02_joins.sql` — attribute join dan spatial join
- `sql/03_queries.sql` — query spasial dengan komentar penjelasan
- `scripts/03_load_postgis.py` — memuat layer dari GeoPackage dan CSV ke PostGIS (`geoalchemy2`/`to_postgis`), idempoten (`if_exists="replace"` hanya untuk tabel milik skema ini)
- `02_Geodatabase/dokumentasi_database.md` — daftar tabel & kolom, ERD (diagram Mermaid), penjelasan relasi, cara memulihkan database (`pg_dump`/skrip)
- `02_Geodatabase/sig_uas_dump.sql` (hasil `pg_dump --schema=sig_uas`, tanpa kredensial) bila `pg_dump` tersedia

## Skema minimum (boleh disesuaikan, jelaskan alasannya)
Tabel: `kelurahan(kelurahan_id PK, kelurahan, geom)`, `penduduk_kelurahan(kelurahan_id FK, jumlah_penduduk, luas_km2, tahun, sumber)`, `halte(halte_id PK, nama, operator, dalam_wilayah, kelurahan_id FK, geom)`, `kampus(kampus_id PK, nama, kelurahan_id FK, geom)`, `permukiman(permukiman_id PK, geom)`, plus tabel hasil analisis ringkas (`stat_kelurahan`) dan layer hasil (`blindspot_*`) yang relevan. Semua geometri EPSG:32749 dengan indeks GIST.

## Join dan query yang wajib
1. **Attribute join:** `kelurahan ⟕ penduduk_kelurahan` pada `kelurahan_id` (hasil: view `v_kelurahan_penduduk`, termasuk kepadatan = penduduk / luas_km2).
2. **Spatial join:** halte → kelurahan dengan `ST_Within(halte.geom, kelurahan.geom)`; kampus → kelurahan dengan `ST_Within` pada centroid. Simpan hasilnya di kolom `kelurahan_id`.
3. **Query spasial A:** permukiman yang berjarak > 800 m dari halte terdekat (`NOT EXISTS ... ST_DWithin(..., 800)`), dengan luas dalam ha per kelurahan.
4. **Query spasial B:** 5 kampus dengan jarak terbesar ke halte terdekat (`ORDER BY ST_Distance` + `LATERAL`/KNN `<->`).
5. **Query spasial C:** kelurahan dengan penduduk terbanyak yang memiliki % blindspot tertinggi (menggabungkan attribute join + hasil analisis).

## Kriteria penerimaan
- [TC-1] `python scripts/03_load_postgis.py` berjalan dari nol pada database kosong tanpa error; dapat dijalankan ulang.
- [TC-2] Semua tabel geometri punya indeks GIST dan SRID 32749 (tampilkan hasil `SELECT Find_SRID(...)` / `geometry_columns`).
- [TC-3] Jumlah baris di PostGIS = jumlah fitur di GeoPackage untuk tiap layer (tabel perbandingan di output).
- [TC-4] Tidak ada halte/kampus dengan `kelurahan_id` NULL kecuali yang memang di luar wilayah studi (`dalam_wilayah = false`); jumlahnya dilaporkan.
- [TC-5] Hasil query A konsisten dengan blindspot garis lurus 800 m dari SPEC-02 (selisih luas ≤ 1%).
- [TC-6] `dokumentasi_database.md` memuat ERD Mermaid, daftar tabel/kolom, dan setiap query SQL beserta penjelasan bahasa sederhana.
- [TC-7] Jika `penduduk_kelurahan.csv` belum ada atau kosong: skrip memuat semua yang lain, **melewati** attribute join dengan peringatan jelas, dan **tidak mengisi data penduduk sendiri**.
- [TC-8] Tidak ada kredensial di repo, log, atau dump.

## Di luar cakupan
Screenshot hasil query dan join (mahasiswa menjalankan query di pgAdmin/QGIS DB Manager dan mengambil screenshot sendiri), hosting database online, autentikasi pengguna.

## Berhenti dan tanya jika
- Koneksi DB gagal (tampilkan pesan error tanpa kredensial dan minta mahasiswa memeriksa `.env` dan ekstensi PostGIS).
- Nama kelurahan di CSV BPS tidak cocok dengan data OSM (tampilkan daftar yang tidak cocok; jangan menebak pemetaannya).

## Prompt pembuka (salin ke opencode)
> Baca `AGENTS.md`, `PRD.md`, lalu kerjakan `specs/03-postgis.spec.md`. SPEC-01 dan SPEC-02 sudah selesai; PostGIS sudah terpasang dan `.env` sudah kuisi. Buat skrip, SQL, dan dokumentasinya, jalankan, dan tampilkan hasil TC-1 sampai TC-8. Jelaskan tiap query dengan bahasa sederhana. Jangan mengisi data penduduk sendiri.
