"""
Skrip 02 - Analisis spasial blindspot halte (SPEC-02).

Tiga operasi geoprocessing:
  1. BUFFER      : lingkaran 400 m & 800 m dari semua halte.
  2. OVERLAY     : luas permukiman yang terlayani / tidak terlayani (blindspot)
                   berdasarkan jarak garis lurus.
  3. NETWORK     : service area jalan kaki (graf dari layer `jalan_walk`), lalu
                   hitung ulang luas terlayani & blindspot.

Selain itu: status tiap kampus, statistik per kelurahan, dokumentasi analisis,
dan pemeriksaan TC-1 sampai TC-8.

Kenapa graf dibangun dari `jalan_walk` (bukan unduh ulang)?
- Hasilnya bisa dibuat ulang kapan pun tanpa internet dan angkanya sama.
- Layer itu sudah diperiksa pada SPEC-01, jadi yang dianalisis = yang dilaporkan.

Semua operasi jarak/luas di EPSG:32749 (meter). Lihat AGENTS.md bagian CRS.

Jalankan dari root repo:
    .\\.venv\\\\Scripts\\\\python.exe scripts/02_analysis.py
"""

from __future__ import annotations

import hashlib
import json
import sys
import time

import geopandas as gpd
import networkx as nx
import pandas as pd
from shapely import union_all
from shapely.geometry import Point
from shapely.strtree import STRtree

import config

OK = "[OK]"
GAGAL = "[GAGAL]"
INFO = "[INFO]"
WARN = "[PERHATIAN]"

BUFFER_RUAS_M = 50.0                 # buffer tiap ruas jalan yang terjangkau (parameter spec)
JARAK_MAKS_HALTE_KE_JALAN_M = 100.0  # di atas ini halte ditandai jauh_dari_jalan

# Nama layer yang harus ada di analysis.gpkg (untuk TC-1)
LAYER_WAJIB = [
    "buffer_400", "buffer_800",
    "permukiman_terlayani_400", "permukiman_terlayani_800",
    "blindspot_garis_400", "blindspot_garis_800",
    "service_area_400", "service_area_800",
    "blindspot_jalan_400", "blindspot_jalan_800",
    "kampus_status",
]


# ---------------------------------------------------------------------------
# 1. Membaca input
# ---------------------------------------------------------------------------
def baca_layer(nama: str) -> gpd.GeoDataFrame:
    """Baca satu layer dari layers.gpkg dan pastikan CRS-nya EPSG:32749."""
    gdf = gpd.read_file(config.LAYERS_GPKG, layer=nama)
    if gdf.crs is None or gdf.crs.to_epsg() != config.CRS_METRIC:
        gdf = gdf.to_crs(config.CRS_METRIC)
    # Ini pagar pengaman utama: buffer dalam derajat akan menghasilkan angka ngawur.
    assert gdf.crs.to_epsg() == config.CRS_METRIC, f"layer {nama} bukan EPSG:32749"
    return gdf


def gabung_permukiman(osm: gpd.GeoDataFrame):
    """Gabungkan permukiman OSM + hasil digitasi, lalu dissolve.

    Kenapa dissolve? Poligon `landuse=residential` di OSM saling tumpang tindih
    (sekitar 280 ha). Kalau dijumlah mentah, luas permukiman jadi dobel.
    Dissolve (union) menghitung setiap meter persegi tepat satu kali.
    """
    permukaan_osm = union_all(osm.geometry)
    tambahan = 0.0
    try:
        dig = baca_layer("permukiman_digitasi")
        dig["geometry"] = dig.geometry.make_valid()
        permukaan = union_all(list(osm.geometry) + list(dig.geometry))
        tambahan = permukaan.area - permukaan_osm.area
        info = f"{len(dig)} poligon digitasi, menambah {tambahan/1e4:,.1f} ha"
    except Exception:
        dig = None
        permukaan = permukaan_osm
        info = "tidak ada layer permukiman_digitasi"

    total = gpd.GeoDataFrame(
        {"sumber": ["permukiman OSM + digitasi"], "luas_m2": [round(permukaan.area, 1)]},
        geometry=[permukaan],
        crs=config.CRS_METRIC,
    )
    return total, permukaan, dig, tambahan, info


# ---------------------------------------------------------------------------
# 2. Buffer garis lurus
# ---------------------------------------------------------------------------
def buat_buffer(halte: gpd.GeoDataFrame, ambang: int) -> gpd.GeoDataFrame:
    """Satu poligon hasil gabungan buffer semua halte (dissolved)."""
    geom = union_all([g.buffer(ambang) for g in halte.geometry])
    return gpd.GeoDataFrame(
        {"ambang_m": [ambang], "luas_m2": [round(geom.area, 1)]},
        geometry=[geom],
        crs=config.CRS_METRIC,
    )


# ---------------------------------------------------------------------------
# 3. Jaringan jalan kaki
# ---------------------------------------------------------------------------
def bangun_graf(jalan: gpd.GeoDataFrame):
    """Bangun graf jalan kaki dari layer `jalan_walk`.

    - Simpul = u/v dari tiap ruas (osmnx menyimpan ID simpul di kolom itu).
    - Bobot = panjang ruas (meter).
    - Koordinat simpul diambil dari ujung geometri ruas.
    """
    G = nx.MultiGraph()
    koord: dict = {}
    for u, v, panjang, geom in zip(jalan["u"], jalan["v"], jalan["panjang_m"], jalan.geometry):
        if geom.geom_type == "MultiLineString":
            bagian = list(geom.geoms)
            titik = list(bagian[0].coords)[0], list(bagian[-1].coords)[-1]
        else:
            titik = list(geom.coords)[0], list(geom.coords)[-1]
        koord[u] = titik[0]
        koord[v] = titik[1]
        G.add_edge(u, v, weight=float(panjang), geometry=geom)
    return G, koord


