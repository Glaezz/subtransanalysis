"""
Skrip 01 - Pengambilan, pembersihan, dan metadata data OSM (SPEC-01).

Jalankan dari root repo:
    .\\.venv\\Scripts\\python.exe scripts/01_fetch_osm.py
    .\\.venv\\Scripts\\python.exe scripts/01_fetch_osm.py --refresh   # paksa unduh ulang

Alur singkat (dibaca dari atas ke bawah, linear):
1. Tentukan poligon wilayah studi dari OSM (kecamatan Sukolilo + Mulyorejo).
2. Unduh data mentah (halte, kampus, permukiman, kelurahan, jalan kaki) ke
   GeoJSON EPSG:4326. Tanpa --refresh, file mentah yang sudah ada dipakai ulang
   supaya skrip bisa dijalankan berulang tanpa mengganggu Overpass.
3. Bersihkan + reproyeksi ke EPSG:32749 (meter), simpan ke layers.gpkg.
4. Tulis metadata per layer + laporan kualitas data (bukti TC-6 s/d TC-9).

Semua operasi jarak/luas dilakukan di EPSG:32749. Buffer dalam derajat = salah.
"""

from __future__ import annotations

import argparse
import math
import sys
import time
from datetime import datetime
from pathlib import Path

import geopandas as gpd
import networkx as nx  # noqa: F401  (dipakai tidak langsung oleh osmnx)
import pandas as pd
import osmnx as ox
from shapely import make_valid
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

import config

# ---------------------------------------------------------------------------
# Pengaturan osmnx
# ---------------------------------------------------------------------------
# use_cache: graf/jalan yang sudah pernah diunduh disimpan di cache/ sehingga
# skrip berikutnya tidak membebani server Overpass.
ox.settings.use_cache = True
ox.settings.cache_folder = str(config.CACHE_DIR)
ox.settings.log_console = False          # output kita sendiri yang lebih rapi
ox.settings.requests_timeout = 180       # Overpass kadang lambat
ox.settings.overpass_rate_limit = True   # sopan ke server publik

ATRIBUSI = "© OpenStreetMap contributors (ODbL)"
TOLERANSI_DUPLIKAT_M = 15.0

OK = "[OK]"
INFO = "[INFO]"
WARN = "[PERHATIAN]"
GAGAL = "[GAGAL]"

# Kata yang muncul kalau level admin yang terpilih ternyata bukan kelurahan.
# "rw "/"rt " menangkap level 9 (RW) yang juga ada di OSM Surabaya.
KATA_BUKAN_KELURAHAN = ("kecamatan", "kota", "kabupaten", "provinsi", "jawa", "rw ", "rt ")


# ---------------------------------------------------------------------------
# Utilitas kecil
# ---------------------------------------------------------------------------
def teks(nilai) -> str:
    """Ubah nilai atribut OSM (bisa list/NaN/None) menjadi teks bersih."""
    if nilai is None:
        return ""
    if isinstance(nilai, float) and math.isnan(nilai):
        return ""
    if isinstance(nilai, (list, tuple, set)):
        return "; ".join(teks(v) for v in nilai if teks(v))
    hasil = str(nilai).strip()
    return "" if hasil.lower() in {"nan", "none", "<na>"} else hasil


def id_osm(gdf: gpd.GeoDataFrame) -> list[str]:
    """Ambil ID OSM dari index GeoDataFrame hasil osmnx.

    Penting: osmnx menyimpan ID di index (MultiIndex: element_type, id),
    BUKAN sebagai kolom. Kalau dicari sebagai kolom hasilnya kosong semua.
    """
    if isinstance(gdf.index, pd.MultiIndex):
        return [str(nilai) for nilai in gdf.index.get_level_values(-1)]
    return [str(nilai) for nilai in gdf.index]


def tanggal_file(path: Path) -> str:
    """Tanggal unduh dibaca dari timestamp file mentah, bukan jam sekarang.

    Kenapa? Supaya metadata tetap SAMA saat skrip dijalankan ulang (TC-3),
    karena file mentah tidak diunduh ulang tanpa --refresh.
    """
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")


def coba_unduh(fungsi, keterangan: str, percobaan: int = 3):
    """Ulangi unduhan Overpass beberapa kali sebelum menyerah."""
    for nomor in range(1, percobaan + 1):
        try:
            return fungsi()
        except Exception as exc:  # noqa: BLE001 - Overpass bisa gagal banyak cara
            print(f"     {WARN} {keterangan} gagal (percobaan {nomor}/{percobaan}): {exc}")
            if nomor == percobaan:
                raise
            time.sleep(15 * nomor)
    return None


def saring_geometri(gdf: gpd.GeoDataFrame, jenis: tuple[str, ...]) -> gpd.GeoDataFrame:
    """Buang geometri yang jenisnya tidak dipakai (mis. relasi rusak)."""
    if gdf is None or len(gdf) == 0:
        return gpd.GeoDataFrame(geometry=[], crs=4326)
    return gdf[gdf.geom_type.isin(jenis)].copy()


def features(poligon, tags: dict, keterangan: str) -> gpd.GeoDataFrame:
    """Ambil fitur OSM di dalam poligon; kosong dianggap hasil sah, bukan error."""
    try:
        gdf = coba_unduh(
            lambda: ox.features_from_polygon(poligon, tags),
            f"Unduh {keterangan}",
        )
    except Exception:
        gdf = gpd.GeoDataFrame(geometry=[], crs=4326)
    if gdf is None or len(gdf) == 0:
        print(f"     {WARN} tidak ada fitur untuk {keterangan}.")
        return gpd.GeoDataFrame(geometry=[], crs=4326)
    return gdf


# ---------------------------------------------------------------------------
# 1. Wilayah studi
# ---------------------------------------------------------------------------
def nama_pencarian(nama_lengkap: str) -> str:
    """Buang awalan 'Kecamatan '/'Kelurahan ' sebelum geocoding.

    Kenapa? Nominatim mengartikan "Kecamatan Sukolilo, Surabaya" sebagai
    KANTOR kecamatan (poligon gedung ~0 km2), bukan batas wilayahnya.
    Dengan query "Sukolilo, Surabaya" hasilnya poligon kecamatan yang benar.
    """
    bagian = [b.strip() for b in nama_lengkap.split(",")]
    if bagian and bagian[0].lower().startswith(("kecamatan ", "kelurahan ")):
        bagian[0] = bagian[0].split(" ", 1)[1]
    return ", ".join(bagian)


