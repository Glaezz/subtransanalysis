# Metadata layer `jalan_walk`

**Judul:** Jaringan jalan kaki

**Deskripsi:** Ruas jalan yang dapat dilalui pejalan kaki, dipakai untuk analisis network service area pada SPEC-02.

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
| `key` | Kunci ruas (jika ada beberapa ruas antara u dan v) |
| `panjang_m` | Panjang ruas jalan dalam meter (atribut 'length' osmnx) |
| `highway` | Kelas jalan menurut OSM (footway, residential, dll.) |
| `name` | Nama objek menurut tag OSM 'name' |

## Keterbatasan

Hanya jalan bertag OSM yang dapat dilalui pejalan kaki; gang yang belum dipetakan tidak terhitung.

> Atribusi wajib: © OpenStreetMap contributors (ODbL)