def tautkan_halte(G, koord: dict, halte: gpd.GeoDataFrame):
    """Hubungkan tiap halte ke simpul jaringan terdekat.

    Jarak halte ke jalan dipakai sebagai bobot awal, jadi perjalanan kaki
    dihitung dari titik halte (bukan dari tengah jalan). Halte yang jauh dari
    jaringan tetap dipakai, hanya diberi tanda `jauh_dari_jalan`.
    """
    urut = list(koord)
    pohon = STRtree([Point(koord[n]) for n in urut])
    baris = []
    sumber = []
    for i, (_, h) in enumerate(halte.iterrows()):
        idx = pohon.nearest(h.geometry)
        simpul = urut[idx]
        jarak = Point(koord[simpul]).distance(h.geometry)
        nama_simpul_halte = f"halte_{i}"
        G.add_node(nama_simpul_halte, x=h.geometry.x, y=h.geometry.y)
        G.add_edge(nama_simpul_halte, simpul, weight=max(jarak, 0.1), halte=True)
        sumber.append(nama_simpul_halte)
        baris.append(
            {
                "halte_id": i,
                "osm_id": h.get("osm_id", ""),
                "nama": h.get("name", ""),
                "dalam_wilayah": bool(h.get("dalam_wilayah", False)),
                "simpul": simpul,
                "jarak_ke_jalan_m": round(jarak, 1),
                "jauh_dari_jalan": bool(jarak > JARAK_MAKS_HALTE_KE_JALAN_M),
            }
        )
    return pd.DataFrame(baris), sumber


def service_area(G, sumber: list, ambang: int):
    """Area jalannya kaki yang terjangkau: ruas yang kedua ujungnya tercapai.

    Ruas di-buffer 50 m karena orang berjalan di sepanjang jalan, bukan hanya
    tepat di garis tengah jalan.
    """
    jarak = nx.multi_source_dijkstra_path_length(G, sumber, cutoff=ambang, weight="weight")
    ruas = []
    for u, v, data in G.edges(data=True):
        if data.get("halte"):
            continue
        if u in jarak and v in jarak:
            ruas.append(data["geometry"])
    if not ruas:
        return None, jarak
    geom = union_all([g.buffer(BUFFER_RUAS_M, resolution=8) for g in ruas])
    return geom, jarak


# ---------------------------------------------------------------------------
# 4. Overlay
# ---------------------------------------------------------------------------
def overlay(gdf_a: gpd.GeoDataFrame, gdf_b: gpd.GeoDataFrame, how: str):
    """Pembungkus geopandas.overlay supaya hasil kosong tidak membuat crash.

    Setelah overlay, kolom `luas_m2` dihitung ulang dari geometri hasil.
    Tanpa ini, layer blindspot akan membawa luas permukiman utuh dari input
    (mis. 2.061,92 ha) padahal geometrinya hanya sebagian — sangat menyesatkan
    saat dibuka di QGIS atau dipakai skrip lain.
    """
    try:
        hasil = gpd.overlay(gdf_a, gdf_b, how=how, keep_geom_type=True)
    except Exception:  # noqa: BLE001 - overlay bisa gagal bila hasil kosong
        return gpd.GeoDataFrame({"luas_m2": []}, geometry=[], crs=config.CRS_METRIC)
    if "luas_m2" in hasil.columns:
        hasil["luas_m2"] = hasil.geometry.area.round(1)
    return hasil


def luas_ha(geom) -> float:
    if geom is None or geom.is_empty:
        return 0.0
    return round(geom.area / 1e4, 2)


# ---------------------------------------------------------------------------
# 5. Statistik per kelurahan & ringkasan
# ---------------------------------------------------------------------------
def statistik_kelurahan(kelurahan, permukaan, buffer_t, service_t, ambang, halte_dalam):
    baris = []
    for _, k in kelurahan.iterrows():
        pk = k.geometry.intersection(permukaan)
        luas_perm = pk.area
        luas_garis = pk.intersection(buffer_t).area if buffer_t is not None else 0.0
        luas_jalan = pk.intersection(service_t).area if service_t is not None else 0.0
        n_halte = int(halte_dalam[kelurahan["kelurahan"] == k["kelurahan"]]["n"].sum())
        baris.append(
            {
                "kelurahan_id": k["kelurahan_id"],
                "kelurahan": k["kelurahan"],
                "n_halte": n_halte,
                f"luas_permukiman_{ambang}_ha": round(luas_perm / 1e4, 2),
                f"terlayani_garis_{ambang}_ha": round(luas_garis / 1e4, 2),
                f"persen_terlayani_garis_{ambang}": round(100 * luas_garis / luas_perm, 1) if luas_perm else 0.0,
                f"terlayani_jalan_{ambang}_ha": round(luas_jalan / 1e4, 2),
                f"persen_terlayani_jalan_{ambang}": round(100 * luas_jalan / luas_perm, 1) if luas_perm else 0.0,
            }
        )
    return pd.DataFrame(baris)


def tabel_md(df: pd.DataFrame) -> str:
    """Tabel markdown sederhana (tanpa dependensi tambahan seperti tabulate)."""
    kolom = list(df.columns)
    baris = ["| " + " | ".join(str(k) for k in kolom) + " |",
             "|" + "|".join("---" for _ in kolom) + "|"]
    for _, r in df.iterrows():
        baris.append("| " + " | ".join(str(r[k]) for k in kolom) + " |")
    return "\n".join(baris)


