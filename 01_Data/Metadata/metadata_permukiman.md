# Metadata layer `permukiman`

**Judul:** Area permukiman

**Deskripsi:** Poligon landuse=residential yang sudah diperbaiki geometrinya dan dipotong ke batas wilayah studi.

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
| `name` | Nama objek menurut tag OSM 'name' |
| `landuse` | Jenis penggunaan lahan OSM (residential) |
| `luas_m2` | Luas geometri dalam meter persegi (dihitung di EPSG:32749) |

## Keterbatasan

Hanya area yang sudah diberi tag landuse=residential; permukiman yang belum dipetakan tidak terhitung.

> Atribusi wajib: © OpenStreetMap contributors (ODbL)
