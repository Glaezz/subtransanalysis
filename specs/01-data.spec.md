---
type: Spec
id: SPEC-01
title: Pengambilan, pembersihan, dan metadata data OSM
status: draft
depends_on: [SPEC-00]
sources: [scripts/01_fetch_osm.py]
---

## Tujuan
Menghasilkan layer dasar (halte, kampus, permukiman, jalan kaki, kelurahan) untuk wilayah studi, lengkap dengan metadata dan laporan kualitas data.

## Konteks
Baca `AGENTS.md` (terutama aturan 1, 3, CRS) dan `PRD.md` bagian 5. Wilayah studi dan konstanta ada di `scripts/config.py`.

## Input
- Overpass/OSM melalui `osmnx` untuk `STUDY_AREAS`.
- Opsional: layer digitasi manual `permukiman_digitasi` / `kampus_digitasi` di `01_Data/Processed_Data/layers.gpkg` (jika ada, **jangan ditimpa**; baca saja).

## Output (path persis)
- `01_Data/Raw_Data/osm_halte.geojson`, `osm_kampus.geojson`, `osm_permukiman.geojson`, `osm_kelurahan.geojson` (EPSG:4326, apa adanya dari OSM)
- `01_Data/Processed_Data/layers.gpkg` dengan layer: `halte`, `kampus`, `permukiman`, `kelurahan`, `jalan_walk` (semua EPSG:32749)
- `01_Data/Raw_Data/penduduk_kelurahan_TEMPLATE.csv` — kolom `kelurahan,jumlah_penduduk,luas_km2,tahun,sumber`, baris diisi nama kelurahan dari data, kolom lain **kosong** (mahasiswa mengisi dari BPS)
- `01_Data/Metadata/metadata_<layer>.md` per layer: judul, deskripsi, sumber, tanggal unduh, query/tag yang dipakai, lisensi (ODbL + atribusi), CRS, jenis geometri, jumlah fitur, daftar atribut dan artinya, keterbatasan
- `01_Data/Metadata/laporan_kualitas_data.md` (lihat TC-6 sampai TC-9)

## Langkah
1. Gabungkan `STUDY_AREAS` menjadi satu poligon wilayah studi.
2. **Halte:** ambil `highway=bus_stop` dan `public_transport=platform` dengan `bus=yes`. Hapus duplikat (titik < 15 m satu sama lain dari entitas yang sama; catat jumlah yang dihapus). Simpan tag `name`, `operator`, `network`, `ref`, `route_ref` bila ada.
3. **Filter halte:** hitung berapa halte yang punya `operator`/`network`/`name` yang mengandung "Suroboyo", "Semanggi", atau "Wira". Laporkan statistik ini. **Jangan memfilter diam-diam** (lihat "Berhenti dan tanya").
4. Ambil halte dari area wilayah studi **diperluas `NETWORK_MARGIN_M`** (halte di luar batas tetap bisa melayani permukiman di tepi). Beri kolom `dalam_wilayah` (bool).
5. **Kampus:** `amenity=university|college`. Poligon disimpan sebagai poligon plus kolom titik centroid; atribut minimal `nama`.
6. **Permukiman:** `landuse=residential`. Perbaiki geometri invalid, potong ke wilayah studi.
7. **Kelurahan:** batas administrasi. Periksa nilai `admin_level` yang tersedia dan pilih level kelurahan/desa dengan memeriksa nama-nama hasil (kemungkinan 8; verifikasi, jangan asumsi). Buat `kelurahan_id` berurutan dan `kelurahan`.
8. **Jalan:** `ox.graph_from_polygon(..., network_type="walk")` pada area + margin; simpan sebagai garis (edges) ke `jalan_walk`.
9. Reproyeksi semua ke EPSG:32749, simpan, tulis metadata dan laporan kualitas.

## Kriteria penerimaan
- [TC-1] `layers.gpkg` memuat kelima layer; tiap layer ≥ 1 fitur.
- [TC-2] Semua layer EPSG:32749; tidak ada geometri kosong/invalid.
- [TC-3] Jalankan ulang skrip dua kali → hasil sama dan `Raw_Data` tidak ditimpa tanpa `--refresh`.
- [TC-4] Metadata ada untuk setiap layer dengan semua bidang di atas terisi (tidak ada "TODO").
- [TC-5] File template penduduk berisi satu baris per kelurahan, kolom BPS kosong.
- [TC-6] Laporan kualitas memuat: jumlah fitur mentah vs olahan per layer; jumlah duplikat dihapus; ringkasan frekuensi tag halte (`operator`, `network`); persentase halte tanpa `name`.
- [TC-7] Laporan kualitas memuat **cakupan permukiman**: persentase luas kelurahan yang tertutup `landuse=residential` (per kelurahan + total).
- [TC-8] Laporan kualitas memuat daftar kampus yang ditemukan (nama).
- [TC-9] Laporan kualitas memuat keterbatasan data OSM (kelengkapan, tanggal unduh) dalam bahasa Indonesia yang bisa dikutip ke laporan akhir.

## Di luar cakupan
Analisis (SPEC-02), data penduduk BPS (manual), digitasi (manual).

## Berhenti dan tanya jika
- Halte < 15 di wilayah studi + margin, atau kampus = 0.
- Cakupan permukiman total < 30% dari luas kelurahan, atau tidak ada satu pun poligon `landuse=residential` (saran ke mahasiswa: digitasi manual di QGIS; ini sekaligus memenuhi syarat digitasi).
- Tag `operator`/`network` tidak memadai untuk membedakan layanan Suroboyo — tanyakan: pakai semua halte bus atau filter berdasar nama?
- Overpass gagal/timeout berulang kali.

## Prompt pembuka (salin ke opencode)
> Baca `AGENTS.md`, `PRD.md`, lalu kerjakan `specs/01-data.spec.md` sampai semua TC lulus. Jalankan skripnya, tampilkan hasil tiap TC, dan berhenti untuk bertanya jika ada kondisi di bagian "Berhenti dan tanya jika". Akhiri dengan ringkasan, asumsi, dan hal yang harus kuperiksa manual di QGIS.
