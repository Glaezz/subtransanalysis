# Panduan Digitasi Permukiman (manual, QGIS)

Dokumen ini untuk dikerjakan **manual oleh mahasiswa**. Skrip tidak membuat layer ini.

## 1. Kenapa harus digitasi

`permukiman` dari OSM hanya menutupi **31,0 %** luas kelurahan (1.518,9 ha dari 4.902 ha).
Sisanya sebagian memang bukan permukiman (kampus, tambak, sawah, industri), tetapi
banyak kampung belum diberi tag `landuse=residential`. Kekosongan itu membuat analisis
blindspot (SPEC-02) salah hitung: area yang dihuni dianggap kosong.

Hasil digitasi juga memenuhi rubrik **digitasi ≥ 1 layer (20 %)**.

## 2. Layer yang dibuat

| Hal | Nilai |
|---|---|
| File | `01_Data/Processed_Data/layers.gpkg` |
| Nama layer | `permukiman_digitasi` |
| Geometri | Polygon / MultiPolygon |
| CRS | **EPSG:32749** (WGS 84 / UTM zona 49S, satuan meter) |
| Skema | sama dengan layer `permukiman`: `fid`, `osm_id`, `name`, `landuse`, `luas_m2` |

Layer ini **tidak pernah ditimpa** skrip lain. `01_fetch_osm.py` bahkan berhenti sendiri
bila menemukan fitur tanpa `osm_id` di layer `permukiman`, supaya hasil digitasi tidak
terhapus.

## 3. Cara membuat layer di QGIS

1. **Layer → Create Layer → New GeoPackage Layer**.
2. **Database**: pilih `01_Data/Processed_Data/layers.gpkg` (file yang sudah ada).
3. **Table name**: `permukiman_digitasi`.
4. **Geometry type**: `Polygon`. **CRS**: `EPSG:32749 - WGS 84 / UTM zone 49S`.
5. Tambahkan field:

| Field | Tipe | Panjang | Keterangan |
|---|---|---|---|
| `osm_id` | Text | 40 | **kosongkan** (hasil digitasi tidak punya ID OSM) |
| `name` | Text | 80 | isi nama permukiman (lihat aturan penamaan) |
| `landuse` | Text | 30 | default `residential` |
| `luas_m2` | Decimal | 20,2 | default ekspresi `$area` (otomatis, CRS meter) |

6. **Layer Properties → Attributes Form**: pasang default
   - `landuse` = `residential`
   - `luas_m2` = `$area`
7. **Layer Properties → Metadata → Abstract**: tulis
   `Digitasi manual batas permukiman dari citra Esri World Imagery, Desember 2026`.

## 4. Basemap

Jangan memakai OSM standar untuk menentukan batas (itu peta hasil mapping, bukan kondisi
lapangan, dan membuat kita cenderung menjiplak poligon yang sudah ada).

**Browser panel → XYZ Tiles → New Connection**:

- Name: `Esri World Imagery`
- URL: `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}`

Susunan layer yang enak dipakai:

| Urutan (atas → bawah) | Layer | Gaya |
|---|---|---|
| 1 | `permukiman_digitasi` | fill hijau 30 %, outline hijau |
| 2 | `kandidat_permukiman` | fill kuning 20 %, tanpa outline |
| 3 | `permukiman` | fill transparan, outline merah tebal |
| 4 | `kelurahan` | outline abu-abu putus-putus |
| 5 | Esri World Imagery | citra |

## 5. Aturan menggambar

1. Skala **1:2.000–1:5.000**, aktifkan **snapping** ke `permukiman` dan
   `permukiman_digitasi` (toleransi ±5 m).
2. Gambar **manual** di atas citra. Jangan copy-paste geometri poligon kandidat —
   kandidat hanya penunjuk arah.
3. Batas mengikuti **blok/jalan/gang/sungai** yang terlihat di citra, bukan kotak grid.
4. **Tidak boleh** tumpang tindih dengan `permukiman` lama atau antar fitur digitasi.
5. Tetap di dalam batas `kelurahan` wilayah studi.
6. Satu fitur = satu blok/kampung yang jelas. Kalau satu kandidat memuat dua kampung
   terpisah gang, pecah menjadi dua fitur.
7. **Definisi permukiman** (dipakai konsisten di laporan): kawasan terbangun campuran —
   perumahan, **ruko/toko, masjid, gereja, sekolah, puskesmas/RS, pasar**, lapangan dan
   taman lingkungan. **Bukan** permukiman: kampus, kawasan industri/gudang, tambak,
   sawah, tanah kosong, kuburan, air, rel/bandara, stadion besar.
   Mal/kompleks komersial yang menempel pada kampung **dibiarkan ikut** (total 46,2 ha
   atau 0,9 % wilayah studi); dicatat sebagai keterbatasan yang membuat luas blindspot
   sedikit *underestimate*.

## 6. Aturan penamaan (`name`)

Format: **`Permukiman <Kelurahan> <patokan>`**, huruf kecil mengikuti gaya nama yang
sudah ada, dan **unik per fitur**.

| Kondisi | Contoh |
|---|---|
| Ada patokan jalan/gang | `semolowaru utara jl mulyorejo` |
| Ada nomor RW | `nginden jangkungan rw 03` |
| Tidak tahu | `keputih 1`, `keputih 2` |
| Perumahan bernama | `villa kalijudan indah` (ikut nama yang ada) |

Jangan mengosongkan `name` dan jangan memberi semua fitur nama yang sama —
`name` muncul di popup peta web dan di tabel laporan.

## 7. Setelah selesai

Jalankan berurutan dari root repo:

```powershell
.\.venv\Scripts\python.exe scripts/01b_kandidat_permukiman.py
.\.venv\Scripts\python.exe scripts/01_fetch_osm.py
```

- `01b` mencetak **kenaikan cakupan per kelurahan** dan memperbarui daftar kandidat
  (area yang sudah didigitasi otomatis hilang dari daftar).
- `01_fetch_osm.py` membuktikan layer `permukiman` bisa dibuat ulang tanpa menghapus
  hasil digitasi.

Cek cepat di QGIS: layer `permukiman_digitasi` masih ada setelah skrip dijalankan.

## 8. Kalau ragu

- **Jangan** mengedit langsung layer `permukiman` (isinya berasal dari OSM dan akan
  dibuat ulang oleh skrip).
- **Jangan** menambahkan field baru (`luas_ha`, `sumber`, `catatan`) — cukup isi lewat
  metadata layer, supaya skema tetap sama dengan `permukiman`.
- Kalau QGIS menampilkan data lama setelah skrip dijalankan: klik kanan layer →
  **Reload** (atau tutup-buka proyek).
