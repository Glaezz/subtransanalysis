-- ============================================================================
-- 01_schema.sql — Struktur geodatabase PostGIS untuk UAS SIG
-- ----------------------------------------------------------------------------
-- Kenapa skema ini dibuat ulang (DROP ... CASCADE) setiap kali dimuat?
-- Supaya skrip 03_load_postgis.py idempoten: dijalankan dari database kosong
-- maupun dari database yang sudah berisi, hasilnya sama. Skema ini khusus
-- milik proyek (sig_uas), jadi tidak ada data pengguna lain yang terhapus.
--
-- Semua geometri memakai SRID 32749 (meter, UTM 49S) — sama dengan operasi
-- analisis di SPEC-01/SPEC-02. Jangan menyimpan geometri dalam derajat di sini.
-- ============================================================================

DROP SCHEMA IF EXISTS sig_uas CASCADE;
CREATE SCHEMA sig_uas;
SET search_path TO sig_uas, public;

-- ---------------------------------------------------------------------------
-- 1. Tabel referensi wilayah
-- ---------------------------------------------------------------------------
CREATE TABLE kelurahan (
    kelurahan_id integer PRIMARY KEY,
    kelurahan    text NOT NULL,
    osm_id       text,
    luas_m2      double precision,
    geom         geometry(Geometry, 32749) NOT NULL
);
COMMENT ON TABLE kelurahan IS '13 kelurahan wilayah studi (Sukolilo & Mulyorejo), batas dari OSM.';
COMMENT ON COLUMN kelurahan.luas_m2 IS 'Luas poligon hasil ukur skrip 01 (meter persegi, EPSG:32749).';

-- Data penduduk diisi manual oleh mahasiswa dari BPS (lihat TC-7 SPEC-03).
-- Tabel tetap dibuat walau file CSV belum ada agar struktur database lengkap.
CREATE TABLE penduduk_kelurahan (
    kelurahan_id    integer PRIMARY KEY REFERENCES kelurahan (kelurahan_id),
    jumlah_penduduk integer,
    luas_km2        numeric,
    tahun           integer,
    sumber          text
);
COMMENT ON TABLE penduduk_kelurahan IS 'Jumlah penduduk per kelurahan dari BPS. Diisi manual, TIDAK boleh dikarang skrip.';

-- ---------------------------------------------------------------------------
-- 2. Tabel titik/poligon tematik
-- ---------------------------------------------------------------------------
CREATE TABLE halte (
    halte_id         integer PRIMARY KEY,
    osm_id           text,
    nama             text,
    operator         text,
    network          text,
    ref              text,
    route_ref        text,
    highway          text,
    public_transport text,
    dalam_wilayah    boolean NOT NULL,
    kelurahan_id     integer REFERENCES kelurahan (kelurahan_id),
    geom             geometry(Geometry, 32749) NOT NULL
);
COMMENT ON TABLE halte IS '226 halte angkutan umum dari OSM (termasuk halte di margin 1000 m).';
COMMENT ON COLUMN halte.dalam_wilayah IS 'TRUE bila halte berada di dalam 13 kelurahan wilayah studi.';
COMMENT ON COLUMN halte.kelurahan_id IS 'Diisi oleh spatial join ST_Within pada 02_joins.sql.';

CREATE TABLE kampus (
    kampus_id     integer PRIMARY KEY,
    osm_id        text,
    nama          text,
    amenity       text,
    geometri_asal text,
    kelurahan_id  integer REFERENCES kelurahan (kelurahan_id),
    geom          geometry(Geometry, 32749) NOT NULL
);
COMMENT ON TABLE kampus IS '32 kampus/universitas dari OSM; sebagian berupa titik yang di-buffer 50 m.';
COMMENT ON COLUMN kampus.geometri_asal IS 'Menandai apakah geometri asli poligon OSM atau titik yang di-buffer.';
COMMENT ON COLUMN kampus.kelurahan_id IS 'Diisi oleh spatial join ST_Within(ST_Centroid(geom), kelurahan.geom).';

