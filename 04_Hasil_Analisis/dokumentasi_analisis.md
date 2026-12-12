# Dokumentasi Analisis Spasial (SPEC-02)

Dokumen ini **dihasilkan otomatis oleh `scripts/02_analysis.py`**. Angka di sini
berasal langsung dari perhitungan skrip, bukan perkiraan.

> **Catatan penting:** semua bagian "Interpretasi" bertanda **DRAF**. Skrip tidak
> menulis kesimpulan final; mahasiswa wajib memeriksa dan menuliskan interpretasi
> sendiri di laporan.

## Ringkasan input

| Hal | Nilai |
|---|---|
| Wilayah studi | 13 kelurahan, 4,901.99 ha (EPSG:32749) |
| Halte | 226 titik (122 di dalam wilayah studi) |
| Kampus | 32 fitur |
| Permukiman gabungan | 2,061.92 ha, termasuk tambahan digitasi 542.98 ha |
| Jaringan jalan kaki | 9,748 simpul, 25,706 ruas, 1 komponen |
| Halte jauh dari jaringan (>100 m) | 0 titik |

Semua operasi jarak dan luas dihitung di **EPSG:32749** (meter). Buffer dihitung
dari **semua** halte (termasuk yang berada di luar batas wilayah studi) supaya
area pinggir tidak tampak sebagai blindspot palsu.

---

## 1. Analisis BUFFER (jarak garis lurus)

**Tujuan:** mengukur luas permukiman yang berada dalam radius 400 m dan 800 m
dari halte, tanpa memperhatikan bentuk jaringan jalan.

**Parameter**

| Parameter | Nilai |
|---|---|
| Ambang | 400 m dan 800 m |
| Sumber buffer | semua 226 halte |
| CRS | EPSG:32749 |
| Metode | `buffer` per titik halte lalu `union` (dissolved) |

**Hasil**

| Ambang | Luas buffer (ha) |
|---|---|
| 400 m | 2,931.31 |
| 800 m | 5,009.61 |

Berkas: `Analisis_Buffer/buffer.gpkg` (layer `buffer_400`, `buffer_800`).

**Interpretasi (DRAF — mahasiswa wajib memeriksa):**
Buffer menunjukkan batas **optimistis**: orang dianggap bisa berjalan lurus
menembus bangunan, pagar, dan sungai. Karena itu hitungan ini dipakai sebagai
pembanding, bukan hasil utama.

**Bagaimana ini menjawab studi kasus:** memberi gambaran cepat area mana yang
sama sekali tidak memiliki halte dalam radius jalan kaki ideal, sebelum
memperhitungkan rute jalan yang sebenarnya.

---

## 2. Analisis OVERLAY (permukiman terlayani vs blindspot)

**Tujuan:** memisahkan luas permukiman menjadi bagian **terlayani** dan
**blindspot** pada tiap ambang.

**Parameter**

| Parameter | Nilai |
|---|---|
| Input | permukiman gabungan (2,061.92 ha, sudah `dissolve`) |
| Operasi | `intersection` (terlayani) dan `difference` (blindspot) |
| CRS | EPSG:32749 |

**Hasil**

| Ambang | Terlayani (ha) | Terlayani (%) | Blindspot (ha) | Blindspot (%) |
|---|---|---|---|---|
| 400 m | 1,117.96 | 54.2 | 943.96 | 45.8 |
| 800 m | 1,725.53 | 83.7 | 336.38 | 16.3 |

Berkas: `Analisis_Overlay/overlay.gpkg` (layer `permukiman_terlayani_*`, `blindspot_garis_*`).

**Interpretasi (DRAF — mahasiswa wajib memeriksa):**
Selisih antara ambang 400 m dan 800 m menunjukkan luas permukiman yang
hanya terjangkau bila orang mau berjalan lebih jauh. Angka ini masih memakai
jarak garis lurus, jadi blindspot sebenarnya **lebih besar atau sama** dengan
angka ini.

**Bagaimana ini menjawab studi kasus:** menjawab langsung pertanyaan PRD
"berapa persen luas permukiman yang berada dalam 400 m / 800 m dari halte",
dalam versi paling optimistis.

---

## 3. Analisis NETWORK (service area jalan kaki)

**Tujuan:** menghitung area yang benar-benar dapat dicapai dengan berjalan kaki
mengikuti jaringan jalan, bukan garis lurus.

**Parameter**

