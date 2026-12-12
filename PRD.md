# PRD — Analisis Blindspot Halte Angkutan Umum Surabaya (UAS SIG)

| | |
|---|---|
| Status | Draft v1 |
| Pemilik | Mahasiswa (individu) |
| Penilai | Dosen mata kuliah SIG |
| Deadline | 15 Desember 2026, 23:59 WIB |

## 1. Masalah
Halte angkutan umum hanya berguna jika orang bisa mencapainya dengan berjalan kaki yang wajar.
Pemetaan sebaran halte saja tidak menjawab: **permukiman dan kampus mana yang berada di luar jangkauan jalan kaki ideal?**
Area itu disebut *blindspot* (celah layanan first-mile/last-mile).

## 2. Tujuan
1. Mengidentifikasi dan mengukur blindspot halte (400 m dan 800 m) terhadap permukiman dan kampus di wilayah studi.
2. Membandingkan jarak garis lurus (buffer) dengan jarak jalan kaki sebenarnya (network service area).
3. Menyajikan hasilnya sebagai peta web interaktif dan laporan yang memenuhi rubrik UAS.

**Kriteria sukses utama:** seluruh item rubrik terpenuhi tepat waktu; angka di laporan = angka di peta web = angka di database.

## 3. Pertanyaan analisis
- Berapa persen luas permukiman yang berada dalam 400 m / 800 m dari halte (garis lurus vs jalan kaki)?
- Kampus mana yang terlayani / tidak terlayani, dan berapa jarak ke halte terdekat?
- Kelurahan mana yang paling banyak blindspot, dan bagaimana kaitannya dengan jumlah penduduk?

## 4. Cakupan
**Masuk:** satu wilayah studi kecil (1–2 kecamatan, diatur di `scripts/config.py`), 3 operasi geoprocessing, PostGIS, peta web statis (GeoJSON), laporan.
**Tidak masuk (non-goals):** seluruh Kota Surabaya, data real-time/jadwal bus, kapasitas armada, backend/server, autentikasi, aplikasi mobile native, analisis demand penumpang.
**Opsional (hanya jika semua wajib selesai):** klik peta → jarak & status ke halte terdekat (Turf.js), kernel density halte.

## 5. Data
| Layer | Geometri | Sumber | Keterangan |
|---|---|---|---|
| halte | titik | OpenStreetMap (Overpass/osmnx) | `highway=bus_stop`, `public_transport=platform`; dedup |
| kampus | titik/poligon | OSM | `amenity=university/college` |
| permukiman | poligon | OSM `landuse=residential` (+ digitasi manual jika kurang lengkap) | cek cakupan |
| jalan_walk | garis | OSM (jaringan jalan kaki) | untuk network analysis |
| kelurahan | poligon | OSM batas administrasi (cek `admin_level`) | kunci join |
| penduduk_kelurahan | tabel | BPS Kota Surabaya (diunduh **manual**) | untuk attribute join |

Lisensi OSM: ODbL → wajib atribusi. Data BPS dicantumkan sumber dan tahun.

## 6. Kebutuhan fungsional (ditelusuri ke rubrik)
| ID | Kebutuhan | Rubrik (bobot) | Spec | Pelaksana |
|---|---|---|---|---|
| FR-1 | ≥3 layer + metadata + laporan kualitas data | Data (15%) | 01 | Agent + cek manual |
| FR-2 | Skema PostGIS, attribute join, spatial join, ≥1 query spasial, dokumentasi | Geodatabase (15%) | 03 | Agent + manual (screenshot) |
| FR-3 | Digitasi ≥1 layer | Digitasi (20%) | — | **Manual (QGIS)** |
| FR-4 | Layout peta profesional (judul, legenda, skala, utara, sumber) PDF + PNG 300 DPI + .qgz | Visualisasi (20%) | — | **Manual (QGIS)** |
| FR-5 | ≥3 geoprocessing: buffer, overlay, network service area; dokumentasi + interpretasi | Analisis (20%) | 02 | Agent + verifikasi manual |
| FR-6 | Web map: basemap, ≥3 layer toggle, popup, legenda, search, responsif, online | Web GIS (20%) | 04 | Agent + deploy manual |
| FR-7 | Laporan Bab I–V, ≥15 hlm, ≥5 referensi | Laporan (10%) | 05 | Agent (draf) + **manual (final)** |

