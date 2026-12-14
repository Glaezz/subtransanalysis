# Daftar Periksa Laporan Akhir

Dokumen ini digunakan pada tahap verifikasi laporan akhir sebelum berkas
dikumpulkan.

## 1. Ketentuan format

- [ ] Berkas final berformat **PDF**.
- [ ] Panjang **minimal 15 halaman**, tidak termasuk lampiran.
- [ ] Font **Times New Roman 12 pt**.
- [ ] Spasi **1,5**.
- [ ] Margin konsisten, misalnya 4-4-3-3 cm atau 2,5 cm pada semua sisi.
- [ ] Penomoran halaman tersedia, termasuk daftar isi, daftar tabel, dan daftar gambar.
- [ ] **Minimal 5 referensi** nyata dengan sitasi konsisten, misalnya APA 7.
- [ ] Similarity Turnitin **maksimal 20 %**.
- [ ] Bab I–V lengkap dan berurutan sesuai `draft_laporan_v2.md`.
- [ ] Atribusi "© OpenStreetMap contributors (ODbL)" tercantum di laporan.
- [x] Sumber data penduduk dan luas wilayah BPS 2026 disebutkan.
- [ ] Nama file dan folder mengikuti format
      `3125600002_FiezaRausyanAlGhifari_TugasAkhir_SIG`.

## 2. Bagian yang ditulis dengan kalimat sendiri

Bagian berikut ditulis ulang dan disesuaikan dengan gaya penulisan laporan:

- [ ] 1.1 Latar Belakang (3–5 paragraf).
- [ ] 1.2 Rumusan Masalah.
- [ ] 1.3 Maksud dan Tujuan.
- [ ] 1.4 Manfaat.
- [ ] 2.1 Gambaran Umum Studi Kasus.
- [ ] 2.2 Teori Pendukung dengan sitasi lengkap.
- [ ] 2.3 Penelitian Terdahulu (minimal 2 penelitian nyata).
- [ ] 4.3 Interpretasi (periksa tafsir dan hasil pada peta).
- [ ] 4.4 Pembahasan (termasuk keterbatasan).
- [ ] 5.1 Kesimpulan.
- [ ] 5.2 Saran.

Orisinalitas: naskah sumber dibaca, ditutup, lalu ditulis ulang dengan kalimat
sendiri. Angka pada naskah baru dicocokkan setelah penulisan selesai.

## 3. Referensi

- [ ] Setiap penanda referensi diganti dengan sitasi lengkap yang sudah
      diverifikasi: penulis, tahun, judul, penerbit/DOI/URL, dan tanggal akses.
- [ ] Minimal 5 sumber, dengan minimal 2 jurnal atau artikel ilmiah.
- [ ] Kata kunci pada Daftar Pustaka naskah sumber dihapus setelah sumber ditemukan.
- [ ] Sumber benar-benar membahas topik yang dikutip, bukan hanya memiliki judul serupa.
- [ ] Referensi mencakup ambang 400 m/800 m, *first-mile/last-mile*,
      buffer versus network, OSM/ODbL, PostGIS, dan Leaflet.

## 4. Angka dan konsistensi

- [ ] Setiap angka di Bab IV memiliki kode sumber `[S1]`–`[S7]` yang merujuk
      file di dalam repo.
- [ ] Angka laporan = angka `stat_ringkasan.csv` = angka panel peta web.
- [ ] Angka kunci berikut diperiksa terhadap `stat_ringkasan.csv`:
  - permukiman total 2.061,92 ha;
  - blindspot garis 400 m 943,96 ha (45,8 %), 800 m 336,38 ha (16,3 %);
  - blindspot jalan 400 m 1.513,51 ha (73,4 %), 800 m 884,58 ha (42,9 %).
- [ ] Angka 17,989 km² adalah jumlah poligon mentah yang saling tumpang tindih,
      bukan luas permukiman gabungan. Luas yang dipakai adalah 1.518,94 ha
      (gabungan OSM) + 542,98 ha (digitasi).
- [ ] Konversi desimal konsisten: tabel CSV memakai titik (943.96), laporan
      memakai koma (943,96).
