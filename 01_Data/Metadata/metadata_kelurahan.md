# Metadata layer `kelurahan`

**Judul:** Batas kelurahan

**Deskripsi:** Batas administrasi tingkat kelurahan di wilayah studi, dengan kunci kelurahan_id untuk join atribut.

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
| `kelurahan_id` | ID kelurahan berurutan buatan skrip (1..n) |
| `kelurahan` | Nama kelurahan tanpa awalan 'Kelurahan ' |
| `osm_id` | ID fitur OpenStreetMap (node/way/relation) |
| `luas_m2` | Luas geometri dalam meter persegi (dihitung di EPSG:32749) |

## Keterbatasan

Batas OSM dapat berbeda sedikit dari batas resmi pemerintah/BPS. Luas bersifat perkiraan.

> Atribusi wajib: © OpenStreetMap contributors (ODbL)
