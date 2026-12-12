---
type: Spec
id: SPEC-02
title: Analisis spasial — buffer, overlay, dan network service area
status: draft
depends_on: [SPEC-01]
sources: [scripts/02_analysis.py]
---

## Tujuan
Mengukur blindspot halte untuk permukiman dan kampus dengan tiga operasi geoprocessing: **buffer**, **overlay**, dan **network service area**; menghasilkan statistik per kelurahan dan dokumentasi analisis.

## Konteks
Baca `AGENTS.md` (aturan CRS: **semua operasi metrik di EPSG:32749**) dan `PRD.md` bagian 3. Input: `01_Data/Processed_Data/layers.gpkg`.

Istilah:
- **Terlayani (garis lurus):** berada dalam buffer halte `T` meter.
- **Terlayani (jalan kaki):** dapat dicapai dari halte lewat jaringan jalan kaki dengan jarak ≤ `T` meter.
- **Blindspot:** permukiman/kampus yang tidak terlayani pada ambang `T`.

## Input
`layers.gpkg`: `halte`, `kampus`, `permukiman`, `kelurahan`, `jalan_walk`. Jika ada layer `permukiman_digitasi`, gabungkan (union) ke `permukiman` dan catat berapa luas yang ditambahkan.

## Output (path persis)
Semua di `04_Hasil_Analisis/`, kecuali dinyatakan lain. Layer baru disimpan di `01_Data/Processed_Data/analysis.gpkg`.
- `Analisis_Buffer/`: layer `buffer_400`, `buffer_800` (dissolved, dari semua halte)
- `Analisis_Overlay/`: layer `permukiman_terlayani_400/800`, `blindspot_garis_400/800` (= permukiman − buffer, via `difference`), `kampus_status`
- `Analisis_Lainnya/`: layer `service_area_400/800` (jaringan), `blindspot_jalan_400/800`; tabel `stat_kelurahan.csv`, `stat_ringkasan.csv`
- `04_Hasil_Analisis/dokumentasi_analisis.md`
- Tiap analisis juga diekspor sebagai GeoPackage terpisah di subfoldernya agar mudah dibuka di QGIS.

## Langkah
1. Verifikasi CRS 32749 pada semua layer input (`assert`).
2. **Buffer:** `halte.buffer(T)` untuk T di `THRESHOLDS_M`, `unary_union` → satu poligon per ambang.
3. **Overlay:** `permukiman ∩ buffer_T` (terlayani) dan `permukiman − buffer_T` (blindspot) via `geopandas.overlay`. Hitung luas dalam ha.
4. **Network:** bangun graf jalan kaki dari `jalan_walk` (atau `osmnx` yang sudah di-cache); tautkan tiap halte ke simpul terdekat (catat halte yang jaraknya > 100 m ke jalan; jangan dibuang diam-diam, tandai kolom `jauh_dari_jalan`). Gunakan `multi_source_dijkstra_path_length(cutoff=T, weight="length")` untuk simpul yang terjangkau; ambil ruas yang kedua ujungnya terjangkau, buffer 50 m, dissolve → `service_area_T`. Blindspot jaringan = permukiman − service area.
5. **Kampus:** untuk tiap kampus hitung `jarak_garis_m` ke halte terdekat, `jarak_jalan_m` (jika bisa dihitung lewat graf; jika tidak, `NULL` dan jelaskan), serta status: `terlayani_400`, `terlayani_800`, atau `blindspot`.
6. **Statistik per kelurahan:** `n_halte` (spatial join halte → kelurahan, hanya halte yang `dalam_wilayah`), luas permukiman (ha), % terlayani garis lurus & jalan kaki untuk 400 dan 800 m. Ringkasan total wilayah.
7. Tulis `dokumentasi_analisis.md` per analisis: tujuan, tools/algoritma, **parameter** (ambang, CRS, buffer ruas 50 m, cutoff), jumlah fitur hasil, angka kunci, dan kolom "Interpretasi (DRAF — mahasiswa wajib memeriksa)". Tambahkan satu paragraf "bagaimana analisis ini menjawab studi kasus" untuk tiap analisis (diminta rubrik).

## Kriteria penerimaan
- [TC-1] Semua layer output ada, tidak kosong (kecuali blindspot yang memang bisa kosong → jelaskan di dokumentasi), CRS 32749.
- [TC-2] `luas(buffer_800) ≥ luas(buffer_400)`; `luas(blindspot_garis_800) ≤ luas(blindspot_garis_400)`.
- [TC-3] Untuk setiap ambang, `% terlayani jalan kaki ≤ % terlayani garis lurus + 5 poin` (toleransi karena buffer ruas 50 m). Jika dilanggar, selidiki dan laporkan — jangan disembunyikan.
- [TC-4] Semua persentase berada di 0–100; `terlayani + blindspot = luas permukiman` (toleransi 0,1%).
- [TC-5] `stat_kelurahan.csv` memuat satu baris per kelurahan; jumlah `n_halte` kelurahan = jumlah halte `dalam_wilayah`.
- [TC-6] `dokumentasi_analisis.md` memuat parameter eksplisit untuk ketiga analisis dan **tidak berisi interpretasi final** — hanya draf bertanda.
- [TC-7] Menjalankan ulang skrip menghasilkan angka yang identik.
- [TC-8] Skrip mencetak tabel ringkasan (angka kunci) di terminal untuk diverifikasi mahasiswa terhadap QGIS.

## Di luar cakupan
Layout peta (QGIS manual), PostGIS (SPEC-03), kernel density/hotspot, analisis permintaan penumpang.

## Berhenti dan tanya jika
- Lebih dari 30% halte `jauh_dari_jalan`, atau graf jalan tidak terhubung dengan baik (banyak komponen terpisah) sehingga service area tidak masuk akal.
- Hasil blindspot 0% atau 100% untuk semua ambang (kemungkinan masalah data/CRS).
- Waktu proses > 15 menit (sarankan memperkecil wilayah).

## Prompt pembuka (salin ke opencode)
> Baca `AGENTS.md`, `PRD.md`, lalu kerjakan `specs/02-analisis.spec.md`. Pastikan SPEC-01 sudah selesai dan `layers.gpkg` sudah kuperiksa. Jalankan skrip, tampilkan hasil TC-1 sampai TC-8 dan tabel angka kunci. Jelaskan setiap langkah kode dalam bahasa sederhana supaya aku paham. Berhenti dan tanya jika ada kondisi di "Berhenti dan tanya jika".
