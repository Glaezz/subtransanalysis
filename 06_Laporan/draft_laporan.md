# DRAF LAPORAN AKHIR — Analisis Blindspot Halte Angkutan Umum terhadap Permukiman dan Kampus di Surabaya Timur

> **Status berkas:** DRAF BAHAN, bukan naskah final. Bagian bertanda
> ISI MANUAL wajib ditulis/diperiksa mahasiswa dengan bahasa sendiri.
> Angka di laporan ini berasal dari file proyek (lihat kode sumber `[S1]`–`[S7]`
> di awal Bab IV). Referensi nyata belum dimasukkan: `[REF-n]` hanya penanda
> topik, kata kunci pencariannya ada di Daftar Pustaka.
>
> Atribusi data: © OpenStreetMap contributors (ODbL).
> Laporan final: Times New Roman 12 pt, spasi 1,5, minimal 15 halaman di luar
> lampiran, minimal 5 referensi.

---

## BAB I PENDAHULUAN

### 1.1 Latar Belakang

`[ISI MANUAL]` — tulis 3–5 paragraf dengan bahasa sendiri.

Poin fakta yang boleh dipakai:

- Wilayah studi terdiri atas 13 kelurahan di Kecamatan Sukolilo dan
  Kecamatan Mulyorejo, Surabaya, dengan luas total 4.901,99 ha `[S3]`.
- Terdapat 226 titik halte angkutan umum di data OSM; 122 di antaranya berada
  di dalam batas 13 kelurahan `[S3]` `[S4]`.
- Permukiman yang terpetakan (OSM + digitasi manual) seluas 2.061,92 ha `[S3]`.
- Pada ambang 800 m, 42,9 % luas permukiman berada di luar jangkauan jalan kaki
  dari halte `[S1]`.

Pertanyaan pemandu:

1. Mengapa keberadaan halte saja belum menjamin layanan angkutan umum
   terjangkau? Kaitkan dengan konsep *first-mile/last-mile* `[REF-2]`.
2. Apa dampak blindspot terhadap kelompok pengguna (pelajar, pekerja, lansia)?
3. Mengapa studi kasus Surabaya Timur (banyak kampus dan permukiman padat)
   relevan dipilih?

### 1.2 Rumusan Masalah

`[ISI MANUAL]` — rumuskan 3 pertanyaan yang sejalan dengan PRD.

Kerangka yang disarankan (pakai kalimat sendiri):

1. Berapa luas dan persentase permukiman yang berada dalam jangkauan 400 m dan
   800 m dari halte, jika diukur dengan jarak garis lurus (*buffer*)?
2. Berapa luas dan persentase yang sama jika diukur dengan jarak jalan kaki
   sebenarnya (*network service area*)?
3. Kampus mana saja yang terlayani atau menjadi blindspot, dan kelurahan mana
   yang paling perlu diprioritaskan?

Pertanyaan pemandu: apakah ketiga pertanyaan itu bisa dijawab oleh data yang
tersedia di repo ini? Jika tidak, ubah rumusannya, jangan memaksakan.

### 1.3 Maksud dan Tujuan

`[ISI MANUAL]` — tulis maksud (satu kalimat) dan tujuan operasional (poin).

Fakta yang dapat dipakai:

- Tujuan 1: mengukur blindspot halte pada ambang 400 m dan 800 m `[S1]`.
- Tujuan 2: membandingkan metode jarak garis lurus dengan jarak jalan kaki
  `[S3]`.
- Tujuan 3: menyajikan hasil sebagai peta web interaktif dan geodatabase
  PostGIS `[S5]` `[S6]`.

Pertanyaan pemandu: apa bukti bahwa tiap tujuan benar-benar tercapai? Sebut
nama file output-nya.

### 1.4 Manfaat

`[ISI MANUAL]` — bagi pemerintah kota, operator angkutan umum, kampus, dan
masyarakat.

Pertanyaan pemandu:

1. Siapa yang bisa memakai peta ini dan untuk keputusan apa?
2. Apa manfaat metode yang reprodusibel (skrip) dibanding peta statis?
3. Apa keterbatasan manfaatnya karena data OSM tidak lengkap?

---

## BAB II TINJAUAN PUSTAKA

### 2.1 Gambaran Umum Studi Kasus

`[ISI MANUAL]` — tulis profil wilayah studi dengan bahasa sendiri.

