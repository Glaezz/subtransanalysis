# Dokumentasi Geodatabase PostGIS (SPEC-03)

Database: PostgreSQL 18 + PostGIS 3.7, database `sig_uas`, schema `sig_uas`.
Semua geometri disimpan dalam **EPSG:32749** (WGS 84 / UTM zona 49S, satuan
meter), sehingga `ST_Distance`, `ST_DWithin`, dan `ST_Area` langsung
menghasilkan meter dan meter persegi.

Kredensial (host, port, user, password) hanya ada di `.env`. Dokumen ini dan
seluruh isi repo tidak memuat password.

## 1. Daftar tabel

Tabel dibuat oleh `sql/01_schema.sql`, data dimuat oleh
`scripts/03_load_postgis.py`.

| Tabel | Kunci utama | Kolom penting | Isi |
|---|---|---|---|
| `kelurahan` | `kelurahan_id` | `kelurahan`, `osm_id`, `luas_m2`, `geom` | 13 kelurahan wilayah studi |
| `penduduk_kelurahan` | `kelurahan_id` (FK) | `jumlah_penduduk`, `luas_km2`, `tahun`, `sumber` | 13 baris (BPS Kota Surabaya, 2026) |
| `halte` | `halte_id` | `nama`, `operator`, `dalam_wilayah`, `kelurahan_id` (FK), `geom` | 226 halte (termasuk margin 1000 m) |
| `kampus` | `kampus_id` | `nama`, `amenity`, `geometri_asal`, `kelurahan_id` (FK), `geom` | 32 kampus |
| `permukiman` | `permukiman_id` | `sumber` (`osm`/`digitasi`), `geom` | 135 poligon (113 OSM + 22 digitasi) |
| `stat_kelurahan` | `kelurahan_id` (FK) | 12 kolom luas/persen 400 & 800 m | Statistik hasil `scripts/02_analysis.py` |
| `blindspot_garis_400` | `id` | `luas_m2`, `geom` | Blindspot jarak garis lurus 400 m |
| `blindspot_garis_800` | `id` | `luas_m2`, `geom` | Blindspot jarak garis lurus 800 m |
| `blindspot_jalan_400` | `id` | `luas_m2`, `geom` | Blindspot service area jalan kaki 400 m |
| `blindspot_jalan_800` | `id` | `luas_m2`, `geom` | Blindspot service area jalan kaki 800 m |

View tambahan:

| View | Isi |
|---|---|
| `v_kelurahan_penduduk` | Hasil **attribute join** `kelurahan ⟕ penduduk_kelurahan`, plus `kepadatan_per_km2` dan `luas_ha`. Hanya dibuat bila tabel penduduk berisi data. |

Semua tabel geometri (`kelurahan`, `halte`, `kampus`, `permukiman`,
`blindspot_*`) memiliki **indeks GIST** pada kolom `geom` (lihat TC-2) dan
kolom `kelurahan_id` pada `halte`/`kampus` memiliki indeks B-tree.

## 2. ERD (Entity Relationship Diagram)

```mermaid
erDiagram
    kelurahan ||--o| penduduk_kelurahan : "1 kelurahan punya 0/1 data BPS"
    kelurahan ||--o{ halte : "spatial join ST_Within"
    kelurahan ||--o{ kampus : "spatial join centroid"
    kelurahan ||--o| stat_kelurahan : "1 kelurahan punya 1 baris statistik"
    kelurahan {
        integer kelurahan_id PK
        text    kelurahan
        text    osm_id
        float   luas_m2
        geometry geom
    }
    penduduk_kelurahan {
        integer kelurahan_id PK, FK
        integer jumlah_penduduk
        numeric luas_km2
        integer tahun
        text    sumber
    }
    halte {
        integer halte_id PK
        text    nama
        text    operator
        boolean dalam_wilayah
        integer kelurahan_id FK
        geometry geom
    }
    kampus {
        integer kampus_id PK
        text    nama
        text    amenity
        text    geometri_asal
        integer kelurahan_id FK
        geometry geom
    }
    permukiman {
        integer permukiman_id PK
        text    sumber
        geometry geom
    }
    stat_kelurahan {
        integer kelurahan_id PK, FK
        integer n_halte
        numeric persen_terlayani_jalan_400
        numeric persen_terlayani_jalan_800
    }
```