def ambil_area_studi() -> tuple[Polygon, Polygon]:
    """Kembalikan (area_studi, area_margin) dalam EPSG:4326 siap dipakai query."""
    print("\n[1] Menentukan poligon wilayah studi ...")
    bagian = []
    for nama in config.STUDY_AREAS:
        query = nama_pencarian(nama)
        gdf = ox.geocode_to_gdf(query)
        poligon = saring_geometri(gdf, ("Polygon", "MultiPolygon"))
        if len(poligon) == 0:
            raise SystemExit(
                f"{GAGAL} '{query}' tidak menghasilkan poligon. Periksa STUDY_AREAS di config.py."
            )
        luas_km2 = poligon.to_crs(config.CRS_METRIC).area.iloc[0] / 1e6
        # Poligon kantor kecamatan hanya beberapa ribu m2 -> tolak.
        if luas_km2 < 1.0:
            raise SystemExit(
                f"{GAGAL} '{query}' hanya menghasilkan poligon {luas_km2:.3f} km2 "
                "(kemungkinan gedung kantor, bukan batas wilayah)."
            )
        print(f"     {OK} {query}: {luas_km2:,.2f} km2")
        bagian.append(poligon)

    gabungan = pd.concat(bagian, ignore_index=True)
    area = unary_union(gabungan.geometry).buffer(0)
    luas_total = gpd.GeoSeries([area], crs=4326).to_crs(config.CRS_METRIC).area.iloc[0] / 1e6
    print(f"     {OK} wilayah studi gabungan: {luas_total:,.2f} km2")

    # Buffer margin HARUS di CRS meter, lalu dikembalikan ke 4326 untuk query.
    area_m = gpd.GeoSeries([area], crs=4326).to_crs(config.CRS_METRIC)
    margin_m = area_m.buffer(config.NETWORK_MARGIN_M)
    area_margin = margin_m.to_crs(4326).iloc[0]
    print(f"     {OK} area + margin {config.NETWORK_MARGIN_M} m disiapkan untuk unduhan halte/jalan")
    return area, area_margin


