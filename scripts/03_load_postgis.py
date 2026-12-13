"""
Skrip 03 - Memuat data ke PostGIS (SPEC-03).

Alur:
  1. Baca kredensial dari .env (tidak pernah dicetak ke layar).
  2. Jalankan sql/01_schema.sql  -> skema sig_uas, tabel, PK/FK, indeks GIST.
  3. Muat layer GeoPackage + CSV ke tabel PostGIS.
  4. Jalankan sql/02_joins.sql  -> spatial join halte/kampus, attribute join
     penduduk (hanya bila CSV penduduk sudah diisi).
  5. Jalankan Query A untuk membandingkan hasil dengan SPEC-02 (TC-5).
  6. Periksa TC-1 .. TC-8, lalu buat dump dengan pg_dump (bila tersedia).

Kenapa memakai psycopg2 langsung (bukan to_postgis)?
- sql/01_schema.sql sudah mendefinisikan PK/FK/indeks. Kalau memakai
  to_postgis(if_exists="replace"), tabel dibuat ulang tanpa PK/FK.
- INSERT biasa + ST_GeomFromText membuat alurnya mudah dibaca mahasiswa.

Jalankan dari root repo:
    .\\.venv\\Scripts\\python.exe scripts/03_load_postgis.py
"""

from __future__ import annotations

import glob
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_values
from shapely import union_all

import config

OK = "[OK]"
GAGAL = "[GAGAL]"
INFO = "[INFO]"
WARN = "[PERHATIAN]"

SQL_SCHEMA = config.ROOT / "sql" / "01_schema.sql"
SQL_JOINS = config.ROOT / "sql" / "02_joins.sql"
SQL_QUERIES = config.ROOT / "sql" / "03_queries.sql"

DUMP_SQL = config.GEODATABASE / "sig_uas_dump.sql"
DOK_DB = config.GEODATABASE / "dokumentasi_database.md"

# Tabel yang dibandingkan jumlah barisnya dengan sumber (TC-3).
PASANGAN_HITUNG = [
    ("kelurahan", "kelurahan"),
    ("halte", "halte"),
    ("kampus", "kampus"),
    ("permukiman", "permukiman (OSM + digitasi)"),
    ("stat_kelurahan", "stat_kelurahan"),
    ("blindspot_garis_400", "blindspot_garis_400"),
    ("blindspot_garis_800", "blindspot_garis_800"),
    ("blindspot_jalan_400", "blindspot_jalan_400"),
    ("blindspot_jalan_800", "blindspot_jalan_800"),
]

TABEL_GEOMETRI = [
    "kelurahan", "halte", "kampus", "permukiman",
    "blindspot_garis_400", "blindspot_garis_800",
    "blindspot_jalan_400", "blindspot_jalan_800",
]


# ---------------------------------------------------------------------------
# 1. Koneksi database
# ---------------------------------------------------------------------------
def baca_kredensial() -> dict:
    """Baca .env tanpa pernah mencetak password."""
    env_file = config.ROOT / ".env"
    if not env_file.exists():
        raise SystemExit(
            f"{GAGAL} File .env tidak ditemukan.\n"
            "        Salin .env.example menjadi .env lalu isi PGHOST/PGPORT/PGDATABASE/\n"
            "        PGUSER/PGPASSWORD sesuai PostgreSQL milikmu."
        )
    load_dotenv(env_file)
    return {
        "host": os.getenv("PGHOST", "localhost"),
        "port": os.getenv("PGPORT", "5432"),
        "dbname": os.getenv("PGDATABASE", "sig_uas"),
        "user": os.getenv("PGUSER", "postgres"),
        "password": os.getenv("PGPASSWORD", ""),
    }


def sambung(params: dict):
    """Buka koneksi; kalau gagal, tampilkan pesan tanpa kredensial."""
    try:
        conn = psycopg2.connect(**params)
    except Exception as e:  # noqa: BLE001
        raise SystemExit(
            f"{GAGAL} Koneksi database gagal: {type(e).__name__}.\n"
            "        Periksa: server PostgreSQL berjalan? nama database benar?\n"
            "        PostGIS sudah dipasang (CREATE EXTENSION postgis)?\n"
            f"        Detail teknis (tanpa password): {str(e).strip()}"
        )
    return conn