- [ ] Jika data penduduk berubah, `scripts/03_load_postgis.py` dijalankan ulang
      dan hasil Query C digunakan; angka penduduk tidak diketik dari ingatan.

## 5. Gambar dan peta

- [x] `fig_3_1_lokasi.png` — peta lokasi 13 kelurahan.
- [x] `fig_3_2_alur.png` — diagram alur kerja.
- [x] `fig_4_1_buffer.png` — buffer 400 m dan 800 m.
- [x] `fig_4_2_blindspot_garis.png` — blindspot garis lurus 800 m.
- [x] `fig_4_3_blindspot_jalan.png` — service area dan blindspot jalan 800 m.
- [x] `fig_4_4_kampus.png` — status kampus (hijau/oranye/merah).
- [x] `fig_4_5_web_desktop.png` — tangkapan layar peta web desktop.
- [x] `fig_4_6_web_mobile.png` — tangkapan layar peta web ponsel.
- [x] `fig_4_7_postgis.png` — tabel dan Query C PostGIS.
- [x] `fig_4_8_digitasi.png` — hasil digitasi dibanding OSM.

Setiap gambar memuat judul, legenda, skala, panah utara untuk peta, dan sumber
data "© OpenStreetMap contributors (ODbL)".

## 6. Layout peta

- [x] Layout QGIS memuat judul, legenda, skala batang, panah utara, dan sumber;
      inset/logo kampus bersifat opsional.
- [x] Ekspor **PDF** dan **PNG minimal 300 DPI**.
- [x] Proyek `.qgz` disimpan di `07_Project_QGIS/`.
- [x] File layout disimpan di `03_Layout_Peta/`.

## 7. Web GIS

- [ ] `scripts/04_export_web.py` dijalankan setelah analisis berubah.
- [ ] Uji lokal dengan `python -m http.server` di `05_WebGIS/source_code`.
- [ ] Deploy ke GitHub Pages sesuai panduan di `05_WebGIS/README.md`.
- [ ] URL peta dicantumkan di bagian atas `05_WebGIS/README.md`.
- [ ] Uji di desktop dan ponsel: layer toggle, popup, legenda, pencarian,
      zoom/pan, dan panel angka.
- [ ] Tangkapan layar disimpan di `05_WebGIS/screenshot/`.
- [ ] Atribusi OSM terlihat pada peta.

## 8. Digitasi dan data penduduk

- [ ] Periksa 22 poligon `permukiman_digitasi` di QGIS dan rapikan bila diperlukan.
- [ ] Buka `01_Data/Processed_Data/kandidat_permukiman.*`, lalu digitasi area
      yang jelas permukiman dan belum tercakup.
- [x] Data penduduk dan luas wilayah per kelurahan dari BPS Kota Surabaya 2026
      sudah diisi di `01_Data/Raw_Data/penduduk_kelurahan.csv` (13 baris).
      Rincian ada di `01_Data/Metadata/metadata_penduduk.md`.
- [x] Nama kelurahan pada CSV sama dengan 13 nama di `stat_kelurahan.csv`.
- [x] `scripts/03_load_postgis.py` sudah dijalankan; view
      `v_kelurahan_penduduk` dibuat dan Query C berhasil.

## 9. Pemeriksaan akhir sebelum unggah

- [ ] Seluruh alur dapat dijalankan dari awal tanpa error.
- [ ] `02_Geodatabase/sig_uas_dump.sql` diperbarui setelah perubahan data.
- [ ] Tidak ada password atau kredensial di repo; hanya `.env` yang di-.gitignore.
- [ ] Tidak ada file lebih dari 50 MB yang ikut ter-commit.
- [ ] Nama struktur folder tidak diubah.
- [ ] PDF final, peta, tangkapan layar, dan `.qgz` berada di folder yang benar.
- [ ] Unggah ke Google Drive dengan izin akses yang dapat dibuka oleh penilai.
- [ ] Unggah sebelum **15 Desember 2026, 23.59 WIB** dengan target internal
      14 Desember 2026.
- [ ] Bukti unggah (tangkapan layar atau tautan) disimpan.