Fakta dari proyek:

- Wilayah: Kecamatan Sukolilo dan Mulyorejo, Surabaya Timur `[S3]`.
- 13 kelurahan: Dukuh Sutorejo, Gebang Putih, Kalijudan, Kalisari, Kejawen
  Putih Tambak, Keputih, Klampis Ngasem, Manyar Sabrangan, Medokan Semampir,
  Menur Pumpungan, Mulyorejo, Ngiden Jangkungan, Semolowaru `[S4]`.
- Luas wilayah studi 4.901,99 ha `[S3]`.
- Jumlah halte 226 (122 di dalam wilayah studi) `[S4]`.
- Jumlah kampus 32 fitur OSM `[S4]`.
- Jumlah kelurahan dan batas administrasi berasal dari OSM `admin_level=7`
  `[S4]`.

Pertanyaan pemandu:

1. Bagaimana karakteristik kawasan (kampus, permukiman padat, tambak) menurut
   pengamatanmu atau sumber BPS?
2. Mengapa batas kelurahan versi OSM bisa berbeda dari batas resmi? `[REF-4]`

### 2.2 Teori Pendukung

`[ISI MANUAL]` — tulis teori, jangan mengutip angka dari laporan ini tanpa
sumber.

Topik yang perlu dicari (gunakan `[REF-n]`):

- `[REF-1: standar jarak jalan kaki ke halte transit]` — mengapa 400 m dan
  800 m dipakai sebagai ambang.
- `[REF-2: konsep first-mile/last-mile]` — definisi dan kaitannya dengan
  aksesibilitas angkutan umum.
- `[REF-3: buffer vs network service area dalam SIG]` — kelebihan/kekurangan
  jarak garis lurus dan jarak jaringan.
- `[REF-4: kualitas data OpenStreetMap dan lisensi ODbL]` — kelengkapan,
  ketidakpastian, dan kewajiban atribusi.
- `[REF-5: basis data spasial PostGIS]` — attribute join, spatial join, query
  spasial.
- `[REF-6: peta web interaktif Leaflet]` — komponen peta web statis.

Pertanyaan pemandu:

1. Apa definisi operasional "terlayani" yang kamu pakai? (jarak garis lurus
   atau jarak jalan kaki; ke batas poligon atau titik tengah)
2. Mengapa 1 derajat bukan satuan panjang, dan mengapa analisis harus di CRS
   meter seperti EPSG:32749?
3. Apa arti "blindspot" dalam konteks penelitian ini?

### 2.3 Penelitian Terdahulu

`[ISI MANUAL]` — cari minimal 2 penelitian/artikel nyata, lalu tulis
persamaan dan perbedaannya dengan proyek ini.

Pertanyaan pemandu:

1. Apa metode dan data yang dipakai penelitian itu?
2. Apa perbedaan wilayah, ambang jarak, atau metode (buffer/network)?
3. Apa celah yang diisi proyek ini?

Jangan menulis nama penulis/jurnal sebelum memverifikasi sumbernya. Tandai
setiap sumber dengan `[REF-n]` yang sama seperti di Daftar Pustaka.

---

## BAB III METODOLOGI

Bab ini bersifat faktual dan boleh dipakai hampir utuh (tetap periksa
kesesuaiannya dengan skrip).

### 3.1 Lokasi Penelitian

- Wilayah studi: Kecamatan Sukolilo dan Kecamatan Mulyorejo, Surabaya,
  Jawa Timur `[S3]`.
- Jumlah kelurahan: 13 `[S4]`.
- Luas wilayah studi: 4.901,99 ha `[S3]`.
- Sistem koordinat penyimpanan dan web: EPSG:4326 (WGS 84).
- Sistem koordinat analisis: EPSG:32749 (WGS 84 / UTM zona 49S, satuan meter).
  Semua buffer, overlay, jarak, dan luas dihitung pada CRS ini
  (`scripts/config.py`).

### 3.2 Sumber dan Jenis Data