def jalankan_berkas_sql(conn, path: Path) -> None:
    """Jalankan seluruh isi file .sql (boleh berisi banyak pernyataan)."""
    isi = path.read_text(encoding="utf-8")
    with conn.cursor() as cur:
        cur.execute(isi)
    conn.commit()
    print(f"     {OK} menjalankan {path.relative_to(config.ROOT)}")


# ---------------------------------------------------------------------------
# 2. Memuat data
# ---------------------------------------------------------------------------
def bersih(nilai):
    """Ubah NaN/NaT pandas menjadi None, dan tipe numpy menjadi tipe Python biasa.

    psycopg2 tidak bisa mengadaptasi np.int64/np.float64 secara langsung,
    jadi angka dikonversi dulu.
    """
    if nilai is None or nilai is pd.NaT:
        return None
    try:
        if pd.isna(nilai):
            return None
    except (TypeError, ValueError):
        pass
    if isinstance(nilai, np.integer):
        return int(nilai)
    if isinstance(nilai, np.floating):
        return float(nilai)
    if isinstance(nilai, np.bool_):
        return bool(nilai)
    return nilai


def muat(conn, tabel: str, kolom: list, baris: list) -> int:
    """INSERT banyak baris; kolom terakhir wajib geometri (WKT)."""
    if not baris:
        print(f"     {WARN} tabel {tabel}: tidak ada baris untuk dimuat")
        return 0
    template = "(" + ", ".join(["%s"] * (len(kolom) - 1)) + ", ST_GeomFromText(%s, 32749))"
    sql = (
        f"INSERT INTO {config.PG_SCHEMA}.{tabel} ({', '.join(kolom)}) VALUES %s"
    )
    with conn.cursor() as cur:
        execute_values(cur, sql, baris, template=template, page_size=500)
    conn.commit()
    print(f"     {OK} {tabel}: {len(baris)} baris")
    return len(baris)


def baca_gpkg(nama: str) -> gpd.GeoDataFrame:
    path = config.LAYERS_GPKG if nama in ("kelurahan", "halte", "kampus", "permukiman",
                                          "permukiman_digitasi") else config.ANALYSIS_GPKG
    gdf = gpd.read_file(path, layer=nama)
    assert gdf.crs is not None and gdf.crs.to_epsg() == config.CRS_METRIC, \
        f"layer {nama} bukan EPSG:{config.CRS_METRIC}"
    # Perbaiki geometri tidak valid sebelum masuk database, supaya
    # ST_Intersection/ST_DWithin di query tidak error.
    tidak_valid = int((~gdf.geometry.is_valid).sum())
    if tidak_valid:
        gdf["geometry"] = gdf.geometry.make_valid()
        print(f"     {INFO} {nama}: {tidak_valid} geometri diperbaiki dengan make_valid")
    return gdf


def baris_geometri(gdf: gpd.GeoDataFrame, kolom: list):
    """Ubah GeoDataFrame menjadi list baris; geometri sebagai WKT."""
    hasil = []
    for _, r in gdf.iterrows():
        baris = [bersih(r[k]) for k in kolom[:-1]]
        baris.append(r.geometry.wkt)
        hasil.append(tuple(baris))
    return hasil