CREATE TABLE permukiman (
    permukiman_id integer PRIMARY KEY,
    sumber        text NOT NULL,
    geom          geometry(Geometry, 32749) NOT NULL
);
COMMENT ON TABLE permukiman IS 'Permukiman OSM + hasil digitasi manual. Poligon masih asli (belum dissolve), sumber menandai asalnya.';
COMMENT ON COLUMN permukiman.sumber IS 'osm = dari OpenStreetMap, digitasi = hasil digitasi manual mahasiswa.';

-- ---------------------------------------------------------------------------
-- 3. Tabel hasil analisis (dimuat dari CSV/GeoPackage SPEC-02)
-- ---------------------------------------------------------------------------
CREATE TABLE stat_kelurahan (
    kelurahan_id                 integer PRIMARY KEY REFERENCES kelurahan (kelurahan_id),
    kelurahan                    text,
    n_halte                      integer,
    luas_permukiman_400_ha       numeric,
    terlayani_garis_400_ha       numeric,
    persen_terlayani_garis_400   numeric,
    terlayani_jalan_400_ha       numeric,
    persen_terlayani_jalan_400   numeric,
    luas_permukiman_800_ha       numeric,
    terlayani_garis_800_ha       numeric,
    persen_terlayani_garis_800   numeric,
    terlayani_jalan_800_ha       numeric,
    persen_terlayani_jalan_800   numeric
);
COMMENT ON TABLE stat_kelurahan IS 'Statistik luas permukiman terlayani/blindspot per kelurahan (hasil scripts/02_analysis.py).';

CREATE TABLE blindspot_garis_400 (
    id      serial PRIMARY KEY,
    luas_m2 double precision,
    geom    geometry(Geometry, 32749) NOT NULL
);
COMMENT ON TABLE blindspot_garis_400 IS 'Permukiman di luar radius garis lurus 400 m dari halte terdekat.';

CREATE TABLE blindspot_garis_800 (
    id      serial PRIMARY KEY,
    luas_m2 double precision,
    geom    geometry(Geometry, 32749) NOT NULL
);
COMMENT ON TABLE blindspot_garis_800 IS 'Permukiman di luar radius garis lurus 800 m dari halte terdekat.';

CREATE TABLE blindspot_jalan_400 (
    id      serial PRIMARY KEY,
    luas_m2 double precision,
    geom    geometry(Geometry, 32749) NOT NULL
);
COMMENT ON TABLE blindspot_jalan_400 IS 'Permukiman di luar service area jalan kaki 400 m (buffer jalan 50 m).';

CREATE TABLE blindspot_jalan_800 (
    id      serial PRIMARY KEY,
    luas_m2 double precision,
    geom    geometry(Geometry, 32749) NOT NULL
);
COMMENT ON TABLE blindspot_jalan_800 IS 'Permukiman di luar service area jalan kaki 800 m (buffer jalan 50 m).';

-- ---------------------------------------------------------------------------
-- 4. Indeks GIST untuk semua kolom geometri (wajib agar query spasial cepat)
-- ---------------------------------------------------------------------------
CREATE INDEX kelurahan_geom_gist ON kelurahan USING GIST (geom);
CREATE INDEX halte_geom_gist     ON halte     USING GIST (geom);
CREATE INDEX kampus_geom_gist    ON kampus    USING GIST (geom);
CREATE INDEX permukiman_geom_gist ON permukiman USING GIST (geom);
CREATE INDEX blindspot_garis_400_geom_gist ON blindspot_garis_400 USING GIST (geom);
CREATE INDEX blindspot_garis_800_geom_gist ON blindspot_garis_800 USING GIST (geom);
CREATE INDEX blindspot_jalan_400_geom_gist ON blindspot_jalan_400 USING GIST (geom);
CREATE INDEX blindspot_jalan_800_geom_gist ON blindspot_jalan_800 USING GIST (geom);

-- Indeks biasa untuk kolom foreign key (mempercepat join atribut).
CREATE INDEX halte_kelurahan_id_idx  ON halte (kelurahan_id);
CREATE INDEX kampus_kelurahan_id_idx ON kampus (kelurahan_id);