| No | Data | Geometri | Sumber | Lisensi/Keterangan |
|---|---|---|---|---|
| 1 | Halte angkutan umum | titik | OpenStreetMap via Overpass (osmnx) | ODbL; tag `highway=bus_stop`, `public_transport=platform` + `bus=yes` |
| 2 | Kampus | poligon/titik | OpenStreetMap | ODbL; `amenity=university` dan `amenity=college` |
| 3 | Permukiman | poligon | OpenStreetMap + digitasi manual | ODbL; `landuse=residential`, ditambah 22 poligon digitasi |
| 4 | Batas kelurahan | poligon | OpenStreetMap | ODbL; `boundary=administrative`, `admin_level=7` |
| 5 | Jaringan jalan kaki | garis | OpenStreetMap | ODbL; graf `network_type="walk"` |
| 6 | Jumlah penduduk per kelurahan | tabel | BPS Kota Surabaya (manual) | **Belum diisi** di repo ini |

Jumlah fitur hasil pengolahan `[S4]`:

| Layer | Mentah | Olahan |
|---|---:|---:|
| halte | 253 | 226 |
| kampus | 32 | 32 |
| permukiman | 113 | 113 |
| kelurahan | 181 | 13 |
| jalan_walk | 25.706 | 25.706 |

Catatan: data mentah disimpan di `01_Data/Raw_Data/`; data olahan di
`01_Data/Processed_Data/layers.gpkg`. Data BPS **belum tersedia**, sehingga
analisis penduduk belum dijalankan dan tidak ada angka penduduk dalam laporan
ini (lihat 4.4).

### 3.3 Metode Pengumpulan Data

1. **Unduh OSM** dengan `scripts/01_fetch_osm.py` (osmnx + Overpass API) untuk
   dua kecamatan, ditambah margin 1.000 m agar halte di tepi batas tetap
   terhitung.
2. **Pembersihan**: reproyeksi ke EPSG:32749, perbaikan geometri tidak valid
   dengan `make_valid`, pemotongan ke batas wilayah, deduplikasi halte
   berjarak < 15 m (27 titik dihapus) `[S4]`.
3. **Digitasi manual** (QGIS) untuk melengkapi poligon permukiman yang belum
   bertag `landuse=residential`. Hasil digitasi dipisahkan ke layer
   `permukiman_digitasi` oleh `scripts/01c_pisahkan_digitasi.py`.
4. **Data penduduk** diunduh manual dari BPS dan diisi ke
   `01_Data/Raw_Data/penduduk_kelurahan.csv` mengikuti template. Skrip
   `03_load_postgis.py` akan melewati attribute join bila file ini belum ada
   (tidak mengarang angka).

Pertanyaan pemandu: berapa lama proses unduh, dan apakah tanggal unduh perlu
dicantumkan di laporan? (Tanggal tercatat: 12 Desember 2026 `[S4]`.)

### 3.4 Tools dan Software

| Alat | Fungsi |
|---|---|
| Python 3.11+ dengan `geopandas`, `shapely`, `pyogrio`, `osmnx`, `networkx`, `pandas` | unduh, bersihkan, analisis vektor dan jaringan |
| `sqlalchemy`, `geoalchemy2`, `psycopg2` | memuat data ke PostGIS |
| PostgreSQL + PostGIS | geodatabase, join, query spasial |
| QGIS 3.x | pemeriksaan data, digitasi manual, layout peta |
| Leaflet 1.9.4 + Turf.js 7.1.0 | peta web interaktif (tanpa build step) |
| Git | versi kode dan data |

Semua skrip dijalankan dari root repo dengan
`.\.venv\Scripts\python.exe scripts/<nama_skrip>.py` dan bersifat idempoten
(dapat dijalankan ulang dengan hasil sama).

### 3.5 Alur Kerja

```mermaid
flowchart TD
    A["scripts/config.py<br/>wilayah, ambang 400/800 m, CRS 32749"] --> B["01_fetch_osm.py<br/>unduh & bersihkan OSM"]
    B --> C[("01_Data/Raw_Data/*.geojson")]
    B --> D[("Processed_Data/layers.gpkg")]
    D --> E["Digitasi manual di QGIS<br/>(pekerjaan mahasiswa)"]
    E --> F["01c_pisahkan_digitasi.py<br/>pisahkan permukiman_digitasi"]
    F --> D
    D --> G["02_analysis.py"]

    G --> H["Buffer 400/800 m<br/>jarak garis lurus"]
    G --> I["Overlay intersection/difference<br/>terlayani vs blindspot"]
    G --> J["Network service area<br/>multi_source_dijkstra + buffer 50 m"]

    H --> K[("analysis.gpkg<br/>buffer.gpkg, overlay.gpkg, network.gpkg")]
    I --> K
    J --> K
    K --> L[("stat_ringkasan.csv<br/>stat_kelurahan.csv<br/>dokumentasi_analisis.md")]

    K --> M["03_load_postgis.py<br/>sql/01_schema.sql, 02_joins.sql, 03_queries.sql"]
    M --> N[("PostGIS: schema sig_uas<br/>8 tabel + view + query")]
    N --> O[("02_Geodatabase/sig_uas_dump.sql")]

    K --> P["04_export_web.py"]
    L --> P
    P --> Q[("05_WebGIS/source_code/data<br/>8 GeoJSON + ringkasan.json")]
    Q --> R["index.html + app.js + style.css<br/>Leaflet + Turf.js"]
    R --> S[("GitHub Pages<br/>peta web online")]
```