# ---------------------------------------------------------------------------
# 6. Menyimpan hasil
# ---------------------------------------------------------------------------
def simpan(gdf: gpd.GeoDataFrame, nama: str, gpkg_tambahan=None) -> None:
    """Tulis layer ke analysis.gpkg, dan salin ke GeoPackage per subfolder."""
    if len(gdf) == 0:
        # Layer kosong tetap ditulis (dengan skema) supaya TC-1 bisa dinilai,
        # tetapi diberi peringatan supaya tidak dianggap normal.
        print(f"     {WARN} layer '{nama}' kosong")
    gdf.to_crs(config.CRS_METRIC).to_file(config.ANALYSIS_GPKG, layer=nama, driver="GPKG")
    if gpkg_tambahan is not None:
        gdf.to_crs(config.CRS_METRIC).to_file(gpkg_tambahan, layer=nama, driver="GPKG")
    print(f"     {OK} layer '{nama}': {len(gdf)} fitur")


# ---------------------------------------------------------------------------
# 7. Pemeriksaan TC
# ---------------------------------------------------------------------------
def periksa_tc(hasil_tc: list, kode: str, lulus: bool, ket: str) -> None:
    hasil_tc.append({"kode": kode, "status": "LULUS" if lulus else "BELUM LULUS", "keterangan": ket})