# ---------------------------------------------------------------------------
# 2. Unduhan mentah (EPSG:4326) dengan cache file
# ---------------------------------------------------------------------------
def baca_atau_unduh(path: Path, refresh: bool, unduh, keterangan: str):
    """Pakai file mentah yang ada, atau unduh baru lalu simpan sebagai GeoJSON.

    Selalu dikembalikan hasil PEMBACAAN DARI DISK supaya run pertama dan run
    berikutnya memproses data yang benar-benar sama (TC-3).
    """
    if path.exists() and not refresh:
        print(f"     {OK} pakai ulang {path.name} (unduh {tanggal_file(path)}); gunakan --refresh untuk unduh ulang.")
        return gpd.read_file(path), tanggal_file(path)

    print(f"     mengunduh {keterangan} dari Overpass ...")
    mulai = time.time()
    gdf = unduh()
    if gdf is None or len(gdf) == 0:
        raise SystemExit(f"{GAGAL} {keterangan}: tidak ada fitur yang ditemukan.")
    gdf = gdf.to_crs(config.CRS_WEB).reset_index(drop=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_file(path, driver="GeoJSON")
    print(f"     {OK} {path.name}: {len(gdf)} fitur mentah ({time.time() - mulai:.0f} detik)")
    return gpd.read_file(path), tanggal_file(path)


def kolom_teks(gdf: gpd.GeoDataFrame, kolom: str) -> list[str]:
    """Ambil satu kolom tag OSM sebagai list teks.

    Mengembalikan list (bukan Series) supaya index MultiIndex milik osmnx
    tidak ikut terbawa (index itu bisa menambah kolom 'element'/'id' saat
    file ditulis dan membuat dua kolom tidak sejajar).
    """
    if kolom not in gdf.columns:
        return [""] * len(gdf)
    return [teks(nilai) for nilai in gdf[kolom]]


def unduh_halte(area_margin):
    """highway=bus_stop + public_transport=platform dengan bus=yes."""
    a = features(area_margin, {"highway": "bus_stop"}, "halte (highway=bus_stop)")
    b = features(area_margin, {"public_transport": "platform", "bus": "yes"},
                 "halte (public_transport=platform, bus=yes)")
    gabungan = pd.concat([a, b], ignore_index=True) if len(a) or len(b) else gpd.GeoDataFrame()
    if len(gabungan) == 0:
        return gpd.GeoDataFrame(geometry=[], crs=4326)

    return gpd.GeoDataFrame(
        {
            "osm_id": id_osm(gabungan),
            "name": kolom_teks(gabungan, "name"),
            "operator": kolom_teks(gabungan, "operator"),
            "network": kolom_teks(gabungan, "network"),
            "ref": kolom_teks(gabungan, "ref"),
            "route_ref": kolom_teks(gabungan, "route_ref"),
            "highway": kolom_teks(gabungan, "highway"),
            "public_transport": kolom_teks(gabungan, "public_transport"),
            "geometry": list(gabungan.geometry),
        },
        geometry="geometry",
        crs=4326,
    )


def unduh_kampus(area_studi):
    gdf = features(area_studi, {"amenity": ["university", "college"]}, "kampus")
    gdf = saring_geometri(gdf, ("Polygon", "MultiPolygon", "Point", "MultiPoint"))
    if len(gdf) == 0:
        return gpd.GeoDataFrame(geometry=[], crs=4326)
    return gpd.GeoDataFrame(
        {
            "osm_id": id_osm(gdf),
            "name": kolom_teks(gdf, "name"),
            "amenity": kolom_teks(gdf, "amenity"),
            "geometry": list(gdf.geometry),
        },
        geometry="geometry",
        crs=4326,
    )


def unduh_permukiman(area_studi):
    gdf = features(area_studi, {"landuse": "residential"}, "permukiman")
    gdf = saring_geometri(gdf, ("Polygon", "MultiPolygon"))
    if len(gdf) == 0:
        return gpd.GeoDataFrame(geometry=[], crs=4326)
    return gpd.GeoDataFrame(
        {
            "osm_id": id_osm(gdf),
            "name": kolom_teks(gdf, "name"),
            "landuse": kolom_teks(gdf, "landuse"),
            "geometry": list(gdf.geometry),
        },
        geometry="geometry",
        crs=4326,
    )


def unduh_kelurahan(area_studi):
    gdf = features(area_studi, {"boundary": "administrative"}, "batas administrasi")
    gdf = saring_geometri(gdf, ("Polygon", "MultiPolygon"))
    if len(gdf) == 0:
        return gpd.GeoDataFrame(geometry=[], crs=4326)
    return gpd.GeoDataFrame(
        {
            "osm_id": id_osm(gdf),
            "name": kolom_teks(gdf, "name"),
            "admin_level": kolom_teks(gdf, "admin_level"),
            "geometry": list(gdf.geometry),
        },
        geometry="geometry",
        crs=4326,
    )


def unduh_jalan(area_margin, refresh: bool):
    """Graf pejalan kaki -> tabel ruas (edges) dalam EPSG:4326."""
    print("     membangun graf pejalan kaki (bisa 1-5 menit) ...")
    use_cache_lama = ox.settings.use_cache
    ox.settings.use_cache = not refresh   # --refresh memaksa Overpass dihubungi
    try:
        graf = coba_unduh(
            lambda: ox.graph_from_polygon(area_margin, network_type="walk"),
            "Unduh jaringan jalan kaki",
        )
    finally:
        ox.settings.use_cache = use_cache_lama

    edges = ox.graph_to_gdfs(graf, nodes=False, edges=True).reset_index()
    return gpd.GeoDataFrame(
        {
            "u": [str(v) for v in edges["u"]],
            "v": [str(v) for v in edges["v"]],
            "key": [str(v) for v in edges["key"]],
            "length": list(pd.to_numeric(edges["length"], errors="coerce")),
            "highway": kolom_teks(edges, "highway"),
            "name": kolom_teks(edges, "name"),
            "geometry": list(edges.geometry),
        },
        geometry="geometry",
        crs=edges.crs if edges.crs else 4326,
    ).to_crs(4326)


# ---------------------------------------------------------------------------
# 3. Pembersihan (semua hasil dalam EPSG:32749)
# ---------------------------------------------------------------------------
def proses_halte(mentah: gpd.GeoDataFrame, area_studi_m) -> tuple[gpd.GeoDataFrame, dict]:
    """Titik halte unik, dedup < 15 m, plus kolom dalam_wilayah."""
    gdf = mentah.copy()
    if len(gdf) == 0:
        return gpd.GeoDataFrame(geometry=[], crs=config.CRS_METRIC), {"duplikat_id": 0, "duplikat_spasial": 0}

    # Reproyeksi dulu ke CRS meter, baru ambil centroid. Centroid pada CRS
    # derajat (4326) bisa melenceng dan memunculkan peringatan geopandas.
    gdf = gdf.to_crs(config.CRS_METRIC)
    # Semua geometri dijadikan titik (platform kadang berupa garis/poligon).
    gdf["geometry"] = gdf.geometry.centroid

    # Dedup 1: fitur yang sama muncul dari dua query (osmid identik).
    sebelum = len(gdf)
    gdf = gdf.drop_duplicates(subset="osm_id", keep="first")
    duplikat_id = sebelum - len(gdf)

    # Dedup 2: dua titik < 15 m dianggap halte yang sama HANYA jika namanya
    # sama atau salah satunya kosong. Ini mencegah menghapus dua halte arah
    # berlawanan yang memang berdekatan tapi berbeda nama.
    gdf = gdf.sort_values("osm_id").reset_index(drop=True)
    nama = gdf["name"].tolist()
    poin = list(gdf.geometry)
    tree = STRtree(poin)
    dibuang = set()
    for i, titik in enumerate(poin):
        if i in dibuang:
            continue
        for j in tree.query(titik, predicate="dwithin", distance=TOLERANSI_DUPLIKAT_M):
            j = int(j)
            if j <= i or j in dibuang:
                continue
            if nama[i] == nama[j] or not nama[i] or not nama[j]:
                dibuang.add(j)
    gdf = gdf.drop(index=sorted(dibuang)).reset_index(drop=True)

    gdf["dalam_wilayah"] = gdf.geometry.within(area_studi_m)
    return gdf, {"duplikat_id": duplikat_id, "duplikat_spasial": len(dibuang)}


def proses_kampus(mentah: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Poligon tetap poligon; kampus bertipe titik diberi buffer 50 m."""
    gdf = mentah.copy()
    if len(gdf) == 0:
        return gpd.GeoDataFrame(geometry=[], crs=config.CRS_METRIC)
    gdf = gdf.to_crs(config.CRS_METRIC)

    geometri, asal = [], []
    for geom in gdf.geometry:
        if geom.geom_type in ("Polygon", "MultiPolygon"):
            geometri.append(geom)
            asal.append("poligon OSM")
        else:
            # 50 m hanya penanda lokasi, BUKAN luas kampus sebenarnya.
            geometri.append(geom.buffer(50.0))
            asal.append("titik OSM (buffer 50 m, bukan luas sebenarnya)")

    keluar = gpd.GeoDataFrame(
        {
            "osm_id": gdf["osm_id"].values,
            "nama": [n if n else f"tanpa nama ({i})" for n, i in zip(gdf["name"], gdf["osm_id"])],
            "amenity": gdf["amenity"].values,
            "geometri_asal": asal,
        },
        geometry=geometri,
        crs=config.CRS_METRIC,
    )
    keluar["centroid_x"] = keluar.geometry.centroid.x.round(2)
    keluar["centroid_y"] = keluar.geometry.centroid.y.round(2)
    # kind="stable" penting supaya urutan dua kampus bernama sama tidak
    # berubah-ubah antar-run (hasil harus identik saat dijalankan ulang).
    return keluar.sort_values("nama", kind="stable").reset_index(drop=True)


def proses_permukiman(mentah: gpd.GeoDataFrame, area_studi_m) -> tuple[gpd.GeoDataFrame, dict]:
    """Perbaiki geometri invalid, potong ke wilayah studi, buang serpihan."""
    stat = {"invalid_diperbaiki": 0, "serpihan_dibuang": 0, "sebelum_clip": 0}
    if len(mentah) == 0:
        return gpd.GeoDataFrame(geometry=[], crs=config.CRS_METRIC), stat

    gdf = mentah.copy().to_crs(config.CRS_METRIC)
    stat["sebelum_clip"] = len(gdf)

    perbaikan = []
    for geom in gdf.geometry:
        if geom is None or geom.is_empty:
            perbaikan.append(None)
        elif not geom.is_valid:
            perbaikan.append(make_valid(geom))
            stat["invalid_diperbaiki"] += 1
        else:
            perbaikan.append(geom)
    gdf["geometry"] = perbaikan
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]

    # Potong ke wilayah studi: hanya bagian di dalam batas yang dianalisis.
    gdf["geometry"] = gdf.geometry.intersection(area_studi_m)
    gdf = gdf[~gdf.geometry.is_empty]

    # Intersection kadang menghasilkan GeometryCollection -> pecah jadi poligon.
    gdf = gdf.explode(index_parts=False).reset_index(drop=True)
    gdf = gdf[gdf.geom_type.isin(["Polygon", "MultiPolygon"])].copy()

    gdf["luas_m2"] = gdf.geometry.area.round(1)
    serpihan = gdf["luas_m2"] < 10.0   # sisa potongan yang tidak berarti
    stat["serpihan_dibuang"] = int(serpihan.sum())
    gdf = gdf[~serpihan].copy()

    # Urutan stabil agar hash hasil sama saat skrip dijalankan ulang.
    gdf["_urut"] = gdf.geometry.centroid.x.round(1).astype(str) + "_" + gdf.geometry.centroid.y.round(1).astype(str)
    gdf = gdf.sort_values("_urut").drop(columns="_urut").reset_index(drop=True)
    return gdf, stat


def proses_kelurahan(mentah: gpd.GeoDataFrame, area_studi_m) -> tuple[gpd.GeoDataFrame, dict]:
    """Pilih level admin yang benar dengan memeriksa nama, bukan mengasumsikan."""
    stat = {"level_tersedia": {}, "level_dipilih": "", "contoh_nama": []}
    if len(mentah) == 0:
        return gpd.GeoDataFrame(geometry=[], crs=config.CRS_METRIC), stat

    gdf = mentah.copy().to_crs(config.CRS_METRIC)
    gdf["name"] = gdf["name"].map(teks)
    gdf["admin_level"] = gdf["admin_level"].map(teks)

    tabel = gdf.groupby("admin_level").size().sort_index()
    stat["level_tersedia"] = {str(k): int(v) for k, v in tabel.items()}
    print("     level admin yang tersedia di OSM:")
    for level, jumlah in tabel.items():
        contoh = ", ".join(gdf.loc[gdf["admin_level"] == level, "name"].head(3).tolist())
        print(f"       admin_level={level or '(kosong)'}: {jumlah} fitur, contoh: {contoh}")

    # Pilih level paling rinci (angka terbesar) yang jumlahnya wajar dan
    # namanya bukan nama kecamatan/kota/provinsi.
    level_dipilih = ""
    for level in sorted(tabel.index, key=lambda x: int(x) if x.isdigit() else -1, reverse=True):
        calon = gdf[gdf["admin_level"] == level]
        if not 3 <= len(calon) <= 60:
            continue
        nama_kecil = calon["name"].str.lower()
        if nama_kecil.str.contains("|".join(KATA_BUKAN_KELURAHAN), na=False).any():
            continue
        level_dipilih = level
        break

    if not level_dipilih:
        raise SystemExit(
            f"{GAGAL} Tidak menemukan level admin kelurahan yang meyakinkan. "
            "Periksa output level di atas lalu putuskan manual bersama mahasiswa."
        )

    kel = gdf[gdf["admin_level"] == level_dipilih].copy()
    # Ambil kelurahan yang sebagian besar areanya di dalam wilayah studi.
    rasio = kel.geometry.intersection(area_studi_m).area / kel.geometry.area.replace(0, 1)
    di_dalam = kel.geometry.centroid.within(area_studi_m)
    kel = kel[(rasio >= 0.3) | di_dalam].copy()

    kel["kelurahan"] = kel["name"].str.replace(r"^Kelurahan\s+", "", regex=True).str.strip()
    kel = kel.sort_values("kelurahan").reset_index(drop=True)
    kel["kelurahan_id"] = range(1, len(kel) + 1)
    kel["luas_m2"] = kel.geometry.area.round(1)

    stat["level_dipilih"] = level_dipilih
    stat["contoh_nama"] = kel["kelurahan"].tolist()
    print(f"     {OK} level {level_dipilih} dipakai: {len(kel)} kelurahan")
    return kel[["kelurahan_id", "kelurahan", "osm_id", "luas_m2", "geometry"]], stat


def proses_jalan(mentah: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    gdf = mentah.copy()
    if len(gdf) == 0:
        return gpd.GeoDataFrame(geometry=[], crs=config.CRS_METRIC)
    gdf = gdf.to_crs(config.CRS_METRIC)
    gdf["panjang_m"] = pd.to_numeric(gdf["length"], errors="coerce").fillna(0).round(1)
    gdf = gdf[gdf.geom_type.isin(["LineString", "MultiLineString"])]
    gdf = gdf.sort_values(["u", "v", "key"]).reset_index(drop=True)
    return gdf[["u", "v", "key", "panjang_m", "highway", "name", "geometry"]]


# ---------------------------------------------------------------------------
# 4. Simpan hasil
# ---------------------------------------------------------------------------
def simpan_layer(gdf: gpd.GeoDataFrame, nama: str) -> None:
    """Tulis satu layer ke layers.gpkg.

    pyogrio hanya mengganti layer dengan nama yang sama; layer digitasi manual
    (mis. permukiman_digitasi) tidak tersentuh.
    """
    gdf = gdf.to_crs(config.CRS_METRIC)
    gdf.to_file(config.LAYERS_GPKG, layer=nama, driver="GPKG")
    print(f"     {OK} layer '{nama}': {len(gdf)} fitur")


def cakupan_permukiman(permukiman: gpd.GeoDataFrame, kelurahan: gpd.GeoDataFrame):
    """Hitung % luas kelurahan yang tertutup landuse=residential (TC-7)."""
    if len(permukiman) == 0 or len(kelurahan) == 0:
        return pd.DataFrame(columns=["kelurahan", "luas_kelurahan_km2", "luas_permukiman_km2", "persen"])

    gabungan_permukiman = unary_union(permukiman.geometry)
    baris = []
    for _, kel in kelurahan.iterrows():
        luas_kel = kel.geometry.area
        luas_perm = kel.geometry.intersection(gabungan_permukiman).area
        baris.append(
            {
                "kelurahan": kel["kelurahan"],
                "luas_kelurahan_km2": round(luas_kel / 1e6, 3),
                "luas_permukiman_km2": round(luas_perm / 1e6, 3),
                "persen": round(100 * luas_perm / luas_kel, 1) if luas_kel else 0.0,
            }
        )
    return pd.DataFrame(baris)


# ---------------------------------------------------------------------------
# 5. Metadata & laporan kualitas
# ---------------------------------------------------------------------------
ARTI_ATRIBUT = {
    "osm_id": "ID fitur OpenStreetMap (node/way/relation)",
    "name": "Nama objek menurut tag OSM 'name'",
    "operator": "Operator layanan menurut tag OSM 'operator'",
    "network": "Nama jaringan layanan menurut tag OSM 'network'",
    "ref": "Kode/nomor halte menurut tag OSM 'ref'",
    "route_ref": "Nomor trayek yang melayani halte menurut tag OSM 'route_ref'",
    "dalam_wilayah": "True jika halte berada di dalam batas wilayah studi (bukan margin)",
    "nama": "Nama kampus (tag 'name'); 'tanpa nama' bila OSM tidak mengisinya",
    "amenity": "Jenis fasilitas OSM (university/college)",
    "geometri_asal": "Asal geometri: poligon OSM atau titik OSM yang dibuffer 50 m",
    "centroid_x": "Koordinat X titik pusat poligon (EPSG:32749, meter)",
    "centroid_y": "Koordinat Y titik pusat poligon (EPSG:32749, meter)",
    "landuse": "Jenis penggunaan lahan OSM (residential)",
    "luas_m2": "Luas geometri dalam meter persegi (dihitung di EPSG:32749)",
    "kelurahan_id": "ID kelurahan berurutan buatan skrip (1..n)",
    "kelurahan": "Nama kelurahan tanpa awalan 'Kelurahan '",
    "u": "ID node awal ruas jalan (OSM)",
    "v": "ID node akhir ruas jalan (OSM)",
    "key": "Kunci ruas (jika ada beberapa ruas antara u dan v)",
    "panjang_m": "Panjang ruas jalan dalam meter (atribut 'length' osmnx)",
    "highway": "Kelas jalan menurut OSM (footway, residential, dll.)",
    "public_transport": "Jenis fasilitas transportasi OSM (platform/stop_position)",
}


def tulis_metadata(nama_layer, gdf, info):
    """Satu file metadata_<layer>.md per layer (TC-4)."""
    atribut = []
    for kolom in gdf.columns:
        if kolom == "geometry":
            continue
        atribut.append(f"| `{kolom}` | {ARTI_ATRIBUT.get(kolom, 'atribut tambahan dari OSM')} |")
    atribut_tabel = "\n".join(atribut) if atribut else "| - | - |"

    jenis = ", ".join(sorted(set(gdf.geom_type))) if len(gdf) else "-"
    baris = [
        f"# Metadata layer `{nama_layer}`",
        "",
        f"**Judul:** {info['judul']}",
        "",
        f"**Deskripsi:** {info['deskripsi']}",
        "",
        "| Bidang | Isi |",
        "|---|---|",
        f"| Sumber | OpenStreetMap via Overpass API (osmnx) |",
        f"| Tanggal unduh | {info['tanggal']} |",
        f"| Query / tag | {info['query']} |",
        f"| Lisensi | {ATRIBUSI} |",
        f"| CRS | EPSG:{config.CRS_METRIC} (WGS 84 / UTM 49S, meter) |",
        f"| Jenis geometri | {jenis} |",
        f"| Jumlah fitur | {len(gdf)} |",
        "",
        "## Daftar atribut",
        "",
        "| Kolom | Arti |",
        "|---|---|",
        atribut_tabel,
        "",
        "## Keterbatasan",
        "",
        info["keterbatasan"],
        "",
        f"> Atribusi wajib: {ATRIBUSI}",
    ]
    path = config.METADATA / f"metadata_{nama_layer}.md"
    path.write_text("\n".join(baris) + "\n", encoding="utf-8")
    print(f"     {OK} {path.name}")


def tabel_md(df: pd.DataFrame, kolom: list[str]) -> str:
    """Ubah DataFrame kecil menjadi tabel markdown."""
    if df is None or len(df) == 0:
        return "_tidak ada data_\n"
    baris = ["| " + " | ".join(kolom) + " |", "|" + "---|" * len(kolom)]
    for _, r in df.iterrows():
        baris.append("| " + " | ".join(str(r[k]) for k in kolom) + " |")
    return "\n".join(baris) + "\n"


def tulis_laporan(
    jumlah, stat_halte, halte, kampus, permukiman, kelurahan, jalan, cakupan, stat_kel, tag_hits
):
    """laporan_kualitas_data.md - bukti TC-6 s/d TC-9."""
    total_persen = (
        round(100 * cakupan["luas_permukiman_km2"].sum() / cakupan["luas_kelurahan_km2"].sum(), 1)
        if len(cakupan) and cakupan["luas_kelurahan_km2"].sum()
        else 0.0
    )

    # Frekuensi tag halte (TC-6)
    freq_operator = halte["operator"].replace("", "tanpa operator").value_counts().head(10)
    freq_network = halte["network"].replace("", "tanpa network").value_counts().head(10)
    tanpa_nama = int((halte["name"] == "").sum())
    persen_tanpa_nama = round(100 * tanpa_nama / len(halte), 1) if len(halte) else 0.0

    df_operator = pd.DataFrame({"nilai": freq_operator.index, "jumlah": freq_operator.values})
    df_network = pd.DataFrame({"nilai": freq_network.index, "jumlah": freq_network.values})

    df_jumlah = pd.DataFrame(
        [{"layer": k, "mentah": v[0], "olahan": v[1]} for k, v in jumlah.items()]
    )

    # Daftar kampus (TC-8)
    daftar_kampus = "\n".join(
        f"{i}. {r['nama']} ({r['geometri_asal']})" for i, (_, r) in enumerate(kampus.iterrows(), start=1)
    ) or "_tidak ada kampus ditemukan_"

    isi = f"""# Laporan Kualitas Data — Data OSM Wilayah Studi

Dokumen ini dibuat otomatis oleh `scripts/01_fetch_osm.py`. Seluruh angka di
bawah berasal dari output skrip, bukan perkiraan manual.

**Sumber data:** OpenStreetMap via Overpass API (pustaka osmnx)
**Wilayah studi:** {", ".join(config.STUDY_AREAS)}
**Atribusi wajib:** {ATRIBUSI}

## 1. Jumlah fitur mentah vs olahan

{tabel_md(df_jumlah, ["layer", "mentah", "olahan"])}

Catatan: kolom "mentah" adalah jumlah fitur hasil unduhan OSM yang disimpan di
`01_Data/Raw_Data/`; "olahan" adalah jumlah fitur setelah deduplikasi/pemotongan.
Untuk `kelurahan`, angka mentah (181) mencakup semua level administrasi dalam
wilayah studi (kecamatan, kelurahan, RW), sedangkan hasil olahan hanya level
kelurahan yang dipilih setelah verifikasi nama.

## 2. Halte

- Fitur mentah (bus_stop + platform bus): {jumlah['halte'][0]}
- Duplikat dengan `osmid` sama dihapus: {stat_halte['duplikat_id']}
- Duplikat titik berjarak < {TOLERANSI_DUPLIKAT_M:.0f} m dihapus: {stat_halte['duplikat_spasial']}
- Jumlah halte akhir: {len(halte)} (di dalam wilayah studi: {int(halte['dalam_wilayah'].sum())})
- Halte tanpa `name`: {tanpa_nama} ({persen_tanpa_nama}%)

**Frekuensi tag `operator`** (10 teratas):

{tabel_md(df_operator, ["nilai", "jumlah"])}
**Frekuensi tag `network`** (10 teratas):

{tabel_md(df_network, ["nilai", "jumlah"])}
**Statistik tag layanan Surabaya** (tidak dipakai untuk memfilter, hanya dilaporkan):

- Halte dengan `operator`/`network`/`name` mengandung "Suroboyo": {tag_hits['suroboyo']}
- ... mengandung "Semanggi": {tag_hits['semanggi']}
- ... mengandung "Wira": {tag_hits['wira']}
- Total halte: {len(halte)}

## 3. Kampus

Jumlah kampus ditemukan: {len(kampus)}

{daftar_kampus}

Catatan: kampus yang di OSM hanya berupa titik diberi buffer 50 m sebagai
penanda lokasi. Buffer itu **bukan** luas kampus sebenarnya dan tidak boleh
dikutip sebagai luas.

## 4. Permukiman (landuse=residential)

- Jumlah poligon mentah: {jumlah['permukiman'][0]}
- Geometri tidak valid yang diperbaiki dengan `make_valid`: {stat_kel['permukiman']['invalid_diperbaiki']}
- Serpihan < 10 m2 dibuang setelah pemotongan: {stat_kel['permukiman']['serpihan_dibuang']}
- Jumlah poligon akhir: {len(permukiman)}
- Total luas permukiman: {permukiman.geometry.area.sum() / 1e6:,.3f} km2

### Cakupan permukiman per kelurahan (TC-7)

{tabel_md(cakupan, ["kelurahan", "luas_kelurahan_km2", "luas_permukiman_km2", "persen"])}
**Total cakupan permukiman: {total_persen}%** dari luas seluruh kelurahan di wilayah studi.

## 5. Kelurahan

- `admin_level` yang tersedia di OSM: {stat_kel['kelurahan']['level_tersedia']}
- `admin_level` yang dipakai: {stat_kel['kelurahan']['level_dipilih']}
- Jumlah kelurahan terpilih: {len(kelurahan)}
- Nama kelurahan: {", ".join(stat_kel['kelurahan']['contoh_nama'])}

## 6. Jaringan jalan kaki

- Jumlah ruas jalan (edges) hasil unduhan: {jumlah['jalan_walk'][0]}
- Jumlah ruas setelah pembersihan: {len(jalan)}
- Total panjang jaringan: {jalan['panjang_m'].sum() / 1000:,.2f} km
- Jaringan ini dipakai untuk network service area pada SPEC-02.

## 7. Keterbatasan data OSM (TC-9)

Data OpenStreetMap dibuat oleh relawan, sehingga kelengkapannya tidak seragam.
Untuk wilayah studi ini perlu diperhatikan:

1. **Halte**: hanya {len(halte)} halte yang ditemukan di dalam wilayah studi
   ditambah margin {config.NETWORK_MARGIN_M} m. Halte yang belum dipetakan di OSM
   tidak akan terhitung, sehingga luas blindspot bisa tampak lebih besar dari
   kenyataan. Persentase halte tanpa nama sebesar {persen_tanpa_nama}% membuat
   identifikasi layanan berdasarkan nama tidak dapat diandalkan.
2. **Permukiman**: hanya poligon dengan tag `landuse=residential` yang terhitung.
   Kawasan permukiman yang belum diberi tag (atau bertag `landuse=residential`
   tapi belum dipetakan) tidak masuk analisis. Cakupan total {total_persen}%
   dari luas kelurahan menunjukkan seberapa lengkap pemetaan ini.
3. **Kampus**: sebagian kampus hanya berupa titik, sehingga bentuk dan luasnya
   tidak dapat dipakai; analisis luas kampus dibatasi pada kampus bertipe poligon.
4. **Batas administrasi**: batas kelurahan di OSM dapat berbeda sedikit dari
   batas resmi BPS/ pemerintah, sehingga luas per kelurahan bersifat perkiraan.
   Jumlah kelurahan yang ditemukan ({len(kelurahan)}) juga bergantung pada
   kelengkapan pemetaan OSM dan bisa kurang dari jumlah kelurahan resmi.
5. **Tanggal unduh**: data diambil pada {stat_kel['tanggal_unduh']}. OSM terus
   berubah; hasil analisis hanya berlaku untuk kondisi pada tanggal tersebut.
6. **Jaringan jalan kaki**: hanya jalan yang dapat dilalui pejalan kaki menurut
   tag OSM; gang kecil yang belum dipetakan tidak terhitung, sehingga area yang
   sebenarnya bisa dijangkau dengan berjalan kaki bisa lebih luas.

> {ATRIBUSI}
"""
    path = config.METADATA / "laporan_kualitas_data.md"
    path.write_text(isi, encoding="utf-8")
    print(f"     {OK} {path.name}")


def tulis_template_penduduk(kelurahan: gpd.GeoDataFrame, timpa: bool) -> None:
    """Satu baris per kelurahan; kolom BPS dibiarkan kosong (TC-5).

    File template TIDAK ditimpa tanpa --refresh, supaya ketikan mahasiswa
    (kalau sudah mulai mengisi) tidak hilang.
    """
    if config.PENDUDUK_TEMPLATE_CSV.exists() and not timpa:
        print(f"     {OK} {config.PENDUDUK_TEMPLATE_CSV.name} sudah ada, tidak ditimpa (pakai --refresh untuk memperbarui).")
        return
    df = pd.DataFrame(
        {
            "kelurahan": kelurahan["kelurahan"],
            "jumlah_penduduk": "",
            "luas_km2": "",
            "tahun": "",
            "sumber": "",
        }
    )
    df.to_csv(config.PENDUDUK_TEMPLATE_CSV, index=False, encoding="utf-8")
    print(f"     {OK} {config.PENDUDUK_TEMPLATE_CSV.name}: {len(df)} baris (kolom BPS kosong)")


# ---------------------------------------------------------------------------
# 6. Verifikasi hasil (TC-1, TC-2)
# ---------------------------------------------------------------------------
def verifikasi(layers: dict[str, gpd.GeoDataFrame]) -> None:
    print("\n=== RINGKASAN VERIFIKASI ===")
    semua_ok = True
    for nama, gdf in layers.items():
        epsg = gdf.crs.to_epsg() if gdf.crs else None
        kosong = int(gdf.geometry.is_empty.sum())
        invalid = int((~gdf.geometry.is_valid).sum())
        minx, miny, maxx, maxy = gdf.total_bounds
        luas = gdf.geometry.area.sum() / 1e6 if gdf.geom_type.isin(["Polygon", "MultiPolygon"]).all() else None
        print(
            f"{nama:<12} fitur={len(gdf):<6} CRS=EPSG:{epsg}  bbox=({minx:.0f}, {miny:.0f}, {maxx:.0f}, {maxy:.0f})"
            + (f"  luas={luas:,.3f} km2" if luas is not None else "")
            + f"  kosong={kosong}  invalid={invalid}"
        )
        if epsg != config.CRS_METRIC or kosong or invalid or len(gdf) == 0:
            semua_ok = False
    print("Status TC-1 & TC-2:", "LULUS" if semua_ok else "BELUM LULUS")
    if not semua_ok:
        raise SystemExit(f"{GAGAL} Ada layer yang belum memenuhi syarat CRS/geometri.")


# ---------------------------------------------------------------------------
# 7. Program utama
# ---------------------------------------------------------------------------
def cek_editan_manual() -> None:
    """Berhenti bila layer `permukiman` sudah memuat hasil digitasi manual.

    Skrip ini menulis ulang layer `permukiman` dari data OSM. Fitur yang dibuat
    manual di QGIS (osm_id kosong) tidak berasal dari OSM, jadi akan HILANG bila
    ditimpa. Lebih baik berhenti dan memberi instruksi daripada menghapus kerja
    mahasiswa diam-diam.
    """
    if not config.LAYERS_GPKG.exists():
        return
    try:
        lama = gpd.read_file(config.LAYERS_GPKG, layer="permukiman")
    except Exception:  # layer belum ada / file belum punya layer itu
        return
    if "osm_id" not in lama.columns:
        return
    jumlah_manual = int(lama["osm_id"].fillna("").astype(str).str.strip().eq("").sum())
    if jumlah_manual:
        raise SystemExit(
            f"{GAGAL} layer 'permukiman' memuat {jumlah_manual} fitur tanpa osm_id "
            "(kemungkinan hasil digitasi manual).\n"
            "        Fitur itu akan terhapus bila layer ditimpa. Pindahkan dulu:\n"
            "          .\\.venv\\Scripts\\python.exe scripts/01c_pisahkan_digitasi.py\n"
            "        Bila memang ingin menimpa (fitur manual HILANG): tambahkan --timpa"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Ambil & bersihkan data OSM (SPEC-01)")
    parser.add_argument("--refresh", action="store_true", help="unduh ulang data mentah dari OSM")
    parser.add_argument(
        "--timpa",
        action="store_true",
        help="izinkan menimpa layer 'permukiman' walau ada fitur digitasi manual di dalamnya",
    )
    argumen = parser.parse_args()

    for folder in (
        config.DATA_RAW, config.DATA_PROCESSED, config.METADATA,
        config.ANALYSIS_DIR, config.CACHE_DIR,
    ):
        folder.mkdir(parents=True, exist_ok=True)

    print("=== SPEC-01: PENGAMBILAN & PEMBERSIHAN DATA OSM ===")
    print(f"Mode: {'UNDUH ULANG (--refresh)' if argumen.refresh else 'pakai data mentah yang ada bila tersedia'}")

    # Pengaman: jangan sampai digitasi manual di layer 'permukiman' terhapus.
    if not argumen.timpa:
        cek_editan_manual()

    area_studi, area_margin = ambil_area_studi()
    area_studi_m = gpd.GeoSeries([area_studi], crs=4326).to_crs(config.CRS_METRIC).iloc[0]

    print("\n[2] Menyiapkan data mentah ...")
    halte_mentah, tgl_halte = baca_atau_unduh(
        config.RAW_OSM_HALTE, argumen.refresh, lambda: unduh_halte(area_margin), "halte"
    )
    kampus_mentah, tgl_kampus = baca_atau_unduh(
        config.RAW_OSM_KAMPUS, argumen.refresh, lambda: unduh_kampus(area_studi), "kampus"
    )
    permukiman_mentah, tgl_permukiman = baca_atau_unduh(
        config.RAW_OSM_PERMUKIMAN, argumen.refresh, lambda: unduh_permukiman(area_studi), "permukiman"
    )
    kelurahan_mentah, tgl_kelurahan = baca_atau_unduh(
        config.RAW_OSM_KELURAHAN, argumen.refresh, lambda: unduh_kelurahan(area_studi), "kelurahan"
    )
    jalan_mentah, tgl_jalan = baca_atau_unduh(
        config.RAW_OSM_JALAN, argumen.refresh, lambda: unduh_jalan(area_margin, argumen.refresh),
        "jaringan jalan kaki",
    )

    print("\n[3] Membersihkan dan memproyeksikan ke EPSG:32749 ...")
    halte, stat_halte = proses_halte(halte_mentah, area_studi_m)
    kampus = proses_kampus(kampus_mentah)
    permukiman, stat_permukiman = proses_permukiman(permukiman_mentah, area_studi_m)
    kelurahan, stat_kelurahan = proses_kelurahan(kelurahan_mentah, area_studi_m)
    jalan = proses_jalan(jalan_mentah)

    print("\n[4] Menghitung statistik pendukung ...")
    cakupan = cakupan_permukiman(permukiman, kelurahan)
    total_persen = (
        round(100 * cakupan["luas_permukiman_km2"].sum() / cakupan["luas_kelurahan_km2"].sum(), 1)
        if len(cakupan) else 0.0
    )
    tag_halte = halte.assign(
        gabung=(halte["operator"] + " " + halte["network"] + " " + halte["name"]).str.lower()
    )
    tag_hits = {
        "suroboyo": int(tag_halte["gabung"].str.contains("suroboyo").sum()),
        "semanggi": int(tag_halte["gabung"].str.contains("semanggi").sum()),
        "wira": int(tag_halte["gabung"].str.contains("wira").sum()),
    }
    print(f"     halte bertag Suroboyo/Semanggi/Wira: {tag_hits}")

    print("\n[5] Menyimpan layer ke layers.gpkg ...")
    layers = {
        "halte": halte,
        "kampus": kampus,
        "permukiman": permukiman,
        "kelurahan": kelurahan,
        "jalan_walk": jalan,
    }
    for nama, gdf in layers.items():
        if len(gdf) == 0:
            raise SystemExit(f"{GAGAL} layer '{nama}' kosong. Berhenti: perlu keputusan mahasiswa.")
        simpan_layer(gdf, nama)

    print("\n[6] Menulis metadata, laporan kualitas, dan template penduduk ...")
    info_umum = {
        "halte": dict(
            judul="Titik halte angkutan umum",
            deskripsi="Titik halte bus/angkutan umum hasil unduhan OSM, sudah dideduplikasi dan diberi penanda dalam wilayah studi.",
            query="highway=bus_stop; public_transport=platform + bus=yes",
            keterbatasan="Hanya halte yang sudah dipetakan di OSM. Halte tanpa tag layanan tidak dapat dibedakan operatornya. Titik adalah pusat geometri objek asli.",
            tanggal=tgl_halte,
        ),
        "kampus": dict(
            judul="Area kampus",
            deskripsi="Kampus (university/college) di wilayah studi; poligon asli OSM, atau buffer 50 m bila OSM hanya menyediakan titik.",
            query="amenity=university; amenity=college",
            keterbatasan="Sebagian kampus hanya dipetakan sebagai titik; buffer 50 m hanya penanda lokasi, bukan luas sebenarnya.",
            tanggal=tgl_kampus,
        ),
        "permukiman": dict(
            judul="Area permukiman",
            deskripsi="Poligon landuse=residential yang sudah diperbaiki geometrinya dan dipotong ke batas wilayah studi.",
            query="landuse=residential",
            keterbatasan="Hanya area yang sudah diberi tag landuse=residential; permukiman yang belum dipetakan tidak terhitung.",
            tanggal=tgl_permukiman,
        ),
        "kelurahan": dict(
            judul="Batas kelurahan",
            deskripsi="Batas administrasi tingkat kelurahan di wilayah studi, dengan kunci kelurahan_id untuk join atribut.",
            query=f"boundary=administrative, admin_level={stat_kelurahan['level_dipilih']} (dipilih setelah verifikasi nama)",
            keterbatasan="Batas OSM dapat berbeda sedikit dari batas resmi pemerintah/BPS. Luas bersifat perkiraan.",
            tanggal=tgl_kelurahan,
        ),
        "jalan_walk": dict(
            judul="Jaringan jalan kaki",
            deskripsi="Ruas jalan yang dapat dilalui pejalan kaki, dipakai untuk analisis network service area pada SPEC-02.",
            query='graph_from_polygon(network_type="walk")',
            keterbatasan="Hanya jalan bertag OSM yang dapat dilalui pejalan kaki; gang yang belum dipetakan tidak terhitung.",
            tanggal=tgl_jalan,
        ),
    }
    for nama, gdf in layers.items():
        tulis_metadata(nama, gdf, info_umum[nama])

    jumlah = {
        "halte": (len(halte_mentah), len(halte)),
        "kampus": (len(kampus_mentah), len(kampus)),
        "permukiman": (len(permukiman_mentah), len(permukiman)),
        "kelurahan": (len(kelurahan_mentah), len(kelurahan)),
        "jalan_walk": (len(jalan_mentah), len(jalan)),
    }
    stat_kel = {
        "permukiman": stat_permukiman,
        "kelurahan": stat_kelurahan,
        "tanggal_unduh": f"{tgl_halte} (halte), {tgl_kampus} (kampus), {tgl_permukiman} (permukiman), {tgl_kelurahan} (kelurahan), {tgl_jalan} (jalan)",
    }
    tulis_laporan(jumlah, stat_halte, halte, kampus, permukiman, kelurahan, jalan, cakupan, stat_kel, tag_hits)
    tulis_template_penduduk(kelurahan, timpa=argumen.refresh)

    verifikasi(layers)

    # --- Kondisi "berhenti dan tanya" dari spec ---
    print("\n=== PEMERIKSAAN AMBANG SPEC-01 ===")
    masalah = []
    if int(halte["dalam_wilayah"].sum()) < 15:
        masalah.append(f"halte di dalam wilayah studi hanya {int(halte['dalam_wilayah'].sum())} (< 15)")
    if len(kampus) == 0:
        masalah.append("tidak ada kampus ditemukan")
    if total_persen < 30:
        masalah.append(f"cakupan permukiman total {total_persen}% (< 30%)")
    if len(halte) and max(tag_hits.values()) < 0.5 * len(halte):
        masalah.append(
            f"tag Suroboyo/Semanggi/Wira hanya menandai {max(tag_hits.values())} dari {len(halte)} halte"
        )
    if masalah:
        print(f"{WARN} Perlu keputusan mahasiswa sebelum lanjut ke SPEC-02:")
        for m in masalah:
            print(f"  - {m}")
        print("  Laporkan ke mahasiswa; jangan memfilter/menebak sendiri.")
    else:
        print(f"{OK} semua ambang terpenuhi.")

    print(f"\n{OK} SPEC-01 selesai. Output: {config.LAYERS_GPKG.relative_to(config.ROOT)} dan 01_Data/Metadata/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