Skrip bantu `01b_kandidat_permukiman.py` tidak wajib dijalankan; fungsinya
hanya membuat daftar kandidat area yang belum didigitasi (bukti metode, bukan
layer analisis).

---

## BAB IV HASIL DAN PEMBAHASAN

### 4.0 Kode sumber angka

Semua angka di Bab IV dikutip dari berkas berikut (semuanya ada di repo):

| Kode | Berkas |
|---|---|
| `[S1]` | `04_Hasil_Analisis/Analisis_Lainnya/stat_ringkasan.csv` |
| `[S2]` | `04_Hasil_Analisis/Analisis_Lainnya/stat_kelurahan.csv` |
| `[S3]` | `04_Hasil_Analisis/dokumentasi_analisis.md` |
| `[S4]` | `01_Data/Metadata/laporan_kualitas_data.md` |
| `[S5]` | `02_Geodatabase/dokumentasi_database.md` |
| `[S6]` | `05_WebGIS/README.md` |
| `[S7]` | `05_WebGIS/source_code/data/ringkasan.json` |

Catatan konsistensi: `laporan_kualitas_data.md` mencantumkan 17,989 km² sebagai
**jumlah luas poligon mentah** yang masih saling tumpang tindih `[S4]`.
Luas permukiman **gabungan (dissolve)** yang dipakai analisis adalah 1.518,94 ha
(15,19 km²) `[S3]` `[S7]`. Selisih ±280 ha berasal dari tumpang tindih poligon
OSM; angka 1.518,94 ha yang dipakai di seluruh perhitungan.

### 4.1 Pengumpulan dan Pemrosesan Data

**a. Halte.** Dari 253 fitur mentah, 27 titik duplikat berjarak < 15 m dihapus,
menyisakan 226 halte; 122 berada di dalam wilayah studi `[S4]`. Hanya 8 halte
yang memiliki tag operator/network yang menyebut layanan Surabaya (Wirawiri
Suroboyo), dan tidak ada yang menyebut Trans Semanggi `[S4]`. Karena itu
analisis memakai **semua** halte, bukan satu operator.

**b. Kampus.** Ditemukan 32 fitur kampus `[S4]`. Sebagian kampus hanya berupa
titik di OSM sehingga diberi buffer 50 m sebagai penanda lokasi; buffer itu
bukan luas kampus sebenarnya `[S4]`.

**c. Permukiman.** OSM menyediakan 113 poligon `landuse=residential` dengan
luas gabungan 1.518,94 ha `[S3]` `[S7]`, atau 31,0 % dari luas 13 kelurahan
`[S4]`. Karena cakupan itu dianggap kurang, dilakukan digitasi manual 22
poligon seluas 542,98 ha `[S3]` `[S7]`, sehingga total permukiman menjadi
2.061,92 ha `[S3]`.

**d. Jaringan jalan kaki.** Graf memiliki 9.748 simpul dan 25.706 ruas dengan
total panjang 1.756,43 km `[S3]` `[S4]`. Tidak ada halte yang berjarak lebih
dari 100 m dari jaringan `[S3]`.

**e. Geometri tidak valid.** Jumlah geometri tidak valid yang diperbaiki dengan
`make_valid` pada data permukiman: 0 `[S4]`.

**f. Data penduduk.** Belum tersedia `[S3]`. Akibatnya attribute join
`kelurahan ⟕ penduduk_kelurahan` belum menghasilkan view
`v_kelurahan_penduduk`, dan tidak ada analisis penduduk yang dilaporkan.

### 4.2 Hasil Analisis