| Parameter | Nilai |
|---|---|
| Graf | dibangun dari layer `jalan_walk` (9,748 simpul, 25,706 ruas) |
| Bobot | panjang ruas (meter) + jarak halte ke simpul terdekat |
| Cutoff | 400 m dan 800 m |
| Buffer ruas | 50 m (orang berjalan di sepanjang jalan, bukan di garis tengah) |
| Algoritma | `multi_source_dijkstra_path_length` dari seluruh halte |
| CRS | EPSG:32749 |

**Hasil**

| Ambang | Service area (ha) | Terlayani (ha) | Terlayani (%) | Blindspot (ha) | Blindspot (%) |
|---|---|---|---|---|---|
| 400 m | 1,451.19 | 548.41 | 26.6 | 1,513.51 | 73.4 |
| 800 m | 2,662.77 | 1,177.34 | 57.1 | 884.58 | 42.9 |

Berkas: `Analisis_Lainnya/network.gpkg` (layer `service_area_*`, `blindspot_jalan_*`).

**Interpretasi (DRAF — mahasiswa wajib memeriksa):**
Selisih persentase terlayani antara metode garis lurus dan jalan kaki
menunjukkan besarnya "optimisme" buffer. Jika selisihnya besar, berarti banyak
halte yang secara garis lurus dekat tetapi terpisah oleh sungai, rel, atau jalan
yang tidak punya jalur pejalan kaki.

**Penting — angka ini batas bawah.** Service area hanya mencakup ruas jalan yang
terjangkau **ditambah buffer 50 m**. Artinya, bagian tengah blok
permukiman yang lebih dari 50 m dari jalan tidak ikut terhitung,
padahal orang yang tinggal di situ tetap bisa berjalan ke jalan terdekat. Karena
itu persentase "terlayani jalan" (26.6% dan
57.1%) adalah **batas bawah**, sedangkan
blindspot jalan (73.4% dan
42.9%) adalah **batas atas**. Angka yang
sebenarnya berada di antara hasil garis lurus dan hasil jalan kaki ini.

**Bagaimana ini menjawab studi kasus:** ini ukuran yang paling mendekati
kenyataan first-mile/last-mile, karena mengikuti rute yang benar-benar bisa
dilewati orang.

---

## 4. Status kampus

**Parameter**

| Parameter | Nilai |
|---|---|
| `jarak_garis_m` | jarak terdekat dari **batas** poligon kampus ke titik halte |
| `jarak_jalan_m` | titik wakil kampus → simpul terdekat → halte terdekat (lewat graf) |
| Status | `terlayani_400`, `terlayani_800`, atau `blindspot` (memakai `jarak_jalan_m`, atau `jarak_garis_m` bila jaringan tidak terhubung) |

**Hasil:** {'terlayani_400': 21, 'terlayani_800': 6, 'blindspot': 5}

Berkas: `Analisis_Lainnya/network.gpkg` (layer `kampus_status`).

**Interpretasi (DRAF — mahasiswa wajib memeriksa):** kampus dengan status
`blindspot` berarti tidak ada halte dalam jarak jalan kaki 800 m dari titik
wakilnya. Perlu dicek manual: apakah kampus itu punya gerbang lain yang lebih
dekat ke halte.

---

## 5. Statistik per kelurahan

Berkas: `Analisis_Lainnya/stat_kelurahan.csv` (13 baris).

