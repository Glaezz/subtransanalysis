# DRAF LAPORAN AKHIR — Analisis Blindspot Halte Angkutan Umum terhadap Permukiman dan Kampus di Surabaya Timur

> Kode sumber angka `[S1]`-`[S7]` dan `[P1]` dijelaskan pada bagian 4.0.
> Atribusi data: © OpenStreetMap contributors (ODbL); data penduduk dan luas wilayah: BPS Kota Surabaya (2026).

---

## BAB I PENDAHULUAN

### 1.1 Latar Belakang

Angkutan umum perkotaan hanya dapat melayani masyarakat jika halte dapat dijangkau dengan mudah. Setiap perjalanan dengan angkutan umum diawali dan diakhiri dengan perjalanan menuju dan dari halte, yang dalam literatur disebut perjalanan _first mile_ dan _last mile_. Mohiuddin (2021) menyatakan bahwa keberhasilan angkutan umum bergantung pada tersedianya akses yang memadai ke dan dari halte. Dengan demikian, keberadaan halte di suatu kawasan belum cukup untuk menyimpulkan bahwa kawasan itu terlayani. Yang menentukan adalah apakah penduduk dan pengguna kawasan itu dapat mencapai halte dengan jarak berjalan kaki yang wajar.

Dalam perencanaan angkutan umum, kewajaran jarak berjalan kaki biasanya dinyatakan dengan ambang tertentu. El-Geneidy dkk. (2014) mencatat bahwa 400 meter (seperempat mil) merupakan ukuran standar yang paling umum dipakai untuk jarak berjalan kaki ke halte, sekaligus menunjukkan bahwa jarak berjalan kaki yang sebenarnya bervariasi menurut karakteristik layanan dan penggunanya. Di Indonesia, Keputusan Direktur Jenderal Perhubungan Darat Nomor 271/HK.105/DRJD/96 mengatur jarak antar tempat henti menurut tata guna lahan, dari 200-300 m di pusat kegiatan sangat padat hingga 500-1.000 m di kawasan campuran jarang (Direktorat Jenderal Perhubungan Darat, 1996). Ambang-ambang semacam ini menjadi dasar untuk menilai apakah suatu kawasan berada di dalam atau di luar jangkauan halte.

Persoalan berikutnya adalah cara mengukur jarak. Jarak garis lurus dari halte (_buffer_) mudah dihitung, tetapi tidak memperhitungkan sungai, rel, atau jaringan jalan yang terputus sehingga cenderung terlalu optimis (Oliver dkk., 2007). Jarak menurut jaringan jalan kaki lebih mendekati kondisi sebenarnya, tetapi membutuhkan data jaringan jalan dan perhitungan yang lebih rumit. Penelitian ini membandingkan kedua pendekatan tersebut.

Wilayah studi penelitian ini adalah Kecamatan Sukolilo dan Kecamatan Mulyorejo di Surabaya Timur, yang terdiri atas 13 kelurahan dengan luas 4.901,99 ha `[S3]`. Di dalamnya terdapat 32 fitur kampus `[S4]`, 122 halte di dalam batas kelurahan (dari 226 halte yang terpetakan di OSM, termasuk margin 1 km) `[S3]` `[S4]`, dan permukiman seluas 2.061,92 ha `[S3]`. Hasil analisis menunjukkan bahwa pada ambang 800 m, 42,9 % luas permukiman berada di luar jangkauan jalan kaki dari halte `[S1]`, sedangkan jika diukur dengan garis lurus angkanya hanya 16,3 % `[S1]`. Selisih ini menunjukkan bahwa peta sebaran halte saja dapat memberi kesan layanan yang lebih baik daripada kenyataannya, sehingga analisis _blindspot_ berbasis jaringan jalan diperlukan.

### 1.2 Rumusan Masalah

Berdasarkan latar belakang tersebut, rumusan masalah penelitian ini adalah sebagai berikut.

1. Berapa luas dan persentase permukiman di wilayah studi yang berada di dalam dan di luar jangkauan halte pada ambang 400 m dan 800 m jika diukur dengan jarak garis lurus (_buffer_)?
2. Berapa luas dan persentase yang sama jika diukur dengan jarak berjalan kaki menurut jaringan jalan (_network service area_), dan seberapa besar selisihnya dengan hasil _buffer_?
3. Kampus mana saja yang terlayani atau berada di luar jangkauan halte, dan kelurahan mana yang paling perlu diperhatikan berdasarkan persentase permukiman yang terlayani dan jumlah penduduknya?

### 1.3 Maksud dan Tujuan

**Maksud.** Penelitian ini bermaksud memetakan dan mengukur kesenjangan jangkauan halte angkutan umum (_blindspot first-mile/last-mile_) terhadap permukiman dan kampus di Kecamatan Sukolilo dan Mulyorejo, Surabaya.

**Tujuan.**

1. Mengukur _blindspot_ permukiman pada ambang 400 m dan 800 m dengan metode _buffer_ dan _overlay_ (`blindspot_garis_400/800`, `stat_ringkasan.csv`) `[S1]`.
2. Mengukur _blindspot_ dengan _network service area_ dan membandingkannya dengan hasil _buffer_ (`service_area_400/800`, `blindspot_jalan_400/800`) `[S1]` `[S3]`.
3. Menentukan status layanan tiap kampus dan kelurahan yang memiliki persentase permukiman terlayani terendah (`kampus_status`, `stat_kelurahan.csv`) `[S2]` `[S3]`.
4. Menyajikan data dan hasil analisis dalam geodatabase PostGIS dan peta web interaktif (`02_Geodatabase/`, `05_WebGIS/`) `[S5]` `[S6]`.

### 1.4 Manfaat

Bagi pemerintah kota dan dinas perhubungan, hasil penelitian ini memberi gambaran awal tentang kawasan yang perlu dipertimbangkan untuk penambahan halte, penyesuaian rute pengumpan (_feeder_), atau perbaikan akses pejalan kaki. Bagi operator angkutan umum, peta _blindspot_ dapat menjadi bahan evaluasi cakupan layanan. Bagi pengelola kampus, status layanan tiap kampus dapat menjadi dasar untuk berkoordinasi dengan operator, misalnya soal penempatan halte atau layanan antar-jemput. Bagi masyarakat, peta web yang dapat diakses terbuka membantu melihat posisi halte terhadap tempat tinggal atau kampus.

Dari sisi keilmuan, penelitian ini menunjukkan alur kerja yang dapat diulang: skrip mengambil data, menganalisis, memuat ke basis data, dan mengekspor ke peta web, sehingga metode yang sama dapat diterapkan di kecamatan lain hanya dengan mengubah konfigurasi wilayah. Manfaat ini dibatasi oleh kelengkapan data OpenStreetMap. Hasilnya sebaiknya dibaca sebagai indikasi awal, bukan sebagai satu-satunya dasar keputusan.