#### 4.2.1 Ringkasan luas (semua ambang)

Tabel 4.1 — Ringkasan hasil analisis `[S1]`

| Analisis | Ambang (m) | Luas (ha) | Persen permukiman (%) |
|---|---:|---:|---:|
| Buffer (garis lurus) | 400 | 2.931,31 | — |
| Terlayani garis lurus | 400 | 1.117,96 | 54,2 |
| Blindspot garis lurus | 400 | 943,96 | 45,8 |
| Service area jalan kaki | 400 | 1.451,19 | — |
| Terlayani jalan kaki | 400 | 548,41 | 26,6 |
| Blindspot jalan kaki | 400 | 1.513,51 | 73,4 |
| Buffer (garis lurus) | 800 | 5.009,61 | — |
| Terlayani garis lurus | 800 | 1.725,53 | 83,7 |
| Blindspot garis lurus | 800 | 336,38 | 16,3 |
| Service area jalan kaki | 800 | 2.662,77 | — |
| Terlayani jalan kaki | 800 | 1.177,34 | 57,1 |
| Blindspot jalan kaki | 800 | 884,58 | 42,9 |

Basis persentase adalah luas permukiman total 2.061,92 ha `[S3]`.
Baris "buffer" dan "service area" adalah luas area jangkauan, bukan luas
permukiman, sehingga tidak memiliki persentase permukiman.

#### 4.2.2 Hasil per kelurahan

Tabel 4.2 — Statistik per kelurahan `[S2]`

| ID | Kelurahan | Halte | Permukiman 400 m (ha) | Terlayani garis 400 (ha) | % garis 400 | Terlayani jalan 400 (ha) | % jalan 400 | Terlayani garis 800 (ha) | % garis 800 | Terlayani jalan 800 (ha) | % jalan 800 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Dukuh Sutorejo | 2 | 133,63 | 75,06 | 56,2 | 40,14 | 30,0 | 133,63 | 100,0 | 110,08 | 82,4 |
| 2 | Gebang Putih | 2 | 65,94 | 45,97 | 69,7 | 12,05 | 18,3 | 65,94 | 100,0 | 64,29 | 97,5 |
| 3 | Kalijudan | 4 | 107,85 | 65,95 | 61,1 | 26,70 | 24,8 | 107,85 | 100,0 | 78,23 | 72,5 |
| 4 | Kalisari | 7 | 257,81 | 53,29 | 20,7 | 17,82 | 6,9 | 124,99 | 48,5 | 41,24 | 16,0 |
| 5 | Kejawen Putih Tambak | 3 | 152,13 | 53,90 | 35,4 | 25,83 | 17,0 | 114,34 | 75,2 | 66,34 | 43,6 |
| 6 | Keputih | 23 | 377,49 | 159,01 | 42,1 | 93,62 | 24,8 | 267,43 | 70,8 | 168,67 | 44,7 |
| 7 | Klampis Ngasem | 15 | 123,40 | 96,17 | 77,9 | 36,53 | 29,6 | 123,40 | 100,0 | 85,55 | 69,3 |
| 8 | Manyar Sabrangan | 16 | 126,22 | 119,99 | 95,1 | 75,10 | 59,5 | 126,22 | 100,0 | 125,13 | 99,1 |
| 9 | Medokan Semampir | 12 | 158,98 | 48,22 | 30,3 | 38,02 | 23,9 | 110,66 | 69,6 | 47,91 | 30,1 |
| 10 | Menur Pumpungan | 10 | 130,08 | 101,56 | 78,1 | 46,22 | 35,5 | 130,08 | 100,0 | 90,73 | 69,8 |
| 11 | Mulyorejo | 14 | 199,15 | 150,30 | 75,5 | 52,84 | 26,5 | 199,15 | 100,0 | 153,84 | 77,2 |
| 12 | Ngiden Jangkungan | 4 | 85,77 | 47,74 | 55,7 | 24,35 | 28,4 | 85,76 | 100,0 | 56,51 | 65,9 |
| 13 | Semolowaru | 10 | 143,46 | 100,80 | 70,3 | 59,19 | 41,3 | 136,08 | 94,9 | 88,80 | 61,9 |