| kelurahan_id | kelurahan | n_halte | luas_permukiman_400_ha | terlayani_garis_400_ha | persen_terlayani_garis_400 | terlayani_jalan_400_ha | persen_terlayani_jalan_400 | luas_permukiman_800_ha | terlayani_garis_800_ha | persen_terlayani_garis_800 | terlayani_jalan_800_ha | persen_terlayani_jalan_800 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dukuh Sutorejo | 2 | 133.63 | 75.06 | 56.2 | 40.14 | 30.0 | 133.63 | 133.63 | 100.0 | 110.08 | 82.4 |
| 2 | Gebang Putih | 2 | 65.94 | 45.97 | 69.7 | 12.05 | 18.3 | 65.94 | 65.94 | 100.0 | 64.29 | 97.5 |
| 3 | Kalijudan | 4 | 107.85 | 65.95 | 61.1 | 26.7 | 24.8 | 107.85 | 107.85 | 100.0 | 78.23 | 72.5 |
| 4 | Kalisari | 7 | 257.81 | 53.29 | 20.7 | 17.82 | 6.9 | 257.81 | 124.99 | 48.5 | 41.24 | 16.0 |
| 5 | Kejawen Putih Tambak | 3 | 152.13 | 53.9 | 35.4 | 25.83 | 17.0 | 152.13 | 114.34 | 75.2 | 66.34 | 43.6 |
| 6 | Keputih | 23 | 377.49 | 159.01 | 42.1 | 93.62 | 24.8 | 377.49 | 267.43 | 70.8 | 168.67 | 44.7 |
| 7 | Klampis Ngasem | 15 | 123.4 | 96.17 | 77.9 | 36.53 | 29.6 | 123.4 | 123.4 | 100.0 | 85.55 | 69.3 |
| 8 | Manyar Sabrangan | 16 | 126.22 | 119.99 | 95.1 | 75.1 | 59.5 | 126.22 | 126.22 | 100.0 | 125.13 | 99.1 |
| 9 | Medokan Semampir | 12 | 158.98 | 48.22 | 30.3 | 38.02 | 23.9 | 158.98 | 110.66 | 69.6 | 47.91 | 30.1 |
| 10 | Menur Pumpungan | 10 | 130.08 | 101.56 | 78.1 | 46.22 | 35.5 | 130.08 | 130.08 | 100.0 | 90.73 | 69.8 |
| 11 | Mulyorejo | 14 | 199.15 | 150.3 | 75.5 | 52.84 | 26.5 | 199.15 | 199.15 | 100.0 | 153.84 | 77.2 |
| 12 | Ngiden Jangkungan | 4 | 85.77 | 47.74 | 55.7 | 24.35 | 28.4 | 85.77 | 85.76 | 100.0 | 56.51 | 65.9 |
| 13 | Semolowaru | 10 | 143.46 | 100.8 | 70.3 | 59.19 | 41.3 | 143.46 | 136.08 | 94.9 | 88.8 | 61.9 |

**Catatan kolom:** `n_halte` hanya menghitung halte yang `dalam_wilayah`.
Persentase dihitung terhadap luas permukiman **di kelurahan itu**, bukan luas
kelurahan.

**Interpretasi (DRAF — mahasiswa wajib memeriksa):** kelurahan dengan persentase
terlayani jalan kaki terendah adalah prioritas perbaikan akses halte; bandingkan
dengan jumlah penduduk (join di SPEC-03) sebelum menyimpulkan prioritas.

---

## 6. Batasan yang harus ditulis di laporan

1. **Cakupan halte tidak dapat difilter per operator.** Hanya 8 dari 226 halte
   yang punya tag yang menyebut Suroboyo Bus/Wira-Wiri, dan tidak ada yang
   menyebut Trans Semanggi. Karena itu analisis mengukur **akses ke halte
   angkutan umum**, bukan khusus satu operator.
2. **Permukiman OSM tidak lengkap.** Cakupan awal hanya 31,0% luas kelurahan;
   setelah digitasi manual 22 poligon digitasi, menambah 543.0 ha, total menjadi
   2,061.92 ha. Sisa area yang belum terpetakan tetap
   menjadi keterbatasan.
3. **Kawasan terbangun campuran.** Ruko, masjid, sekolah, dan rumah sakit ikut
   dihitung sebagai permukiman. Mal/kompleks komersial yang menempel juga ikut
   (46,2 ha atau 0,9% wilayah studi), sehingga luas blindspot sedikit
   *underestimate*.
4. **Service area = ruas jalan terlayani + buffer 50 m.** Interior
   blok yang lebih jauh dari 50 m dari jalan tidak ikut terhitung,
   sehingga persentase terlayani jalan adalah **batas bawah** dan blindspot jalan
   adalah **batas atas**. Angka sebenarnya berada di antara hasil garis lurus
   (bagian 2) dan hasil jalan kaki (bagian 3).
5. **Halte di luar wilayah studi** (dalam margin 1000 m)
   tetap dipakai sebagai titik asal, sehingga area tepi tidak dihitung buta.

---

## 7. Cara memverifikasi di QGIS

1. Buka `01_Data/Processed_Data/analysis.gpkg` (11 layer) atau GeoPackage per
   subfolder.
2. Pilih layer `blindspot_jalan_400`, lalu **Statistics → Area (ha)**; bandingkan
   dengan angka di tabel bagian 3.
3. Tampilkan `buffer_400` dan `blindspot_garis_400` bersamaan: blindspot harus
   berada **di luar** buffer.
4. Cek `kampus_status`: urutkan kolom `jarak_garis_m`, lalu bandingkan beberapa
   kampus dengan pengukuran manual (Measure Line) di QGIS.
