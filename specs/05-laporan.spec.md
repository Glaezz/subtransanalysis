# Spesifikasi Laporan Akhir

## Tujuan

Menyusun laporan akhir Bab I–V berdasarkan hasil proyek, dengan angka yang dapat
ditelusuri ke file sumber dan referensi yang dapat diverifikasi.

## Konteks

Laporan bersifat individu dan diperiksa similarity-nya dengan batas maksimal
20%. Naskah sumber disimpan di `06_Laporan/draft_laporan_v2.md`; versi final
tersedia dalam format DOCX dan PDF. Daftar periksa verifikasi tersedia di
`06_Laporan/checklist_laporan.md`.

## Input

`01_Data/Metadata/*`, `04_Hasil_Analisis/dokumentasi_analisis.md`,
`04_Hasil_Analisis/Analisis_Lainnya/stat_*.csv`,
`02_Geodatabase/dokumentasi_database.md`, `05_WebGIS/README.md`, dan `PRD.md`.

## Struktur laporan

- **BAB I Pendahuluan:** latar belakang, rumusan masalah, maksud dan tujuan, dan
  manfaat.
- **BAB II Tinjauan Pustaka:** gambaran umum studi kasus, teori pendukung, dan
  penelitian terdahulu.
- **BAB III Metodologi:** lokasi penelitian, sumber dan jenis data, metode
  pengumpulan data, tools dan software, serta alur kerja dalam diagram Mermaid.
- **BAB IV Hasil dan Pembahasan:** pengumpulan dan pemrosesan data, hasil
  analisis berupa tabel dari CSV, interpretasi, dan pembahasan.
- **BAB V Kesimpulan dan Saran.**
- **Daftar Pustaka.**
- **Lampiran:** daftar tabel dan gambar yang disisipkan, termasuk nama file dan
  lokasinya.

## Aturan isi

1. **Angka** dikutip dari CSV atau dokumentasi dan ditandai sumbernya. Tidak ada
   angka yang tidak berasal dari file proyek.
2. **Referensi** harus dapat diverifikasi. Kutipan memuat penulis, tahun, judul,
   penerbit/DOI/URL, dan tanggal akses. Minimal lima sumber, dengan minimal dua
   jurnal atau artikel ilmiah.
3. Bagian interpretasi, kesimpulan, saran, dan keterbatasan ditulis sebagai
   pembahasan yang didukung hasil analisis, bukan sebagai pernyataan tanpa dasar.
4. Bab III bersifat faktual dan mengikuti konfigurasi, tag OSM, tools, serta
   urutan langkah yang benar-benar dipakai.
5. Bahasa Indonesia baku, netral, dan tidak memuat klaim berlebihan.
6. Keterbatasan data OSM, BPS, dan metode analisis dijelaskan.
7. Atribusi "© OpenStreetMap contributors (ODbL)" dan sumber BPS beserta tahun
   dicantumkan.

## Kriteria verifikasi

- Seluruh bab dan subbab tersedia dan berurutan.
- Setiap angka pada Bab IV memiliki penanda sumber file yang ada di repo.
- Tidak ada referensi atau kutipan yang tidak dapat diverifikasi.
- Diagram alur kerja Mermaid sesuai dengan program dan urutan proses yang
  sebenarnya.
- Format laporan memenuhi ketentuan: PDF, minimal 15 halaman di luar lampiran,
  Times New Roman 12 pt, spasi 1,5, dan minimal 5 referensi.
- Angka pada laporan, peta web, dan basis data konsisten.

## Di luar cakupan

Pembuatan format Word/PDF final, pencarian referensi nyata, interpretasi final,
dan pemeriksaan Turnitin. Proses tersebut dilakukan pada tahap verifikasi akhir.

## Kondisi yang memerlukan konfirmasi

Jika terdapat file input yang hilang atau angka antar-dokumen tidak konsisten,
ketidakkonsistenan dilaporkan dan tidak diselesaikan dengan memilih salah satu
angka secara diam-diam.
