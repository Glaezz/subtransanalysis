# AGENTS.md — Pengetahuan Umum Proyek (baca ini SEBELUM mengerjakan spec apa pun)

## 1. Proyek ini apa
Tugas UAS mata kuliah Sistem Informasi Geografis (SIG), dikerjakan **individu** oleh seorang mahasiswa.
Judul tugas dari dosen: *"Pengembangan Peta Digital Interaktif Berbasis SIG dengan Analisis Spasial dan Visualisasi Data"*.

**Studi kasus kita:** Analisis *first-mile/last-mile blindspot* halte angkutan umum Surabaya
(Suroboyo Bus / Trans Semanggi / Feeder Wira-Wiri) terhadap permukiman dan kampus.
Kita mengukur area permukiman dan kampus yang berada di luar jarak jalan kaki ideal
(**400 m** dan **800 m**) dari halte terdekat, lalu menampilkannya di peta web interaktif.

Dokumen pendamping: `PRD.md` (apa & kenapa), `PLAN.md` (urutan kerja), `specs/*.spec.md` (tugas per tahap).
**Deadline pengumpulan: 15 Desember 2026, 23:59 WIB.** Waktu sangat terbatas → utamakan yang wajib, hindari fitur tambahan.

## 2. Aturan yang tidak boleh dilanggar
1. **Jangan mengarang data, angka, atau referensi.** Semua angka di laporan/peta harus berasal dari output skrip.
   Jika data tidak ada, katakan tidak ada dan berhenti (lihat bagian "Berhenti dan tanya").
2. **Mahasiswa harus paham semua kode.** Tulis kode sederhana, linear, dengan komentar bahasa Indonesia yang menjelaskan *kenapa*, bukan hanya *apa*. Hindari abstraksi berlebihan, metaprogramming, dan dependensi yang tidak perlu.
3. **Reprodusibel:** setiap skrip bisa dijalankan ulang dari awal dan menghasilkan output yang sama (idempoten). Jangan menimpa `Raw_Data/` yang sudah ada tanpa flag `--refresh`.
4. **Jangan menyentuh** hal yang dikerjakan manual oleh mahasiswa: `07_Project_QGIS/`, `03_Layout_Peta/`, `06_Laporan/` (kecuali file draf yang disebut spec), dan layer hasil digitasi (`*_digitasi` di `layers.gpkg`).
5. **Tidak ada rahasia di repo.** Kredensial database hanya di `.env` (di-`.gitignore`). Sediakan `.env.example`.
6. Jangan menginstal paket sistem, mengubah konfigurasi global, atau menjalankan `git push --force` tanpa izin.
7. Atribusi data OSM wajib: "© OpenStreetMap contributors (ODbL)" di metadata, popup/footer peta web, dan laporan.

## 3. Stack
- Python 3.11+: `geopandas`, `shapely`, `pyogrio`, `osmnx`, `networkx`, `pandas`, `sqlalchemy`, `geoalchemy2`, `psycopg2-binary`, `python-dotenv`
- PostgreSQL + PostGIS (database `sig_uas`, schema `sig_uas`)
- QGIS 3.x → **manual** (digitasi, layout peta, file .qgz)
- Web: HTML + CSS + JavaScript murni, **Leaflet 1.9.x** + **Turf.js**, tanpa build step/npm. Hosting: GitHub Pages.

Setup lingkungan: lihat `specs/00-setup.spec.md`.

## 4. CRS (sering jadi sumber kesalahan)
- **Penyimpanan & web:** EPSG:4326 (WGS 84).
- **Semua operasi jarak/luas/buffer:** EPSG:32749 (WGS 84 / UTM zona 49S, satuan meter). Surabaya berada di zona ini.
- Buffer dalam derajat = bug. Setiap skrip harus `assert gdf.crs.to_epsg() == 32749` sebelum buffer/overlay/ukur luas.
- Konstanta ada di `scripts/config.py`; jangan hardcode ulang.

## 5. Struktur folder (identik dengan struktur wajib dari dosen)
```
.
├── AGENTS.md  PRD.md  PLAN.md  .env.example  requirements.txt  .gitignore
├── specs/                      # tugas untuk agent
├── scripts/                    # config.py, 01_..., 02_..., 03_...
├── sql/                        # skema & query PostGIS
├── 01_Data/{Raw_Data,Processed_Data,Metadata}/
├── 02_Geodatabase/
├── 03_Layout_Peta/             # MANUAL
├── 04_Hasil_Analisis/{Analisis_Buffer,Analisis_Overlay,Analisis_Lainnya}/
├── 05_WebGIS/{source_code,screenshot}/   # README.md ditulis agent
├── 06_Laporan/                 # draf .md oleh agent, PDF final MANUAL
└── 07_Project_QGIS/            # MANUAL
```
Nama folder tidak boleh diubah (folder ini akan di-upload apa adanya ke Google Drive dosen).

## 6. Konvensi kode
- Satu skrip per tahap, dijalankan lewat `python scripts/NN_nama.py` dari root repo. Path dibangun dari `config.py` (pakai `pathlib`).
- Tiap skrip mencetak **ringkasan verifikasi** di akhir: nama layer, jumlah fitur, CRS, bbox, total luas (jika poligon), jumlah geometri tidak valid yang diperbaiki.
- Perbaiki geometri invalid dengan `make_valid`; catat jumlahnya.
- Nama kolom: `snake_case`, tanpa spasi. Kunci kelurahan: `kelurahan_id` (integer berurutan, dibuat skrip) + `kelurahan` (nama).
- Format file: GeoPackage (`.gpkg`) untuk data olahan, GeoJSON untuk data web, CSV untuk tabel.
- Commit kecil per tahap dengan pesan konvensional (`feat: ...`, `data: ...`, `docs: ...`). Jangan commit file > 50 MB.

## 7. Definition of Done (berlaku untuk setiap spec)
1. Skrip jalan dari nol tanpa error.
2. Semua kriteria `[TC-n]` di spec terpenuhi — jalankan pengecekannya dan tampilkan hasil lulus/gagal.
3. Output ada di path persis seperti di spec.
4. Balasan akhir (bahasa Indonesia, ringkas) berisi: apa yang dibuat, hasil tiap TC, **asumsi yang diambil**, dan **hal yang perlu dicek manual oleh mahasiswa**.

## 8. Berhenti dan tanya (jangan menebak)
Hentikan pekerjaan dan tanyakan ke mahasiswa jika:
- Data utama kosong, sangat sedikit, atau jelas tidak lengkap (lihat ambang di tiap spec).
- Ada pilihan yang mengubah makna analisis (mis. memfilter halte hanya Suroboyo Bus vs semua halte bus).
- Skrip membutuhkan koneksi database/kredensial yang belum ada.
- Spec bertentangan dengan `AGENTS.md` atau dengan instruksi dosen.

## 9. Ringkasan persyaratan dosen yang relevan untuk agent
- Min. 3 layer spasial; metadata jelas.
- Geodatabase: PostGIS (atau .gdb), min. 2 join (attribute join **dan** spatial join), min. 1 query spasial.
- Min. 3 operasi geoprocessing (kita: buffer, overlay, network service area).
- Web GIS: basemap, min. 3 layer yang bisa di-toggle, popup atribut, legenda, zoom/pan, responsif; hosting online; source code lengkap + README.
- Laporan Bab I–V, min. 15 halaman, min. 5 referensi (mahasiswa menyusun versi final sendiri).
