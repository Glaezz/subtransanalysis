-- ============================================================================
-- 03_queries.sql — Query spasial wajib (minimal 3)
-- ----------------------------------------------------------------------------
-- Semua query dijalankan di schema sig_uas, geometri EPSG:32749 (meter),
-- sehingga ST_Distance/ST_DWithin/ST_Area menghasilkan meter dan meter persegi.
--
-- Cara menjalankan manual (pgAdmin / QGIS DB Manager):
--   SET search_path TO sig_uas, public;
--   lalu salin salah satu query di bawah.
-- ============================================================================

SET search_path TO sig_uas, public;

-- ---------------------------------------------------------------------------
-- QUERY A — Permukiman yang berjarak LEBIH DARI 800 m dari halte terdekat
-- ---------------------------------------------------------------------------
-- Bahasa sederhana:
--   1. Buat satu poligon gabungan buffer 800 m dari SEMUA halte.
--   2. Potong tiap poligon permukiman dengan buffer itu (ST_Difference).
--      Sisanya = bagian yang jauh dari halte.
--   3. Potong juga dengan batas kelurahan supaya luas bisa dijumlah per
--      kelurahan tanpa tumpang tindih.
--   4. Gabungkan (ST_Union) dan jumlahkan luasnya dalam hektare.
--
-- Kenapa memakai ST_Difference, bukan hanya "buang poligon yang dekat halte"?
-- Poligon permukiman di OSM besar: sebagian dekat halte, sebagian jauh.
-- Kalau poligonnya dibuang seluruhnya, luas blindspot jadi terlalu kecil
-- (sekitar 111 ha, padahal seharusnya ± 336 ha). Karena itu poligon dipotong.
--
-- Kenapa ST_Buffer(..., 800, 16)? Angka 16 = jumlah segmen per seperempat
-- lingkaran. SPEC-02 (shapely) memakai 16 segmen juga, sehingga hasil SQL ini
-- bisa dibandingkan langsung dengan hasil skrip (TC-5, toleransi 1%).
WITH buffer_halte AS (
    SELECT ST_Union(ST_Buffer(geom, 800, 16)) AS geom
    FROM halte
),
sisa AS (
    SELECT
        k.kelurahan_id,
        k.kelurahan,
        ST_Union(ST_Difference(ST_Intersection(p.geom, k.geom), b.geom)) AS geom
    FROM kelurahan k
    JOIN permukiman p ON ST_Intersects(p.geom, k.geom)
    CROSS JOIN buffer_halte b
    GROUP BY k.kelurahan_id, k.kelurahan
)
SELECT
    kelurahan_id,
    kelurahan,
    ROUND((ST_Area(geom) / 10000.0)::numeric, 2) AS luas_blindspot_ha
FROM sisa
ORDER BY luas_blindspot_ha DESC;

-- Total seluruh wilayah (pembanding TC-5 dengan hasil SPEC-02):
WITH buffer_halte AS (
    SELECT ST_Union(ST_Buffer(geom, 800, 16)) AS geom FROM halte
),
sisa AS (
    SELECT
        k.kelurahan_id,
        ST_Union(ST_Difference(ST_Intersection(p.geom, k.geom), b.geom)) AS geom
    FROM kelurahan k
    JOIN permukiman p ON ST_Intersects(p.geom, k.geom)
    CROSS JOIN buffer_halte b
    GROUP BY k.kelurahan_id
)
SELECT ROUND((SUM(ST_Area(geom)) / 10000.0)::numeric, 2) AS total_blindspot_800_ha
FROM sisa;

-- Catatan: bentuk lain yang sering dipakai adalah
--   WHERE NOT EXISTS (SELECT 1 FROM halte h WHERE ST_DWithin(p.geom, h.geom, 800))
-- Itu hanya membuang poligon yang SELURUHNYA jauh dari halte, sehingga
-- menghasilkan 111,45 ha (terlalu kecil). ST_DWithin tetap dipakai di Query B
-- untuk mengurutkan jarak kampus ke halte.

-- ---------------------------------------------------------------------------
-- QUERY B — 5 kampus dengan jarak TERBESAR ke halte terdekat
-- ---------------------------------------------------------------------------
-- Bahasa sederhana:
--   Untuk tiap kampus, cari satu halte terdekat memakai operator KNN "<->"
--   (memakai indeks GIST, jadi cepat), hitung ST_Distance, lalu urutkan dari
--   yang paling jauh dan ambil 5.
SELECT
    c.kampus_id,
    c.nama,
    k.kelurahan,
    ROUND(ST_Distance(c.geom, h.geom)::numeric, 1) AS jarak_halte_terdekat_m,
    h.nama AS halte_terdekat
FROM kampus c
LEFT JOIN kelurahan k ON k.kelurahan_id = c.kelurahan_id
CROSS JOIN LATERAL (
    SELECT h.halte_id, h.nama, h.geom
    FROM halte h
    WHERE h.dalam_wilayah = true   -- hanya halte di dalam wilayah studi
    ORDER BY h.geom <-> c.geom     -- KNN: semakin kecil, semakin dekat
    LIMIT 1
) h
ORDER BY jarak_halte_terdekat_m DESC
LIMIT 5;

-- ---------------------------------------------------------------------------
-- QUERY C — Kelurahan berpenduduk banyak dengan blindspot jalan kaki tinggi
-- ---------------------------------------------------------------------------
-- Bahasa sederhana:
--   Gabungkan view hasil attribute join (penduduk) dengan tabel statistik
--   SPEC-02, hitung persen blindspot jalan kaki 800 m
--   (= 100 - persen terlayani), lalu urutkan penduduk terbanyak.
--
-- CATATAN: query ini memerlukan data penduduk. Data BPS 2026 sudah dimuat,
-- sehingga view v_kelurahan_penduduk tersedia. Kalau view belum ada, psql akan
-- memberi error "relation v_kelurahan_penduduk does not exist" - itu tanda data
-- belum siap.
SELECT
    v.kelurahan,
    v.jumlah_penduduk,
    v.kepadatan_per_km2,
    s.persen_terlayani_jalan_800,
    ROUND((100 - s.persen_terlayani_jalan_800)::numeric, 1) AS persen_blindspot_800
FROM v_kelurahan_penduduk v
JOIN stat_kelurahan s USING (kelurahan_id)
ORDER BY v.jumlah_penduduk DESC, persen_blindspot_800 DESC
LIMIT 5;