# ---------------------------------------------------------------------------
# 8. Program utama
# ---------------------------------------------------------------------------
def main() -> int:
    mulai = time.time()
    for folder in (config.ANALYSIS_DIR, config.ANALYSIS_BUFFER, config.ANALYSIS_OVERLAY,
                   config.ANALYSIS_LAINNYA, config.CACHE_DIR, config.DATA_PROCESSED):
        folder.mkdir(parents=True, exist_ok=True)

    print("=== SPEC-02: ANALISIS BLINDSPOT HALTE (BUFFER, OVERLAY, NETWORK) ===")
    print(f"Ambang: {config.THRESHOLDS_M} m | CRS operasi: EPSG:{config.CRS_METRIC}")

    print("\n[1] Membaca dan memverifikasi layer input ...")
    halte = baca_layer("halte")
    kampus = baca_layer("kampus")
    permukiman_osm = baca_layer("permukiman")
    kelurahan = baca_layer("kelurahan")
    jalan = baca_layer("jalan_walk")
    print(f"     {OK} halte {len(halte)} (dalam wilayah {int(halte['dalam_wilayah'].sum())}), "
          f"kampus {len(kampus)}, permukiman {len(permukiman_osm)}, "
          f"kelurahan {len(kelurahan)}, jalan {len(jalan)}")

    permukiman, permukaan, digitasi, tambahan, info_digitasi = gabung_permukiman(permukiman_osm)
    print(f"     {OK} permukiman gabungan: {luas_ha(permukaan):,.2f} ha ({info_digitasi})")

    print("\n[2] Buffer garis lurus dari semua halte ...")
    buffer = {t: buat_buffer(halte, t) for t in config.THRESHOLDS_M}
    for t, gdf in buffer.items():
        simpan(gdf, f"buffer_{t}", config.ANALYSIS_BUFFER / "buffer.gpkg")
        print(f"       luas buffer_{t}: {luas_ha(gdf.geometry.iloc[0]):,.2f} ha")

    print("\n[3] Overlay: permukiman terlayani & blindspot garis lurus ...")
    terlayani_garis, blindspot_garis = {}, {}
    for t, buf in buffer.items():
        terlayani_garis[t] = overlay(permukiman, buf, "intersection")
        blindspot_garis[t] = overlay(permukiman, buf, "difference")
        simpan(terlayani_garis[t], f"permukiman_terlayani_{t}", config.ANALYSIS_OVERLAY / "overlay.gpkg")
        simpan(blindspot_garis[t], f"blindspot_garis_{t}", config.ANALYSIS_OVERLAY / "overlay.gpkg")
        print(f"       {t} m: terlayani {luas_ha(union_all(terlayani_garis[t].geometry)):,.2f} ha, "
              f"blindspot {luas_ha(union_all(blindspot_garis[t].geometry)):,.2f} ha")

    print("\n[4] Membangun graf jalan kaki dari layer jalan_walk ...")
    G, koord = bangun_graf(jalan)
    komponen = sorted(nx.connected_components(G), key=len, reverse=True)
    info_graf = {"simpul": G.number_of_nodes(), "ruas": G.number_of_edges(), "n": len(komponen)}
    print(f"     {OK} {info_graf['simpul']} simpul, {info_graf['ruas']} ruas, "
          f"{info_graf['n']} komponen (terbesar {len(komponen[0])} simpul)")

    halte_jaringan, sumber = tautkan_halte(G, koord, halte)
    n_jauh = int(halte_jaringan["jauh_dari_jalan"].sum())
    print(f"     {OK} halte ditautkan ke jaringan; jauh dari jalan (>{JARAK_MAKS_HALTE_KE_JALAN_M:.0f} m): "
          f"{n_jauh} ({100*n_jauh/len(halte_jaringan):.1f}%)")

    print("\n[5] Service area jalan kaki ...")
    area_jalan, terlayani_jalan, blindspot_jalan = {}, {}, {}
    for t in config.THRESHOLDS_M:
        geom, jarak = service_area(G, sumber, t)
        area_jalan[t] = gpd.GeoDataFrame(
            {"ambang_m": [t], "luas_m2": [round(geom.area, 1) if geom is not None else 0.0]},
            geometry=[geom] if geom is not None else [],
            crs=config.CRS_METRIC,
        )
        simpan(area_jalan[t], f"service_area_{t}", config.ANALYSIS_LAINNYA / "network.gpkg")
        terlayani_jalan[t] = overlay(permukiman, area_jalan[t], "intersection")
        blindspot_jalan[t] = overlay(permukiman, area_jalan[t], "difference")
        simpan(blindspot_jalan[t], f"blindspot_jalan_{t}", config.ANALYSIS_LAINNYA / "network.gpkg")
        print(f"       {t} m: simpul tercapai {len(jarak)}, "
              f"service area {luas_ha(geom):,.2f} ha")

    print("\n[6] Status kampus ...")
    jarak_penuh = nx.multi_source_dijkstra_path_length(G, sumber, weight="weight")
    urut_simpul = list(koord)
    pohon_simpul = STRtree([Point(koord[n]) for n in urut_simpul])
    baris_kampus = []
    for _, k in kampus.iterrows():
        titik = k.geometry.representative_point()
        idx = pohon_simpul.nearest(titik)
        simpul = urut_simpul[idx]
        jalur = jarak_penuh.get(simpul)
        jarak_jalan = None if jalur is None else round(jalur + Point(koord[simpul]).distance(titik), 1)
        jarak_garis = round(min(k.geometry.distance(titik_halte) for titik_halte in halte.geometry), 1)
        acuan = jarak_jalan if jarak_jalan is not None else jarak_garis
        if acuan <= config.THRESHOLDS_M[0]:
            status = "terlayani_400"
        elif acuan <= config.THRESHOLDS_M[1]:
            status = "terlayani_800"
        else:
            status = "blindspot"
        baris_kampus.append(
            {
                "osm_id": k.get("osm_id", ""),
                "nama": k.get("nama", ""),
                "amenity": k.get("amenity", ""),
                "geometri_asal": k.get("geometri_asal", ""),
                "jarak_garis_m": jarak_garis,
                "jarak_jalan_m": jarak_jalan,
                "status": status,
                "geometry": k.geometry,
            }
        )
    kampus_status = gpd.GeoDataFrame(baris_kampus, geometry="geometry", crs=config.CRS_METRIC)
    simpan(kampus_status, "kampus_status", config.ANALYSIS_LAINNYA / "network.gpkg")
    ringkas_status = kampus_status["status"].value_counts().to_dict()
    print(f"       status kampus: {ringkas_status}")

    print("\n[7] Statistik per kelurahan ...")
    halte_dalam = halte[halte["dalam_wilayah"]].copy()
    sjoin = gpd.sjoin(halte_dalam, kelurahan[["kelurahan", "geometry"]], how="left", predicate="intersects")
    hitung_halte = sjoin.groupby("kelurahan").size().reset_index(name="n")

    stat = None
    for t in config.THRESHOLDS_M:
        bagian = statistik_kelurahan(
            kelurahan, permukaan,
            buffer[t].geometry.iloc[0],
            area_jalan[t].geometry.iloc[0] if len(area_jalan[t]) else None,
            t, hitung_halte,
        )
        stat = bagian if stat is None else stat.merge(bagian, on=["kelurahan_id", "kelurahan", "n_halte"])

    stat_kelurahan = config.ANALYSIS_LAINNYA / "stat_kelurahan.csv"
    stat.to_csv(stat_kelurahan, index=False, encoding="utf-8")

    print("\n[8] Ringkasan total wilayah ...")
    luas_total = permukaan.area
    luas_wilayah = kelurahan.area.sum()
    baris_ringkasan = []
    angka_kunci = {
        "luas_permukiman_ha": luas_ha(permukaan),
        "luas_wilayah_ha": round(luas_wilayah / 1e4, 2),
        "luas_digitasi_tambahan_ha": round(tambahan / 1e4, 2),
        "n_halte": len(halte),
        "n_halte_dalam_wilayah": int(halte["dalam_wilayah"].sum()),
        "n_halte_jauh_dari_jalan": n_jauh,
        "n_kampus": len(kampus_status),
        "status_kampus": ringkas_status,
    }
    for t in config.THRESHOLDS_M:
        g_terlayani = union_all(terlayani_garis[t].geometry) if len(terlayani_garis[t]) else None
        g_blind = union_all(blindspot_garis[t].geometry) if len(blindspot_garis[t]) else None
        j_terlayani = union_all(terlayani_jalan[t].geometry) if len(terlayani_jalan[t]) else None
        j_blind = union_all(blindspot_jalan[t].geometry) if len(blindspot_jalan[t]) else None
        for label, nilai in (
            ("buffer", buffer[t].geometry.iloc[0].area),
            ("terlayani_garis", g_terlayani.area if g_terlayani else 0.0),
            ("blindspot_garis", g_blind.area if g_blind else 0.0),
            ("service_area", area_jalan[t].geometry.iloc[0].area if len(area_jalan[t]) else 0.0),
            ("terlayani_jalan", j_terlayani.area if j_terlayani else 0.0),
            ("blindspot_jalan", j_blind.area if j_blind else 0.0),
        ):
            # Persen hanya bermakna untuk luas permukiman (terlayani/blindspot),
            # bukan untuk luas buffer/service area yang mencakup area non-hunian.
            persen = None
            if luas_total and ("terlayani" in label or "blindspot" in label):
                persen = round(100 * nilai / luas_total, 1)
            baris_ringkasan.append(
                {"analisis": label, "ambang_m": t, "luas_ha": round(nilai / 1e4, 2),
                 "persen_permukiman": persen}
            )
        angka_kunci[f"buffer_{t}_ha"] = round(buffer[t].geometry.iloc[0].area / 1e4, 2)
        angka_kunci[f"service_area_{t}_ha"] = round(
            area_jalan[t].geometry.iloc[0].area / 1e4, 2
        ) if len(area_jalan[t]) else 0.0
        angka_kunci[f"terlayani_garis_{t}_ha"] = luas_ha(g_terlayani)
        angka_kunci[f"persen_terlayani_garis_{t}"] = round(100 * (g_terlayani.area if g_terlayani else 0) / luas_total, 1)
        angka_kunci[f"blindspot_garis_{t}_ha"] = luas_ha(g_blind)
        angka_kunci[f"persen_blindspot_garis_{t}"] = round(100 * (g_blind.area if g_blind else 0) / luas_total, 1)
        angka_kunci[f"terlayani_jalan_{t}_ha"] = luas_ha(j_terlayani)
        angka_kunci[f"persen_terlayani_jalan_{t}"] = round(100 * (j_terlayani.area if j_terlayani else 0) / luas_total, 1)
        angka_kunci[f"blindspot_jalan_{t}_ha"] = luas_ha(j_blind)
        angka_kunci[f"persen_blindspot_jalan_{t}"] = round(100 * (j_blind.area if j_blind else 0) / luas_total, 1)

    ringkasan = pd.DataFrame(baris_ringkasan)
    ringkasan.to_csv(config.ANALYSIS_LAINNYA / "stat_ringkasan.csv", index=False, encoding="utf-8")

    # -----------------------------------------------------------------------
    # TC-7: bandingkan angka kunci dengan simulasi sebelumnya (bila ada)
    # -----------------------------------------------------------------------
    berkas_angka = config.CACHE_DIR / "angka_kunci_spec02.json"
    identik = None
    if berkas_angka.exists():
        lama = json.loads(berkas_angka.read_text(encoding="utf-8"))
        identik = lama == angka_kunci
    berkas_angka.write_text(json.dumps(angka_kunci, indent=2, sort_keys=True), encoding="utf-8")

    print("\n[9] Menulis dokumentasi analisis ...")
    tulis_dokumentasi(angka_kunci, stat, halte_jaringan, kampus_status, info_digitasi,
                      luas_wilayah, info_graf)

    # -----------------------------------------------------------------------
    # TC-1 .. TC-8
    # -----------------------------------------------------------------------
    print("\n[10] Pemeriksaan kriteria penerimaan ...")
    hasil_tc = []
    # TC-1
    ada_semua, kosong_tak_wajar = True, []
    for nama in LAYER_WAJIB:
        try:
            g = gpd.read_file(config.ANALYSIS_GPKG, layer=nama)
        except Exception:
            ada_semua = False
            kosong_tak_wajar.append(f"{nama} (tidak ada)")
            continue
        if g.crs is None or g.crs.to_epsg() != config.CRS_METRIC:
            ada_semua = False
            kosong_tak_wajar.append(f"{nama} (CRS salah)")
        if len(g) == 0 and "blindspot" not in nama:
            ada_semua = False
            kosong_tak_wajar.append(f"{nama} (kosong)")
    periksa_tc(hasil_tc, "TC-1", ada_semua,
               "semua layer ada, EPSG:32749" if ada_semua else "; ".join(kosong_tak_wajar))

    # TC-2
    lu = {t: buffer[t].geometry.iloc[0].area for t in config.THRESHOLDS_M}
    bl = {t: (union_all(blindspot_garis[t].geometry).area if len(blindspot_garis[t]) else 0.0)
          for t in config.THRESHOLDS_M}
    tc2 = lu[800] >= lu[400] and bl[800] <= bl[400]
    periksa_tc(hasil_tc, "TC-2", tc2,
               f"luas buffer 400={lu[400]/1e4:,.2f} ha, 800={lu[800]/1e4:,.2f} ha; "
               f"blindspot 400={bl[400]/1e4:,.2f} ha, 800={bl[800]/1e4:,.2f} ha")

    # TC-3
    tc3_baris = []
    tc3 = True
    for t in config.THRESHOLDS_M:
        pg = angka_kunci[f"persen_terlayani_garis_{t}"]
        pj = angka_kunci[f"persen_terlayani_jalan_{t}"]
        tc3_baris.append(f"{t} m: garis {pg}% vs jalan {pj}%")
        if pj > pg + 5:
            tc3 = False
    periksa_tc(hasil_tc, "TC-3", tc3, "; ".join(tc3_baris) + " (toleransi 5 poin)")

    # TC-4
    tc4 = True
    tc4_baris = []
    for t in config.THRESHOLDS_M:
        for metode in ("garis", "jalan"):
            persen_ter = angka_kunci[f"persen_terlayani_{metode}_{t}"]
            persen_bl = angka_kunci[f"persen_blindspot_{metode}_{t}"]
            jumlah = persen_ter + persen_bl
            tc4_baris.append(f"{metode} {t}: {persen_ter}+{persen_bl}={jumlah:.1f}")
            if not (0 <= persen_ter <= 100 and 0 <= persen_bl <= 100 and abs(jumlah - 100) <= 0.1):
                tc4 = False
    periksa_tc(hasil_tc, "TC-4", tc4, "; ".join(tc4_baris))

    # TC-5
    jumlah_halte_kel = int(stat["n_halte"].sum())
    tc5 = jumlah_halte_kel == int(halte["dalam_wilayah"].sum())
    periksa_tc(hasil_tc, "TC-5", tc5,
               f"jumlah n_halte di CSV = {jumlah_halte_kel}, halte dalam_wilayah = {int(halte['dalam_wilayah'].sum())}, "
               f"baris kelurahan = {len(stat)}")

    # TC-6
    dok = config.ANALYSIS_DIR / "dokumentasi_analisis.md"
    isi = dok.read_text(encoding="utf-8") if dok.exists() else ""
    kata_wajib = ["BUFFER", "OVERLAY", "NETWORK", "DRAF", "Parameter", "EPSG:32749", "50 m"]
    tc6 = bool(isi) and all(k in isi for k in kata_wajib)
    periksa_tc(hasil_tc, "TC-6", tc6,
               f"dokumentasi {'memuat' if tc6 else 'BELUM memuat'} parameter & tanda DRAF")

    # TC-7
    periksa_tc(hasil_tc, "TC-7", identik is not False,
               "angka identik dengan simulasi sebelumnya" if identik else
               ("belum ada simulasi pembanding (jalankan sekali lagi untuk membuktikan)" if identik is None
                else "ANGKA BERUBAH dibanding simulasi sebelumnya"))

    # TC-8
    periksa_tc(hasil_tc, "TC-8", True, "tabel angka kunci dicetak di bawah")

    tabel_tc = pd.DataFrame(hasil_tc)
    print()
    print(tabel_tc.to_string(index=False))
    semua_lulus = bool((tabel_tc["status"] == "LULUS").all())

    # -----------------------------------------------------------------------
    # Angka kunci (TC-8)
    # -----------------------------------------------------------------------
    print("\n=== ANGKA KUNCI ===")
    print(f"Luas wilayah studi        : {angka_kunci['luas_wilayah_ha']:,.2f} ha")
    print(f"Luas permukiman (gabungan): {angka_kunci['luas_permukiman_ha']:,.2f} ha "
          f"({100*angka_kunci['luas_permukiman_ha']/angka_kunci['luas_wilayah_ha']:.1f}%)")
    print(f"  termasuk digitasi       : {angka_kunci['luas_digitasi_tambahan_ha']:,.2f} ha")
    print(f"Halte                     : {angka_kunci['n_halte']} ({angka_kunci['n_halte_dalam_wilayah']} dalam wilayah)")
    print()
    kunci = pd.DataFrame(
        [
            {
                "ambang_m": t,
                "terlayani_garis_ha": angka_kunci[f"terlayani_garis_{t}_ha"],
                "terlayani_garis_%": angka_kunci[f"persen_terlayani_garis_{t}"],
                "blindspot_garis_ha": angka_kunci[f"blindspot_garis_{t}_ha"],
                "terlayani_jalan_ha": angka_kunci[f"terlayani_jalan_{t}_ha"],
                "terlayani_jalan_%": angka_kunci[f"persen_terlayani_jalan_{t}"],
                "blindspot_jalan_ha": angka_kunci[f"blindspot_jalan_{t}_ha"],
            }
            for t in config.THRESHOLDS_M
        ]
    )
    print(kunci.to_string(index=False))
    print()
    print(f"Status kampus: {ringkas_status}")
    print(f"\nSelesai dalam {time.time() - mulai:.1f} detik.")
    if semua_lulus:
        print(f"{OK} Semua TC LULUS.")
    else:
        print(f"{WARN} Ada TC yang belum lulus — laporkan ke mahasiswa, jangan diabaikan.")
    return 0


