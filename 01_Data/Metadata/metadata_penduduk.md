# Metadata Data Penduduk dan Luas Wilayah

Berkas: `01_Data/Raw_Data/penduduk_kelurahan.csv`

## Isi

- 13 baris, satu baris per kelurahan di wilayah studi.
- Kolom: `kelurahan`, `jumlah_penduduk`, `luas_km2`, `tahun`, `sumber`.
- Total penduduk: **203.876 jiwa**.
- Total luas 13 kelurahan menurut BPS: **48,65 km²**.
- Kepadatan agregat: **4.191 jiwa/km²** (203.876 / 48,65, dibulatkan).

## Sumber

Badan Pusat Statistik (BPS) Kota Surabaya, publikasi tahun 2026:

- *Kecamatan Mulyorejo Dalam Angka 2026* (Mulyorejo District in Figures 2026).
  https://surabayakota.bps.go.id/en/publication/2026/09/28/0574ff0963db6c5004166a96/mulyorejo-district-in-figures-2026.html
- *Kecamatan Sukolilo Dalam Angka 2026* (Sukolilo District in Figures 2026).
  https://surabayakota.bps.go.id/en/publication/2026/09/28/e138c8da82d43c21dc69f397/sukolilo-district-in-figures-2026.html

Kolom `tahun` diisi 2026 mengikuti tahun publikasi. Angka penduduk dan luas wilayah bersumber dari tabel publikasi BPS.

## Validasi data

1. Seluruh 13 nama kelurahan pada CSV cocok dengan `stat_kelurahan.csv`. Nama yang tidak cocok akan dilaporkan pada proses impor, tanpa pemetaan nama secara otomatis.
2. Seluruh 13 nilai `luas_km2` cocok sampai dua desimal dengan luas implisit pada tabel kepadatan penduduk BPS tahun 2024 (penduduk dibagi kepadatan). Contoh: Gebang Putih 0,89 km²; Klampis Ngasem 1,77 km²; Keputih 21,22 km²; Medokan Semampir 1,90 km²; Dukuh Sutorejo 2,78 km²; Kalisari 5,55 km².
3. Jumlah penduduk 13 kelurahan adalah 203.876 jiwa. Program `03_load_postgis.py` membuat view `v_kelurahan_penduduk` berisi 13 baris; Query C pada dokumentasi database berhasil dijalankan.

## Catatan

- Luas BPS (48,65 km²) sedikit berbeda dari luas poligon OSM untuk wilayah yang sama (49,02 km²). Selisih 0,37 km² (0,8 %) berasal dari perbedaan batas. Kepadatan dalam laporan menggunakan luas BPS karena penduduk merupakan data administrasi.
- Kepadatan yang dihitung adalah kepadatan bruto kelurahan. Angka ini tidak menunjukkan sebaran penduduk di dalam kelurahan.
- Data penduduk dan luas wilayah bukan data OpenStreetMap. Atribusi OSM (© OpenStreetMap contributors, ODbL) hanya berlaku untuk layer spasial.
