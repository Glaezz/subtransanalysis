# Checklist Laporan Akhir (manual)

Berkas ini menemani `06_Laporan/draft_laporan.md`. Semua item di bawah
dikerjakan **manual oleh mahasiswa** sebelum PDF dikumpulkan.

## 1. Format wajib (sesuai instruksi dosen)

- [ ] Berkas final berformat **PDF**.
- [ ] Panjang **minimal 15 halaman**, tidak termasuk lampiran.
- [ ] Font **Times New Roman 12 pt**.
- [ ] Spasi **1,5**.
- [ ] Margin wajar dan konsisten (mis. 4-4-3-3 cm atau 2,5 cm semua sisi —
      ikuti panduan kampus).
- [ ] Penomoran halaman ada; daftar isi, daftar tabel, daftar gambar.
- [ ] **Minimal 5 referensi** nyata, sitasi konsisten (mis. APA 7).
- [ ] Similarity Turnitin **maksimal 20 %**.
- [ ] Bab I–V lengkap dan berurutan sesuai `draft_laporan_v2.md`.
- [ ] Atribusi "© OpenStreetMap contributors (ODbL)" tercantum di laporan.
- [x] Sumber data penduduk dan luas wilayah BPS 2026 disebutkan.
- [ ] Nama file dan folder sesuai format
      `[NIM]_[Nama_Mahasiswa]_TugasAkhir_SIG`.

## 2. Bagian yang wajib ditulis ulang (bukan copy-paste)

Semua bagian yang perlu dibaca ulang dan disesuaikan dengan gayamu di `draft_laporan_v2.md`:

- [ ] 1.1 Latar Belakang (3–5 paragraf, bahasa sendiri).
- [ ] 1.2 Rumusan Masalah.
- [ ] 1.3 Maksud dan Tujuan.
- [ ] 1.4 Manfaat.
- [ ] 2.1 Gambaran Umum Studi Kasus.
- [ ] 2.2 Teori Pendukung (pakai `[REF-n]`).
- [ ] 2.3 Penelitian Terdahulu (minimal 2 penelitian nyata).
- [ ] 4.3 Interpretasi (periksa tafsir dan tanda `[PERIKSA]` di peta).
- [ ] 4.4 Pembahasan (termasuk keterbatasan).
- [ ] 5.1 Kesimpulan.
- [ ] 5.2 Saran.

Tips anti-plagiarisme: baca draf, tutup file, tulis ulang dengan kalimat
sendiri, baru cocokkan angkanya. Jangan mengandalkan parafrase otomatis.

## 3. Referensi

- [ ] Ganti setiap `[REF-1]` … `[REF-6]` dengan sitasi lengkap yang sudah
      diverifikasi (penulis, tahun, judul, penerbit/DOI/URL, tanggal akses).
- [ ] Minimal 5 sumber; disarankan minimal 2 jurnal/artikel ilmiah.
- [ ] Kata kunci di Daftar Pustaka draf hanya alat bantu — **hapus** setelah
      sumber ditemukan.
- [ ] Pastikan sumber benar-benar membahas topiknya (jangan hanya cocok judul).
- [ ] Cantumkan referensi untuk ambang 400 m/800 m, first-mile/last-mile,
      buffer vs network, OSM/ODbL, PostGIS, dan Leaflet.

## 4. Angka dan konsistensi

- [ ] Setiap angka di Bab IV punya kode sumber `[S1]`–`[S7]`; kode itu
      merujuk file yang ada di repo.
- [ ] Angka laporan = angka `stat_ringkasan.csv` = angka panel peta web.
- [ ] Cek angka kunci berikut (semua dari `stat_ringkasan.csv`):
  - permukiman total 2.061,92 ha;
  - blindspot garis 400 m 943,96 ha (45,8 %), 800 m 336,38 ha (16,3 %);
  - blindspot jalan 400 m 1.513,51 ha (73,4 %), 800 m 884,58 ha (42,9 %).
- [ ] Jangan mengutip 17,989 km² dari laporan kualitas data sebagai luas
      permukiman analisis; itu jumlah poligon mentah yang tumpang tindih.
      Gunakan 1.518,94 ha (luas gabungan OSM) + 542,98 ha digitasi.
- [ ] Konversi desimal: tabel CSV memakai titik (943.96); laporan memakai
      koma (943,96). Jangan tertukar.
