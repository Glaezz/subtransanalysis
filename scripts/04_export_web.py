"""
Skrip 04 - Ekspor data untuk peta web (SPEC-04).

Semua layer disimpan sebagai GeoJSON di 05_WebGIS/source_code/data/:
- EPSG:4326 (derajat) karena Leaflet memakai WGS 84.
- Koordinat dibulatkan 6 desimal (sekitar 0,1 m) lewat shapely.set_precision.
- Geometri poligon disederhanakan supaya tiap file < 2 MB.
- Hanya kolom yang dipakai popup yang diekspor.

Angka ringkasan untuk panel info diambil dari
04_Hasil_Analisis/Analisis_Lainnya/stat_ringkasan.csv lalu disimpan sebagai
ringkasan.json. Jadi angka di peta tidak pernah diketik manual.

Jalankan dari root repo:
    .\\.venv\\Scripts\\python.exe scripts/04_export_web.py
"""

from __future__ import annotations

import json
import sys
import time

import geopandas as gpd
import pandas as pd
import shapely

import config

OK = "[OK]"
INFO = "[INFO]"
WARN = "[PERHATIAN]"

DATA_WEB = config.WEBGIS_SOURCE / "data"
BATAS_MB = 2.0  # batas ukuran tiap file GeoJSON (TC-6)


# ---------------------------------------------------------------------------
# Membaca input
# ---------------------------------------------------------------------------
def baca(nama: str, dari: str = "layers") -> gpd.GeoDataFrame:
    path = config.LAYERS_GPKG if dari == "layers" else config.ANALYSIS_GPKG
    gdf = gpd.read_file(path, layer=nama)
    assert gdf.crs is not None and gdf.crs.to_epsg() == config.CRS_METRIC, \
        f"layer {nama} bukan EPSG:{config.CRS_METRIC}"
    return gdf


def luas_ha(geom) -> float:
    return round(geom.area / 1e4, 2)


# ---------------------------------------------------------------------------
# Ekspor satu layer
# ---------------------------------------------------------------------------
def ekspor(gdf: gpd.GeoDataFrame, nama: str, kolom: list, toleransi: float = 0.0001) -> dict:
    """Tulis satu GeoJSON, sederhanakan bertahap sampai ukurannya < 2 MB.

    toleransi dalam derajat: 0,0001 derajat ~ 11 m. Untuk peta kota, detail
    sebesar itu sudah cukup; yang penting bentuk area tetap dikenali.
    """
    gdf = gdf.copy()
    gdf["geometry"] = gdf.geometry.make_valid()
    gdf = gdf.to_crs(config.CRS_WEB)
    path = DATA_WEB / f"{nama}.geojson"

    ukuran = None
    for tol in (toleransi, toleransi * 2, toleransi * 5, toleransi * 10):
        sementara = gdf.copy()
        if sementara.geom_type.isin(["Polygon", "MultiPolygon"]).any():
            sementara["geometry"] = sementara.geometry.simplify(tol, preserve_topology=True)
        # Bulatkan koordinat ke 6 desimal (~0,1 m).
        sementara["geometry"] = shapely.set_precision(sementara.geometry, 1e-6)
        hasil = sementara[kolom + ["geometry"]]
        hasil.to_file(path, driver="GeoJSON", engine="pyogrio")
        ukuran = path.stat().st_size / 1e6
        if ukuran < BATAS_MB:
            break
    status = OK if ukuran < BATAS_MB else WARN
    print(f"     {status} {nama}.geojson: {len(hasil)} fitur, {ukuran:.2f} MB")
    return {"nama": nama, "fitur": len(hasil), "mb": round(ukuran, 2), "lulus": ukuran < BATAS_MB}