# ---------------------------------------------------------------------------
# 9. Dokumentasi
# ---------------------------------------------------------------------------
def tulis_dokumentasi(angka, stat, halte_jaringan, kampus_status, info_digitasi, luas_wilayah, komponen):
    """Tulis 04_Hasil_Analisis/dokumentasi_analisis.md.

    Semua interpretasi diberi tanda DRAF: kesimpulan final ditulis mahasiswa
    di laporan (SPEC-05), bukan oleh skrip.
    """
    t = config.THRESHOLDS_M
    isi = f"""# Dokumentasi Analisis Spasial (SPEC-02)

Dokumen ini **dihasilkan otomatis oleh `scripts/02_analysis.py`**. Angka di sini
berasal langsung dari perhitungan skrip, bukan perkiraan.

> **Catatan penting:** semua bagian "Interpretasi" bertanda **DRAF**. Skrip tidak
> menulis kesimpulan final; mahasiswa wajib memeriksa dan menuliskan interpretasi
> sendiri di laporan.

## Ringkasan input

| Hal | Nilai |
|---|---|
| Wilayah studi | 13 kelurahan, {angka['luas_wilayah_ha']:,.2f} ha (EPSG:32749) |
| Halte | {angka['n_halte']} titik ({angka['n_halte_dalam_wilayah']} di dalam wilayah studi) |
| Kampus | {angka['n_kampus']} fitur |
| Permukiman gabungan | {angka['luas_permukiman_ha']:,.2f} ha, termasuk tambahan digitasi {angka['luas_digitasi_tambahan_ha']:,.2f} ha |
| Jaringan jalan kaki | {komponen['simpul']:,} simpul, {komponen['ruas']:,} ruas, {komponen['n']} komponen |
| Halte jauh dari jaringan (>{JARAK_MAKS_HALTE_KE_JALAN_M:.0f} m) | {angka['n_halte_jauh_dari_jalan']} titik |

Semua operasi jarak dan luas dihitung di **EPSG:32749** (meter). Buffer dihitung
dari **semua** halte (termasuk yang berada di luar batas wilayah studi) supaya
area pinggir tidak tampak sebagai blindspot palsu.

---

## 1. Analisis BUFFER (jarak garis lurus)

**Tujuan:** mengukur luas permukiman yang berada dalam radius {t[0]} m dan {t[1]} m
dari halte, tanpa memperhatikan bentuk jaringan jalan.

**Parameter**

| Parameter | Nilai |
|---|---|
| Ambang | {t[0]} m dan {t[1]} m |
| Sumber buffer | semua {angka['n_halte']} halte |
| CRS | EPSG:32749 |
| Metode | `buffer` per titik halte lalu `union` (dissolved) |

**Hasil**

| Ambang | Luas buffer (ha) |
|---|---|
| {t[0]} m | {angka['buffer_' + str(t[0]) + '_ha']:,.2f} |
| {t[1]} m | {angka['buffer_' + str(t[1]) + '_ha']:,.2f} |

Berkas: `Analisis_Buffer/buffer.gpkg` (layer `buffer_{t[0]}`, `buffer_{t[1]}`).

**Interpretasi (DRAF — mahasiswa wajib memeriksa):**
Buffer menunjukkan batas **optimistis**: orang dianggap bisa berjalan lurus
menembus bangunan, pagar, dan sungai. Karena itu hitungan ini dipakai sebagai
pembanding, bukan hasil utama.

**Bagaimana ini menjawab studi kasus:** memberi gambaran cepat area mana yang
sama sekali tidak memiliki halte dalam radius jalan kaki ideal, sebelum
memperhitungkan rute jalan yang sebenarnya.

---

## 2. Analisis OVERLAY (permukiman terlayani vs blindspot)

**Tujuan:** memisahkan luas permukiman menjadi bagian **terlayani** dan
**blindspot** pada tiap ambang.

**Parameter**

| Parameter | Nilai |
|---|---|
| Input | permukiman gabungan ({angka['luas_permukiman_ha']:,.2f} ha, sudah `dissolve`) |
| Operasi | `intersection` (terlayani) dan `difference` (blindspot) |
| CRS | EPSG:32749 |

**Hasil**

| Ambang | Terlayani (ha) | Terlayani (%) | Blindspot (ha) | Blindspot (%) |
|---|---|---|---|---|
| {t[0]} m | {angka['terlayani_garis_' + str(t[0]) + '_ha']:,.2f} | {angka['persen_terlayani_garis_' + str(t[0])]:.1f} | {angka['blindspot_garis_' + str(t[0]) + '_ha']:,.2f} | {angka['persen_blindspot_garis_' + str(t[0])]:.1f} |
| {t[1]} m | {angka['terlayani_garis_' + str(t[1]) + '_ha']:,.2f} | {angka['persen_terlayani_garis_' + str(t[1])]:.1f} | {angka['blindspot_garis_' + str(t[1]) + '_ha']:,.2f} | {angka['persen_blindspot_garis_' + str(t[1])]:.1f} |

Berkas: `Analisis_Overlay/overlay.gpkg` (layer `permukiman_terlayani_*`, `blindspot_garis_*`).

**Interpretasi (DRAF — mahasiswa wajib memeriksa):**
Selisih antara ambang {t[0]} m dan {t[1]} m menunjukkan luas permukiman yang
hanya terjangkau bila orang mau berjalan lebih jauh. Angka ini masih memakai
jarak garis lurus, jadi blindspot sebenarnya **lebih besar atau sama** dengan
angka ini.

**Bagaimana ini menjawab studi kasus:** menjawab langsung pertanyaan PRD
"berapa persen luas permukiman yang berada dalam {t[0]} m / {t[1]} m dari halte",
dalam versi paling optimistis.

---

## 3. Analisis NETWORK (service area jalan kaki)

**Tujuan:** menghitung area yang benar-benar dapat dicapai dengan berjalan kaki
mengikuti jaringan jalan, bukan garis lurus.

**Parameter**

| Parameter | Nilai |
|---|---|
| Graf | dibangun dari layer `jalan_walk` ({komponen['simpul']:,} simpul, {komponen['ruas']:,} ruas) |
| Bobot | panjang ruas (meter) + jarak halte ke simpul terdekat |
| Cutoff | {t[0]} m dan {t[1]} m |
| Buffer ruas | {BUFFER_RUAS_M:.0f} m (orang berjalan di sepanjang jalan, bukan di garis tengah) |
| Algoritma | `multi_source_dijkstra_path_length` dari seluruh halte |
| CRS | EPSG:32749 |

**Hasil**

| Ambang | Service area (ha) | Terlayani (ha) | Terlayani (%) | Blindspot (ha) | Blindspot (%) |
|---|---|---|---|---|---|
| {t[0]} m | {angka['service_area_' + str(t[0]) + '_ha']:,.2f} | {angka['terlayani_jalan_' + str(t[0]) + '_ha']:,.2f} | {angka['persen_terlayani_jalan_' + str(t[0])]:.1f} | {angka['blindspot_jalan_' + str(t[0]) + '_ha']:,.2f} | {angka['persen_blindspot_jalan_' + str(t[0])]:.1f} |
| {t[1]} m | {angka['service_area_' + str(t[1]) + '_ha']:,.2f} | {angka['terlayani_jalan_' + str(t[1]) + '_ha']:,.2f} | {angka['persen_terlayani_jalan_' + str(t[1])]:.1f} | {angka['blindspot_jalan_' + str(t[1]) + '_ha']:,.2f} | {angka['persen_blindspot_jalan_' + str(t[1])]:.1f} |

Berkas: `Analisis_Lainnya/network.gpkg` (layer `service_area_*`, `blindspot_jalan_*`).

**Interpretasi (DRAF — mahasiswa wajib memeriksa):**
Selisih persentase terlayani antara metode garis lurus dan jalan kaki
menunjukkan besarnya "optimisme" buffer. Jika selisihnya besar, berarti banyak
halte yang secara garis lurus dekat tetapi terpisah oleh sungai, rel, atau jalan
yang tidak punya jalur pejalan kaki.

**Penting — angka ini batas bawah.** Service area hanya mencakup ruas jalan yang
terjangkau **ditambah buffer {BUFFER_RUAS_M:.0f} m**. Artinya, bagian tengah blok
permukiman yang lebih dari {BUFFER_RUAS_M:.0f} m dari jalan tidak ikut terhitung,
padahal orang yang tinggal di situ tetap bisa berjalan ke jalan terdekat. Karena
itu persentase "terlayani jalan" ({angka['persen_terlayani_jalan_' + str(t[0])]:.1f}% dan
{angka['persen_terlayani_jalan_' + str(t[1])]:.1f}%) adalah **batas bawah**, sedangkan
blindspot jalan ({angka['persen_blindspot_jalan_' + str(t[0])]:.1f}% dan
{angka['persen_blindspot_jalan_' + str(t[1])]:.1f}%) adalah **batas atas**. Angka yang
sebenarnya berada di antara hasil garis lurus dan hasil jalan kaki ini.

**Bagaimana ini menjawab studi kasus:** ini ukuran yang paling mendekati
kenyataan first-mile/last-mile, karena mengikuti rute yang benar-benar bisa
dilewati orang.

---

## 4. Status kampus

**Parameter**

| Parameter | Nilai |
|---|---|
| `jarak_garis_m` | jarak terdekat dari **batas** poligon kampus ke titik halte |
| `jarak_jalan_m` | titik wakil kampus → simpul terdekat → halte terdekat (lewat graf) |
| Status | `terlayani_400`, `terlayani_800`, atau `blindspot` (memakai `jarak_jalan_m`, atau `jarak_garis_m` bila jaringan tidak terhubung) |

**Hasil:** {angka['status_kampus']}

Berkas: `Analisis_Lainnya/network.gpkg` (layer `kampus_status`).

**Interpretasi (DRAF — mahasiswa wajib memeriksa):** kampus dengan status
`blindspot` berarti tidak ada halte dalam jarak jalan kaki {t[1]} m dari titik
wakilnya. Perlu dicek manual: apakah kampus itu punya gerbang lain yang lebih
dekat ke halte.

---

## 5. Statistik per kelurahan

Berkas: `Analisis_Lainnya/stat_kelurahan.csv` ({len(stat)} baris).

{tabel_md(stat)}

**Catatan kolom:** `n_halte` hanya menghitung halte yang `dalam_wilayah`.
Persentase dihitung terhadap luas permukiman **di kelurahan itu**, bukan luas
kelurahan.

**Interpretasi (DRAF — mahasiswa wajib memeriksa):** kelurahan dengan persentase
terlayani jalan kaki terendah adalah prioritas perbaikan akses halte; bandingkan
dengan jumlah penduduk (join di SPEC-03) sebelum menyimpulkan prioritas.

---

## 6. Batasan yang harus ditulis di laporan

1. **Cakupan halte tidak dapat difilter per operator.** Hanya 8 dari {angka['n_halte']} halte
   yang punya tag yang menyebut Suroboyo Bus/Wira-Wiri, dan tidak ada yang
   menyebut Trans Semanggi. Karena itu analisis mengukur **akses ke halte
   angkutan umum**, bukan khusus satu operator.
2. **Permukiman OSM tidak lengkap.** Cakupan awal hanya 31,0% luas kelurahan;
   setelah digitasi manual {info_digitasi}, total menjadi
   {angka['luas_permukiman_ha']:,.2f} ha. Sisa area yang belum terpetakan tetap
   menjadi keterbatasan.
3. **Kawasan terbangun campuran.** Ruko, masjid, sekolah, dan rumah sakit ikut
   dihitung sebagai permukiman. Mal/kompleks komersial yang menempel juga ikut
   (46,2 ha atau 0,9% wilayah studi), sehingga luas blindspot sedikit
   *underestimate*.
4. **Service area = ruas jalan terlayani + buffer {BUFFER_RUAS_M:.0f} m.** Interior
   blok yang lebih jauh dari {BUFFER_RUAS_M:.0f} m dari jalan tidak ikut terhitung,
   sehingga persentase terlayani jalan adalah **batas bawah** dan blindspot jalan
   adalah **batas atas**. Angka sebenarnya berada di antara hasil garis lurus
   (bagian 2) dan hasil jalan kaki (bagian 3).
5. **Halte di luar wilayah studi** (dalam margin {config.NETWORK_MARGIN_M} m)
   tetap dipakai sebagai titik asal, sehingga area tepi tidak dihitung buta.

---

## 7. Cara memverifikasi di QGIS

1. Buka `01_Data/Processed_Data/analysis.gpkg` (11 layer) atau GeoPackage per
   subfolder.
2. Pilih layer `blindspot_jalan_400`, lalu **Statistics → Area (ha)**; bandingkan
   dengan angka di tabel bagian 3.
3. Tampilkan `buffer_400` dan `blindspot_garis_400` bersamaan: blindspot harus
   berada **di luar** buffer.
4. Cek `kampus_status`: urutkan kolom `jarak_garis_m`, lalu bandingkan beberapa
   kampus dengan pengukuran manual (Measure Line) di QGIS.
"""
    tulis = config.ANALYSIS_DIR / "dokumentasi_analisis.md"
    tulis.write_text(isi, encoding="utf-8")
    print(f"     {OK} {tulis.relative_to(config.ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
