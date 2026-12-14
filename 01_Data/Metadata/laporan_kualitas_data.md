# Laporan Kualitas Data — Data OSM Wilayah Studi

Laporan ini merangkum kualitas data OpenStreetMap yang digunakan dalam analisis.
Seluruh angka dihitung dari data hasil unduhan dan pengolahan, bukan perkiraan.

**Sumber data:** OpenStreetMap via Overpass API (pustaka osmnx)
**Wilayah studi:** Kecamatan Sukolilo, Surabaya, Indonesia, Kecamatan Mulyorejo, Surabaya, Indonesia
**Atribusi:** © OpenStreetMap contributors (ODbL)

## 1. Jumlah fitur mentah vs olahan

| layer | mentah | olahan |
|---|---|---|
| halte | 253 | 226 |
| kampus | 32 | 32 |
| permukiman | 113 | 113 |
| kelurahan | 181 | 13 |
| jalan_walk | 25706 | 25706 |


Catatan: kolom "mentah" adalah jumlah fitur hasil unduhan OSM yang disimpan di
`01_Data/Raw_Data/`; "olahan" adalah jumlah fitur setelah deduplikasi/pemotongan.
Untuk `kelurahan`, angka mentah (181) mencakup semua level administrasi dalam
wilayah studi (kecamatan, kelurahan, RW), sedangkan hasil olahan hanya level
kelurahan yang dipilih setelah verifikasi nama.

## 2. Halte

- Fitur mentah (bus_stop + platform bus): 253
- Duplikat dengan `osmid` sama dihapus: 0
- Duplikat titik berjarak < 15 m dihapus: 27
- Jumlah halte akhir: 226 (di dalam wilayah studi: 122)
- Halte tanpa `name`: 0 (0.0%)

**Frekuensi tag `operator`** (10 teratas):

| nilai | jumlah |
|---|---|
| tanpa operator | 216 |
| Wirawiri Suroboyo | 8 |
| Universitas Airlangga | 2 |

**Frekuensi tag `network`** (10 teratas):

| nilai | jumlah |
|---|---|
| tanpa network | 216 |
| FD04 | 8 |
| Bus Flash Universitas Airlangga | 2 |

**Statistik tag layanan Surabaya** (tidak dipakai sebagai filter, hanya dilaporkan):

- Halte dengan `operator`/`network`/`name` mengandung "Suroboyo": 8
- ... mengandung "Semanggi": 0
- ... mengandung "Wira": 8
- Total halte: 226

## 3. Kampus

Jumlah kampus ditemukan: 32

1. Diploma Teknik Sipil ITS (poligon OSM)
2. FTMM (titik OSM (buffer 50 m, bukan luas sebenarnya))
3. Gedung SAW PENS (titik OSM (buffer 50 m, bukan luas sebenarnya))
4. Institut Teknologi Adhi Tama Surabaya (poligon OSM)
5. Institut Teknologi Sepuluh Nopember (poligon OSM)
6. Kampus C Universitas Airlangga (poligon OSM)
7. Politeknik Elektronika Negeri Surabaya (poligon OSM)
8. Politeknik Perkapalan Negeri Surabaya (titik OSM (buffer 50 m, bukan luas sebenarnya))
9. STIAPAS (poligon OSM)
10. STIAPAS (poligon OSM)
11. STIE Perbanas (poligon OSM)
12. STIESIA (poligon OSM)
13. STIKES Surabaya (poligon OSM)
14. Sekolah Tinggi Agama Islam Luqman Al Hakim (poligon OSM)
15. Sekolah Tinggi Ilmu Administrasi Panglima Sudirman (poligon OSM)
16. Sekolah Tinggi Ilmu Ekonomi Artha Bodhi Iswara (poligon OSM)
17. Sekolah Tinggi Ilmu Ekonomi Perbanas (titik OSM (buffer 50 m, bukan luas sebenarnya))
18. Sekolah Tinggi Ilmu Komunikasi Almamater Wartawan Surabaya (poligon OSM)
19. Sekolah Tinggi Kesenian Wilwatikta (poligon OSM)
20. Universitas 17 Agustus 1945 Surabaya (poligon OSM)
21. Universitas Dr. Soetomo (poligon OSM)
22. Universitas Dr. Soetomo (Unitomo) (titik OSM (buffer 50 m, bukan luas sebenarnya))
23. Universitas Hang Tuah (poligon OSM)
24. Universitas Kartini (poligon OSM)
25. Universitas Kartini Surabaya (poligon OSM)
26. Universitas Katolik Darma Cendika (poligon OSM)
27. Universitas Katolik Widya Mandala (poligon OSM)
28. Universitas Muhammadiyah Surabaya (poligon OSM)
29. Universitas Narotama (poligon OSM)
30. Universitas Putra Bangsa (poligon OSM)
31. Universitas WR Supratman (poligon OSM)
32. Universitas Widya Kartika (poligon OSM)

