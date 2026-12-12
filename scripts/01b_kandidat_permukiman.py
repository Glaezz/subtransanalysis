"""
Skrip bantu 01b - Mencari KANDIDAT area permukiman yang belum terpetakan.

Kenapa ada skrip ini?
Tag `landuse=residential` di OSM belum menutupi semua kampung. Untuk memilih
area digitasi manual dengan alasan yang bisa dipertanggungjawabkan, skrip ini
mencari gumpalan bangunan padat yang belum masuk poligon permukiman (OSM
maupun hasil digitasi). Hasilnya hanya PENUNJUK: batas permukiman tetap
didigitasi manual di QGIS memakai citra satelit.

Yang dipotong dari kandidat (supaya tidak menimpa area lain):
  - poligon kampus (ITS, UNAIR, PENS, ...)
  - area bukan permukiman: tambak/sawah, kawasan industri, kuburan, air,
    rel, bandara, stadion (lihat MASK_TAGS)
  - poligon permukiman yang sudah ada: OSM + `permukiman_digitasi`
  - luar batas kelurahan wilayah studi

Yang TIDAK dipotong (sesuai keputusan mahasiswa): mal/kompleks komersial yang
menempel pada permukiman, karena kawasan terbangun campuran dianggap bagian
permukiman. Keterbatasannya dicatat di laporan.

Skrip ini TIDAK menyentuh layers.gpkg. Output (file bantu):
   01_Data/Processed_Data/kandidat_permukiman.geojson  (EPSG:4326, buka di QGIS)
   01_Data/Processed_Data/kandidat_permukiman.csv      (daftar prioritas)

Jalankan dari root repo:
    .\\.venv\\\\Scripts\\\\python.exe scripts/01b_kandidat_permukiman.py
    .\\.venv\\\\Scripts\\\\python.exe scripts/01b_kandidat_permukiman.py --refresh
"""

from __future__ import annotations

import argparse
import math
import sys
import time

import geopandas as gpd
import pandas as pd
import osmnx as ox
from shapely import union_all
from shapely.geometry import box
from shapely.strtree import STRtree

import config

ox.settings.use_cache = True
ox.settings.cache_folder = str(config.CACHE_DIR)
ox.settings.log_console = False
ox.settings.requests_timeout = 180

# ---------------------------------------------------------------------------
# Ambang (bisa diubah; jelaskan angkanya saat sidang)
# ---------------------------------------------------------------------------
UKURAN_SEL_M = 100.0            # grid analisis kepadatan bangunan
MIN_BANGUNAN_PER_SEL = 10       # sel dengan < 10 bangunan bukan kandidat (jarang)
MAKS_TERTUTUP_SEL = 0.20        # sel yang >= 20% luasnya sudah terpetakan dilewati
BUFFER_GABUNG_M = 20.0          # sel bertetangga (< 40 m) digabung
MIN_BANGUNAN_KANDIDAT = 25      # satu unit kerja harus memuat >= 25 bangunan
MIN_LUAS_KANDIDAT_M2 = 3000.0   # minimal 0,3 hektar
MAKS_LUAS_KANDIDAT_M2 = 80_000  # maksimal 8 hektar per unit kerja
MAKS_LUAS_TAPAK_M2 = 500.0      # tapak > 500 m2 tidak dipakai menghitung kepadatan

# Bangunan yang jelas bukan bagian kawasan hunian. Perhatikan: ruko, toko,
# masjid, sekolah, rumah sakit TIDAK dibuang, karena di kampung kota semuanya
# menempel dan menjadi bagian permukiman.
TAG_BUKAN_HUNIAN = {
    "industrial", "warehouse", "factory", "manufacture", "hangar", "shed",
    "garage", "garages", "service", "utility", "storage_tank", "silo", "barn",
    "farm_auxiliary", "ruins", "construction", "transformer_tower",
    "water_tower", "power", "bridge",
}

# Area luas yang jelas bukan permukiman (dipotong dari poligon kandidat).
MASK_TAGS = {
    "landuse": [
        "farmland", "aquaculture", "forest", "meadow", "cemetery", "quarry",
        "landfill", "military", "industrial", "port",
    ],
    "natural": ["water", "wetland", "beach", "sand"],
    "leisure": ["stadium", "sports_centre", "golf_course"],
    "aeroway": True,
    "railway": ["rail"],
}

