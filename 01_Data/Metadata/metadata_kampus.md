# Metadata layer `kampus`

**Judul:** Area kampus

**Deskripsi:** Kampus (`university`/`college`) di wilayah studi berupa poligon asli OSM, atau buffer 50 m jika OSM hanya menyediakan titik.

| Bidang | Isi |
|---|---|
| Sumber | OpenStreetMap via Overpass API (osmnx) |
| Tanggal unduh | 2026-12-12 13:48 |
| Query / tag | amenity=university; amenity=college |
| Lisensi | © OpenStreetMap contributors (ODbL) |
| CRS | EPSG:32749 (WGS 84 / UTM 49S, meter) |
| Jenis geometri | Polygon |
| Jumlah fitur | 32 |

## Daftar atribut

| Kolom | Arti |
|---|---|
| `osm_id` | ID fitur OpenStreetMap (node/way/relation) |
| `nama` | Nama kampus dari tag `name`; bernilai `tanpa nama` jika OSM tidak mengisinya |
| `amenity` | Jenis fasilitas OSM (university/college) |
| `geometri_asal` | Asal geometri: poligon OSM atau titik OSM yang dibuffer 50 m |
| `centroid_x` | Koordinat X titik pusat poligon (EPSG:32749, meter) |
| `centroid_y` | Koordinat Y titik pusat poligon (EPSG:32749, meter) |

## Keterbatasan

Sebagian kampus hanya dipetakan sebagai titik. Buffer 50 m merupakan penanda lokasi, bukan luas kampus sebenarnya.

> Atribusi: © OpenStreetMap contributors (ODbL)
