# Dokumen Kebutuhan Produk — Analisis Blindspot Halte Angkutan Umum Surabaya

| | |
|---|---|
| Status | Final |
| Penyusun | Fieza Rausyan Al Ghifari |
| Konteks | Tugas individu mata kuliah Sistem Informasi Geografis |
| Batas waktu | 15 Desember 2026, 23.59 WIB |

## 1. Masalah

Halte angkutan umum hanya berguna jika orang dapat mencapainya dengan berjalan
kaki yang wajar. Pemetaan sebaran halte saja tidak menjawab pertanyaan:
**permukiman dan kampus mana yang berada di luar jangkauan jalan kaki ideal?**

Area tersebut disebut *blindspot*, yaitu celah layanan *first-mile/last-mile*.

## 2. Tujuan

1. Mengidentifikasi dan mengukur blindspot halte pada ambang 400 m dan 800 m
   terhadap permukiman dan kampus di wilayah studi.
2. Membandingkan jarak garis lurus (*buffer*) dengan jarak jalan kaki
   sebenarnya (*network service area*).
3. Menyajikan hasil sebagai peta web interaktif dan laporan yang memenuhi
   ketentuan tugas.

**Kriteria keberhasilan:** seluruh ketentuan tugas terpenuhi; angka pada
laporan, peta web, dan basis data konsisten.

## 3. Pertanyaan analisis

- Berapa persen luas permukiman yang berada dalam 400 m atau 800 m dari halte,
  baik menurut garis lurus maupun menurut jalan kaki?
- Kampus mana yang terlayani atau tidak terlayani, dan berapa jarak ke halte
  terdekat?
- Kelurahan mana yang memiliki blindspot terbesar, dan bagaimana kaitannya
  dengan jumlah penduduk?

## 4. Cakupan

**Termasuk:** satu wilayah studi kecil (1–2 kecamatan, diatur di
`scripts/config.py`), tiga operasi geoprocessing, PostGIS, peta web statis
(GeoJSON), dan laporan.

**Tidak termasuk:** seluruh Kota Surabaya, data *real-time* atau jadwal bus,
kapasitas armada, backend/server, autentikasi, aplikasi mobile native, dan
analisis permintaan penumpang.

**Opsional:** klik peta untuk menampilkan jarak dan status ke halte terdekat
(Turf.js), serta *kernel density* halte. Fitur opsional dikerjakan hanya setelah
seluruh kebutuhan wajib selesai.

## 5. Data

| Layer | Geometri | Sumber | Keterangan |
|---|---|---|---|
| halte | titik | OpenStreetMap (Overpass/osmnx) | `highway=bus_stop`, `public_transport=platform`; dideduplikasi |
| kampus | titik/poligon | OSM | `amenity=university/college` |
| permukiman | poligon | OSM `landuse=residential` dan digitasi QGIS | Cakupan diperiksa dan dilengkapi |
| jalan_walk | garis | OSM (jaringan jalan kaki) | Untuk analisis jaringan |
| kelurahan | poligon | OSM batas administrasi | Kunci join |
| penduduk_kelurahan | tabel | BPS Kota Surabaya | Untuk attribute join |

Lisensi OSM: ODbL, dengan atribusi. Data BPS dicantumkan sumber dan tahunnya.

## 6. Kebutuhan fungsional

| ID | Kebutuhan | Acuan |
|---|---|---|
| FR-1 | Minimal 3 layer spasial, metadata, dan laporan kualitas data | Data spasial |
| FR-2 | Skema PostGIS, attribute join, spatial join, minimal 1 query spasial, dan dokumentasi | Geodatabase |
| FR-3 | Digitasi minimal 1 layer di QGIS | Digitasi |
| FR-4 | Layout peta profesional (judul, legenda, skala, panah utara, sumber) dalam PDF, PNG 300 DPI, dan `.qgz` | Visualisasi |
| FR-5 | Minimal 3 operasi geoprocessing: buffer, overlay, dan network service area, beserta dokumentasi dan interpretasi | Analisis |
| FR-6 | Web map dengan basemap, minimal 3 layer toggle, popup, legenda, pencarian, responsif, dan hosting online | Web GIS |
| FR-7 | Laporan Bab I–V, minimal 15 halaman, dan minimal 5 referensi | Laporan |

