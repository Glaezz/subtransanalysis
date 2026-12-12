---
type: Spec
id: SPEC-00
title: Setup lingkungan dan konfigurasi proyek
status: draft
depends_on: []
sources: [scripts/config.py, requirements.txt, .env.example, .gitignore]
---

## Tujuan
Menyiapkan lingkungan Python, file konfigurasi tunggal, dan pengecekan awal agar spec berikutnya berjalan lancar.

## Konteks
Baca `AGENTS.md` dan `PRD.md` terlebih dahulu. Struktur folder sudah ada; jangan diubah.

## Output (path persis)
- `requirements.txt` (versi dipin dengan `>=` minimum yang masuk akal)
- `.gitignore` (venv, `.env`, `__pycache__`, `*.qgz~`, `01_Data/Raw_Data/*.geojson` tetap **di-commit**; cache osmnx diabaikan)
- `.env.example` (`PGHOST`, `PGPORT`, `PGDATABASE=sig_uas`, `PGUSER`, `PGPASSWORD=` kosong)
- `scripts/config.py` berisi:
  - `STUDY_AREAS = ["Kecamatan Sukolilo, Surabaya, Indonesia", "Kecamatan Mulyorejo, Surabaya, Indonesia"]`
  - `CRS_METRIC = 32749`, `CRS_WEB = 4326`
  - `THRESHOLDS_M = [400, 800]`
  - `NETWORK_MARGIN_M = 1000` (margin di sekeliling wilayah studi agar halte di tepi tetap terhitung)
  - semua path folder (pakai `pathlib`, relatif terhadap root repo)
  - `PG_SCHEMA = "sig_uas"`
- `scripts/check_env.py`: mencetak versi Python & paket utama, apakah GDAL/pyogrio terbaca, dan (jika `.env` ada) apakah koneksi PostGIS berhasil serta `SELECT postgis_version()`.

## Langkah
1. Buat `requirements.txt` dan `.gitignore`.
2. Buat `.env.example` (jangan buat `.env` berisi kredensial).
3. Buat `config.py` dan `check_env.py`.
4. Jalankan `python -m venv .venv`, install requirements, jalankan `check_env.py`.

## Kriteria penerimaan
- [TC-1] `python scripts/check_env.py` selesai tanpa traceback; versi paket tercetak.
- [TC-2] Jika `.env` belum ada, skrip mencetak pesan jelas "koneksi DB dilewati" — bukan error.
- [TC-3] `config.py` tidak berisi kredensial atau path absolut.
- [TC-4] `git status` tidak menampilkan `.venv/` atau `.env`.

## Di luar cakupan
Mengunduh data (SPEC-01), instalasi PostgreSQL/PostGIS (mahasiswa mengerjakannya sendiri).

## Berhenti dan tanya jika
`pyogrio`/`osmnx` gagal terpasang di OS mahasiswa (laporkan error persisnya dan tawarkan alternatif conda).