Catatan kolom `[S2]`: `n_halte` hanya menghitung halte `dalam_wilayah`.
Persentase dihitung terhadap luas permukiman **di kelurahan tersebut**,
bukan luas kelurahan. Luas permukiman pada ambang 400 m dan 800 m sama untuk
setiap kelurahan (kolom `luas_permukiman_400_ha` dan `luas_permukiman_800_ha`
bernilai identik), sehingga tabel hanya menampilkan kolom luas 400 m.

#### 4.2.3 Hasil service area dan status kampus

- Service area 800 m (ruas jalan + buffer 50 m) seluas 2.662,77 ha `[S1]`.
- Status kampus: 21 kampus terlayani ≤ 400 m, 6 kampus terlayani 400–800 m,
  dan 5 kampus blindspot > 800 m `[S3]`.
- Lima kampus dengan jarak garis lurus terjauh ke halte `[S5]`:

| Kampus | Kelurahan | Jarak ke halte terdekat (m) |
|---|---|---:|
| Universitas Katolik Widya Mandala | Kalisari | 850,5 |
| Sekolah Tinggi Ilmu Komunikasi Almamater Wartawan Surabaya | Ngiden Jangkungan | 621,7 |
| Universitas Muhammadiyah Surabaya | Dukuh Sutorejo | 566,6 |
| Sekolah Tinggi Kesenian Wilwatikta | Klampis Ngasem | 406,5 |
| Politeknik Perkapalan Negeri Surabaya | Keputih | 312,6 |

#### 4.2.4 Hasil geodatabase dan peta web

- PostGIS memuat 8 tabel geometri (SRID 32749) dan 8 indeks GIST `[S5]`.
- Query A (permukiman > 800 m dari halte) menghasilkan 336,38 ha, sama dengan
  hasil SPEC-02 (selisih 0,00 %) `[S5]`. Query B menghasilkan tabel 5 kampus
  terjauh di atas `[S5]`. Query C belum dapat dijalankan karena data penduduk
  belum diisi `[S5]`.
- Peta web memuat 8 layer, 2 basemap, popup, legenda, dan pencarian `[S6]`.
- Ukuran setiap GeoJSON < 2 MB; file terbesar 0,05 MB `[S6]`.
- Angka panel peta web disalin dari `stat_ringkasan.csv`; misalnya blindspot
  jalan kaki 800 m ditampilkan 884,58 ha `[S7]`.

### 4.3 Interpretasi

`[ISI MANUAL]` — tulis interpretasi dengan bahasa sendiri. Kerangka poin:

1. Bandingkan persentase terlayani garis lurus vs jalan kaki pada 400 m
   (54,2 % vs 26,6 %) dan 800 m (83,7 % vs 57,1 %) `[S1]`. Apa artinya tentang
   "optimisme" buffer?
2. Mengapa blindspot jalan kaki 800 m (884,58 ha; 42,9 %) jauh lebih besar
   daripada blindspot garis lurus 800 m (336,38 ha; 16,3 %) `[S1]`? Sebut
   kemungkinan penghalang (sungai, rel, jalan tanpa trotoar).
3. Kelurahan dengan persentase terlayani jalan 800 m terendah adalah Kalisari
   (16,0 %), diikuti Medokan Semampir (30,1 %) `[S2]`. Apa implikasinya?
4. Bandingkan jumlah halte dengan persentase terlayani: apakah banyak halte
   selalu berarti layanan merata? (Contoh: Keputih 23 halte, 44,7 % terlayani
   jalan 800 m `[S2]`.)
5. Kampus blindspot: 5 kampus `[S3]`. Apakah jarak garis lurus saja cukup
   untuk menyimpulkan, atau perlu cek gerbang kampus?

Pertanyaan pemandu:

1. Apakah hasil ini mendukung atau menolak dugaan awalmu? Jelaskan.
2. Faktor apa yang paling mungkin menjelaskan pola keruangan yang terlihat?
3. Kesalahan/metode apa yang bisa membuat angka ini terlalu tinggi atau
   terlalu rendah?

### 4.4 Pembahasan

`[ISI MANUAL]` — bahas keterkaitan hasil dengan teori dan keterbatasan.

Poin yang wajib dibahas:

1. **Batas bawah/batas atas.** Service area hanya mencakup ruas jalan
   terjangkau ditambah buffer 50 m. Persentase terlayani jalan adalah batas
   bawah, sedangkan blindspot jalan adalah batas atas; nilai sebenarnya berada
   di antara hasil garis lurus dan hasil jalan kaki `[S3]`.
