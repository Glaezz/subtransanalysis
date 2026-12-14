# Metadata layer `permukiman`

**Judul:** Area permukiman

**Deskripsi:** Poligon `landuse=residential` yang telah diperbaiki geometrinya dan dipotong ke batas wilayah studi.

| Bidang | Isi |
|---|---|
| Sumber | OpenStreetMap via Overpass API (osmnx) |
| Tanggal unduh | 2026-12-12 13:48 |
| Query / tag | landuse=residential |
| Lisensi | © OpenStreetMap contributors (ODbL) |
| CRS | EPSG:32749 (WGS 84 / UTM 49S, meter) |
| Jenis geometri | Polygon |
| Jumlah fitur | 113 |

## Daftar atribut

| Kolom | Arti |
|---|---|
| `osm_id` | ID fitur OpenStreetMap (node/way/relation) |
| `name` | Nama objek menurut tag OSM `name` |
| `landuse` | Jenis penggunaan lahan OSM (residential) |
| `luas_m2` | Luas geometri dalam meter persegi (dihitung di EPSG:32749) |

## Layer terkait

Layer `permukiman_digitasi` berisi 22 poligon tambahan yang dibuat melalui digitasi visual di QGIS. Kedua layer digabungkan pada tahap analisis untuk memperoleh cakupan permukiman yang lebih lengkap.

## Keterbatasan

Layer ini hanya memuat area yang sudah diberi tag `landuse=residential`. Permukiman yang belum dipetakan di OSM tidak terhitung dan dilengkapi melalui layer `permukiman_digitasi`.

> Atribusi: © OpenStreetMap contributors (ODbL)