## 7. Kebutuhan non-fungsional
- Kode sederhana dan dipahami penuh oleh mahasiswa (komentar Indonesia).
- Reprodusibel: seluruh data olahan bisa dibuat ulang dengan skrip.
- Peta web ringan: tiap file GeoJSON < 2 MB, halaman terbuka < 3 detik di koneksi biasa.
- Aksesibilitas dasar peta web: kontras legenda cukup, teks popup terbaca di layar ponsel.
- Orisinalitas: Turnitin ≤ 20% (laporan ditulis ulang dalam bahasa mahasiswa sendiri).

## 8. Arsitektur singkat
```
OSM/Overpass ─▶ 01_fetch ─▶ layers.gpkg (EPSG:32749)
BPS (manual CSV) ───────────────┐
digitasi QGIS (manual) ─────────┤
                                ▼
                 02_analysis ─▶ analysis.gpkg + CSV + dokumentasi_analisis.md
                                │
                 03_postgis  ◀──┘ ─▶ PostGIS (sig_uas): joins, query, view
                                │
                 04_export_web ─▶ GeoJSON (EPSG:4326) ─▶ Leaflet ─▶ GitHub Pages
                                │
                 05_laporan ─▶ draft_laporan.md ─▶ (manual) PDF final
```

## 9. Asumsi dan keputusan terbuka
| # | Keputusan | Default | Diputuskan oleh |
|---|---|---|---|
| D1 | Wilayah studi | Kecamatan Sukolilo + Mulyorejo (banyak kampus) | Mahasiswa |
| D2 | Filter halte: hanya Suroboyo Bus/Trans Semanggi/Wira-Wiri atau semua halte bus OSM | Filter jika tag `operator`/`network` memadai; jika tidak, semua halte bus | Mahasiswa (agent wajib bertanya) |
| D3 | Ambang jalan kaki | 400 m (≈5 menit) dan 800 m (≈10 menit); cari referensinya untuk Bab II | Mahasiswa |
| D4 | PostGIS vs .gdb | PostGIS (rubrik membolehkan keduanya) | Konfirmasi ke dosen |
| D5 | Hari deadline | Dokumen menulis "Senin, 15 Desember 2026" padahal 15 Desember 2026 jatuh pada **Selasa** | Konfirmasi ke dosen; target aman: selesai Senin 14 Des |

## 10. Risiko
| Risiko | Dampak | Mitigasi |
|---|---|---|
| OSM kurang lengkap (halte/permukiman) | Hasil bias | Laporan kualitas data; digitasi manual melengkapi; bahas keterbatasan di laporan |
| Ukuran data/analisis terlalu besar | Lambat | Wilayah studi kecil; `config.py` bisa diperkecil |
| CRS salah | Angka salah | Assert CRS 32749; verifikasi di QGIS |
| Agent membuat angka/referensi palsu | Plagiarisme/fabrikasi | Aturan di AGENTS.md; verifikasi manual |
| Waktu habis | Penalti −10 | Urutan kerja di PLAN.md; fitur opsional dibuang bila telat |

## 11. Checklist penerimaan akhir
- [ ] Struktur folder Drive sesuai instruksi; nama folder `[NIM]_[Nama_Mahasiswa]_TugasAkhir_SIG`
- [ ] ≥3 layer + metadata; ≥2 join; ≥1 query; ≥1 layer didigitasi
- [ ] Layout peta PDF + PNG ≥300 DPI + .qgz lengkap
- [ ] ≥3 analisis terdokumentasi (parameter, hasil, interpretasi) + peta hasilnya
- [ ] Web map online: URL berfungsi, ≥3 layer toggle, popup, legenda, responsif; screenshot desktop & mobile; README
- [ ] Laporan PDF: Bab I–V, ≥15 hlm (di luar lampiran), TNR 12, spasi 1.5, ≥5 referensi
- [ ] Link Drive dapat dibuka dosen; diunggah sebelum tenggat
