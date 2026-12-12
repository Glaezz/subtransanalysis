-- ============================================================================
-- 02_joins.sql — Attribute join dan spatial join
-- ----------------------------------------------------------------------------
-- Dijalankan oleh scripts/03_load_postgis.py SETELAH data dimuat.
-- Semua geometri dalam meter (EPSG:32749), jadi angka jarak/luas langsung
-- masuk akal tanpa konversi derajat.
-- ============================================================================

SET search_path TO sig_uas, public;

-- ---------------------------------------------------------------------------
-- A. SPATIAL JOIN 1: halte -> kelurahan
-- ---------------------------------------------------------------------------
-- Kenapa ST_Within dan bukan ST_Intersects?
-- Halte berupa titik. ST_Within memastikan titik benar-benar berada DI DALAM
-- poligon kelurahan (bukan tepat di garis batas). Halte di margin 1000 m
-- (dalam_wilayah = false) akan tetap NULL — itu memang diharapkan (TC-4).
UPDATE halte h
SET kelurahan_id = k.kelurahan_id
FROM kelurahan k
WHERE h.geom && k.geom                 -- filter cepat memakai indeks GIST
  AND ST_Within(h.geom, k.geom);

-- ---------------------------------------------------------------------------
-- B. SPATIAL JOIN 2: kampus -> kelurahan
-- ---------------------------------------------------------------------------
-- Kampus bisa berupa poligon besar atau titik yang di-buffer 50 m. Yang
-- dibandingkan adalah TITIK TENGAH kampus (ST_Centroid) supaya kampus yang
-- batasnya melewati dua kelurahan tetap masuk ke satu kelurahan saja.
UPDATE kampus c
SET kelurahan_id = k.kelurahan_id
FROM kelurahan k
WHERE ST_Within(ST_Centroid(c.geom), k.geom);

-- ---------------------------------------------------------------------------
-- C. ATTRIBUTE JOIN: kelurahan <-> penduduk_kelurahan
-- ---------------------------------------------------------------------------
-- Data penduduk diisi manual dari BPS. Kalau CSV belum diisi, tabel
-- penduduk_kelurahan kosong dan view TIDAK dibuat — skrip hanya memberi
-- peringatan. Skrip tidak pernah mengisi angka penduduk sendiri (TC-7).
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM penduduk_kelurahan) THEN
        EXECUTE $view$
            CREATE OR REPLACE VIEW v_kelurahan_penduduk AS
            SELECT
                k.kelurahan_id,
                k.kelurahan,
                p.jumlah_penduduk,
                p.luas_km2,
                p.tahun,
                p.sumber,
                -- Kepadatan = penduduk / luas wilayah (km2), dibulatkan.
                CASE WHEN p.luas_km2 > 0
                     THEN ROUND(p.jumlah_penduduk / p.luas_km2)
                END AS kepadatan_per_km2,
                ROUND((ST_Area(k.geom) / 10000.0)::numeric, 2) AS luas_ha
            FROM kelurahan k
            LEFT JOIN penduduk_kelurahan p USING (kelurahan_id)
        $view$;
        RAISE NOTICE 'Attribute join aktif: view v_kelurahan_penduduk dibuat.';
    ELSE
        RAISE NOTICE 'penduduk_kelurahan kosong -> attribute join DILEWATI (tidak ada angka penduduk yang dikarang).';
    END IF;
END $$;
