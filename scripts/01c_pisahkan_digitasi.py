"""
Skrip migrasi 01c - Memisahkan poligon permukiman hasil DIGITASI MANUAL.

Kenapa perlu skrip ini?
`01_fetch_osm.py` menulis ulang layer `permukiman` dari data OSM setiap kali
dijalankan. Poligon yang dibuat manual di QGIS tidak berasal dari OSM, jadi
kalau dibiarkan di layer `permukiman` akan TERHAPUS saat skrip itu dijalankan.
Skrip ini memindahkannya ke layer `permukiman_digitasi` (layer ini tidak pernah
disentuh skrip lain) supaya hasil digitasi aman dan asalnya jelas.

Cara membedakan: fitur hasil digitasi tidak punya `osm_id` (kosong), sedangkan
fitur OSM selalu punya `osm_id`.

Sekali pakai dan idempoten: kalau layer `permukiman` sudah tidak memuat fitur
tanpa `osm_id`, skrip hanya memberi tahu bahwa migrasi sudah selesai.

Jalankan dari root repo:
    .\\.venv\\\\Scripts\\\\python.exe scripts/01c_pisahkan_digitasi.py
"""

from __future__ import annotations

import shutil
import sys

import geopandas as gpd
import pyogrio
from shapely import union_all

import config

OK = "[OK]"
INFO = "[INFO]"
WARN = "[PERHATIAN]"

KOLOM = ["osm_id", "name", "landuse", "luas_m2", "geometry"]
LUAS_MINIMAL_M2 = 10.0  # potongan < 10 m2 (sisa pemotongan) dibuang

# Koreksi nama: dua fitur bernama sama dibedakan dengan nomor, dan fitur tanpa
# nama diberi nama lokasi. Dijelaskan di baris komentar tiap langkah.
NAMA_GANDA = "nginden"


def ambil_poligon(geom):
    """Ambil hanya bagian poligon dari sebuah geometri.

    `make_valid` dan `difference` kadang menghasilkan GeometryCollection yang
    berisi garis/titik. Bagian itu tidak berguna untuk analisis luas.
    """
    if geom is None or geom.is_empty:
        return None
    if geom.geom_type in ("Polygon", "MultiPolygon"):
        return geom
    if geom.geom_type == "GeometryCollection":
        bagian = [g for g in geom.geoms if g.geom_type in ("Polygon", "MultiPolygon")]
        return union_all(bagian) if bagian else None
    return None


def kelurahan_terluas(geom, kelurahan: gpd.GeoDataFrame) -> str:
    """Nama kelurahan dengan irisan terluas (untuk memberi nama lokasi)."""
    irisan = [(k["kelurahan"], geom.intersection(k.geometry).area) for _, k in kelurahan.iterrows()]
    nama, luas = max(irisan, key=lambda pasangan: pasangan[1])
    return nama if luas > 0 else "di luar kelurahan"