- [ ] Jika data penduduk sudah diisi, jalankan ulang
      `scripts/03_load_postgis.py`, lalu salin hasil Query C; jangan mengetik
      angka penduduk dari ingatan.

## 5. Gambar dan peta (sudah dibuat otomatis; cek visual)

- [x] `fig_3_1_lokasi.png` — peta lokasi 13 kelurahan.
- [x] `fig_3_2_alur.png` — diagram alur kerja (otomatis).
- [x] `fig_4_1_buffer.png` — buffer 400 m dan 800 m.
- [x] `fig_4_2_blindspot_garis.png` — blindspot garis lurus 800 m.
- [x] `fig_4_3_blindspot_jalan.png` — service area + blindspot jalan 800 m.
- [x] `fig_4_4_kampus.png` — status kampus (hijau/oranye/merah).
- [x] `fig_4_5_web_desktop.png` — screenshot peta web desktop.
- [x] `fig_4_6_web_mobile.png` — screenshot peta web ponsel.
- [x] `fig_4_7_postgis.png` — tabel dan Query C PostGIS (otomatis).
- [x] `fig_4_8_digitasi.png` — hasil digitasi dibanding OSM.

Setiap gambar wajib punya: judul, legenda, skala, panah utara (untuk peta),
dan sumber data ("© OpenStreetMap contributors (ODbL)").

## 6. Layout peta (rubrik visualisasi)

- [x] Layout di QGIS: judul, legenda, skala batang, panah utara, sumber,
      inset/logo kampus (opsional).
- [x] Ekspor **PDF** dan **PNG minimal 300 DPI**.
- [x] Simpan proyek `.qgz` di `07_Project_QGIS/`.
- [x] File layout di `03_Layout_Peta/`.

## 7. Web GIS (rubrik web)

- [ ] Jalankan `scripts/04_export_web.py` setelah analisis berubah.
- [ ] Uji lokal: `python -m http.server` di `05_WebGIS/source_code`.
- [ ] Deploy ke GitHub Pages (langkah di `05_WebGIS/README.md`).
- [ ] Isi URL peta di bagian atas `05_WebGIS/README.md`.
- [ ] Uji di desktop dan ponsel: layer toggle, popup, legenda, pencarian,
      zoom/pan, panel angka.
- [ ] Simpan screenshot ke `05_WebGIS/screenshot/`.
- [ ] Pastikan atribusi OSM terlihat di peta.

## 8. Digitasi dan data penduduk (pekerjaan manual)

- [ ] Periksa 22 poligon `permukiman_digitasi` di QGIS; rapikan bila perlu.
- [ ] Buka `01_Data/Processed_Data/kandidat_permukiman.*`; digitasi area yang
      jelas permukiman dan belum tercakup (bukti metode + rubrik digitasi).
- [x] Data penduduk dan luas wilayah per kelurahan dari BPS Kota Surabaya 2026
      sudah diisi di `01_Data/Raw_Data/penduduk_kelurahan.csv` (13 baris).
      Rincian ada di `01_Data/Metadata/metadata_penduduk.md`.
- [x] Nama kelurahan di CSV sudah sama persis dengan 13 nama di
      `stat_kelurahan.csv`.
- [x] `scripts/03_load_postgis.py` sudah dijalankan; view
      `v_kelurahan_penduduk` dibuat dan Query C berhasil.

## 9. Pemeriksaan akhir sebelum unggah

- [ ] Semua skrip bisa dijalankan dari nol tanpa error (lihat pesan
      "Semua TC LULUS" di tiap skrip).
- [ ] `02_Geodatabase/sig_uas_dump.sql` diperbarui setelah perubahan data.
- [ ] Tidak ada password/kredensial di repo (hanya `.env`, yang di-.gitignore).
- [ ] Tidak ada file > 50 MB yang ikut ter-commit.
- [ ] Struktur folder tidak diubah namanya.
- [ ] PDF final, peta, screenshot, dan `.qgz` ada di folder yang benar.
- [ ] Upload ke Google Drive dengan izin akses yang bisa dibuka dosen.
- [ ] Unggah sebelum **15 Desember 2026, 23:59 WIB** (target internal: 14
      Desember).
- [ ] Simpan bukti unggah (screenshot/link).