OK = "[OK]"
INFO = "[INFO]"
WARN = "[PERHATIAN]"


# ---------------------------------------------------------------------------
# Utilitas
# ---------------------------------------------------------------------------
def teks(nilai) -> str:
    if nilai is None:
        return ""
    if isinstance(nilai, float) and math.isnan(nilai):
        return ""
    if isinstance(nilai, (list, tuple, set)):
        return "; ".join(teks(v) for v in nilai if teks(v))
    hasil = str(nilai).strip()
    return "" if hasil.lower() in {"nan", "none", "<na>"} else hasil


def id_osm(gdf: gpd.GeoDataFrame) -> list[str]:
    """osmnx menyimpan ID di index (element_type, id), bukan kolom."""
    if isinstance(gdf.index, pd.MultiIndex):
        return [str(n) for n in gdf.index.get_level_values(-1)]
    return [str(n) for n in gdf.index]


def unduh_bangunan(area_4326, refresh: bool) -> gpd.GeoDataFrame:
    """Bangunan di wilayah studi -> titik centroid + luas tapak (EPSG:4326).

    Luas tapak disimpan karena dipakai menyaring gedung besar (bukan rumah).
    """
    path = config.RAW_OSM_BANGUNAN
    if path.exists() and not refresh:
        baca = gpd.read_file(path)
        if "luas_tapak_m2" in baca.columns:
            print(f"     {OK} pakai ulang {path.name} ({len(baca)} bangunan; --refresh untuk unduh ulang)")
            return baca

    print("     mengunduh bangunan (building=*) dari Overpass, bisa 1-5 menit ...")
    mulai = time.time()
    try:
        gdf = ox.features_from_polygon(area_4326, {"building": True})
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(f"{WARN} unduhan bangunan gagal: {exc}") from exc
    if len(gdf) == 0:
        raise SystemExit(f"{WARN} tidak ada bangunan ditemukan.")

    poligon = gdf.geometry.to_crs(config.CRS_METRIC)
    hasil = gpd.GeoDataFrame(
        {
            "osm_id": id_osm(gdf),
            "bangunan": [teks(v) for v in gdf.get("building", [""] * len(gdf))],
            "luas_tapak_m2": poligon.area.round(1).to_numpy(),
            "geometry": list(poligon.centroid.to_crs(config.CRS_WEB)),
        },
        geometry="geometry",
        crs=config.CRS_WEB,
    ).reset_index(drop=True)
    hasil.to_file(path, driver="GeoJSON")
    print(f"     {OK} {path.name}: {len(hasil)} bangunan ({time.time() - mulai:.0f} detik)")
    return gpd.read_file(path)


def unduh_mask(area_4326, refresh: bool) -> gpd.GeoDataFrame:
    """Poligon area bukan permukiman (tambak, sawah, industri, air, dst.)."""
    path = config.RAW_OSM_MASK
    if path.exists() and not refresh:
        print(f"     {OK} pakai ulang {path.name} (--refresh untuk unduh ulang)")
        return gpd.read_file(path)

    print("     mengunduh mask non-permukiman dari Overpass ...")
    try:
        gdf = ox.features_from_polygon(area_4326, MASK_TAGS)
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(f"{WARN} unduhan mask gagal: {exc}") from exc
    poligon = gdf[gdf.geom_type.isin(["Polygon", "MultiPolygon"])]
    hasil = gpd.GeoDataFrame(
        {"osm_id": id_osm(poligon), "geometry": list(poligon.geometry)},
        geometry="geometry",
        crs=config.CRS_WEB,
    ).reset_index(drop=True)
    hasil.to_file(path, driver="GeoJSON")
    print(f"     {OK} {path.name}: {len(hasil)} poligon")
    return gpd.read_file(path)


def cakupan_per_kelurahan(permukaan, kelurahan: gpd.GeoDataFrame) -> pd.Series:
    """Persen luas tiap kelurahan yang tertutup poligon permukiman."""
    if permukaan is None or permukaan.is_empty:
        return pd.Series(0.0, index=kelurahan["kelurahan"])
    return pd.Series(
        [
            100 * k.geometry.intersection(permukaan).area / k.geometry.area if k.geometry.area else 0.0
            for _, k in kelurahan.iterrows()
        ],
        index=kelurahan["kelurahan"],
    ).round(1)