# ---------------------------------------------------------------------------
# Menyiapkan tiap layer
# ---------------------------------------------------------------------------
def siapkan_halte() -> gpd.GeoDataFrame:
    halte = baca("halte")
    kelurahan = baca("kelurahan")[["kelurahan", "geometry"]]
    gabung = gpd.sjoin(halte, kelurahan, how="left", predicate="within")
    gabung = gabung[~gabung.index.duplicated(keep="first")]  # satu titik bisa kena 2 poligon
    gabung["nama"] = gabung["name"].fillna("Tanpa nama")
    gabung["operator"] = gabung["operator"].fillna("")
    gabung["kelurahan"] = gabung["kelurahan"].fillna("Di luar wilayah studi")
    return gabung


def siapkan_kampus() -> gpd.GeoDataFrame:
    kampus = baca("kampus_status", dari="analysis")
    # Isi nama kelurahan lewat titik wakil kampus (sama seperti skrip 02).
    titik = kampus.copy()
    titik["geometry"] = titik.geometry.representative_point()
    kelurahan = baca("kelurahan")[["kelurahan", "geometry"]]
    gabung = gpd.sjoin(titik, kelurahan, how="left", predicate="within")
    gabung = gabung[~gabung.index.duplicated(keep="first")]
    kampus["kelurahan"] = gabung["kelurahan"].fillna("Di luar wilayah studi").values
    # Status asli berupa kode; tambahkan label bahasa Indonesia untuk popup.
    label = {
        "terlayani_400": "Terlayani ≤ 400 m",
        "terlayani_800": "Terlayani 400–800 m",
        "blindspot": "Blindspot > 800 m",
    }
    kampus["status_label"] = kampus["status"].map(label).fillna(kampus["status"])
    return kampus


def siapkan_halaman() -> gpd.GeoDataFrame:
    """Permukiman OSM + digitasi, digabung per sumber agar tidak dobel."""
    osm = baca("permukiman")
    osm["sumber"] = "OpenStreetMap"
    dig = baca("permukiman_digitasi")
    dig["sumber"] = "Digitasi manual"
    gabung = pd.concat([osm[["sumber", "geometry"]], dig[["sumber", "geometry"]]],
                       ignore_index=True)
    gabung = gpd.GeoDataFrame(gabung, geometry="geometry", crs=config.CRS_METRIC)
    gabung["geometry"] = gabung.geometry.make_valid()
    hasil = gabung.dissolve(by="sumber", as_index=False)
    hasil["luas_ha"] = hasil.geometry.apply(luas_ha)
    return hasil