# ---------------------------------------------------------------------------
# 3. Pemuatan tiap kelompok data
# ---------------------------------------------------------------------------
def muat_semua(conn) -> dict:
    print("\n[2] Memuat layer wilayah & tematik ...")
    jumlah = {}

    kelurahan = baca_gpkg("kelurahan")
    jumlah["kelurahan"] = muat(
        conn, "kelurahan",
        ["kelurahan_id", "kelurahan", "osm_id", "luas_m2", "geom"],
        baris_geometri(kelurahan, ["kelurahan_id", "kelurahan", "osm_id", "luas_m2", "geometry"]),
    )

    halte = baca_gpkg("halte")
    baris = []
    for i, (_, h) in enumerate(halte.iterrows(), start=1):
        baris.append((
            i, bersih(h["osm_id"]), bersih(h["name"]), bersih(h["operator"]),
            bersih(h["network"]), bersih(h["ref"]), bersih(h["route_ref"]),
            bersih(h["highway"]), bersih(h["public_transport"]),
            bool(h["dalam_wilayah"]), h.geometry.wkt,
        ))
    jumlah["halte"] = muat(
        conn, "halte",
        ["halte_id", "osm_id", "nama", "operator", "network", "ref", "route_ref",
         "highway", "public_transport", "dalam_wilayah", "geom"],
        baris,
    )

    kampus = baca_gpkg("kampus")
    baris = []
    for i, (_, k) in enumerate(kampus.iterrows(), start=1):
        baris.append((
            i, bersih(k["osm_id"]), bersih(k["nama"]), bersih(k["amenity"]),
            bersih(k["geometri_asal"]), k.geometry.wkt,
        ))
    jumlah["kampus"] = muat(
        conn, "kampus",
        ["kampus_id", "osm_id", "nama", "amenity", "geometri_asal", "geom"],
        baris,
    )

    print("\n[3] Memuat permukiman OSM + digitasi ...")
    osm = baca_gpkg("permukiman")
    osm["sumber"] = "osm"
    dig = baca_gpkg("permukiman_digitasi")
    dig["sumber"] = "digitasi"
    gabungan = pd.concat([osm[["sumber", "geometry"]], dig[["sumber", "geometry"]]],
                         ignore_index=True)
    gabungan = gpd.GeoDataFrame(gabungan, geometry="geometry", crs=config.CRS_METRIC)
    baris = []
    for i, (_, p) in enumerate(gabungan.iterrows(), start=1):
        baris.append((i, p["sumber"], p.geometry.wkt))
    jumlah["permukiman"] = muat(
        conn, "permukiman", ["permukiman_id", "sumber", "geom"], baris,
    )

    print("\n[4] Memuat hasil analisis SPEC-02 ...")
    stat = pd.read_csv(config.ANALYSIS_LAINNYA / "stat_kelurahan.csv")
    kolom_stat = ["kelurahan_id", "kelurahan", "n_halte",
                  "luas_permukiman_400_ha", "terlayani_garis_400_ha",
                  "persen_terlayani_garis_400", "terlayani_jalan_400_ha",
                  "persen_terlayani_jalan_400", "luas_permukiman_800_ha",
                  "terlayani_garis_800_ha", "persen_terlayani_garis_800",
                  "terlayani_jalan_800_ha", "persen_terlayani_jalan_800"]
    baris = [tuple(bersih(v) for v in r) for r in stat[kolom_stat].itertuples(index=False)]
    # stat memakai execute_values tanpa geometri -> trik: tidak lewat muat()
    sql = (f"INSERT INTO {config.PG_SCHEMA}.stat_kelurahan ({', '.join(kolom_stat)}) "
           "VALUES %s")
    with conn.cursor() as cur:
        execute_values(cur, sql, baris)
    conn.commit()
    print(f"     {OK} stat_kelurahan: {len(baris)} baris")
    jumlah["stat_kelurahan"] = len(baris)

    for nama in ("blindspot_garis_400", "blindspot_garis_800",
                 "blindspot_jalan_400", "blindspot_jalan_800"):
        gdf = baca_gpkg(nama)
        baris = [(bersih(v), g.wkt) for v, g in zip(gdf["luas_m2"], gdf.geometry)]
        jumlah[nama] = muat(conn, nama, ["luas_m2", "geom"], baris)

    return jumlah


