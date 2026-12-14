# Metadata layer `halte`

**Judul:** Titik halte angkutan umum

**Deskripsi:** Titik halte bus/angkutan umum dari OpenStreetMap yang telah dideduplikasi dan ditandai posisinya terhadap wilayah studi.

| Bidang | Isi |
|---|---|
| Sumber | OpenStreetMap via Overpass API (osmnx) |
| Tanggal unduh | 2026-12-12 13:42 |
| Query / tag | highway=bus_stop; public_transport=platform + bus=yes |
| Lisensi | © OpenStreetMap contributors (ODbL) |
| CRS | EPSG:32749 (WGS 84 / UTM 49S, meter) |
| Jenis geometri | Point |
| Jumlah fitur | 226 |

## Daftar atribut

| Kolom | Arti |
|---|---|
| `osm_id` | ID fitur OpenStreetMap (node/way/relation) |
| `name` | Nama objek menurut tag OSM `name` |
| `operator` | Operator layanan menurut tag OSM `operator` |
| `network` | Nama jaringan layanan menurut tag OSM `network` |
| `ref` | Kode/nomor halte menurut tag OSM `ref` |
| `route_ref` | Nomor trayek yang melayani halte menurut tag OSM `route_ref` |
| `highway` | Kelas jalan menurut OSM (footway, residential, dan lainnya) |
| `public_transport` | Jenis fasilitas transportasi OSM (platform/stop_position) |
| `dalam_wilayah` | Bernilai benar jika halte berada di dalam batas wilayah studi, bukan pada margin |

## Keterbatasan

Data hanya mencakup halte yang sudah dipetakan di OSM. Halte tanpa tag layanan tidak dapat dibedakan menurut operator. Titik menunjukkan pusat geometri objek asli.

> Atribusi: © OpenStreetMap contributors (ODbL)
