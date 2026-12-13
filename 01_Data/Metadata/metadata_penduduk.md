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

- _Kecamatan Mulyorejo Dalam Angka 2026_ (Mulyorejo District in Figures 2026).
  https://surabayakota.bps.go.id/en/publication/2026/09/28/0574ff0963db6c5004166a96/mulyorejo-district-in-figures-2026.html
- _Kecamatan Sukolilo Dalam Angka 2026_ (Sukolilo District in Figures 2026).
  https://surabayakota.bps.go.id/en/publication/2026/09/28/e138c8da82d43c21dc69f397/sukolilo-district-in-figures-2026.html

Kolom `tahun` diisi 2026 mengikuti tahun publikasi. Angka penduduk dan luas
wilayah diambil dari tabel publikasi tersebut, bukan dikarang oleh skrip.

## Pemeriksaan yang sudah dilakukan

1. Semua 13 nama kelurahan di CSV cocok dengan `stat_kelurahan.csv`; skrip
   `03_load_postgis.py` akan berhenti bila ada nama yang tidak cocok.
2. Seluruh 13 nilai `luas_km2` cocok sampai dua desimal dengan luas implisit
   pada tabel kepadatan penduduk BPS tahun 2024 (penduduk dibagi kepadatan).
   Contoh: Gebang Putih 0,89 km²; Klampis Ngasem 1,77 km²; Keputih 21,22 km²;
   Medokan Semampir 1,90 km²; Dukuh Sutorejo 2,78 km²; Kalisari 5,55 km².
3. Jumlah penduduk 13 kelurahan = 203.876 jiwa. Setelah `scripts/03_load_postgis.py`
   dijalankan, view `v_kelurahan_penduduk` berisi 13 baris dan Query C berhasil.

## Catatan

- Luas BPS (48,65 km²) sedikit berbeda dari luas poligon OSM untuk wilayah yang
  sama (49,02 km²). Selisih 0,37 km² (0,8 %) berasal dari perbedaan batas.
  Kepadatan dalam laporan memakai luas BPS karena penduduknya data administrasi.
- Kepadatan yang dihitung adalah kepadatan bruto kelurahan. Angka ini tidak
  menunjukkan sebaran penduduk di dalam kelurahan.
- Data penduduk dan luas wilayah bukan data OpenStreetMap. Atribusi OSM
  (© OpenStreetMap contributors, ODbL) hanya berlaku untuk layer spasial.