# ---------------------------------------------------------------------------
# Ringkasan JSON untuk panel info (sumber: stat_ringkasan.csv)
# ---------------------------------------------------------------------------
def tulis_ringkasan() -> dict:
    csv = config.ANALYSIS_LAINNYA / "stat_ringkasan.csv"
    df = pd.read_csv(csv)
    baris = []
    for _, r in df.iterrows():
        baris.append({
            "analisis": str(r["analisis"]),
            "ambang_m": int(r["ambang_m"]),
            "luas_ha": float(r["luas_ha"]),
            "persen_permukiman": None if pd.isna(r["persen_permukiman"]) else float(r["persen_permukiman"]),
        })

    # Luas permukiman total = terlayani garis + blindspot garis (angka dari CSV).
    def cari(analisis, ambang):
        for b in baris:
            if b["analisis"] == analisis and b["ambang_m"] == ambang:
                return b
        raise KeyError(f"{analisis} {ambang} tidak ada di CSV")

    luas_permukiman = round(
        cari("terlayani_garis", 400)["luas_ha"] + cari("blindspot_garis", 400)["luas_ha"], 2
    )
    isi = {
        "sumber": "04_Hasil_Analisis/Analisis_Lainnya/stat_ringkasan.csv",
        "catatan": "Semua angka di panel info disalin dari file ini oleh skrip 04.",
        "luas_permukiman_ha": luas_permukiman,
        "baris": baris,
    }
    path = DATA_WEB / "ringkasan.json"
    path.write_text(json.dumps(isi, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"     {OK} ringkasan.json: {len(baris)} baris dari stat_ringkasan.csv")
    return isi


# ---------------------------------------------------------------------------
# Program utama
# ---------------------------------------------------------------------------
def main() -> int:
    mulai = time.time()
    DATA_WEB.mkdir(parents=True, exist_ok=True)
    print("=== SPEC-04: EKSPOR DATA WEB (GEOJSON + RINGKASAN) ===")

    print("\n[1] Menyiapkan data ...")
    halte = siapkan_halte()
    kampus = siapkan_kampus()
    permukiman = siapkan_halaman()
    print(f"     {OK} halte {len(halte)}, kampus {len(kampus)}, "
          f"permukiman {len(permukiman)} kelompok (OSM + digitasi)")

    print("\n[2] Menulis GeoJSON ...")
    hasil = []
    hasil.append(ekspor(halte, "halte",
                        ["nama", "operator", "kelurahan", "dalam_wilayah"]))
    hasil.append(ekspor(kampus, "kampus",
                        ["nama", "kelurahan", "jarak_garis_m", "jarak_jalan_m",
                         "status", "status_label"]))
    hasil.append(ekspor(permukiman, "permukiman", ["sumber", "luas_ha"], toleransi=0.0002))

    batas = baca("kelurahan").copy()
    batas["luas_ha"] = batas.geometry.apply(luas_ha)
    hasil.append(ekspor(batas, "kelurahan", ["kelurahan", "luas_ha"], toleransi=0.00005))

    for ambang in config.THRESHOLDS_M:
        buf = baca(f"buffer_{ambang}", dari="analysis").copy()
        buf["luas_ha"] = buf.geometry.apply(luas_ha)
        hasil.append(ekspor(buf, f"buffer_{ambang}", ["ambang_m", "luas_ha"], toleransi=0.0002))

    area = baca("service_area_800", dari="analysis").copy()
    area["luas_ha"] = area.geometry.apply(luas_ha)
    hasil.append(ekspor(area, "service_area_800", ["ambang_m", "luas_ha"], toleransi=0.0002))

    blind = baca("blindspot_jalan_800", dari="analysis").copy()
    # Hitung dari geometri, bukan dari kolom luas_m2 (kolom itu bisa berasal
    # dari versi skrip lama; geometri selalu yang benar).
    blind["luas_ha"] = blind.geometry.apply(luas_ha)
    hasil.append(ekspor(blind, "blindspot_jalan_800", ["luas_ha"], toleransi=0.0001))

    print("\n[3] Menulis ringkasan.json untuk panel info ...")
    tulis_ringkasan()

    # -----------------------------------------------------------------------
    # Pemeriksaan TC
    # -----------------------------------------------------------------------
    print("\n[4] Pemeriksaan kriteria penerimaan ...")
    tc = []

    # TC-6: semua file < 2 MB
    tc6 = all(h["lulus"] for h in hasil)
    tc.append({"kode": "TC-6", "status": "LULUS" if tc6 else "BELUM LULUS",
               "keterangan": f"{len(hasil)} file, terbesar {max(h['mb'] for h in hasil):.2f} MB (< 2 MB)"})

    # TC-8: angka ringkasan.json harus sama dengan stat_ringkasan.csv
    csv = pd.read_csv(config.ANALYSIS_LAINNYA / "stat_ringkasan.csv")
    ringkasan = json.loads((DATA_WEB / "ringkasan.json").read_text(encoding="utf-8"))
    cocok = len(csv) == len(ringkasan["baris"]) and all(
        abs(float(a["luas_ha"]) - float(b["luas_ha"])) < 0.001
        and a["analisis"] == b["analisis"] and int(a["ambang_m"]) == b["ambang_m"]
        for a, b in zip(csv.to_dict("records"), ringkasan["baris"])
    )
    tc.append({"kode": "TC-8", "status": "LULUS" if cocok else "BELUM LULUS",
               "keterangan": f"{len(csv)} baris CSV = {len(ringkasan['baris'])} baris JSON, nilai sama"})

    print(pd.DataFrame(tc).to_string(index=False))
    print(f"\nSelesai dalam {time.time() - mulai:.1f} detik.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