Catatan: `blindspot_garis_400/800` dan `blindspot_jalan_400/800` tidak punya
foreign key karena merupakan hasil analisis (bukan data referensi); relasinya
ke `kelurahan` hanya secara spasial (`ST_Intersects`).

## 3. Relasi dan join

### 3.1 Spatial join (`sql/02_joins.sql`)

- **Halte → kelurahan**: `UPDATE halte SET kelurahan_id = ... WHERE ST_Within(halte.geom, kelurahan.geom)`.
  Halte yang berada di margin 1000 m (di luar 13 kelurahan) tetap `NULL`;
  jumlahnya dilaporkan skrip (TC-4).
- **Kampus → kelurahan**: memakai titik tengah kampus,
  `ST_Within(ST_Centroid(kampus.geom), kelurahan.geom)`, supaya kampus yang
  batasnya melewati dua kelurahan tetap masuk satu kelurahan.

### 3.2 Attribute join (`sql/02_joins.sql`)

```sql
SELECT k.kelurahan_id, k.kelurahan, p.jumlah_penduduk, ...
FROM kelurahan k
LEFT JOIN penduduk_kelurahan p USING (kelurahan_id);
```

Dibungkus `DO $$ ... $$`: view `v_kelurahan_penduduk` hanya dibuat bila
`penduduk_kelurahan` berisi data. Bila CSV BPS belum diisi, join **dilewati**
dan skrip memberi peringatan — skrip tidak pernah mengarang angka penduduk.

## 4. Query spasial (`sql/03_queries.sql`)

### Query A — permukiman > 800 m dari halte terdekat

```sql
WITH buffer_halte AS (
    SELECT ST_Union(ST_Buffer(geom, 800, 16)) AS geom FROM halte
),
sisa AS (
    SELECT k.kelurahan_id, k.kelurahan,
           ST_Union(ST_Difference(ST_Intersection(p.geom, k.geom), b.geom)) AS geom
    FROM kelurahan k
    JOIN permukiman p ON ST_Intersects(p.geom, k.geom)
    CROSS JOIN buffer_halte b
    GROUP BY k.kelurahan_id, k.kelurahan
)
SELECT kelurahan_id, kelurahan,
       ROUND((ST_Area(geom) / 10000.0)::numeric, 2) AS luas_blindspot_ha
FROM sisa ORDER BY luas_blindspot_ha DESC;
```

**Penjelasan sederhana:** gabungkan buffer 800 m semua halte, potong poligon
permukiman dengan buffer itu, lalu jumlahkan sisanya per kelurahan.

Hasil total database = **336,38 ha**, sama dengan
`blindspot_garis_800` hasil `scripts/02_analysis.py` (selisih 0,00 %, TC-5).
Angka 16 pada `ST_Buffer` = jumlah segmen per seperempat lingkaran, dipilih
agar identik dengan shapely (default 16 segmen) yang dipakai SPEC-02.

### Query B — 5 kampus terjauh dari halte

```sql
SELECT c.nama, k.kelurahan,
       ROUND(ST_Distance(c.geom, h.geom)::numeric, 1) AS jarak_halte_terdekat_m,
       h.nama AS halte_terdekat
FROM kampus c
LEFT JOIN kelurahan k ON k.kelurahan_id = c.kelurahan_id
CROSS JOIN LATERAL (
    SELECT h.nama, h.geom FROM halte h
    WHERE h.dalam_wilayah = true
    ORDER BY h.geom <-> c.geom LIMIT 1
) h
ORDER BY jarak_halte_terdekat_m DESC LIMIT 5;
```

**Penjelasan sederhana:** untuk tiap kampus, ambil satu halte terdekat
(operator `<->` = KNN yang memakai indeks GIST), hitung jaraknya, urutkan dari
yang paling jauh.

