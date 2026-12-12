---
type: Spec
id: SPEC-05
title: Draf laporan akhir (Bab I–V) dari hasil proyek
status: draft
depends_on: [SPEC-01, SPEC-02, SPEC-03, SPEC-04]
sources: [06_Laporan/draft_laporan.md]
---

## Tujuan
Menyusun **draf kerangka** laporan sesuai struktur dosen, terisi fakta dari output proyek, dengan penanda jelas pada bagian yang harus ditulis/diverifikasi mahasiswa. Laporan final (PDF) disusun mahasiswa sendiri.

## Konteks
Baca `AGENTS.md` (aturan 1: tidak mengarang) dan `PRD.md`. Tugas bersifat individu dan dicek Turnitin (maks. 20% similarity): draf ini adalah **bahan**, bukan naskah akhir.

## Input
`01_Data/Metadata/*`, `04_Hasil_Analisis/dokumentasi_analisis.md`, `Analisis_Lainnya/stat_*.csv`, `02_Geodatabase/dokumentasi_database.md`, `05_WebGIS/README.md`, `PRD.md`.

## Output (path persis)
`06_Laporan/draft_laporan.md` dengan struktur persis:
- BAB I Pendahuluan: latar belakang, rumusan masalah, maksud dan tujuan, manfaat
- BAB II Tinjauan Pustaka: gambaran umum studi kasus, teori pendukung, penelitian terdahulu
- BAB III Metodologi: lokasi penelitian, sumber & jenis data, metode pengumpulan data, tools & software, alur kerja (diagram Mermaid)
- BAB IV Hasil dan Pembahasan: pengumpulan & pemrosesan data, hasil analisis (tabel dari CSV), interpretasi, pembahasan
- BAB V Kesimpulan dan Saran
- Daftar Pustaka
- Lampiran: daftar tabel/figur yang harus disisipkan (nama file gambar dan di mana letaknya)

Plus `06_Laporan/checklist_laporan.md`: daftar tugas manual (gambar yang harus di-screenshot, bagian yang wajib ditulis ulang, pengecekan format).

## Aturan isi
1. **Angka** dikutip dari CSV/dokumentasi, ditandai sumbernya (nama file). Tidak boleh ada angka yang tidak berasal dari file proyek.
2. **Referensi:** jangan menulis kutipan/jurnal yang tidak bisa diverifikasi. Gunakan penanda `[REF-n: topik]` (mis. `[REF-1: standar jarak jalan kaki ke halte transit]`) dan di Daftar Pustaka tuliskan **kata kunci pencarian** untuk tiap `[REF-n]`; mahasiswa mencari sumber nyatanya (min. 5).
3. Bagian yang butuh penilaian mahasiswa (interpretasi, kesimpulan, saran, keterbatasan) ditulis sebagai **kerangka poin + pertanyaan pemandu**, ditandai `[ISI MANUAL]`, bukan prosa final.
4. Bab III bersifat faktual dari skrip dan konfigurasi (lokasi, tag OSM, tools, urutan langkah) — boleh ditulis penuh sebagai bahan.
5. Bahasa Indonesia baku, netral, tanpa klaim berlebihan; sebutkan keterbatasan data OSM.
6. Atribusi: "© OpenStreetMap contributors (ODbL)" dan sumber BPS (tahun).

## Kriteria penerimaan
- [TC-1] Semua bab dan subbab dari instruksi dosen ada dan berurutan.
- [TC-2] Setiap angka di Bab IV punya penanda sumber file yang ada di repo.
- [TC-3] Tidak ada referensi/kutipan nyata palsu; hanya `[REF-n]` + kata kunci.
- [TC-4] Setiap `[ISI MANUAL]` memiliki pertanyaan pemandu.
- [TC-5] Diagram alur kerja Mermaid di Bab III sesuai dengan skrip sebenarnya.
- [TC-6] `checklist_laporan.md` memuat format wajib: PDF, ≥15 halaman di luar lampiran, Times New Roman 12 pt, spasi 1,5, ≥5 referensi.

## Di luar cakupan
Format Word/PDF final, pengisian referensi nyata, interpretasi final, pengecekan Turnitin.

## Berhenti dan tanya jika
Ada file input yang hilang atau angka antar-dokumen tidak konsisten (laporkan ketidakkonsistenannya, jangan memilih salah satu diam-diam).

## Prompt pembuka (salin ke opencode)
> Baca `AGENTS.md`, `PRD.md`, lalu kerjakan `specs/05-laporan.spec.md`. Semua output SPEC-01 sampai SPEC-04 sudah ada. Buat draf kerangka laporan: kutip angka hanya dari file proyek, gunakan `[REF-n]` untuk referensi (jangan mengarang sumber), dan tandai bagian yang harus kutulis sendiri dengan `[ISI MANUAL]` plus pertanyaan pemandu. Tampilkan hasil TC-1 sampai TC-6.