---

## BAB II TINJAUAN PUSTAKA

### 2.1 Gambaran Umum Studi Kasus

Wilayah studi berada di Surabaya Timur dan mencakup dua kecamatan, yaitu Sukolilo dan Mulyorejo `[S3]`. Kecamatan Sukolilo terdiri atas tujuh kelurahan dan Kecamatan Mulyorejo atas enam kelurahan, sehingga seluruhnya 13 kelurahan: Dukuh Sutorejo, Gebang Putih, Kalijudan, Kalisari, Kejawen Putih Tambak, Keputih, Klampis Ngasem, Manyar Sabrangan, Medokan Semampir, Menur Pumpungan, Mulyorejo, Ngiden Jangkungan, dan Semolowaru `[S4]`. Luas wilayah studi 4.901,99 ha `[S3]`.

Menurut BPS Kota Surabaya (2026) `[P1]`, jumlah penduduk tercatat di 13 kelurahan tersebut adalah 203.876 jiwa. Jumlah luas 13 kelurahan menurut BPS adalah 48,65 km², sehingga kepadatannya sekitar 4.191 jiwa/km². Luas poligon OSM untuk wilayah yang sama adalah 49,02 km²; selisih 0,37 km² (0,8 %) berasal dari perbedaan batas. Untuk kepadatan dipakai luas BPS karena penduduknya merupakan data administrasi. Kelurahan dengan penduduk tercatat terbanyak adalah Keputih (21.658 jiwa) dan Medokan Semampir (19.548 jiwa), sedangkan yang paling sedikit adalah Gebang Putih (7.581 jiwa) dan Kejawen Putih Tambak (7.774 jiwa) `[P1]`.

Di wilayah ini terpetakan 32 fitur kampus `[S4]`, antara lain Universitas Katolik Widya Mandala, Universitas Muhammadiyah Surabaya, dan Politeknik Perkapalan Negeri Surabaya `[S5]`. Data OSM mencatat 226 halte, 122 di antaranya berada di dalam batas 13 kelurahan `[S4]`. Kawasan permukiman yang terpetakan di OSM baru mencakup 31,0 % luas kelurahan sehingga perlu dilengkapi dengan digitasi manual `[S4]`.

Batas kelurahan dalam penelitian ini berasal dari OpenStreetMap (`admin_level=7`) `[S4]`. OSM dikelola secara sukarela sehingga batas, nama, dan atribut objeknya dapat berbeda dari data resmi pemerintah (Haklay, 2010). Contohnya, OSM memakai nama "Ngiden Jangkungan", sedangkan ejaan lengkapnya "Nginden Jangkungan". Pada penelitian ini nama versi OSM dipertahankan sebagai kunci penggabungan data, dan perbedaan penulisan diperiksa pada saat pencocokan nama.

### 2.2 Teori Pendukung

#### 2.2.1 Aksesibilitas dan perjalanan _first mile/last mile_

Aksesibilitas angkutan umum tidak hanya ditentukan oleh keberadaan rute dan halte, tetapi juga oleh kemudahan menuju halte tersebut. Perjalanan dari asal ke halte dan dari halte ke tujuan dikenal sebagai _first mile_ dan _last mile_, dan kualitas keduanya memengaruhi minat orang memakai angkutan umum (Mohiuddin, 2021). Kawasan yang berada jauh dari halte, atau terpisah dari halte oleh penghalang fisik, menjadi celah layanan atau _blindspot_.

#### 2.2.2 Ambang jarak berjalan kaki

Jarak 400 m (seperempat mil) merupakan ukuran standar yang paling umum dipakai untuk jarak berjalan kaki ke halte, tetapi jarak yang sebenarnya ditempuh orang bervariasi menurut jenis layanan, frekuensi, dan karakteristik pengguna maupun lingkungannya (El-Geneidy dkk., 2014). Karena itu ambang tunggal merupakan penyederhanaan. Penelitian ini memakai dua ambang. Ambang 400 m mengikuti ukuran yang umum dipakai. Ambang 800 m, dua kali lipatnya, dipakai sebagai batas yang lebih longgar. Dengan asumsi kecepatan berjalan sekitar 5 km/jam, kedua ambang itu setara dengan kira-kira 5 dan 10 menit berjalan kaki. Asumsi kecepatan ini merupakan pilihan peneliti, bukan angka dari sumber di atas. Pedoman Direktorat Jenderal Perhubungan Darat (1996) mengatur jarak antar tempat henti, bukan jarak berjalan kaki ke halte. Pedoman itu menetapkan 200-300 m untuk pusat kegiatan sangat padat, 300-400 m untuk kawasan padat dan permukiman kota, serta 500-1.000 m untuk kawasan campuran jarang. Ambang 400 m dalam penelitian ini sejalan dengan zona permukiman kota, sedangkan 800 m lebih longgar daripada pedoman dan dipakai sebagai skenario batas atas. Karena pedoman itu mengatur jarak antar halte, kedua ambang tetap merupakan pilihan metodologis, bukan angka standar akses.

#### 2.2.3 _Buffer_ dan _network service area_

Metode _buffer_ menggambar lingkaran dengan jari-jari tertentu di sekitar halte. Metode ini sederhana, tetapi tidak memperhitungkan kondisi sebenarnya seperti sungai, rel, atau jalan buntu, sehingga hasilnya cenderung terlalu optimis (Oliver dkk., 2007). Metode _network service area_ menelusuri jaringan jalan kaki dari halte sejauh jarak tertentu, sehingga area yang dihasilkan mengikuti jalan yang benar-benar dapat dilalui. Oliver dkk. (2007) menunjukkan bahwa pilihan antara _buffer_ lingkaran dan _buffer_ jaringan memengaruhi hasil analisis secara berarti, sehingga pilihan metode perlu dipertimbangkan dengan cermat dan dijelaskan.

#### 2.2.4 Kualitas data OpenStreetMap dan pengolahan jaringan jalan

OpenStreetMap (OSM) adalah data geografis yang dikumpulkan secara sukarela. Haklay (2010) membandingkan OSM dengan data Ordnance Survey di Inggris dan menemukan bahwa posisi objek OSM dapat cukup akurat, tetapi kelengkapan wilayah dan kelengkapan atributnya tidak merata. Temuan itu berlaku di Inggris, namun menjadi alasan untuk memeriksa kelengkapan data OSM di wilayah studi sebelum dipakai. Data OSM berlisensi ODbL dan penggunaannya mensyaratkan atribusi kepada OpenStreetMap contributors (OpenStreetMap, n.d.). Untuk jaringan jalan, penelitian ini memakai pustaka OSMnx yang dapat mengunduh data jaringan dari OSM, membentuknya menjadi graf, dan menganalisis rute (Boeing, 2017).

