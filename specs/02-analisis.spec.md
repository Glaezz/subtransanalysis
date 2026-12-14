# Spesifikasi Analisis Spasial: Buffer, Overlay, dan Network Service Area

## Tujuan

Mengukur blindspot halte untuk permukiman dan kampus melalui tiga operasi
geoprocessing: **buffer**, **overlay**, dan **network service area**. Tahap ini
juga menghasilkan statistik per kelurahan dan dokumentasi analisis.

## Konteks

Seluruh operasi metrik dilakukan di EPSG:32749. Input utama adalah
`01_Data/Processed_Data/layers.gpkg`.

Istilah:

- **Terlayani (garis lurus):** berada dalam buffer halte sejauh `T` meter.
- **Terlayani (jalan kaki):** dapat dicapai dari halte melalui jaringan jalan
  kaki dengan jarak ≤ `T` meter.
- **Blindspot:** permukiman atau kampus yang tidak terlayani pada ambang `T`.

## Input

`layers.gpkg`: `halte`, `kampus`, `permukiman`, `kelurahan`, dan `jalan_walk`.
Jika tersedia layer `permukiman_digitasi`, gabungkan dengan `permukiman` dan
catat luas tambahannya.

## Luaran

Seluruh hasil disimpan di `04_Hasil_Analisis/`, kecuali dinyatakan lain. Layer
baru disimpan di `01_Data/Processed_Data/analysis.gpkg`.

- `Analisis_Buffer/`: `buffer_400`, `buffer_800` (dissolved dari seluruh halte)
- `Analisis_Overlay/`: `permukiman_terlayani_400/800`, `blindspot_garis_400/800`
  (permukiman dikurangi buffer melalui `difference`), dan `kampus_status`
- `Analisis_Lainnya/`: `service_area_400/800`, `blindspot_jalan_400/800`,
  `stat_kelurahan.csv`, dan `stat_ringkasan.csv`
- `04_Hasil_Analisis/dokumentasi_analisis.md`
- GeoPackage terpisah pada setiap subfolder agar mudah dibuka di QGIS.

## Langkah

1. Periksa CRS 32749 pada seluruh layer input.
2. **Buffer:** buat `halte.buffer(T)` untuk setiap nilai `THRESHOLDS_M`, lalu
   gabungkan dengan `unary_union` menjadi satu poligon per ambang.
3. **Overlay:** hitung `permukiman ∩ buffer_T` sebagai area terlayani dan
   `permukiman − buffer_T` sebagai blindspot menggunakan `geopandas.overlay`.
   Luas dihitung dalam hektare.
4. **Network:** bangun graf jalan kaki dari `jalan_walk`. Tautkan setiap halte
   ke simpul terdekat dan catat halte yang berjarak lebih dari 100 m dari jalan
   melalui kolom `jauh_dari_jalan`. Gunakan
   `multi_source_dijkstra_path_length(cutoff=T, weight="length")` untuk simpul
   yang terjangkau, ambil ruas yang kedua ujungnya terjangkau, buffer 50 m, lalu
   dissolve menjadi `service_area_T`. Blindspot jaringan adalah permukiman
   dikurangi service area.
5. **Kampus:** hitung `jarak_garis_m` dari batas kampus ke halte terdekat,
   `jarak_jalan_m` melalui graf jika tersedia, dan status `terlayani_400`,
   `terlayani_800`, atau `blindspot`.
6. **Statistik per kelurahan:** hitung `n_halte` dari spatial join halte ke
   kelurahan dengan filter `dalam_wilayah`, luas permukiman, persentase
   terlayani garis lurus dan jalan kaki pada 400 m dan 800 m, serta ringkasan
   total wilayah.
7. Tulis `dokumentasi_analisis.md` yang memuat tujuan, tools/algoritma,
   parameter, jumlah fitur hasil, angka kunci, interpretasi, dan keterbatasan.

## Kriteria verifikasi

- Seluruh layer output tersedia, tidak kosong, dan menggunakan EPSG:32749.
  Blindspot yang kosong dijelaskan pada dokumentasi.
- Luas `buffer_800` lebih besar atau sama dengan `buffer_400`; luas
  `blindspot_garis_800` lebih kecil atau sama dengan `blindspot_garis_400`.
- Pada setiap ambang, persentase terlayani jalan kaki tidak lebih dari 5 poin
  persentase di atas hasil garis lurus. Selisih yang melampaui batas tersebut
  diselidiki dan dilaporkan.
- Seluruh persentase berada pada rentang 0–100 dan jumlah terlayani + blindspot
  sama dengan luas permukiman, dengan toleransi 0,1%.
- `stat_kelurahan.csv` memuat satu baris per kelurahan dan jumlah `n_halte`
  sesuai jumlah halte `dalam_wilayah`.
- Dokumentasi memuat parameter eksplisit untuk ketiga analisis dan interpretasi
  yang disusun dari hasil perhitungan.
- Program dapat dijalankan ulang dengan angka yang identik.
- Ringkasan angka kunci dicetak pada akhir proses untuk dibandingkan dengan
  hasil di QGIS.

## Di luar cakupan

Layout peta QGIS, pemuatan PostGIS, *kernel density*, dan analisis permintaan
penumpang.

## Kondisi yang memerlukan konfirmasi

- Lebih dari 30% halte berstatus `jauh_dari_jalan`, atau graf jalan terpecah
  menjadi banyak komponen sehingga service area tidak masuk akal.
- Blindspot bernilai 0% atau 100% pada semua ambang, yang dapat menunjukkan
  masalah data atau CRS.
- Waktu proses melebihi 15 menit; wilayah studi atau resolusi data perlu
  dipertimbangkan ulang.