Catatan: kampus yang di OSM hanya berupa titik diberi buffer 50 m sebagai
penanda lokasi. Buffer tersebut **bukan** luas kampus sebenarnya dan tidak
digunakan sebagai luas kampus.

## 4. Permukiman (landuse=residential)

- Jumlah poligon mentah: 113
- Geometri tidak valid yang diperbaiki dengan `make_valid`: 0
- Serpihan < 10 m2 dibuang setelah pemotongan: 0
- Jumlah poligon akhir: 113
- Total luas poligon mentah: 17.989 km2

Angka 17.989 km2 merupakan penjumlahan luas seluruh poligon OSM sebelum
digabungkan. Poligon tersebut dapat saling tumpang tindih, sehingga angka ini
bukan luas permukiman gabungan yang dipakai dalam analisis.

### Cakupan permukiman per kelurahan

| kelurahan | luas_kelurahan_km2 | luas_permukiman_km2 | persen |
|---|---|---|---|
| Dukuh Sutorejo | 3.416 | 0.902 | 26.4 |
| Gebang Putih | 0.902 | 0.658 | 72.9 |
| Kalijudan | 1.442 | 0.367 | 25.4 |
| Kalisari | 6.377 | 2.578 | 40.4 |
| Kejawen Putih Tambak | 3.181 | 1.383 | 43.5 |
| Keputih | 20.487 | 3.286 | 16.0 |
| Klampis Ngasem | 1.752 | 0.732 | 41.8 |
| Manyar Sabrangan | 1.566 | 1.248 | 79.7 |
| Medokan Semampir | 2.497 | 0.884 | 35.4 |
| Menur Pumpungan | 1.635 | 0.543 | 33.2 |
| Mulyorejo | 2.943 | 1.713 | 58.2 |
| Ngiden Jangkungan | 1.057 | 0.458 | 43.3 |
| Semolowaru | 1.764 | 0.439 | 24.9 |

**Total cakupan permukiman: 31.0%** dari luas seluruh kelurahan di wilayah studi.

## 5. Kelurahan

- `admin_level` yang tersedia di OSM: {'5': 1, '6': 7, '7': 23, '9': 150}
- `admin_level` yang dipakai: 7
- Jumlah kelurahan terpilih: 13
- Nama kelurahan: Dukuh Sutorejo, Gebang Putih, Kalijudan, Kalisari, Kejawen Putih Tambak, Keputih, Klampis Ngasem, Manyar Sabrangan, Medokan Semampir, Menur Pumpungan, Mulyorejo, Ngiden Jangkungan, Semolowaru

## 6. Jaringan jalan kaki

- Jumlah ruas jalan (edges) hasil unduhan: 25706
- Jumlah ruas setelah pembersihan: 25706
- Total panjang jaringan: 1,756.43 km
- Jaringan ini dipakai untuk analisis *network service area*.

## 7. Keterbatasan data OSM

Data OpenStreetMap dibuat oleh relawan, sehingga kelengkapannya tidak seragam.
Untuk wilayah studi ini perlu diperhatikan:

1. **Halte**: hanya 226 halte yang ditemukan di dalam wilayah studi
   ditambah margin 1000 m. Halte yang belum dipetakan di OSM
   tidak akan terhitung, sehingga luas blindspot bisa tampak lebih besar dari
   kenyataan. Persentase halte tanpa nama sebesar 0.0% menunjukkan bahwa
   identifikasi layanan berdasarkan nama tidak dapat diandalkan.
2. **Permukiman**: hanya poligon dengan tag `landuse=residential` yang terhitung.
   Kawasan permukiman yang belum diberi tag (atau bertag `landuse=residential`
   tapi belum dipetakan) tidak masuk analisis. Cakupan total 31.0%
   dari luas kelurahan menunjukkan seberapa lengkap pemetaan ini.
3. **Kampus**: sebagian kampus hanya berupa titik, sehingga bentuk dan luasnya
   tidak dapat dipakai; analisis luas kampus dibatasi pada kampus bertipe poligon.
4. **Batas administrasi**: batas kelurahan di OSM dapat berbeda sedikit dari
   batas resmi BPS/ pemerintah, sehingga luas per kelurahan bersifat perkiraan.
   Jumlah kelurahan yang ditemukan (13) juga bergantung pada
   kelengkapan pemetaan OSM dan bisa kurang dari jumlah kelurahan resmi.
5. **Tanggal unduh**: data diambil pada 2026-12-12 13:42 (halte), 2026-12-12 13:48 (kampus), 2026-12-12 13:48 (permukiman), 2026-12-12 13:48 (kelurahan), 2026-12-12 13:40 (jalan). OSM terus
   berubah; hasil analisis hanya berlaku untuk kondisi pada tanggal tersebut.
6. **Jaringan jalan kaki**: hanya jalan yang dapat dilalui pejalan kaki menurut
   tag OSM; gang kecil yang belum dipetakan tidak terhitung, sehingga area yang
   sebenarnya bisa dijangkau dengan berjalan kaki bisa lebih luas.

> © OpenStreetMap contributors (ODbL)
