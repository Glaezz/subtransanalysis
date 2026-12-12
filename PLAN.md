# PLAN — Urutan Pengerjaan UAS SIG

Legenda: 🤖 = didelegasikan ke AI agent (opencode) · 🧑 = dikerjakan manual · ✅ = titik cek wajib sebelum lanjut

> **Perhatikan tanggal:** instruksi dosen menulis "Senin, 15 Desember 2026", tetapi 15 Desember 2026 jatuh pada **Selasa**. Tanyakan ke dosen (WhatsApp/email atau diskusi Jumat). **Target aman: semua selesai Senin 14 Desember malam.**
> Telat = −10 poin.

## Cara memakai paket ini
1. Salin isi folder ini ke folder kerja, rename folder root menjadi `[NIM]_[Nama_Mahasiswa]_TugasAkhir_SIG`.
2. Buka folder itu di opencode. `AGENTS.md` otomatis menjadi konteks umum agent.
3. Untuk tiap tahap 🤖: tempel **prompt pembuka** (ada di bawah tiap spec dan di tabel ini), biarkan agent bekerja, lalu lakukan ✅ sebelum lanjut.
4. `git init` + commit setelah tiap tahap selesai (agar mudah kembali).

## Urutan kerja

| # | Tahap | Siapa | Output | Cek (✅) |
|---|---|---|---|---|
| 0 | Instal QGIS (selesai), PostgreSQL+PostGIS, pgAdmin; buat database `sig_uas`, jalankan `CREATE EXTENSION postgis;`; salin `.env.example` → `.env` | 🧑 | DB siap | `SELECT postgis_version();` berhasil |
| 1 | Setup lingkungan Python & konfigurasi | 🤖 `specs/00-setup.spec.md` | `config.py`, `requirements.txt`, `check_env.py` | TC lulus; koneksi DB OK |
| 2 | Konfirmasi ke dosen: PostGIS boleh sebagai pengganti .gdb? wilayah studi? hari deadline? | 🧑 | Jawaban dosen | Catat jawabannya |
| 3 | Ambil & bersihkan data OSM, metadata, laporan kualitas | 🤖 `specs/01-data.spec.md` | `layers.gpkg`, metadata, template CSV | ✅ **Buka `layers.gpkg` di QGIS**: halte pas di jalan? kampus lengkap? permukiman cukup? Baca `laporan_kualitas_data.md` |
| 4 | Unduh data penduduk kelurahan dari BPS Kota Surabaya, isi `penduduk_kelurahan.csv` (salin dari TEMPLATE; catat tahun & sumber) | 🧑 | `penduduk_kelurahan.csv` | Nama kelurahan cocok dengan template |
| 5 | **Digitasi** ≥1 layer di QGIS (mis. permukiman yang kosong di OSM, atau poligon kampus) dengan basemap citra; simpan sebagai layer `*_digitasi` di `layers.gpkg` | 🧑 | Layer digitasi | Atribut terisi, CRS 32749, tidak ada poligon tumpang tindih |
| 6 | Analisis: buffer, overlay, network service area, statistik, dokumentasi | 🤖 `specs/02-analisis.spec.md` | `analysis.gpkg`, CSV, `dokumentasi_analisis.md` | ✅ Ulangi **buffer 400/800 manual** di QGIS (Processing Toolbox → Buffer, dissolve) dan bandingkan luasnya dengan skrip. Screenshot parameter untuk laporan |
| 7 | PostGIS: muat data, join, query, dokumentasi | 🤖 `specs/03-postgis.spec.md` | SQL, dokumentasi, dump | ✅ Jalankan tiap query di pgAdmin/QGIS DB Manager, **screenshot hasil join & query** → `02_Geodatabase/` |
| 8 | Web GIS: ekspor GeoJSON & buat peta web | 🤖 `specs/04-webgis.spec.md` | `05_WebGIS/source_code/` | ✅ Jalankan lokal, coba semua toggle, popup, search. Cek di HP |
| 9 | Deploy ke GitHub Pages; screenshot desktop & mobile (DevTools → device toolbar) | 🧑 | URL online, screenshot | URL terbuka dari perangkat lain; isi URL di README |
| 10 | **Layout peta di QGIS:** peta utama + peta hasil analisis (judul, legenda, skala grafik & numerik, north arrow, grid koordinat, sumber data/atribusi); ekspor PDF + PNG ≥300 DPI; simpan `.qgz` | 🧑 | `03_Layout_Peta/`, `07_Project_QGIS/` | Layout lengkap sesuai daftar rubrik; `.qgz` bisa dibuka ulang (path relatif) |
| 11 | Draf laporan | 🤖 `specs/05-laporan.spec.md` | `draft_laporan.md`, `checklist_laporan.md` | Tidak ada angka/referensi yang tak berasal dari file |
| 12 | **Tulis laporan final:** tulis ulang dengan kata-katamu, isi `[ISI MANUAL]`, cari ≥5 referensi nyata, sisipkan peta & screenshot; Word → PDF (≥15 hlm, TNR 12, spasi 1,5) | 🧑 | `06_Laporan/Laporan_Akhir_SIG_[NIM]_[Nama].pdf` | Baca ulang semua; kamu bisa menjelaskan tiap angka dan langkah |
| 13 | Rapikan folder sesuai struktur dosen, upload ke Google Drive, buka link dari akun lain untuk memastikan akses | 🧑 | Folder Drive | Struktur & nama sama persis |

