# Spesifikasi Pengambilan, Pembersihan, dan Metadata Data OSM

## Tujuan

Menghasilkan layer dasar untuk wilayah studi, yaitu halte, kampus, permukiman,
jalan kaki, dan kelurahan, lengkap dengan metadata dan laporan kualitas data.

## Konteks

Wilayah studi dan konstanta didefinisikan di `scripts/config.py`. Seluruh
operasi geometri menggunakan EPSG:32749. Data mentah disimpan di
`01_Data/Raw_Data/`.

## Input

- Data OpenStreetMap melalui Overpass API menggunakan `osmnx` untuk
  `STUDY_AREAS`.
- Layer digitasi `permukiman_digitasi` atau `kampus_digitasi` di
  `01_Data/Processed_Data/layers.gpkg` jika sudah tersedia. Layer tersebut
  dipertahankan dan tidak ditimpa.

## Luaran

- `01_Data/Raw_Data/osm_halte.geojson`, `osm_kampus.geojson`,
  `osm_permukiman.geojson`, dan `osm_kelurahan.geojson` dalam EPSG:4326 sesuai
  data OSM.
- `01_Data/Processed_Data/layers.gpkg` dengan layer `halte`, `kampus`,
  `permukiman`, `kelurahan`, dan `jalan_walk` dalam EPSG:32749.
- `01_Data/Raw_Data/penduduk_kelurahan_TEMPLATE.csv` dengan kolom
  `kelurahan,jumlah_penduduk,luas_km2,tahun,sumber`. Kolom BPS dikosongkan untuk
  diisi dari publikasi BPS.
- `01_Data/Metadata/metadata_<layer>.md` untuk setiap layer, memuat judul,
  deskripsi, sumber, tanggal unduh, query/tag, lisensi, CRS, jenis geometri,
  jumlah fitur, daftar atribut, dan keterbatasan.
- `01_Data/Metadata/laporan_kualitas_data.md`.

## Langkah

1. Gabungkan `STUDY_AREAS` menjadi satu poligon wilayah studi.
2. **Halte:** ambil `highway=bus_stop` dan `public_transport=platform` dengan
   `bus=yes`. Hapus duplikat dengan `osm_id` yang sama dan duplikat titik yang
   berjarak kurang dari 15 m. Simpan atribut `name`, `operator`, `network`,
   `ref`, dan `route_ref` jika tersedia.
3. **Statistik layanan:** hitung halte yang memiliki `operator`, `network`, atau
   `name` yang mengandung "Suroboyo", "Semanggi", atau "Wira". Statistik ini
   dilaporkan, tetapi tidak dipakai sebagai filter tanpa keputusan eksplisit.
4. Ambil halte pada wilayah studi yang diperluas `NETWORK_MARGIN_M`. Tambahkan
   kolom `dalam_wilayah` untuk menandai halte di dalam batas studi.
5. **Kampus:** ambil `amenity=university|college`. Simpan poligon dan titik
   centroid, dengan atribut minimal `nama`.
6. **Permukiman:** ambil `landuse=residential`, perbaiki geometri tidak valid,
   lalu potong ke batas wilayah studi.
7. **Kelurahan:** periksa nilai `admin_level` yang tersedia dan pilih level
   kelurahan setelah verifikasi nama. Buat `kelurahan_id` berurutan dan kolom
   `kelurahan`.
8. **Jalan:** gunakan `ox.graph_from_polygon(..., network_type="walk")` pada
   area dan margin, lalu simpan ruas jalan sebagai layer `jalan_walk`.
9. Reproyeksi seluruh layer ke EPSG:32749, simpan ke GeoPackage, dan tulis
   metadata serta laporan kualitas data.

## Kriteria verifikasi

- `layers.gpkg` memuat kelima layer dan setiap layer memiliki minimal satu fitur.
- Seluruh layer menggunakan EPSG:32749 dan tidak memiliki geometri kosong atau
  tidak valid.
- Program dapat dijalankan dua kali dengan hasil yang sama; `Raw_Data` tidak
  ditimpa tanpa `--refresh`.
- Metadata tersedia untuk setiap layer dan seluruh bidang terisi.
- Template penduduk memuat satu baris per kelurahan dengan kolom BPS kosong.
- Laporan kualitas memuat jumlah fitur mentah dan olahan per layer, jumlah
  duplikat yang dihapus, frekuensi tag halte, dan persentase halte tanpa nama.
- Laporan kualitas memuat cakupan permukiman per kelurahan dan total.
- Laporan kualitas memuat daftar kampus yang ditemukan.
- Laporan kualitas memuat keterbatasan data OSM dan tanggal unduh.

## Di luar cakupan

Analisis spasial, pengisian data penduduk BPS, dan digitasi permukiman.

## Kondisi yang memerlukan konfirmasi

- Halte di wilayah studi dan margin kurang dari 15, atau tidak ada kampus.
- Cakupan permukiman total kurang dari 30% luas kelurahan atau tidak ada poligon
  `landuse=residential`. Pada kondisi ini, digitasi QGIS diperlukan.
- Tag `operator` atau `network` tidak memadai untuk membedakan layanan. Pilihan
  antara semua halte bus dan filter berbasis nama perlu diputuskan.
- Overpass gagal atau timeout berulang kali.
