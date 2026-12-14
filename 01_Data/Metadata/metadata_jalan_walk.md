# Metadata layer `jalan_walk`

**Judul:** Jaringan jalan kaki

**Deskripsi:** Ruas jalan yang dapat dilalui pejalan kaki dan digunakan untuk analisis *network service area*.

| Bidang | Isi |
|---|---|
| Sumber | OpenStreetMap via Overpass API (osmnx) |
| Tanggal unduh | 2026-12-12 13:40 |
| Query / tag | graph_from_polygon(network_type="walk") |
| Lisensi | © OpenStreetMap contributors (ODbL) |
| CRS | EPSG:32749 (WGS 84 / UTM 49S, meter) |
| Jenis geometri | LineString |
| Jumlah fitur | 25706 |

## Daftar atribut

| Kolom | Arti |
|---|---|
| `u` | ID node awal ruas jalan (OSM) |
| `v` | ID node akhir ruas jalan (OSM) |
| `key` | Kunci ruas jika terdapat beberapa ruas antara `u` dan `v` |
| `panjang_m` | Panjang ruas jalan dalam meter (atribut `length` dari osmnx) |
| `highway` | Kelas jalan menurut OSM (footway, residential, dan lainnya) |
| `name` | Nama objek menurut tag OSM `name` |

## Keterbatasan

Data hanya mencakup jalan yang memiliki tag OSM dan dapat dilalui pejalan kaki. Gang yang belum dipetakan tidak terhitung.

> Atribusi: © OpenStreetMap contributors (ODbL)