Hasil saat ini (dari `scripts/03_load_postgis.py`):

| Kampus | Kelurahan | Jarak ke halte terdekat (m) |
|---|---|---|
| Universitas Katolik Widya Mandala | Kalisari | 850,5 |
| Sekolah Tinggi Ilmu Komunikasi Almamater Wartawan Surabaya | Ngiden Jangkungan | 621,7 |
| Universitas Muhammadiyah Surabaya | Dukuh Sutorejo | 566,6 |
| Sekolah Tinggi Kesenian Wilwatikta | Klampis Ngasem | 406,5 |
| Politeknik Perkapalan Negeri Surabaya | Keputih | 312,6 |

### Query C — penduduk banyak + blindspot jalan kaki tinggi

```sql
SELECT v.kelurahan, v.jumlah_penduduk, v.kepadatan_per_km2,
       ROUND((100 - s.persen_terlayani_jalan_800)::numeric, 1) AS persen_blindspot_800
FROM v_kelurahan_penduduk v
JOIN stat_kelurahan s USING (kelurahan_id)
ORDER BY v.jumlah_penduduk DESC, persen_blindspot_800 DESC
LIMIT 5;
```

**Penjelasan sederhana:** gabungkan tabel penduduk (attribute join) dengan
statistik blindspot jalan kaki, lalu urutkan penduduk terbanyak.

Data penduduk sudah diisi dari BPS Kota Surabaya (2026), sehingga view
`v_kelurahan_penduduk` dan Query C dapat dijalankan. Hasil saat ini (dari
`scripts/03_load_postgis.py`):

| Kelurahan | Penduduk (jiwa) | Kepadatan (jiwa/km²) | Blindspot jalan 800 m (%) |
|---|---:|---:|---:|
| Keputih | 21.658 | 1.021 | 55,3 |
| Medokan Semampir | 19.548 | 10.288 | 69,9 |
| Semolowaru | 19.080 | 11.093 | 38,1 |
| Mulyorejo | 17.664 | 6.049 | 22,8 |
| Klampis Ngasem | 17.225 | 9.732 | 30,7 |

Total penduduk 13 kelurahan = 203.876 jiwa; total luas BPS = 48,65 km²;
kepadatan agregat = 4.191 jiwa/km². Rincian sumber dan pemeriksaan angka ada di
`01_Data/Metadata/metadata_penduduk.md`.

## 5. Cara memulihkan database

Pilihan 1 — jalankan ulang skrip (paling disarankan, idempoten):

```powershell
.\.venv\Scripts\python.exe scripts/03_load_postgis.py
```

Skrip menjalankan `sql/01_schema.sql` (yang diawali `DROP SCHEMA ... CASCADE`)
lalu memuat ulang semua data. Skema ini khusus proyek, jadi aman dibuat ulang.

Pilihan 2 — pulihkan dari dump:

```powershell
psql -U postgres -d sig_uas -f 02_Geodatabase/sig_uas_dump.sql
```

Dump dibuat otomatis oleh `pg_dump --schema=sig_uas` bila `pg_dump` tersedia
(pada mesin ini: `C:\laragon\bin\postgresql\pgsql-18\bin\pg_dump.exe`).
Dump hanya berisi schema `sig_uas`, tanpa `OWNER`/privileges dan tanpa
kredensial.

## 6. Catatan penting

1. **Data penduduk sudah diisi.** Kolom `jumlah_penduduk`, `luas_km2`,
   `tahun`, dan `sumber` berisi 13 baris dari BPS Kota Surabaya (2026).
   Skrip sengaja berhenti bila nama kelurahan di CSV tidak cocok, daripada
   menebak.
2. **Tipe geometri** memakai `geometry(Geometry, 32749)` (bukan
   `MultiPolygon`) karena beberapa layer berisi campuran Polygon dan
   MultiPolygon. SRID tetap 32749 dan indeks GIST tetap bekerja.
3. **Atribusi data:** batas kelurahan, halte, kampus, dan permukiman berasal
   dari OpenStreetMap — © OpenStreetMap contributors (ODbL).
