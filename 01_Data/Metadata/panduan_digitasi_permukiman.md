# Panduan Digitasi Permukiman di QGIS

Panduan ini menjelaskan prosedur pembuatan layer `permukiman_digitasi`, yaitu layer poligon permukiman yang dilengkapi melalui digitasi visual di QGIS. Layer ini disimpan terpisah dari layer `permukiman` yang berasal dari OpenStreetMap.

## 1. Latar belakang

Layer `permukiman` dari OpenStreetMap mencakup **31,0 %** luas kelurahan (1.518,9 ha dari 4.902 ha). Sebagian area lainnya memang bukan permukiman, seperti kampus, tambak, sawah, dan industri. Namun, beberapa kampung belum memiliki tag `landuse=residential`. Kekosongan tersebut membuat analisis blindspot dapat menghitung area yang dihuni sebagai area kosong.

Digitasi ini menambahkan poligon permukiman yang belum terwakili oleh tag OSM. Hasilnya digunakan sebagai sumber tambahan pada analisis jangkauan halte.

## 2. Spesifikasi layer

| Hal | Nilai |
|---|---|
| File | `01_Data/Processed_Data/layers.gpkg` |
| Nama layer | `permukiman_digitasi` |
| Geometri | Polygon / MultiPolygon |
| CRS | **EPSG:32749** (WGS 84 / UTM zona 49S, satuan meter) |
| Skema | `fid`, `osm_id`, `name`, `landuse`, `luas_m2` |

Layer ini diproduksi melalui QGIS dan tidak termasuk dalam pipeline pembaruan OSM. Prosedur pembaruan OSM mempertahankan fitur tanpa `osm_id` agar hasil digitasi tidak terhapus.

## 3. Pembuatan layer di QGIS

1. Buka **Layer → Create Layer → New GeoPackage Layer**.
2. Pilih **Database**: `01_Data/Processed_Data/layers.gpkg`.
3. Isi **Table name**: `permukiman_digitasi`.
4. Pilih **Geometry type**: `Polygon`; **CRS**: `EPSG:32749 - WGS 84 / UTM zone 49S`.
5. Tambahkan field berikut.

| Field | Tipe | Panjang | Keterangan |
|---|---|---|---|
| `osm_id` | Text | 40 | Dikosongkan karena hasil digitasi tidak memiliki ID OSM |
| `name` | Text | 80 | Nama permukiman; lihat aturan penamaan |
| `landuse` | Text | 30 | Nilai default `residential` |
| `luas_m2` | Decimal | 20,2 | Nilai default `$area` (dihitung dalam CRS meter) |

6. Pada **Layer Properties → Attributes Form**, tetapkan nilai default:
   - `landuse` = `residential`
   - `luas_m2` = `$area`

7. Pada **Layer Properties → Metadata → Abstract**, tulis:
   `Digitasi batas permukiman dari citra Esri World Imagery, Desember 2026`.

## 4. Basemap

Basemap OSM menampilkan hasil pemetaan, bukan kondisi visual permukaan. Untuk menentukan batas permukiman, gunakan citra satelit agar poligon tidak menyalin geometri OSM yang sudah ada.

Langkah menambahkan basemap:

**Browser panel → XYZ Tiles → New Connection**

- Name: `Esri World Imagery`
- URL: `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}`

Susunan layer untuk digitasi:

| Urutan (atas → bawah) | Layer | Gaya |
|---|---|---|
| 1 | `permukiman_digitasi` | fill hijau 30 %, outline hijau |
| 2 | `kandidat_permukiman` | fill kuning 20 %, tanpa outline |
| 3 | `permukiman` | fill transparan, outline merah tebal |
| 4 | `kelurahan` | outline abu-abu putus-putus |
| 5 | Esri World Imagery | citra |

## 5. Aturan digitasi

1. Gunakan skala **1:2.000–1:5.000** dan aktifkan **snapping** ke `permukiman` serta `permukiman_digitasi` dengan toleransi ±5 m.
2. Gambar batas di atas citra. Poligon `kandidat_permukiman` hanya menjadi penunjuk area, bukan geometri yang disalin.
3. Batas mengikuti **blok, jalan, gang, atau sungai** yang terlihat pada citra, bukan kotak grid.
4. Poligon tidak boleh tumpang tindih dengan `permukiman` lama atau dengan fitur digitasi lain.
5. Seluruh fitur berada di dalam batas `kelurahan` wilayah studi.
6. Satu fitur mewakili satu blok atau kampung yang jelas. Jika satu kandidat memuat dua kampung yang terpisah oleh gang, buat dua fitur.
7. **Definisi permukiman** yang dipakai konsisten: kawasan terbangun campuran yang mencakup perumahan, ruko/toko, masjid, gereja, sekolah, puskesmas/rumah sakit, pasar, lapangan, dan taman lingkungan. Kampus, kawasan industri/gudang, tambak, sawah, tanah kosong, kuburan, air, rel/bandara, dan stadion besar tidak termasuk.
   Mal atau kompleks komersial yang menempel pada kampung tetap dimasukkan. Area ini mencakup 46,2 ha atau 0,9 % wilayah studi dan dicatat sebagai keterbatasan yang membuat luas blindspot sedikit *underestimate*.

## 6. Aturan penamaan

Format nama: **`Permukiman <Kelurahan> <patokan>`**, menggunakan huruf kecil mengikuti gaya nama yang sudah ada, dan unik untuk setiap fitur.

| Kondisi | Contoh |
|---|---|
| Ada patokan jalan/gang | `semolowaru utara jl mulyorejo` |
| Ada nomor RW | `nginden jangkungan rw 03` |
| Tidak ada patokan | `keputih 1`, `keputih 2` |
| Perumahan bernama | `villa kalijudan indah` |

Kolom `name` harus terisi dan tidak boleh sama untuk semua fitur. Nilai ini muncul di popup peta web dan tabel laporan.

## 7. Validasi setelah digitasi

Jalankan dari root repo:

```powershell
.\.venv\Scripts\python.exe scripts/01b_kandidat_permukiman.py
.\.venv\Scripts\python.exe scripts/01_fetch_osm.py
```

- `01b_kandidat_permukiman.py` mencetak kenaikan cakupan per kelurahan dan memperbarui daftar kandidat. Area yang sudah didigitasi akan hilang dari daftar kandidat.
- `01_fetch_osm.py` memastikan layer `permukiman` dapat dibuat ulang tanpa menghapus hasil digitasi.

Pemeriksaan akhir di QGIS: layer `permukiman_digitasi` masih tersedia setelah proses pembaruan dijalankan.

## 8. Batasan dan penanganan

- Layer `permukiman` tidak diedit langsung karena berasal dari OSM dan akan diperbarui oleh proses pemutakhiran data.
- Skema layer dipertahankan. Field tambahan seperti `luas_ha`, `sumber`, atau `catatan` tidak ditambahkan; informasi tersebut dicatat pada metadata layer.
- Jika QGIS menampilkan data lama setelah proses pembaruan, muat ulang layer melalui klik kanan → **Reload** atau tutup dan buka kembali proyek.