## Jadwal (hari ini Rabu 9 Desember)

| Hari | Target |
|---|---|
| **Rabu 9** | Tahap 0, 1, 2 (kirim pertanyaan ke dosen), 3. Mulai tahap 4 |
| **Kamis 10** | Tahap 4 selesai, 5 (digitasi), 6 (analisis + verifikasi manual) |
| **Jumat 11** | Tahap 7 (PostGIS + screenshot), 8 mulai. **15:00–16:00 diskusi online dosen** — manfaatkan untuk konfirmasi |
| **Sabtu 12** | Tahap 8 selesai, 9 (deploy), 10 (layout peta) |
| **Minggu 13** | Tahap 11, 12 (laporan — porsi terbesar) |
| **Senin 14** | Selesaikan tahap 12, 13; cek ulang checklist PRD §11; **kirim malam ini** |
| Selasa 15 | Cadangan (hanya jika dosen mengonfirmasi tenggat Selasa) |

Jika tertinggal: buang fitur opsional (klik-peta Turf.js), perkecil wilayah studi, dan jangan korbankan laporan.

## Prompt pembuka per tahap

**Tahap 1 (SPEC-00)**
> Baca `AGENTS.md` dan `PRD.md`, lalu kerjakan `specs/00-setup.spec.md` sampai semua TC lulus. Tampilkan hasil tiap TC dan hal yang perlu kuperiksa manual.

**Tahap 3 (SPEC-01)**
> Baca `AGENTS.md`, `PRD.md`, lalu kerjakan `specs/01-data.spec.md` sampai semua TC lulus. Jalankan skripnya, tampilkan hasil tiap TC, dan berhenti untuk bertanya jika ada kondisi di bagian "Berhenti dan tanya jika". Akhiri dengan ringkasan, asumsi, dan hal yang harus kuperiksa manual di QGIS.

**Tahap 6 (SPEC-02)**
> Baca `AGENTS.md`, `PRD.md`, lalu kerjakan `specs/02-analisis.spec.md`. Pastikan SPEC-01 sudah selesai dan `layers.gpkg` sudah kuperiksa. Jalankan skrip, tampilkan hasil TC-1 sampai TC-8 dan tabel angka kunci. Jelaskan setiap langkah kode dalam bahasa sederhana supaya aku paham. Berhenti dan tanya jika ada kondisi di "Berhenti dan tanya jika".

**Tahap 7 (SPEC-03)**
> Baca `AGENTS.md`, `PRD.md`, lalu kerjakan `specs/03-postgis.spec.md`. SPEC-01 dan SPEC-02 sudah selesai; PostGIS sudah terpasang dan `.env` sudah kuisi. Buat skrip, SQL, dan dokumentasinya, jalankan, dan tampilkan hasil TC-1 sampai TC-8. Jelaskan tiap query dengan bahasa sederhana. Jangan mengisi data penduduk sendiri.

**Tahap 8 (SPEC-04)**
> Baca `AGENTS.md`, `PRD.md`, lalu kerjakan `specs/04-webgis.spec.md`. Hasil analisis dari SPEC-02 sudah ada. Buat skrip ekspor dan web map, jalankan server lokal, dan tampilkan hasil TC-1 sampai TC-9. Fitur opsional hanya jika semua TC wajib lulus. Kodenya harus sederhana dan berkomentar bahasa Indonesia supaya aku bisa menjelaskannya.

**Tahap 11 (SPEC-05)**
> Baca `AGENTS.md`, `PRD.md`, lalu kerjakan `specs/05-laporan.spec.md`. Semua output SPEC-01 sampai SPEC-04 sudah ada. Buat draf kerangka laporan: kutip angka hanya dari file proyek, gunakan `[REF-n]` untuk referensi (jangan mengarang sumber), dan tandai bagian yang harus kutulis sendiri dengan `[ISI MANUAL]` plus pertanyaan pemandu. Tampilkan hasil TC-1 sampai TC-6.

## Tips bekerja dengan agent
- Satu spec per sesi/konteks bersih; jika agent melenceng, ulangi dengan: "Kembali ke spec; yang kuminta hanya TC-n."
- Selalu minta agent menjelaskan kode; kamu yang akan ditanya dosen.
- Jika agent bertanya (bagian "Berhenti dan tanya"), jawab dengan keputusanmu; jangan suruh ia menebak.
- Perubahan keputusan (mis. wilayah studi) cukup diubah di `scripts/config.py` lalu jalankan ulang skrip dari tahap 3.
- Gunakan Jumat 15:00 untuk menanyakan hal yang membuatmu bingung dari instruksi tugas.