def muat_penduduk(conn) -> dict:
    """Muat penduduk_kelurahan.csv bila ada dan terisi.

    Mengembalikan {"rows": jumlah, "status": "kosong"|"ada"|"tidak_ada", ...}
    """
    print("\n[5] Memeriksa data penduduk (diisi manual dari BPS) ...")
    path = config.PENDUDUK_CSV
    if not path.exists():
        print(f"     {WARN} {path.relative_to(config.ROOT)} belum ada.")
        print("          Attribute join DILEWATI. Skrip TIDAK mengisi data penduduk sendiri.")
        return {"rows": 0, "status": "tidak_ada"}

    df = pd.read_csv(path)
    wajib = ["kelurahan", "jumlah_penduduk", "luas_km2", "tahun", "sumber"]
    kurang = [k for k in wajib if k not in df.columns]
    if kurang:
        raise SystemExit(f"{GAGAL} CSV penduduk tidak punya kolom: {kurang}")
    df = df.dropna(subset=["jumlah_penduduk"])
    if df.empty:
        print(f"     {WARN} {path.name} ada tetapi kolom jumlah_penduduk masih kosong.")
        print("          Attribute join DILEWATI. Skrip TIDAK mengisi data penduduk sendiri.")
        return {"rows": 0, "status": "kosong"}

    # Cocokkan nama kelurahan dengan database; kalau ada yang beda, BERHENTI.
    with conn.cursor() as cur:
        cur.execute(f"SELECT kelurahan FROM {config.PG_SCHEMA}.kelurahan")
        nama_db = {r[0] for r in cur.fetchall()}
    nama_csv = set(df["kelurahan"].astype(str).str.strip())
    tidak_cocok = sorted(nama_csv - nama_db)
    if tidak_cocok:
        raise SystemExit(
            f"{GAGAL} Nama kelurahan di CSV tidak cocok dengan data OSM: {tidak_cocok}\n"
            "        Perbaiki ejaan di CSV. Skrip sengaja berhenti daripada menebak."
        )

    with conn.cursor() as cur:
        cur.execute(f"SELECT kelurahan_id, kelurahan FROM {config.PG_SCHEMA}.kelurahan")
        peta = {r[1]: r[0] for r in cur.fetchall()}
    baris = []
    for _, r in df.iterrows():
        baris.append((
            peta[str(r["kelurahan"]).strip()], int(r["jumlah_penduduk"]),
            bersih(r["luas_km2"]), bersih(r["tahun"]), bersih(r["sumber"]),
        ))
    sql = (f"INSERT INTO {config.PG_SCHEMA}.penduduk_kelurahan "
           "(kelurahan_id, jumlah_penduduk, luas_km2, tahun, sumber) VALUES %s")
    with conn.cursor() as cur:
        execute_values(cur, sql, baris)
    conn.commit()
    print(f"     {OK} penduduk_kelurahan: {len(baris)} baris dari {path.name}")
    return {"rows": len(baris), "status": "ada"}


# ---------------------------------------------------------------------------
# 4. Query verifikasi
# ---------------------------------------------------------------------------
def query_a_total(conn) -> float:
    """Total luas blindspot 800 m (garis lurus) versi database, dalam ha.

    Caranya: potong permukiman dengan buffer gabungan 800 m semua halte
    (16 segmen per seperempat lingkaran, sama seperti shapely di SPEC-02),
    lalu gabungkan dan jumlahkan luasnya. Lihat sql/03_queries.sql.
    """
    sql = f"""
        WITH buffer_halte AS (
            SELECT ST_Union(ST_Buffer(geom, 800, 16)) AS geom
            FROM {config.PG_SCHEMA}.halte
        ),
        sisa AS (
            SELECT k.kelurahan_id,
                   ST_Union(ST_Difference(ST_Intersection(p.geom, k.geom),
                                          b.geom)) AS geom
            FROM {config.PG_SCHEMA}.kelurahan k
            JOIN {config.PG_SCHEMA}.permukiman p ON ST_Intersects(p.geom, k.geom)
            CROSS JOIN buffer_halte b
            GROUP BY k.kelurahan_id
        )
        SELECT COALESCE(SUM(ST_Area(geom)), 0) / 10000.0 FROM sisa;
    """
    with conn.cursor() as cur:
        cur.execute(sql)
        return float(cur.fetchone()[0])


def ambil(conn, sql: str):
    with conn.cursor() as cur:
        cur.execute(sql)
        return cur.fetchall()


# ---------------------------------------------------------------------------
# 5. Dump database
# ---------------------------------------------------------------------------
def cari_pg_dump():
    kandidat = [os.getenv("PG_DUMP")]
    ada = shutil.which("pg_dump")
    if ada:
        kandidat.append(ada)
    for pola in (r"C:\laragon\bin\postgresql\*\bin\pg_dump.exe",
                 r"C:\Program Files\PostgreSQL\*\bin\pg_dump.exe"):
        kandidat.extend(sorted(glob.glob(pola), reverse=True))
    return next((Path(p) for p in kandidat if p and Path(p).exists()), None)