def pecah_unit(geom, maks_luas: float) -> list:
    """Pecah poligon besar dengan grid 300 m supaya tiap unit mudah ditelusuri."""
    if geom.area <= maks_luas:
        return [geom]
    potongan = []
    bx0, by0, bx1, by1 = geom.bounds
    x = bx0
    while x < bx1:
        y = by0
        while y < by1:
            bagian = geom.intersection(box(x, y, x + 300, y + 300))
            if not bagian.is_empty and bagian.geom_type in ("Polygon", "MultiPolygon"):
                potongan.append(bagian)
            y += 300
        x += 300
    return potongan


# ---------------------------------------------------------------------------
# Program utama
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="Cari kandidat area digitasi permukiman")
    parser.add_argument("--refresh", action="store_true", help="unduh ulang bangunan & mask")
    argumen = parser.parse_args()

    for folder in (config.DATA_RAW, config.DATA_PROCESSED, config.CACHE_DIR):
        folder.mkdir(parents=True, exist_ok=True)

    print("=== SPEC-01b: KANDIDAT AREA PERMUKIMAN YANG BELUM TERPETAKAN ===")
    if not config.LAYERS_GPKG.exists():
        raise SystemExit(f"{WARN} {config.LAYERS_GPKG} belum ada. Jalankan SPEC-01 dulu.")

    print("\n[1] Membaca layer dasar ...")
    permukiman = gpd.read_file(config.LAYERS_GPKG, layer="permukiman").to_crs(config.CRS_METRIC)
    kampus = gpd.read_file(config.LAYERS_GPKG, layer="kampus").to_crs(config.CRS_METRIC)
    kelurahan = gpd.read_file(config.LAYERS_GPKG, layer="kelurahan").to_crs(config.CRS_METRIC)
    area_studi = union_all(kelurahan.geometry)
    area_4326 = gpd.GeoSeries([area_studi], crs=config.CRS_METRIC).to_crs(config.CRS_WEB).iloc[0]

    # Hasil digitasi manual ikut dianggap "sudah terpetakan", supaya area yang
    # sudah kamu kerjakan tidak muncul lagi sebagai kandidat.
    try:
        digitasi = gpd.read_file(config.LAYERS_GPKG, layer="permukiman_digitasi").to_crs(config.CRS_METRIC)
        digitasi["geometry"] = digitasi.geometry.make_valid()
        terpetakan = union_all(list(permukiman.geometry) + list(digitasi.geometry))
        print(f"     {OK} permukiman {len(permukiman)} (OSM) + {len(digitasi)} (digitasi), "
              f"kampus {len(kampus)}, kelurahan {len(kelurahan)}")
    except Exception:
        digitasi = None
        terpetakan = union_all(permukiman.geometry)
        print(f"     {OK} permukiman {len(permukiman)} poligon (belum ada 'permukiman_digitasi'), "
              f"kampus {len(kampus)}, kelurahan {len(kelurahan)}")

    print("\n[2] Menyiapkan data bangunan ...")
    bangunan = unduh_bangunan(area_4326, argumen.refresh).to_crs(config.CRS_METRIC)
    jumlah_awal = len(bangunan)

    # (a) buang bangunan di dalam kampus (gedung kuliah/lab bukan permukiman)
    if len(kampus):
        pohon_kampus = STRtree(list(kampus.geometry))
        bangunan = bangunan[
            [len(pohon_kampus.query(t, predicate="intersects")) == 0 for t in bangunan.geometry]
        ]
    setelah_kampus = len(bangunan)

    # (b) buang bangunan bertipe jelas bukan kawasan hunian
    tag = bangunan["bangunan"].astype(str).str.lower().str.strip()
    bangunan = bangunan[~tag.isin(TAG_BUKAN_HUNIAN)]
    setelah_tag = len(bangunan)

    # (c) gedung sangat besar tidak dipakai menghitung kepadatan (tapi areanya
    #     tidak dilubangi dari poligon kandidat)
    bangunan = bangunan[
        (bangunan["luas_tapak_m2"] > 5) & (bangunan["luas_tapak_m2"] <= MAKS_LUAS_TAPAK_M2)
    ].reset_index(drop=True)
    print(
        f"     {OK} {len(bangunan)} bangunan dipakai "
        f"(dibuang: {jumlah_awal - setelah_kampus} di kampus, "
        f"{setelah_kampus - setelah_tag} non-hunian, "
        f"{setelah_tag - len(bangunan)} gedung > {MAKS_LUAS_TAPAK_M2:.0f} m2)"
    )
    if len(bangunan) < 100:
        raise SystemExit(f"{WARN} bangunan terlalu sedikit ({len(bangunan)}); periksa data.")

    print("\n[3] Menghitung kepadatan per sel ...")
    minx, miny, maxx, maxy = area_studi.bounds
    kolom_sel = ((bangunan.geometry.x - minx) // UKURAN_SEL_M).astype(int)
    baris_sel = ((bangunan.geometry.y - miny) // UKURAN_SEL_M).astype(int)
    tabel_sel = (
        pd.DataFrame({"kolom": kolom_sel, "baris": baris_sel})
        .value_counts()
        .rename("jumlah_bangunan")
        .reset_index()
    )
    tabel_sel = tabel_sel[tabel_sel["jumlah_bangunan"] >= MIN_BANGUNAN_PER_SEL]
    print(f"     {OK} {len(tabel_sel)} sel dengan >= {MIN_BANGUNAN_PER_SEL} bangunan")

    sel_kandidat, jumlah_terbuang = [], 0
    for _, sel in tabel_sel.iterrows():
        kotak = box(
            minx + sel["kolom"] * UKURAN_SEL_M,
            miny + sel["baris"] * UKURAN_SEL_M,
            minx + (sel["kolom"] + 1) * UKURAN_SEL_M,
            miny + (sel["baris"] + 1) * UKURAN_SEL_M,
        )
        tertutup = kotak.intersection(terpetakan).area / kotak.area
        if tertutup < MAKS_TERTUTUP_SEL:
            sel_kandidat.append(kotak)
        else:
            jumlah_terbuang += 1
    print(f"     {OK} {len(sel_kandidat)} sel kandidat (dilewati {jumlah_terbuang} sel yang sudah terpetakan)")

    if not sel_kandidat:
        print(f"     {WARN} tidak ada sel kandidat. Kemungkinan cakupan permukiman sudah baik.")
        return 0

    print("\n[4] Memotong area yang bukan permukiman ...")
    mask = unduh_mask(area_4326, argumen.refresh).to_crs(config.CRS_METRIC)
    luas_mask = union_all(mask.geometry) if len(mask) else None
    gabungan = union_all([k.buffer(BUFFER_GABUNG_M) for k in sel_kandidat])
    if len(kampus):
        gabungan = gabungan.difference(union_all(kampus.geometry))
    if luas_mask is not None:
        gabungan = gabungan.difference(luas_mask)
    gabungan = gabungan.difference(terpetakan)
    gabungan = gabungan.intersection(area_studi)
    unit = gpd.GeoDataFrame(geometry=[gabungan], crs=config.CRS_METRIC).explode(index_parts=False)
    unit = unit[unit.geom_type.isin(["Polygon", "MultiPolygon"])]
    print(f"     {OK} mask non-permukiman: {len(mask)} poligon; "
          f"{len(unit)} bagian setelah dipotong kampus/mask/permukiman")

    print("\n[5] Menggabungkan sel bertetangga menjadi unit kerja ...")
    potongan = []
    for geom in unit.geometry:
        potongan.extend(pecah_unit(geom, MAKS_LUAS_KANDIDAT_M2))
    print(f"     {OK} {len(potongan)} unit kerja (maks {MAKS_LUAS_KANDIDAT_M2/10000:.0f} ha)")

    pohon_bangunan = STRtree(list(bangunan.geometry))
    baris = []
    for geom in potongan:
        n_bangunan = len(pohon_bangunan.query(geom, predicate="intersects"))
        if n_bangunan >= MIN_BANGUNAN_KANDIDAT:
            baris.append({"geometry": geom, "jumlah_bangunan": n_bangunan, "luas_m2": round(geom.area, 1)})
    if not baris:
        print(f"     {WARN} semua unit di bawah ambang minimum.")
        return 0

    kandidat = gpd.GeoDataFrame(baris, geometry="geometry", crs=config.CRS_METRIC)
    kandidat = kandidat.sort_values(["jumlah_bangunan", "luas_m2"], ascending=False).reset_index(drop=True)
    kandidat["kandidat_id"] = range(1, len(kandidat) + 1)

    print("\n[6] Melengkapi atribut dan menyimpan ...")
    kandidat["persen_sudah_terpetakan"] = (
        100 * kandidat.geometry.intersection(terpetakan).area / kandidat.geometry.area
    ).round(1)
    nama_kelurahan = []
    for geom in kandidat.geometry:
        luas_irisan = [(k["kelurahan"], geom.intersection(k.geometry).area) for _, k in kelurahan.iterrows()]
        terbesar = max(luas_irisan, key=lambda pasangan: pasangan[1])
        nama_kelurahan.append(terbesar[0] if terbesar[1] > 0 else "di luar kelurahan")
    kandidat["kelurahan"] = nama_kelurahan
    kandidat["luas_ha"] = (kandidat["luas_m2"] / 10000).round(2)

    keluaran = kandidat[["kandidat_id", "kelurahan", "jumlah_bangunan", "luas_m2", "luas_ha",
                         "persen_sudah_terpetakan", "geometry"]]
    keluaran.to_crs(config.CRS_WEB).to_file(config.KANDIDAT_PERMUKIMAN_GEOJSON, driver="GeoJSON")
    keluaran.drop(columns="geometry").to_csv(config.KANDIDAT_PERMUKIMAN_CSV, index=False, encoding="utf-8")
    print(f"     {OK} {config.KANDIDAT_PERMUKIMAN_GEOJSON.name}: {len(keluaran)} unit kerja (EPSG:4326)")
    print(f"     {OK} {config.KANDIDAT_PERMUKIMAN_CSV.name}: daftar prioritas")

    print("\n[7] Pemeriksaan: kandidat tidak boleh menimpa area lain ...")
    u_kandidat = union_all(list(keluaran.geometry))
    for label, lain in (("kampus", union_all(kampus.geometry) if len(kampus) else None),
                        ("permukiman terpetakan", terpetakan)):
        if lain is None:
            continue
        tumpang = u_kandidat.intersection(lain).area / 1e4
        tanda = OK if tumpang < 0.5 else WARN
        print(f"     {tanda} irisan dengan {label}: {tumpang:.1f} ha")

    print("\n[8] Cakupan permukiman sebelum vs sesudah digitasi ...")
    sebelum = cakupan_per_kelurahan(union_all(permukiman.geometry), kelurahan)
    luas_total = kelurahan.geometry.area.sum()
    persen_sebelum = round(100 * union_all(permukiman.geometry).area / luas_total, 1)
    print(f"     cakupan OSM sekarang: {persen_sebelum}%")
    if digitasi is not None:
        sesudah = cakupan_per_kelurahan(terpetakan, kelurahan)
        persen_sesudah = round(100 * terpetakan.area / luas_total, 1)
        print(f"     cakupan setelah + permukiman_digitasi ({len(digitasi)} poligon): {persen_sesudah}%")
        perubahan = (sesudah - sebelum).sort_values(ascending=False)
        print("     kenaikan cakupan per kelurahan (3 teratas):")
        for nama, delta in perubahan.head(3).items():
            print(f"       {nama}: +{delta:.1f} poin (menjadi {sesudah[nama]:.1f}%)")
    else:
        print(f"     {INFO} layer 'permukiman_digitasi' belum ada -> belum ada digitasi untuk dihitung.")

    print("\n=== RINGKASAN ===")
    print(f"Bangunan dipakai        : {len(bangunan)}")
    print(f"Sel kandidat            : {len(sel_kandidat)} (grid {UKURAN_SEL_M:.0f} m)")
    print(f"Unit kerja digitasi     : {len(keluaran)} poligon, total {keluaran['luas_ha'].sum():,.2f} ha")
    print(f"Cakupan permukiman OSM  : {persen_sebelum}% dari luas kelurahan")
    print("\n10 unit kerja prioritas (bangunan terbanyak):")
    print(keluaran.head(10)[["kandidat_id", "kelurahan", "jumlah_bangunan", "luas_ha",
                             "persen_sudah_terpetakan"]].to_string(index=False))
    print(f"\n{OK} Buka {config.KANDIDAT_PERMUKIMAN_GEOJSON.name} di QGIS di atas citra satelit,")
    print("     lalu digitasi batas permukiman sebenarnya ke layer 'permukiman_digitasi'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