#### 2.2.5 Sistem koordinat dan operasi spasial

Operasi jarak, _buffer_, dan luas harus dilakukan pada sistem koordinat yang satuannya meter. Sistem koordinat geografis WGS 84 (EPSG:4326) memakai satuan derajat sehingga _buffer_ 400 tidak berarti 400 meter. Karena itu analisis dilakukan pada EPSG:32749 (WGS 84 / UTM zona 49S), sedangkan penyimpanan dan peta web memakai EPSG:4326. Dokumentasi PostGIS juga menegaskan bahwa satuan jarak pada fungsi ST*DWithin untuk tipe \_geometry* mengikuti sistem referensi koordinat datanya (PostGIS Project, n.d.).

#### 2.2.6 Geodatabase PostGIS dan peta web Leaflet

PostGIS adalah ekstensi basis data PostgreSQL untuk menyimpan dan meng-_query_ data spasial. Penelitian ini memakainya untuk _attribute join_ (menggabungkan tabel kelurahan dengan data penduduk lewat kunci yang sama), _spatial join_ (menentukan kelurahan tempat suatu halte atau kampus berada berdasarkan posisinya), dan _query_ spasial seperti mencari permukiman yang tidak memiliki halte dalam jarak 800 m. Untuk peta web dipakai Leaflet, pustaka JavaScript sumber terbuka untuk peta interaktif yang ramah perangkat seluler (Leaflet, n.d.).

#### 2.2.7 Definisi operasional

- **Halte** adalah titik di data OSM yang bertag `highway=bus_stop` atau `public_transport=platform` dengan `bus=yes`, setelah duplikat dalam jarak kurang dari 15 m dihapus `[S4]`.
- **Terlayani (garis lurus)**: bagian permukiman yang berada dalam _buffer_ halte sejauh 400 m atau 800 m.
- **Terlayani (jalan kaki)**: bagian permukiman yang berada dalam _service area_, yaitu ruas jalan yang terjangkau dari halte sejauh 400 m atau 800 m menurut jaringan jalan kaki, ditambah _buffer_ 50 m di sekeliling ruas tersebut `[S3]`.
- **_Blindspot_** adalah bagian permukiman (atau kampus) yang tidak terlayani pada ambang yang bersangkutan.
- **Permukiman** adalah poligon `landuse=residential` dari OSM ditambah hasil digitasi manual `[S3]`.

### 2.3 Penelitian Terdahulu

Tiga penelitian terdahulu yang relevan dirangkum pada Tabel 2.1.

Tabel 2.1 Perbandingan dengan penelitian terdahulu

| Penelitian             | Wilayah dan metode                                                                                                                                                                | Temuan utama                                                                                                                                                         | Perbedaan dengan penelitian ini                                                                                                                                                   |
| ---------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| El-Geneidy dkk. (2014) | Montréal, Kanada. Survei asal-tujuan dipakai untuk membentuk area layanan berjalan kaki yang bervariasi di sekitar halte.                                                         | Jarak berjalan kaki ke halte bervariasi menurut jenis layanan dan karakteristik pengguna. Area layanan yang diamati membantu menemukan celah dan duplikasi layanan.  | Penelitian ini tidak memakai survei perjalanan. Ambang 400 m dan 800 m ditetapkan tetap, dan analisis berbasis data terbuka (OSM).                                                |
| Oliver dkk. (2007)     | Greater Vancouver, Kanada. Membandingkan _buffer_ lingkaran dan _buffer_ jaringan jalan sejauh 1 km untuk mengaitkan tata guna lahan dengan perilaku berjalan kaki.               | Pilihan jenis _buffer_ berpengaruh besar pada hasil analisis. _Buffer_ lingkaran kurang tepat di area dengan sungai, rel, atau jaringan jalan yang kurang terhubung. | Studi itu bertema kesehatan dan tata guna lahan di sekitar tempat tinggal. Penelitian ini memakai perbandingan _buffer_ dan jaringan untuk menilai jangkauan halte angkutan umum. |
| Isra & Miro (2026)     | Koridor II Trans Padang, Kota Padang. SIG dipakai untuk mengukur jarak antar tempat pemberhentian bus dan menilainya terhadap SK Dirjen Perhubungan Darat No. 271/HK.105/DRJD/96. | Dari 88 tempat pemberhentian bus, 38 memenuhi standar jarak dan 50 tidak.                                                                                            | Studi itu menilai jarak antar halte sepanjang satu koridor. Penelitian ini menilai jangkauan halte terhadap permukiman dan kampus di dua kecamatan.                               |

Dibandingkan dengan ketiga penelitian tersebut, penelitian ini mencoba mengisi celah berikut. Pertama, ia membandingkan jangkauan halte secara langsung dengan dua metode (garis lurus dan jaringan jalan kaki) pada wilayah yang sama di Surabaya. Kedua, objek yang dinilai mencakup kampus selain permukiman. Ketiga, seluruh alur kerjanya reprodusibel dan memanfaatkan data terbuka, sehingga dapat diulang untuk wilayah lain.

---

## BAB III METODOLOGI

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

| No  | Data                          | Geometri      | Sumber                                                      | Lisensi/Keterangan                                                    |
| --- | ----------------------------- | ------------- | ----------------------------------------------------------- | --------------------------------------------------------------------- |
| 1   | Halte angkutan umum           | titik         | OpenStreetMap via Overpass (osmnx)                          | ODbL; tag `highway=bus_stop`, `public_transport=platform` + `bus=yes` |
| 2   | Kampus                        | poligon/titik | OpenStreetMap                                               | ODbL; `amenity=university` dan `amenity=college`                      |
| 3   | Permukiman                    | poligon       | OpenStreetMap + digitasi manual                             | ODbL; `landuse=residential`, ditambah 22 poligon digitasi             |
| 4   | Batas kelurahan               | poligon       | OpenStreetMap                                               | ODbL; `boundary=administrative`, `admin_level=7`                      |
| 5   | Jaringan jalan kaki           | garis         | OpenStreetMap                                               | ODbL; graf `network_type="walk"`                                      |
| 6   | Jumlah penduduk dan luas wilayah per kelurahan | tabel         | BPS Kota Surabaya (2026) `[P1]`                             | Data administrasi; jumlah penduduk dan `luas_km2` tersedia            |

Jumlah fitur hasil pengolahan `[S4]`:

| Layer      | Mentah | Olahan |
| ---------- | -----: | -----: |
| halte      |    253 |    226 |
| kampus     |     32 |     32 |
| permukiman |    113 |    113 |
| kelurahan  |    181 |     13 |
| jalan_walk | 25.706 | 25.706 |