2. **Cakupan halte tidak bisa difilter per operator.** Hanya 8 dari 226 halte
   bertag operator Surabaya, tidak ada tag Trans Semanggi, sehingga analisis
   mengukur akses ke halte angkutan umum secara umum `[S3]` `[S4]`.
3. **Permukiman OSM tidak lengkap.** Cakupan awal 31,0 % `[S4]`; ditambah
   digitasi 542,98 ha `[S3]`. Area yang belum terpetakan tetap menjadi
   keterbatasan.
4. **Kawasan terbangun campuran.** Ruko, masjid, sekolah, dan rumah sakit ikut
   dihitung sebagai permukiman; mal yang menempel (46,2 ha atau 0,9 % wilayah
   studi) membuat blindspot sedikit *underestimate* `[S3]`.
5. **Data penduduk belum ada.** Tanpa data BPS, prioritas kelurahan belum bisa
   dikaitkan dengan jumlah penduduk. Setelah CSV diisi dan
   `scripts/03_load_postgis.py` dijalankan ulang, Query C akan menghasilkan
   urutan prioritas `[S5]`.
6. **Kampus titik vs poligon.** 32 fitur kampus, sebagian hanya titik dengan
   buffer 50 m; status kampus dihitung dari titik wakil atau batas poligon
   sesuai metode di `[S3]`.

Pertanyaan pemandu:

1. Apa perbedaan hasilmu dengan penelitian terdahulu? Mengapa bisa berbeda?
2. Rekomendasi metodologis apa yang kamu usulkan untuk penelitian lanjutan?
3. Apakah hasil ini cukup kuat untuk dijadikan dasar kebijakan? Mengapa?

---

## BAB V KESIMPULAN DAN SARAN

### 5.1 Kesimpulan

`[ISI MANUAL]` — tulis 3–5 poin kesimpulan yang menjawab rumusan masalah.
Jangan menambah angka baru; gunakan angka Bab IV beserta kode sumbernya.

Fakta yang harus dijawab (pilih dan tulis ulang):

- Luas permukiman total 2.061,92 ha `[S3]`.
- Blindspot garis lurus 400 m: 943,96 ha (45,8 %); 800 m: 336,38 ha (16,3 %)
  `[S1]`.
- Blindspot jalan kaki 400 m: 1.513,51 ha (73,4 %); 800 m: 884,58 ha (42,9 %)
  `[S1]`.
- Kampus: 21 terlayani ≤ 400 m, 6 terlayani 400–800 m, 5 blindspot > 800 m
  `[S3]`.
- Kelurahan dengan persentase terlayani jalan 800 m terendah: Kalisari
  (16,0 %) `[S2]`.

Pertanyaan pemandu: apakah kesimpulanmu menjawab ketiga rumusan masalah di
Bab I? Tunjukkan buktinya.

### 5.2 Saran

`[ISI MANUAL]` — tulis saran untuk pemerintah/operator, kampus, dan
penelitian lanjutan.

Pertanyaan pemandu:

1. Halte baru sebaiknya ditempatkan di mana? Sebut kelurahan berdasarkan
   Tabel 4.2, bukan tebakan.
2. Data apa yang perlu dilengkapi lebih dulu (penduduk, halte per operator,
   jaringan gang)?
3. Bagaimana peta web bisa ditingkatkan tanpa mengorbankan kesederhanaan?

---

## DAFTAR PUSTAKA

> Belum ada sumber nyata. Cari sumber untuk setiap `[REF-n]` memakai kata kunci
> di bawah, lalu tulis sitasi lengkap (penulis, tahun, judul, penerbit/URL,
> tanggal akses). Hapus kata kunci setelah sumber ditemukan. Minimal 5 sumber,
> disarankan 2 di antaranya jurnal/artikel ilmiah.

- `[REF-1]` Kata kunci: *bus stop walking distance 400 m 800 m*; *transit
  accessibility walking threshold*; *TCRP pedestrian access transit*.
- `[REF-2]` Kata kunci: *first-mile last-mile public transport accessibility*;
  *first and last mile problem transit*.
- `[REF-3]` Kata kunci: *buffer analysis vs network service area GIS*;
  *network analyst service area walking distance*.
- `[REF-4]` Kata kunci: *OpenStreetMap data quality completeness*;
  *OpenStreetMap ODbL license attribution*.