## 7. Kebutuhan non-fungsional

- Kode sederhana, linear, dan dapat dijelaskan.
- Reprodusibel: seluruh data olahan dapat dibuat ulang dengan program yang sama.
- Peta web ringan: setiap file GeoJSON kurang dari 2 MB dan halaman terbuka
  dalam waktu wajar pada koneksi biasa.
- Aksesibilitas dasar: kontras legenda cukup dan teks popup terbaca pada layar
  ponsel.
- Orisinalitas: similarity Turnitin maksimal 20%; laporan ditulis dengan
  kalimat sendiri.

## 8. Arsitektur singkat

```
OSM/Overpass ─▶ 01_fetch ─▶ layers.gpkg (EPSG:32749)
BPS (CSV) ───────────────────┐
digitasi QGIS ───────────────┤
                             ▼
                 02_analysis ─▶ analysis.gpkg + CSV + dokumentasi_analisis.md
                             │
                 03_postgis  ◀──┘ ─▶ PostGIS (sig_uas): join, query, view
                             │
                 04_export_web ─▶ GeoJSON (EPSG:4326) ─▶ Leaflet ─▶ GitHub Pages
                             │
                 05_laporan ─▶ naskah laporan ─▶ PDF final
```

## 9. Asumsi dan keputusan

| # | Keputusan | Nilai yang dipakai | Penanggung jawab |
|---|---|---|---|
| D1 | Wilayah studi | Kecamatan Sukolilo dan Mulyorejo | Pemilik proyek |
| D2 | Filter halte | Filter jika tag `operator`/`network` memadai; jika tidak, semua halte bus | Pemilik proyek |
| D3 | Ambang jalan kaki | 400 m (sekitar 5 menit) dan 800 m (sekitar 10 menit) | Pemilik proyek |
| D4 | Basis data spasial | PostGIS | Pemilik proyek |
| D5 | Batas waktu | 15 Desember 2026, 23.59 WIB | Ketentuan tugas |

## 10. Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| OSM kurang lengkap (halte/permukiman) | Hasil bias | Laporan kualitas data; digitasi melengkapi; keterbatasan dibahas di laporan |
| Ukuran data atau analisis terlalu besar | Proses lambat | Wilayah studi kecil; `config.py` dapat diperkecil |
| CRS salah | Angka salah | Pemeriksaan CRS 32749; verifikasi di QGIS |
| Angka atau referensi tidak dapat ditelusuri | Kredibilitas laporan menurun | Setiap angka merujuk file sumber; referensi diverifikasi |
| Waktu habis | Pengurangan nilai | Urutan kerja di `PLAN.md`; fitur opsional dibatalkan bila perlu |

## 11. Daftar periksa penerimaan

- [ ] Struktur folder sesuai ketentuan; nama folder
      `3125600002_FiezaRausyanAlGhifari_TugasAkhir_SIG`
- [ ] Minimal 3 layer dan metadata; minimal 2 join; minimal 1 query; minimal 1 layer didigitasi
- [ ] Layout peta PDF, PNG minimal 300 DPI, dan `.qgz` lengkap
- [ ] Minimal 3 analisis terdokumentasi (parameter, hasil, interpretasi) beserta peta hasilnya
- [ ] Web map online: URL berfungsi, minimal 3 layer toggle, popup, legenda, responsif; tangkapan layar desktop dan mobile; README
- [ ] Laporan PDF: Bab I–V, minimal 15 halaman di luar lampiran, Times New Roman 12 pt, spasi 1,5, minimal 5 referensi
- [ ] Tautan Google Drive dapat dibuka oleh penilai dan diunggah sebelum batas waktu