def main() -> int:
    print("=== SPEC-01c: MEMISAHKAN PERMUKIMAN HASIL DIGITASI ===")
    if not config.LAYERS_GPKG.exists():
        raise SystemExit(f"{WARN} {config.LAYERS_GPKG} tidak ditemukan.")

    nama_layer = [n for n, _ in pyogrio.list_layers(config.LAYERS_GPKG)]
    permukiman = gpd.read_file(config.LAYERS_GPKG, layer="permukiman").to_crs(config.CRS_METRIC)
    kelurahan = gpd.read_file(config.LAYERS_GPKG, layer="kelurahan").to_crs(config.CRS_METRIC)

    # Fitur tanpa osm_id = hasil digitasi manual.
    tanpa_id = permukiman["osm_id"].fillna("").astype(str).str.strip().eq("")
    digitasi = permukiman[tanpa_id].copy()
    dari_osm = permukiman[~tanpa_id].copy()

    if len(digitasi) == 0:
        ada_layer = "permukiman_digitasi" in nama_layer
        print(f"{INFO} layer 'permukiman' tidak memuat fitur tanpa osm_id.")
        if not ada_layer:
            print(f"{OK} tidak ada yang perlu dimigrasi.")
            return 0

        # Mode perbaikan: pemotongan tumpang tindih bisa memecah satu poligon
        # menjadi beberapa fitur dengan nama sama. Gabungkan kembali supaya
        # satu permukiman tetap satu fitur.
        d = gpd.read_file(config.LAYERS_GPKG, layer="permukiman_digitasi").to_crs(config.CRS_METRIC)
        dobel = int(d["name"].duplicated(keep=False).sum())
        if dobel == 0:
            print(f"       layer 'permukiman_digitasi' ada ({len(d)} fitur) dan sudah rapi.")
            print(f"{OK} tidak ada yang perlu dimigrasi.")
            return 0

        print(f"     {INFO} ada {dobel} fitur terpecah (nama sama) di 'permukiman_digitasi'")
        d = d.dissolve(by="name", as_index=False, aggfunc="first")
        d["osm_id"] = None
        d["landuse"] = "residential"
        d["luas_m2"] = d.area.round(1)
        d[KOLOM].to_file(config.LAYERS_GPKG, layer="permukiman_digitasi", driver="GPKG")
        print(f"     {OK} digabung kembali menjadi {len(d)} fitur")
        d = gpd.read_file(config.LAYERS_GPKG, layer="permukiman_digitasi").to_crs(config.CRS_METRIC)
        print(f"     {OK} luas digitasi: {union_all(list(d.geometry)).area/1e4:.1f} ha, "
              f"nama ganda: {int(d['name'].duplicated().sum())}, "
              f"invalid: {int((~d.geometry.is_valid).sum())}")
        print(f"\n{OK} perbaikan selesai (mode perbaikan).")
        return 0

    print(f"     {OK} ditemukan {len(digitasi)} fitur digitasi dan {len(dari_osm)} fitur OSM")

    # 1. Backup sekali saja, supaya data asli tetap ada kalau ada yang salah.
    cadangan = config.LAYERS_GPKG.with_name("layers.bak.gpkg")
    if not cadangan.exists():
        shutil.copy2(config.LAYERS_GPKG, cadangan)
        print(f"     {OK} cadangan dibuat: {cadangan.name}")
    else:
        print(f"     {INFO} cadangan sudah ada: {cadangan.name} (tidak ditimpa)")

    # 2. Perbaiki geometri tidak valid. Luas fitur tidak valid bisa salah,
    #    jadi luas dihitung ulang SETELAH perbaikan.
    invalid_awal = int((~digitasi.geometry.is_valid).sum())
    digitasi["geometry"] = digitasi.geometry.make_valid()
    digitasi["geometry"] = digitasi.geometry.apply(ambil_poligon)
    print(f"     {OK} geometri tidak valid diperbaiki: {invalid_awal}")

    # 3. Potong bagian digitasi yang menimpa poligon OSM, supaya dua layer tidak
    #    tumpang tindih dan penjumlahan luas tidak dobel.
    luas_osm = union_all(list(dari_osm.geometry))
    luas_sebelum = digitasi.area.sum()
    digitasi["geometry"] = digitasi.geometry.apply(
        lambda g: g.difference(luas_osm) if g is not None and g.intersects(luas_osm) else g
    )
    digitasi["geometry"] = digitasi.geometry.apply(ambil_poligon)
    digitasi = digitasi[digitasi.geometry.notna()].copy()
    # Satu poligon bisa terpotong jadi beberapa bagian; biarkan sebagai satu
    # fitur MultiPolygon supaya nama dan identitas fitur tidak terpecah.
    digitasi = digitasi[digitasi.area >= LUAS_MINIMAL_M2].reset_index(drop=True)
    # Kolom bantu untuk mengurutkan (bukan kolom akhir, tidak ikut disimpan).
    digitasi["_luas"] = digitasi.area
    digitasi["_x"] = digitasi.geometry.centroid.x
    luas_dipotong = (luas_sebelum - digitasi.area.sum()) / 1e4
    print(f"     {OK} tumpang tindih dengan poligon OSM dipotong: {luas_dipotong:.1f} ha")

    # 4. Perbaiki nama.
    #    (a) dua fitur 'nginden': yang lebih luas jadi 'nginden 1', sisanya 'nginden 2'
    ganda = digitasi["name"].fillna("").astype(str).str.strip().eq(NAMA_GANDA)
    if int(ganda.sum()) >= 2:
        urut = digitasi[ganda].sort_values("_luas", ascending=False).index
        for nomor, idx in enumerate(urut, start=1):
            digitasi.at[idx, "name"] = f"{NAMA_GANDA} {nomor}"
        print(f"     {OK} nama ganda '{NAMA_GANDA}' dibedakan: {int(ganda.sum())} fitur")

    #    (b) fitur tanpa nama: 'kelurahan timur/barat' menurut posisi x
    tanpa_nama = digitasi["name"].fillna("").astype(str).str.strip().eq("")
    if int(tanpa_nama.sum()):
        belum = digitasi[tanpa_nama].copy()
        belum["kel"] = [kelurahan_terluas(g, kelurahan) for g in belum.geometry]
        for kel, grup in belum.groupby("kel"):
            if len(grup) == 2:
                urut = grup.sort_values("_x", ascending=False).index
                for posisi, idx in zip(["timur", "barat"], urut):
                    digitasi.at[idx, "name"] = f"{kel.lower()} {posisi}"
            else:
                for nomor, idx in enumerate(grup.index, start=1):
                    digitasi.at[idx, "name"] = f"{kel.lower()} {nomor}"
        print(f"     {OK} nama untuk fitur tanpa nama diisi: {int(tanpa_nama.sum())} fitur")

    # 5. Lengkapi atribut supaya skemanya sama dengan layer permukiman.
    digitasi["osm_id"] = None
    digitasi["landuse"] = "residential"
    digitasi["luas_m2"] = digitasi.area.round(1)

    # 6. Tulis kedua layer. Hanya layer dengan nama sama yang diganti.
    digitasi[KOLOM].to_file(config.LAYERS_GPKG, layer="permukiman_digitasi", driver="GPKG")
    dari_osm[KOLOM].to_file(config.LAYERS_GPKG, layer="permukiman", driver="GPKG")
    print(f"     {OK} layer 'permukiman_digitasi': {len(digitasi)} fitur")
    print(f"     {OK} layer 'permukiman' (OSM saja): {len(dari_osm)} fitur")

    # 7. Verifikasi hasil: baca ulang dari file, jangan percaya variabel di memori.
    print("\n[VERIFIKASI]")
    p = gpd.read_file(config.LAYERS_GPKG, layer="permukiman").to_crs(config.CRS_METRIC)
    d = gpd.read_file(config.LAYERS_GPKG, layer="permukiman_digitasi").to_crs(config.CRS_METRIC)
    luas_wilayah = kelurahan.area.sum() / 1e4
    gabungan = union_all(list(p.geometry) + list(d.geometry))
    luas_p = union_all(list(p.geometry)).area / 1e4
    luas_d = union_all(list(d.geometry)).area / 1e4
    tumpang = union_all(list(p.geometry)).intersection(union_all(list(d.geometry))).area / 1e4

    # Persen dihitung dari luas GABUNGAN (union), bukan jumlah mentah, karena
    # poligon OSM sendiri saling tumpang tindih.
    print(f"     permukiman         : {len(p):3d} fitur, {luas_p:8.1f} ha "
          f"({100*luas_p/luas_wilayah:.1f}%)")
    print(f"     permukiman_digitasi: {len(d):3d} fitur, {luas_d:8.1f} ha "
          f"({100*luas_d/luas_wilayah:.1f}%)")
    print(f"     gabungan (union)   : {gabungan.area/1e4:8.1f} ha "
          f"({100*gabungan.area/1e4/luas_wilayah:.1f}%)")
    print(f"     tumpang tindih     : {tumpang:.1f} ha")
    print(f"     geometri tidak valid: permukiman {int((~p.geometry.is_valid).sum())}, "
          f"digitasi {int((~d.geometry.is_valid).sum())}")
    print(f"     tipe geometri      : {sorted(set(p.geom_type) | set(d.geom_type))}")
    print(f"     CRS                : EPSG:{p.crs.to_epsg()} / EPSG:{d.crs.to_epsg()}")
    print(f"     tanpa nama         : permukiman {int(p['name'].fillna('').astype(str).str.strip().eq('').sum())}, "
          f"digitasi {int(d['name'].fillna('').astype(str).str.strip().eq('').sum())}")
    print("\nDaftar fitur digitasi:")
    print(d.assign(ha=(d.area / 1e4).round(2))[["name", "luas_m2", "ha"]]
          .sort_values("ha", ascending=False).to_string(index=False))

    print(f"\n{OK} migrasi selesai. layers.gpkg kini punya layer 'permukiman_digitasi'")
    print("     yang tidak akan tersentuh bila 01_fetch_osm.py dijalankan ulang.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