def buat_dump(params: dict) -> Path | None:
    exe = cari_pg_dump()
    if exe is None:
        print(f"     {WARN} pg_dump tidak ditemukan; dump dilewati (bukan wajib).")
        return None
    DUMP_SQL.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PGPASSWORD"] = params["password"]  # lewat environment, bukan argumen CLI
    perintah = [
        str(exe), f"--schema={config.PG_SCHEMA}", "--no-owner", "--no-privileges",
        "--encoding=UTF8", f"--file={DUMP_SQL}",
        f"--host={params['host']}", f"--port={params['port']}",
        f"--username={params['user']}", params["dbname"],
    ]
    hasil = subprocess.run(perintah, env=env, capture_output=True, text=True)
    if hasil.returncode != 0:
        print(f"     {WARN} pg_dump gagal: {hasil.stderr.strip()[:200]}")
        return None
    ukuran = DUMP_SQL.stat().st_size / 1024
    print(f"     {OK} dump: {DUMP_SQL.relative_to(config.ROOT)} ({ukuran:,.0f} KB)")
    return DUMP_SQL


# ---------------------------------------------------------------------------
# 6. Program utama
# ---------------------------------------------------------------------------
def main() -> int:
    mulai = time.time()
    print("=== SPEC-03: GEODATABASE POSTGIS (SKEMA, JOIN, QUERY SPASIAL) ===")

    params = baca_kredensial()
    print(f"     {OK} kredensial dibaca dari .env (password tidak ditampilkan)")
    print(f"     {INFO} host={params['host']} port={params['port']} "
          f"database={params['dbname']} user={params['user']}")

    conn = sambung(params)
    with conn.cursor() as cur:
        cur.execute("SELECT postgis_version()")
        versi_postgis = cur.fetchone()[0]
    print(f"     {OK} PostGIS {versi_postgis}")

    print("\n[1] Membuat skema, tabel, PK/FK, dan indeks GIST ...")
    jalankan_berkas_sql(conn, SQL_SCHEMA)

    jumlah = muat_semua(conn)
    info_penduduk = muat_penduduk(conn)

    print("\n[6] Menjalankan spatial join & attribute join ...")
    jalankan_berkas_sql(conn, SQL_JOINS)

    print("\n[7] Menjalankan Query A (pembanding SPEC-02) ...")
    luas_db = query_a_total(conn)
    gdf = gpd.read_file(config.ANALYSIS_GPKG, layer="blindspot_garis_800")
    luas_spec02 = union_all(gdf.geometry).area / 1e4
    selisih = abs(luas_db - luas_spec02) / luas_spec02 * 100 if luas_spec02 else 0.0
    print(f"     blindspot 800 m: database {luas_db:,.2f} ha vs SPEC-02 {luas_spec02:,.2f} ha "
          f"(selisih {selisih:.2f}%)")

    print("\n[8] Menjalankan Query B (5 kampus terjauh dari halte) ...")
    for r in ambil(conn, f"""
        SELECT c.nama, k.kelurahan,
               ROUND(ST_Distance(c.geom, h.geom)::numeric, 1) AS jarak_m,
               h.nama
        FROM {config.PG_SCHEMA}.kampus c
        LEFT JOIN {config.PG_SCHEMA}.kelurahan k ON k.kelurahan_id = c.kelurahan_id
        CROSS JOIN LATERAL (
            SELECT h.halte_id, h.nama, h.geom FROM {config.PG_SCHEMA}.halte h
            WHERE h.dalam_wilayah = true
            ORDER BY h.geom <-> c.geom LIMIT 1
        ) h
        ORDER BY jarak_m DESC LIMIT 5
    """):
        print(f"       - {r[0]} ({r[1]}): {r[2]} m ke halte '{r[3]}'")

    print("\n[9] Menjalankan Query C (attribute join + statistik) ...")
    with conn.cursor() as cur:
        cur.execute("""
            SELECT 1 FROM information_schema.views
            WHERE table_schema = %s AND table_name = 'v_kelurahan_penduduk'
        """, (config.PG_SCHEMA,))
        ada_view = cur.fetchone() is not None
    if ada_view:
        for r in ambil(conn, f"""
            SELECT v.kelurahan, v.jumlah_penduduk, v.kepadatan_per_km2,
                   ROUND((100 - s.persen_terlayani_jalan_800)::numeric, 1)
            FROM {config.PG_SCHEMA}.v_kelurahan_penduduk v
            JOIN {config.PG_SCHEMA}.stat_kelurahan s USING (kelurahan_id)
            ORDER BY v.jumlah_penduduk DESC, (100 - s.persen_terlayani_jalan_800) DESC
            LIMIT 5
        """):
            print(f"       - {r[0]}: {r[1]} jiwa, kepadatan {r[2]} jiwa/km2, "
                  f"blindspot jalan 800 m {r[3]}%")
    else:
        print(f"     {WARN} view v_kelurahan_penduduk belum ada karena data penduduk kosong;")
        print("          Query C dilewati. Isi 01_Data/Raw_Data/penduduk_kelurahan.csv lalu jalankan ulang.")

    print("\n[10] Membuat dump database ...")
    dump = buat_dump(params)

    # -----------------------------------------------------------------------
    # Pemeriksaan TC
    # -----------------------------------------------------------------------
    print("\n[11] Pemeriksaan kriteria penerimaan ...")
    hasil_tc = []

    def tc(kode, lulus, ket):
        hasil_tc.append({"kode": kode, "status": "LULUS" if lulus else "BELUM LULUS",
                         "keterangan": ket})

    # TC-1: skrip selesai dari skema kosong (schema.sql diawali DROP SCHEMA)
    tabel_ada = {r[0] for r in ambil(conn, f"""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = '{config.PG_SCHEMA}' AND table_type = 'BASE TABLE'
    """)}
    harap = {nama for nama, _ in PASANGAN_HITUNG}
    tc1 = harap.issubset(tabel_ada)
    tc("TC-1", tc1, "skrip selesai dari skema kosong; jalankan ulang untuk bukti idempoten"
       if tc1 else f"tabel belum lengkap: {sorted(harap - tabel_ada)}")

    # TC-2: semua tabel geometri SRID 32749 + indeks GIST
    srid = dict(ambil(conn, f"""
        SELECT f_table_name, srid FROM geometry_columns
        WHERE f_table_schema = '{config.PG_SCHEMA}'
    """))
    baris_gist = ambil(conn, f"""
        SELECT tablename, indexdef FROM pg_indexes
        WHERE schemaname = '{config.PG_SCHEMA}' AND indexdef ILIKE '%USING gist%'
    """)
    tabel_gist = {r[0] for r in baris_gist}
    tc2 = (all(srid.get(t) == config.CRS_METRIC for t in TABEL_GEOMETRI)
           and set(TABEL_GEOMETRI).issubset(tabel_gist))
    tc("TC-2", tc2,
       f"{len(TABEL_GEOMETRI)} tabel geometri SRID 32749; {len(tabel_gist)} indeks GIST"
       if tc2 else f"SRID: {srid}; tabel tanpa GIST: {sorted(set(TABEL_GEOMETRI) - tabel_gist)}")

    # TC-3: jumlah baris PostGIS = jumlah fitur sumber
    dengan_conn = []
    with conn.cursor() as cur:
        for tabel, label in PASANGAN_HITUNG:
            cur.execute(f"SELECT COUNT(*) FROM {config.PG_SCHEMA}.{tabel}")
            dengan_conn.append((label, jumlah.get(tabel, 0), cur.fetchone()[0]))
    tc3 = all(sumber == db for _, sumber, db in dengan_conn)
    tc("TC-3", tc3, "semua jumlah baris sama dengan sumber" if tc3 else "ada selisih jumlah baris")

    # TC-4: tidak ada halte/kampus NULL yang seharusnya punya kelurahan
    with conn.cursor() as cur:
        cur.execute(f"""
            SELECT COUNT(*) FROM {config.PG_SCHEMA}.halte
            WHERE dalam_wilayah = true AND kelurahan_id IS NULL
        """)
        halte_null = cur.fetchone()[0]
        cur.execute(f"""
            SELECT COUNT(*) FROM {config.PG_SCHEMA}.halte
            WHERE dalam_wilayah = false AND kelurahan_id IS NULL
        """)
        halte_luar = cur.fetchone()[0]
        cur.execute(f"SELECT nama FROM {config.PG_SCHEMA}.kampus WHERE kelurahan_id IS NULL")
        kampus_null = [r[0] for r in cur.fetchall()]
    tc4 = halte_null == 0 and not kampus_null
    tc("TC-4", tc4,
       f"halte dalam wilayah NULL = {halte_null}; halte luar wilayah NULL = {halte_luar} (wajar); "
       f"kampus NULL = {len(kampus_null)}" if tc4 else
       f"halte dalam wilayah NULL = {halte_null}; kampus NULL = {kampus_null}")

    # TC-5: Query A konsisten dengan SPEC-02 (toleransi 1%)
    tc5 = selisih <= 1.0
    tc("TC-5", tc5,
       f"database {luas_db:,.2f} ha vs SPEC-02 {luas_spec02:,.2f} ha (selisih {selisih:.2f}% <= 1%)"
       if tc5 else f"selisih {selisih:.2f}% melebihi 1%")

    # TC-6: dokumentasi database lengkap
    isi_dok = DOK_DB.read_text(encoding="utf-8") if DOK_DB.exists() else ""
    penanda = ["erDiagram", "Query A", "Query B", "Query C", "v_kelurahan_penduduk",
               "pg_dump", "geometri"]
    tc6 = all(p in isi_dok for p in penanda)
    tc("TC-6", tc6,
       f"dokumentasi_database.md memuat ERD, tabel, dan 3 query"
       if tc6 else f"penanda belum lengkap: {[p for p in penanda if p not in isi_dok]}")

    # TC-7: data penduduk kosong -> join dilewati, tidak ada angka karangan
    with conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) FROM {config.PG_SCHEMA}.penduduk_kelurahan")
        baris_penduduk = cur.fetchone()[0]
    if info_penduduk["status"] in ("tidak_ada", "kosong"):
        tc7 = baris_penduduk == 0 and not ada_view
        ket = (f"CSV penduduk {info_penduduk['status']} -> attribute join dilewati; "
               f"tabel penduduk {baris_penduduk} baris (tidak dikarang)")
    else:
        tc7 = baris_penduduk == info_penduduk["rows"] and ada_view
        ket = f"CSV penduduk terisi: {baris_penduduk} baris; view attribute join aktif"
    tc("TC-7", tc7, ket)

    # TC-8: tidak ada kredensial bocor
    sandi = params["password"]
    bocor = []
    if sandi:
        for pola in ("scripts/*.py", "sql/*.sql", "02_Geodatabase/*.md", "02_Geodatabase/*.sql"):
            for p in glob.glob(str(config.ROOT / pola)):
                if Path(p).name == ".env":
                    continue
                try:
                    if sandi in Path(p).read_text(encoding="utf-8", errors="ignore"):
                        bocor.append(Path(p).name)
                except OSError:
                    pass
    gitignore_ok = ".env" in (config.ROOT / ".gitignore").read_text(encoding="utf-8")
    tc8 = not bocor and gitignore_ok
    tc("TC-8", tc8,
       "password tidak muncul di skrip/SQL/dokumentasi; .env di-.gitignore"
       if tc8 else f"password ditemukan di: {bocor}; .env gitignore={gitignore_ok}")

    tabel_tc = pd.DataFrame(hasil_tc)
    print()
    print(tabel_tc.to_string(index=False))
    semua_lulus = bool((tabel_tc["status"] == "LULUS").all())

    # -----------------------------------------------------------------------
    # Tabel perbandingan jumlah baris (TC-3)
    # -----------------------------------------------------------------------
    print("\n=== PERBANDINGAN JUMLAH BARIS (TC-3) ===")
    print(pd.DataFrame(dengan_conn, columns=["tabel/layer", "sumber", "postgis"])
          .to_string(index=False))

    print(f"\nDump: {dump.relative_to(config.ROOT) if dump else 'tidak dibuat'}")
    print(f"\nSelesai dalam {time.time() - mulai:.1f} detik.")
    if semua_lulus:
        print(f"{OK} Semua TC LULUS.")
    else:
        print(f"{WARN} Ada TC yang belum lulus — periksa tabel di atas.")
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