- `[REF-5]` Kata kunci: *PostGIS spatial join attribute join tutorial*;
  *spatial database PostGIS documentation*.
- `[REF-6]` Kata kunci: *Leaflet web mapping tutorial*; *GeoJSON web map
  Leaflet*.

Atribusi data: © OpenStreetMap contributors (ODbL).
Data penduduk (bila nanti diisi): sebutkan BPS Kota Surabaya dan tahun
publikasinya.

---

## LAMPIRAN

Lampiran berisi daftar tabel, gambar, dan berkas yang harus disisipkan
mahasiswa. Nomor gambar/tabel di bawah adalah usulan; sesuaikan dengan naskah
final.

### A. Daftar tabel yang sudah tersedia di draf

| No | Judul | Sumber angka |
|---|---|---|
| Tabel 4.1 | Ringkasan hasil buffer dan service area | `stat_ringkasan.csv` |
| Tabel 4.2 | Statistik per kelurahan | `stat_kelurahan.csv` |
| Tabel 4.3 | Lima kampus terjauh dari halte | `dokumentasi_database.md` |
| Tabel 3.1 | Sumber dan jenis data | metadata & `laporan_kualitas_data.md` |

### B. Daftar gambar yang harus dibuat/di-screenshot (manual)

| No | Isi gambar | Cara membuat | Nama file usulan |
|---|---|---|---|
| Gambar 3.1 | Peta lokasi penelitian (13 kelurahan + batas kecamatan) | QGIS layout | `fig_3_1_lokasi.png` |
| Gambar 3.2 | Diagram alur kerja | render Mermaid / gambar ulang | `fig_3_2_alur.png` |
| Gambar 4.1 | Peta buffer 400 m dan 800 m | QGIS, layer `buffer_400/800` | `fig_4_1_buffer.png` |
| Gambar 4.2 | Peta blindspot garis lurus 800 m | QGIS, layer `blindspot_garis_800` | `fig_4_2_blindspot_garis.png` |
| Gambar 4.3 | Peta service area dan blindspot jalan kaki 800 m | QGIS, layer `service_area_800` + `blindspot_jalan_800` | `fig_4_3_blindspot_jalan.png` |
| Gambar 4.4 | Peta status kampus | QGIS, layer `kampus_status` | `fig_4_4_kampus.png` |
| Gambar 4.5 | Screenshot peta web desktop | buka URL GitHub Pages, screenshot | `fig_4_5_web_desktop.png` |
| Gambar 4.6 | Screenshot peta web ponsel | buka URL di ponsel, screenshot | `fig_4_6_web_mobile.png` |
| Gambar 4.7 | Screenshot tabel PostGIS / query | pgAdmin atau QGIS DB Manager | `fig_4_7_postgis.png` |
| Gambar 4.8 | Screenshot layer hasil digitasi dibanding OSM | QGIS | `fig_4_8_digitasi.png` |

Simpan gambar di `03_Layout_Peta/` (peta QGIS), `05_WebGIS/screenshot/`
(screenshot web), atau folder lampiran laporan. Jangan menimpa file yang sudah
ada tanpa alasan.

### C. Berkas pendukung yang perlu dilampirkan/disebut

- `02_Geodatabase/dokumentasi_database.md` dan `sig_uas_dump.sql`
- `04_Hasil_Analisis/dokumentasi_analisis.md`
- `01_Data/Metadata/metadata_*.md` dan `laporan_kualitas_data.md`
- `05_WebGIS/README.md`
- `07_Project_QGIS/QGIS_Project.qgz` (manual)
- Layout peta PDF + PNG 300 DPI di `03_Layout_Peta/` (manual)

### D. Hal yang belum selesai (isi sebelum menyerahkan)

1. Data penduduk BPS (`penduduk_kelurahan.csv`) lalu jalankan ulang skrip 03.
2. Digitasi 22 poligon (sudah ada) — periksa kualitasnya di QGIS; kandidat
   area yang belum didigitasi ada di `kandidat_permukiman.*`.
3. Layout peta, file `.qgz`, PDF/PNG 300 DPI.
4. Deploy GitHub Pages, isi URL di `05_WebGIS/README.md`, ambil screenshot.
5. Tulis ulang seluruh bagian bertanda ISI MANUAL, cari 5 referensi nyata, cek
   Turnitin.
