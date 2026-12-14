# Spesifikasi Setup Lingkungan dan Konfigurasi

## Tujuan

Menyiapkan lingkungan Python, konfigurasi proyek, dan pemeriksaan awal agar
tahap pengolahan data dapat dijalankan dengan konsisten.

## Konteks

Struktur folder proyek sudah tersedia dan tidak diubah. Seluruh path dibangun
secara relatif terhadap root repo.

## Luaran

- `requirements.txt` berisi versi paket minimum yang dipakai.
- `.gitignore` mencakup `.venv/`, `.env`, `__pycache__`, `*.qgz~`, dan cache
  osmnx. File `01_Data/Raw_Data/*.geojson` tetap di-commit.
- `.env.example` berisi `PGHOST`, `PGPORT`, `PGDATABASE=sig_uas`, `PGUSER`, dan
  `PGPASSWORD=` tanpa nilai kredensial.
- `scripts/config.py` berisi:
  - `STUDY_AREAS = ["Kecamatan Sukolilo, Surabaya, Indonesia", "Kecamatan Mulyorejo, Surabaya, Indonesia"]`
  - `CRS_METRIC = 32749`, `CRS_WEB = 4326`
  - `THRESHOLDS_M = [400, 800]`
  - `NETWORK_MARGIN_M = 1000` untuk mempertahankan halte di tepi wilayah studi
  - path folder menggunakan `pathlib`
  - `PG_SCHEMA = "sig_uas"`
- `scripts/check_env.py` mencetak versi Python dan paket utama, status GDAL/
  pyogrio, serta status koneksi PostGIS dan `SELECT postgis_version()` jika
  `.env` tersedia.

## Langkah

1. Buat `requirements.txt` dan `.gitignore`.
2. Buat `.env.example` tanpa kredensial.
3. Buat `config.py` dan `check_env.py`.
4. Jalankan `python -m venv .venv`, pasang requirements, lalu jalankan
   `check_env.py`.

## Kriteria verifikasi

- `python scripts/check_env.py` selesai tanpa traceback dan mencetak versi paket.
- Jika `.env` belum tersedia, program mencetak pesan bahwa koneksi database
  dilewati, bukan menghasilkan error.
- `config.py` tidak memuat kredensial atau path absolut.
- `git status` tidak menampilkan `.venv/` atau `.env`.

## Di luar cakupan

Pengunduhan data OSM dan instalasi PostgreSQL/PostGIS. Instalasi basis data
dilakukan secara terpisah sebelum tahap pemuatan data.

## Kondisi yang memerlukan konfirmasi

Jika `pyogrio` atau `osmnx` gagal terpasang, error dilaporkan secara lengkap dan
alternatif instalasi dipertimbangkan sebelum melanjutkan.