Catatan: data mentah disimpan di `01_Data/Raw_Data/`; data olahan di
`01_Data/Processed_Data/layers.gpkg`. Jumlah penduduk dan luas wilayah per kelurahan
(`penduduk_kelurahan.csv`) diambil dari BPS Kota Surabaya (2026) `[P1]`.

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
4. **Data penduduk dan luas wilayah** diambil dari BPS Kota Surabaya (2026) `[P1]` dan diisi ke
   `01_Data/Raw_Data/penduduk_kelurahan.csv` mengikuti template. Skrip `03_load_postgis.py`
   melewati _attribute join_ bila berkas ini belum ada (tidak mengarang angka).

Tanggal unduh OSM: 12 Desember 2026 `[S4]`.

### 3.4 Tools dan Software

| Alat                                                                                 | Fungsi                                         |
| ------------------------------------------------------------------------------------ | ---------------------------------------------- |
| Python 3.11+ dengan `geopandas`, `shapely`, `pyogrio`, `osmnx`, `networkx`, `pandas` | unduh, bersihkan, analisis vektor dan jaringan |
| `sqlalchemy`, `geoalchemy2`, `psycopg2`                                              | memuat data ke PostGIS                         |
| PostgreSQL + PostGIS                                                                 | geodatabase, join, query spasial               |
| QGIS 3.x                                                                             | pemeriksaan data, digitasi manual, layout peta |
| Leaflet 1.9.4 + Turf.js 7.1.0                                                        | peta web interaktif (tanpa build step)         |
| Git                                                                                  | versi kode dan data                            |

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
    M --> N[("PostGIS: schema sig_uas<br/>10 tabel + view + query")]
    N --> O[("02_Geodatabase/sig_uas_dump.sql")]

    K --> P["04_export_web.py"]
    L --> P
    P --> Q[("05_WebGIS/source_code/data<br/>8 GeoJSON + ringkasan.json")]
    Q --> R["index.html + app.js + style.css<br/>Leaflet + Turf.js"]
    R --> S[("GitHub Pages<br/>peta web online")]
