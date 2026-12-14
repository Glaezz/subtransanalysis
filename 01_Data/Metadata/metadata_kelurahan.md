# Metadata layer `kelurahan`

**Judul:** Batas administrasi kelurahan

**Deskripsi:** Batas administrasi tingkat kelurahan di wilayah studi dengan kunci `kelurahan_id` untuk join atribut.

| Bidang | Isi |
|---|---|
| Sumber | OpenStreetMap via Overpass API (osmnx) |
| Tanggal unduh | 2026-12-12 13:48 |
| Query / tag | boundary=administrative, admin_level=7 (dipilih setelah verifikasi nama) |
| Lisensi | © OpenStreetMap contributors (ODbL) |
| CRS | EPSG:32749 (WGS 84 / UTM 49S, meter) |
| Jenis geometri | MultiPolygon, Polygon |
| Jumlah fitur | 13 |

## Daftar atribut

| Kolom | Arti |
|---|---|
| `osm_id` | ID fitur OpenStreetMap (node/way/relation) |
| `kelurahan_id` | ID berurutan untuk join atribut (1..n) |
| `kelurahan` | Nama kelurahan menurut OSM |
| `luas_m2` | Luas geometri dalam meter persegi (dihitung di EPSG:32749) |

## Keterbatasan

Batas dan nama kelurahan mengikuti data OSM. Perbedaan ejaan atau batas dengan data administrasi resmi dicatat pada laporan kualitas data.

> Atribusi: © OpenStreetMap contributors (ODbL)