```

Gambar 3.2 versi siap cetak tersedia di
`03_Layout_Peta/fig_3_2_alur.png` dan dibuat otomatis oleh
`scripts/06_gambar_laporan.py`.

Skrip bantu `01b_kandidat_permukiman.py` tidak wajib dijalankan; fungsinya
hanya membuat daftar kandidat area yang belum didigitasi (bukti metode, bukan
layer analisis).

---

## BAB IV HASIL DAN PEMBAHASAN

### 4.0 Kode sumber angka

Semua angka di Bab IV dikutip dari berkas berikut (semuanya ada di repo):

| Kode   | Berkas                                                                                                  |
| ------ | ------------------------------------------------------------------------------------------------------- |
| `[S1]` | `04_Hasil_Analisis/Analisis_Lainnya/stat_ringkasan.csv`                                                 |
| `[S2]` | `04_Hasil_Analisis/Analisis_Lainnya/stat_kelurahan.csv`                                                 |
| `[S3]` | `04_Hasil_Analisis/dokumentasi_analisis.md`                                                             |
| `[S4]` | `01_Data/Metadata/laporan_kualitas_data.md`                                                             |
| `[S5]` | `02_Geodatabase/dokumentasi_database.md`                                                                |
| `[S6]` | `05_WebGIS/README.md`                                                                                   |
| `[S7]` | `05_WebGIS/source_code/data/ringkasan.json`                                                             |
| `[P1]` | `01_Data/Raw_Data/penduduk_kelurahan.csv` (sumber: BPS Kota Surabaya, 2026) |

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

**f. Data penduduk dan luas wilayah.** Jumlah penduduk dan luas wilayah per kelurahan diambil dari
BPS Kota Surabaya (2026) `[P1]`, dengan total 203.876 jiwa untuk 13 kelurahan. Berkas CSV sudah terisi,
sehingga `scripts/03_load_postgis.py` dapat dijalankan ulang; _attribute join_ menghasilkan view
`v_kelurahan_penduduk` dan Query C dapat dijalankan. Hasil Query C disajikan pada bagian 4.2.4.
Rincian sumber dan pemeriksaan angka ada di `01_Data/Metadata/metadata_penduduk.md`.

### 4.2 Hasil Analisis

#### 4.2.1 Ringkasan luas (semua ambang)

Tabel 4.1 — Ringkasan hasil analisis `[S1]`

| Analisis                | Ambang (m) | Luas (ha) | Persen permukiman (%) |
| ----------------------- | ---------: | --------: | --------------------: |
| Buffer (garis lurus)    |        400 |  2.931,31 |                     — |
| Terlayani garis lurus   |        400 |  1.117,96 |                  54,2 |
| Blindspot garis lurus   |        400 |    943,96 |                  45,8 |
| Service area jalan kaki |        400 |  1.451,19 |                     — |
| Terlayani jalan kaki    |        400 |    548,41 |                  26,6 |
| Blindspot jalan kaki    |        400 |  1.513,51 |                  73,4 |
| Buffer (garis lurus)    |        800 |  5.009,61 |                     — |
| Terlayani garis lurus   |        800 |  1.725,53 |                  83,7 |
| Blindspot garis lurus   |        800 |    336,38 |                  16,3 |
| Service area jalan kaki |        800 |  2.662,77 |                     — |
| Terlayani jalan kaki    |        800 |  1.177,34 |                  57,1 |
| Blindspot jalan kaki    |        800 |    884,58 |                  42,9 |

Basis persentase adalah luas permukiman total 2.061,92 ha `[S3]`.
Baris "buffer" dan "service area" adalah luas area jangkauan, bukan luas
permukiman, sehingga tidak memiliki persentase permukiman.

#### 4.2.2 Hasil per kelurahan

Tabel 4.2 — Statistik per kelurahan `[S2]`

|  ID | Kelurahan            | Halte | Permukiman 400 m (ha) | Terlayani garis 400 (ha) | % garis 400 | Terlayani jalan 400 (ha) | % jalan 400 | Terlayani garis 800 (ha) | % garis 800 | Terlayani jalan 800 (ha) | % jalan 800 |
| --: | -------------------- | ----: | --------------------: | -----------------------: | ----------: | -----------------------: | ----------: | -----------------------: | ----------: | -----------------------: | ----------: |
|   1 | Dukuh Sutorejo       |     2 |                133,63 |                    75,06 |        56,2 |                    40,14 |        30,0 |                   133,63 |       100,0 |                   110,08 |        82,4 |
|   2 | Gebang Putih         |     2 |                 65,94 |                    45,97 |        69,7 |                    12,05 |        18,3 |                    65,94 |       100,0 |                    64,29 |        97,5 |
|   3 | Kalijudan            |     4 |                107,85 |                    65,95 |        61,1 |                    26,70 |        24,8 |                   107,85 |       100,0 |                    78,23 |        72,5 |
|   4 | Kalisari             |     7 |                257,81 |                    53,29 |        20,7 |                    17,82 |         6,9 |                   124,99 |        48,5 |                    41,24 |        16,0 |
|   5 | Kejawen Putih Tambak |     3 |                152,13 |                    53,90 |        35,4 |                    25,83 |        17,0 |                   114,34 |        75,2 |                    66,34 |        43,6 |
|   6 | Keputih              |    23 |                377,49 |                   159,01 |        42,1 |                    93,62 |        24,8 |                   267,43 |        70,8 |                   168,67 |        44,7 |
|   7 | Klampis Ngasem       |    15 |                123,40 |                    96,17 |        77,9 |                    36,53 |        29,6 |                   123,40 |       100,0 |                    85,55 |        69,3 |
|   8 | Manyar Sabrangan     |    16 |                126,22 |                   119,99 |        95,1 |                    75,10 |        59,5 |                   126,22 |       100,0 |                   125,13 |        99,1 |
|   9 | Medokan Semampir     |    12 |                158,98 |                    48,22 |        30,3 |                    38,02 |        23,9 |                   110,66 |        69,6 |                    47,91 |        30,1 |
|  10 | Menur Pumpungan      |    10 |                130,08 |                   101,56 |        78,1 |                    46,22 |        35,5 |                   130,08 |       100,0 |                    90,73 |        69,8 |
|  11 | Mulyorejo            |    14 |                199,15 |                   150,30 |        75,5 |                    52,84 |        26,5 |                   199,15 |       100,0 |                   153,84 |        77,2 |
|  12 | Ngiden Jangkungan    |     4 |                 85,77 |                    47,74 |        55,7 |                    24,35 |        28,4 |                    85,76 |       100,0 |                    56,51 |        65,9 |
|  13 | Semolowaru           |    10 |                143,46 |                   100,80 |        70,3 |                    59,19 |        41,3 |                   136,08 |        94,9 |                    88,80 |        61,9 |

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

Tabel 4.3 — Lima kampus dengan jarak garis lurus terjauh ke halte `[S5]`

| Kampus                                                     | Kelurahan         | Jarak ke halte terdekat (m) |
| ---------------------------------------------------------- | ----------------- | --------------------------: |
| Universitas Katolik Widya Mandala                          | Kalisari          |                       850,5 |
| Sekolah Tinggi Ilmu Komunikasi Almamater Wartawan Surabaya | Ngiden Jangkungan |                       621,7 |
| Universitas Muhammadiyah Surabaya                          | Dukuh Sutorejo    |                       566,6 |
| Sekolah Tinggi Kesenian Wilwatikta                         | Klampis Ngasem    |                       406,5 |
| Politeknik Perkapalan Negeri Surabaya                      | Keputih           |                       312,6 |

#### 4.2.4 Hasil geodatabase dan peta web

- PostGIS memuat 8 tabel geometri (SRID 32749) dan 8 indeks GIST `[S5]`.
- Query A (permukiman > 800 m dari halte) menghasilkan 336,38 ha, sama dengan
  hasil SPEC-02 (selisih 0,00 %) `[S5]`. Query B menghasilkan tabel 5 kampus
  terjauh di atas `[S5]`. Query C (lima kelurahan berpenduduk terbanyak)
  menghasilkan Keputih (21.658 jiwa; 1.021 jiwa/km²; blindspot 55,3 %),
  Medokan Semampir (19.548; 10.288; 69,9 %), Semolowaru (19.080; 11.093; 38,1 %),
  Mulyorejo (17.664; 6.049; 22,8 %), dan Klampis Ngasem (17.225; 9.732; 30,7 %) `[S5]`.
- Peta web memuat 8 layer, 2 basemap, popup, legenda, dan pencarian `[S6]`.
- Ukuran setiap GeoJSON < 2 MB; file terbesar 0,05 MB `[S6]`.
- Angka panel peta web disalin dari `stat_ringkasan.csv`; misalnya blindspot
  jalan kaki 800 m ditampilkan 884,58 ha `[S7]`.

### 4.3 Interpretasi

**1. Buffer cenderung terlalu optimis.** Pada ambang 400 m, 54,2 % permukiman terlayani menurut garis lurus, tetapi hanya 26,6 % menurut jalan kaki, selisih 27,6 poin persentase. Pada ambang 800 m angkanya 83,7 % dan 57,1 %, selisih 26,6 poin `[S1]`. Artinya, sekitar seperempat luas permukiman tampak terlayani di peta _buffer_, tetapi tidak dapat dicapai dalam jarak yang sama jika harus mengikuti jalan. Temuan ini sejalan dengan pendapat Oliver dkk. (2007) bahwa _buffer_ lingkaran kurang tepat bila jaringan jalan membatasi gerak.

**2. Blindspot jalan kaki jauh lebih besar.** _Blindspot_ jalan kaki pada 800 m seluas 884,58 ha (42,9 %), sekitar 2,6 kali _blindspot_ garis lurus 336,38 ha (16,3 %). Pada 400 m perbandingannya 1.513,51 ha (73,4 %) terhadap 943,96 ha (45,8 %), sekitar 1,6 kali `[S1]`. Penghalang yang mungkin menjelaskan selisih ini adalah sungai atau saluran, rel, jalan buntu, dan permukiman yang hanya terhubung lewat gang yang tidak terpetakan di OSM. Sebab pastinya perlu diperiksa di peta, misalnya dengan melihat letak _blindspot_ terhadap sungai dan jalan utama `[PERIKSA]`.

**3. Perbedaan antarkelurahan besar.** Delapan dari 13 kelurahan terlayani 100 % pada 800 m garis lurus, tetapi persentase jalan kaki 800 m di kelurahan yang sama hanya 65,9-99,1 % `[S2]`. Kelurahan dengan persentase jalan kaki 800 m terendah adalah Kalisari (16,0 %), Medokan Semampir (30,1 %), Kejawen Putih Tambak (43,6 %), dan Keputih (44,7 %) `[S2]`. Kelurahan dengan persentase tertinggi adalah Manyar Sabrangan (99,1 %) dan Gebang Putih (97,5 %) `[S2]`.

**4. Jumlah halte tidak menjamin layanan merata.** Keputih memiliki 23 halte, paling banyak di antara 13 kelurahan, tetapi hanya 44,7 % permukimannya terlayani jalan kaki 800 m. Kalisari memiliki 7 halte, namun hanya 16,0 % `[S2]`. Sebaliknya, Gebang Putih dan Dukuh Sutorejo masing-masing hanya memiliki 2 halte di dalam batas kelurahan, tetapi 97,5 % dan 82,4 % permukimannya terlayani `[S2]`. Penyebab yang mungkin adalah letak halte yang menumpuk di satu ruas jalan, permukiman yang berada jauh dari ruas itu, atau halte di luar batas kelurahan yang tetap menjangkau permukiman di tepi (halte dalam margin 1 km ikut dihitung dalam analisis) `[S4]`. Dugaan ini perlu dicek dengan melihat peta per kelurahan `[PERIKSA]`.

**5. Kaitan dengan jumlah penduduk.** Jumlah penduduk tercatat di Keputih (21.658 jiwa) dan Medokan Semampir (19.548 jiwa) adalah yang terbanyak dan kedua terbanyak di wilayah studi `[P1]`. Kedua kelurahan ini juga termasuk empat kelurahan dengan persentase terlayani jalan kaki 800 m terendah `[S2]`. Kalisari, dengan 15.728 jiwa, memiliki persentase terlayani terendah. Perbandingan lengkap disajikan pada Tabel 4.4. Perlu diingat bahwa jumlah penduduk adalah data administrasi BPS dan tidak menunjukkan sebaran penduduk di dalam kelurahan, sehingga tabel ini tidak dapat dibaca sebagai jumlah penduduk yang berada di dalam _blindspot_.

Tabel 4.4 — Jumlah penduduk dan persentase permukiman terlayani jalan kaki 800 m (diurutkan dari persentase terendah)

| Kelurahan            | Penduduk (jiwa) [P1] | Halte dalam wilayah [S2] | % terlayani jalan kaki 800 m [S2] |
| -------------------- | -------------------: | -----------------------: | --------------------------------: |
| Kalisari             |               15.728 |                        7 |                              16,0 |
| Medokan Semampir     |               19.548 |                       12 |                              30,1 |
| Kejawen Putih Tambak |                7.774 |                        3 |                              43,6 |
| Keputih              |               21.658 |                       23 |                              44,7 |
| Semolowaru           |               19.080 |                       10 |                              61,9 |
| Ngiden Jangkungan    |               15.166 |                        4 |                              65,9 |
| Klampis Ngasem       |               17.225 |                       15 |                              69,3 |
| Menur Pumpungan      |               15.686 |                       10 |                              69,8 |
| Kalijudan            |               14.283 |                        4 |                              72,5 |
| Mulyorejo            |               17.664 |                       14 |                              77,2 |
| Dukuh Sutorejo       |               16.242 |                        2 |                              82,4 |
| Gebang Putih         |                7.581 |                        2 |                              97,5 |
| Manyar Sabrangan     |               16.241 |                       16 |                              99,1 |

**6. Status kampus.** Dari 32 kampus, 21 terlayani dalam 400 m, 6 terlayani pada 400-800 m, dan 5 berada di luar 800 m `[S3]`. Kampus dengan jarak garis lurus terjauh ke halte adalah Universitas Katolik Widya Mandala di Kalisari (850,5 m), disusul STIKOSA-AWS di Ngiden Jangkungan (621,7 m) dan Universitas Muhammadiyah Surabaya di Dukuh Sutorejo (566,6 m) `[S5]`. Status kampus pada `[S3]` dihitung dengan `jarak_jalan_m`, yaitu jarak menurut jaringan jalan kaki; `jarak_garis_m` hanya dipakai bila jaringan tidak terhubung. Karena itu kampus dapat berstatus blindspot walaupun jarak garis lurusnya kurang dari 800 m. Tabel 4.3 hanya menunjukkan lima kampus dengan jarak garis lurus terjauh, bukan status layanan. Sebagian kampus di OSM hanya berupa titik yang diberi _buffer_ 50 m, sehingga jarak kampus ke halte dapat berbeda dari jarak dari gerbang kampus `[S4]`.

### 4.4 Pembahasan

**1. Batas bawah dan batas atas.** _Service area_ hanya mencakup ruas jalan yang terjangkau ditambah _buffer_ 50 m. Persentase terlayani jalan kaki adalah batas bawah, sedangkan _blindspot_ jalan kaki adalah batas atas. Nilai sebenarnya diperkirakan berada di antara hasil garis lurus dan hasil jalan kaki `[S3]`. Pembaca sebaiknya melihat kedua hasil bersamaan, bukan memilih salah satunya.

**2. Pemilihan ambang.** Ambang 400 m dan 800 m adalah penyederhanaan. El-Geneidy dkk. (2014) menunjukkan bahwa jarak berjalan kaki yang sebenarnya bervariasi menurut jenis layanan dan karakteristik pengguna. Hasil penelitian ini karena itu berlaku untuk ambang yang dipilih dan tidak dapat langsung dibaca sebagai jangkauan sebenarnya setiap orang. Penelitian lanjutan dapat menguji sensitivitas hasil terhadap ambang lain, misalnya 300 m atau 600 m.

**3. Halte tidak dapat difilter per operator.** Hanya 8 dari 226 halte yang bertag operator Surabaya, dan tidak ada yang bertag Trans Semanggi `[S4]`. Karena itu analisis memakai semua halte bus di OSM, sehingga hasilnya mengukur akses ke halte angkutan umum secara umum, bukan ke satu layanan tertentu seperti Suroboyo Bus atau Wira-Wiri `[S3]` `[S4]`. Selain itu, data tidak memuat jadwal atau frekuensi layanan, sehingga halte yang jarang dilayani diperlakukan sama dengan halte yang sering dilayani.

**4. Kelengkapan permukiman OSM.** Cakupan awal `landuse=residential` hanya 31,0 % luas kelurahan `[S4]`. Digitasi manual menambah 542,98 ha `[S3]`. Haklay (2010) menemukan bahwa kelengkapan OSM tidak merata. Pengalaman di wilayah studi ini sejalan dengan temuan tersebut. Walaupun sudah dilengkapi, masih mungkin ada permukiman yang belum terpetakan, dan hal itu memengaruhi penyebut pada semua persentase.

**5. Kawasan terbangun campuran.** Poligon permukiman juga memuat ruko, masjid, sekolah, rumah sakit, dan fasilitas komersial lain. Mal yang menempel pada poligon permukiman seluas 46,2 ha (0,9 % wilayah studi) membuat luas permukiman sedikit lebih besar dari yang sebenarnya `[S3]`. Pengaruhnya pada persentase relatif kecil, tetapi arahnya perlu dicatat.

**6. Data penduduk dan luas wilayah.** Jumlah penduduk dari BPS `[P1]` menolong menilai kelurahan mana yang berpenduduk banyak, tetapi tidak menunjukkan sebaran penduduk di dalam kelurahan. Luas wilayah per kelurahan juga tersedia dari BPS, sehingga kepadatan bruto dapat dihitung: Kalisari 2.834 jiwa/km², Klampis Ngasem 9.732 jiwa/km², dan Keputih 1.021 jiwa/km² (Keputih luas karena wilayahnya 21,22 km²). Secara agregat, 203.876 jiwa dibagi 48,65 km² menghasilkan 4.191 jiwa/km². Kepadatan ini tidak menunjukkan sebaran penduduk di dalam kelurahan. Untuk menilai prioritas dengan lebih tegas, penelitian lanjutan dapat memakai data kepadatan yang lebih rinci, misalnya per blok atau per RW.

**7. Jaringan jalan dan fasilitas pejalan kaki.** Graf jalan kaki OSM tidak menunjukkan ada tidaknya trotoar, penyeberangan, atau gang kecil yang belum terpetakan. Gang yang belum terpetakan menyebabkan jarak jalan kaki terlalu panjang, sedangkan rintangan yang tidak tercatat, seperti jalan tanpa penyeberangan, menyebabkan jarak terlalu pendek. Karena itu hasil jalan kaki bukan angka pasti.

**8. Perbandingan dengan penelitian terdahulu.** El-Geneidy dkk. (2014) memakai survei perjalanan untuk membentuk area layanan yang bervariasi, sedangkan penelitian ini memakai ambang tetap. Oliver dkk. (2007) menunjukkan pentingnya memilih jenis _buffer_, dan hasil penelitian ini memperlihatkan hal serupa pada konteks halte angkutan umum, yaitu selisih sekitar 27 poin persentase antara _buffer_ dan jaringan pada kedua ambang. Isra dan Miro (2026) menilai jarak antar halte di satu koridor, sedangkan penelitian ini menilai jangkauan halte terhadap permukiman. Karena perbedaan tujuan dan wilayah tersebut, angka-angkanya tidak dapat dibandingkan langsung.

**9. Kekuatan hasil sebagai dasar kebijakan.** Hasil ini cukup kuat untuk menunjukkan kawasan yang perlu diperiksa lebih lanjut, misalnya Kalisari dan Medokan Semampir, tetapi belum cukup untuk menentukan lokasi halte baru. Keputusan seperti itu membutuhkan survei lapangan, data frekuensi layanan, dan data sebaran penduduk yang lebih rinci.

**10. Rekomendasi metodologis.** Penelitian lanjutan dapat (a) memfilter halte per operator setelah tag OSM dilengkapi atau memakai data dari dinas perhubungan, (b) memakai data jaringan yang memuat gang dan trotoar, (c) mengganti ambang tetap dengan jarak berjalan kaki hasil survei, dan (d) memboboti hasil dengan sebaran penduduk.

---

## BAB V KESIMPULAN DAN SARAN

### 5.1 Kesimpulan

1. Pada ambang 400 m, 54,2 % permukiman (1.117,96 ha dari 2.061,92 ha) terlayani menurut garis lurus dan 45,8 % (943,96 ha) menjadi _blindspot_. Pada ambang 800 m, 83,7 % terlayani dan 16,3 % (336,38 ha) menjadi _blindspot_ `[S1]`. Hasil ini menjawab rumusan masalah pertama.
2. Jika diukur menurut jaringan jalan kaki, hanya 26,6 % permukiman terlayani pada 400 m dan 57,1 % pada 800 m. _Blindspot_-nya 1.513,51 ha (73,4 %) pada 400 m dan 884,58 ha (42,9 %) pada 800 m `[S1]`. Selisih dengan hasil _buffer_ sekitar 27 poin persentase pada kedua ambang, sehingga _buffer_ saja memberi kesan jangkauan yang lebih baik daripada yang dapat dicapai dengan berjalan kaki. Hasil ini menjawab rumusan masalah kedua.
3. Dari 32 kampus, 21 terlayani dalam 400 m, 6 pada 400-800 m, dan 5 berada di luar 800 m `[S3]`. Kelurahan dengan persentase permukiman terlayani jalan kaki 800 m terendah adalah Kalisari (16,0 %), Medokan Semampir (30,1 %), Kejawen Putih Tambak (43,6 %), dan Keputih (44,7 %) `[S2]`. Keputih dan Medokan Semampir juga merupakan dua kelurahan berpenduduk tercatat terbanyak `[P1]`. Hasil ini menjawab rumusan masalah ketiga.
4. Jumlah halte di suatu kelurahan tidak otomatis menghasilkan jangkauan yang baik, karena letak halte terhadap permukiman dan jaringan jalan ikut menentukan `[S2]`.
5. Hasil ini adalah indikasi awal. Data OSM belum lengkap (permukiman awal 31,0 %), halte tidak dapat difilter per operator, dan tidak ada data frekuensi layanan `[S3]` `[S4]`.

### 5.2 Saran

**Untuk pemerintah kota dan operator angkutan umum.**

1. Memeriksa lebih dahulu kelurahan dengan persentase permukiman terlayani terendah pada Tabel 4.2 dan Tabel 4.4, yaitu Kalisari, Medokan Semampir, Kejawen Putih Tambak, dan Keputih, melalui survei lapangan. Penentuan lokasi halte baru sebaiknya menunggu hasil survei tersebut, karena hasil penelitian ini hanya menunjukkan kawasan yang perlu diperiksa.
2. Mempertimbangkan perbaikan akses pejalan kaki, misalnya penyeberangan atau penghubung antar ruas, di tempat yang jarak garis lurusnya dekat tetapi jarak jalan kakinya jauh.
3. Melengkapi data halte per operator dan data frekuensi layanan agar analisis dapat dibuat untuk layanan tertentu.

**Untuk kampus.** Kampus yang berada di luar 400 m, misalnya Universitas Katolik Widya Mandala, STIKOSA-AWS, dan Universitas Muhammadiyah Surabaya `[S5]`, dapat berkoordinasi dengan operator untuk membahas penempatan halte atau layanan antar-jemput. Posisi gerbang kampus perlu dicek lebih dahulu karena di OSM sebagian kampus hanya berupa titik.

**Untuk penelitian lanjutan.**

1. Memakai data penduduk dan luas yang lebih rinci per RW atau blok, agar prioritas dapat diboboti dengan sebaran penduduk, bukan hanya jumlah penduduk kelurahan.
2. Menguji sensitivitas hasil terhadap ambang jarak lain dan memakai jarak berjalan kaki dari survei.
3. Melengkapi permukiman dan jaringan gang dengan digitasi tambahan.

**Untuk pengembangan peta web.** Peta dapat ditambah fitur klik di peta untuk melihat jarak ke halte terdekat dan statusnya. Fitur ini sebaiknya ditulis dengan jelas sebagai jarak garis lurus, sehingga pembaca tidak menyamakannya dengan hasil _service area_.

---

## DAFTAR PUSTAKA

Badan Pusat Statistik Kota Surabaya. (2026). _Mulyorejo District in Figures 2026_ [Data Statistik Kecamatan Mulyorejo]. BPS Kota Surabaya. https://surabayakota.bps.go.id/en/publication/2026/09/28/0574ff0963db6c5004166a96/mulyorejo-district-in-figures-2026.html (diakses 13 Desember 2026)

Badan Pusat Statistik Kota Surabaya. (2026). _Sukolilo District in Figures 2026_ [Data Statistik Kecamatan Sukolilo]. BPS Kota Surabaya. https://surabayakota.bps.go.id/en/publication/2026/09/28/e138c8da82d43c21dc69f397/sukolilo-district-in-figures-2026.html (diakses 13 Desember 2026)

Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. _Computers, Environment and Urban Systems, 65_, 126-139. https://doi.org/10.1016/j.compenvurbsys.2017.05.004

Direktorat Jenderal Perhubungan Darat. (1996). _Pedoman teknis perekayasaan tempat perhentian kendaraan penumpang umum_ (Keputusan Direktur Jenderal Perhubungan Darat Nomor 271/HK.105/DRJD/96). Departemen Perhubungan.

El-Geneidy, A., Grimsrud, M., Wasfi, R., Tétreault, P., & Surprenant-Legault, J. (2014). New evidence on walking distances to transit stops: Identifying redundancies and gaps using variable service areas. _Transportation, 41_(1), 193-210. https://doi.org/10.1007/s11116-013-9508-z

Haklay, M. (2010). How good is volunteered geographical information? A comparative study of OpenStreetMap and Ordnance Survey datasets. _Environment and Planning B: Planning and Design, 37_(4), 682-703. https://doi.org/10.1068/b35097

Isra, F., & Miro, F. (2026). _Optimalisasi tempat pemberhentian bus (TPB) dan penentuan lokasi potensial halte Trans Padang berbasis geospasial di Koridor II RTH Imam Bonjol–Bungus Teluk Kabung, Kota Padang_ [Tugas akhir, Universitas Bung Hatta]. Repository Universitas Bung Hatta. https://repository.bunghatta.ac.id/id/eprint/2685/

Leaflet. (n.d.). _Leaflet: An open-source JavaScript library for interactive maps_. https://leafletjs.com/ (diakses 12 Desember 2026)

Mohiuddin, H. (2021). Planning for the first and last mile: A review of practices at selected transit agencies in the United States. _Sustainability, 13_(4), 2222. https://doi.org/10.3390/su13042222

Oliver, L. N., Schuurman, N., & Hall, A. W. (2007). Comparing circular and network buffers to examine the influence of land use on walking for leisure and errands. _International Journal of Health Geographics, 6_, 41. https://doi.org/10.1186/1476-072X-6-41

OpenStreetMap. (n.d.). _Copyright and license_. https://www.openstreetmap.org/copyright (diakses 12 Desember 2026)

PostGIS Project. (n.d.). _ST_DWithin_. PostGIS documentation. https://postgis.net/docs/ST_DWithin.html (diakses 12 Desember 2026)

Atribusi data: © OpenStreetMap contributors (ODbL); data penduduk dan luas wilayah: BPS Kota Surabaya (2026).

---

## LAMPIRAN

Lampiran berisi daftar tabel, gambar, dan berkas yang harus disisipkan
mahasiswa. Nomor gambar/tabel di bawah adalah usulan; sesuaikan dengan naskah
final.

### A. Daftar tabel yang sudah tersedia di draf

| No        | Judul                                    | Sumber angka                                   |
| --------- | ---------------------------------------- | ---------------------------------------------- |
| Tabel 4.1 | Ringkasan hasil buffer dan service area  | `stat_ringkasan.csv`                           |
| Tabel 4.2 | Statistik per kelurahan                  | `stat_kelurahan.csv`                           |
| Tabel 4.3 | Lima kampus terjauh dari halte           | `dokumentasi_database.md`                      |
| Tabel 3.1 | Sumber dan jenis data                    | metadata & `laporan_kualitas_data.md`          |
| Tabel 2.1 | Perbandingan dengan penelitian terdahulu | pustaka                                        |
| Tabel 4.4 | Penduduk dan persentase terlayani        | `penduduk_kelurahan.csv`, `stat_kelurahan.csv` |

### B. Daftar gambar yang sudah tersedia

| No         | Isi gambar                                       | Cara membuat                                      | Nama file usulan              |
| ---------- | ------------------------------------------------ | ------------------------------------------------- | ----------------------------- |
| Gambar 3.1 | Peta lokasi penelitian 13 kelurahan              | layout QGIS otomatis `scripts/05_layout_qgis.py`  | `fig_3_1_lokasi.png`          |
| Gambar 3.2 | Diagram alur kerja                               | otomatis `scripts/06_gambar_laporan.py`           | `fig_3_2_alur.png`            |
| Gambar 4.1 | Peta buffer 400 m dan 800 m                      | layout QGIS otomatis, layer `buffer_400/800`      | `fig_4_1_buffer.png`          |
| Gambar 4.2 | Peta blindspot garis lurus 800 m                 | layout QGIS otomatis, layer `blindspot_garis_800` | `fig_4_2_blindspot_garis.png` |
| Gambar 4.3 | Peta service area dan blindspot jalan kaki 800 m | layout QGIS otomatis                              | `fig_4_3_blindspot_jalan.png` |
| Gambar 4.4 | Peta status kampus                               | layout QGIS otomatis, layer `kampus_status`       | `fig_4_4_kampus.png`          |
| Gambar 4.5 | Screenshot peta web desktop                      | buka URL GitHub Pages, screenshot                 | `fig_4_5_web_desktop.png`     |
| Gambar 4.6 | Screenshot peta web ponsel                       | buka URL di ponsel, screenshot                    | `fig_4_6_web_mobile.png`      |
| Gambar 4.7 | Tabel dan Query C PostGIS                        | otomatis `scripts/06_gambar_laporan.py`           | `fig_4_7_postgis.png`         |
| Gambar 4.8 | Peta layer hasil digitasi dibanding OSM          | layout QGIS otomatis                              | `fig_4_8_digitasi.png`        |

Simpan gambar di `03_Layout_Peta/` (peta QGIS), `05_WebGIS/screenshot/`
(screenshot web), atau folder lampiran laporan. Jangan menimpa file yang sudah
ada tanpa alasan.

### C. Berkas pendukung yang perlu dilampirkan/disebut

- `02_Geodatabase/dokumentasi_database.md` dan `sig_uas_dump.sql`
- `04_Hasil_Analisis/dokumentasi_analisis.md`
- `01_Data/Metadata/metadata_*.md` dan `laporan_kualitas_data.md`
- `05_WebGIS/README.md`
- `07_Project_QGIS/QGIS_Project.qgz` (layout otomatis `AUTO_*`)
- Layout peta PDF + PNG 300 DPI di `03_Layout_Peta/` (otomatis via
  `scripts/05_layout_qgis.py`)
