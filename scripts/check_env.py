"""
Cek cepat apakah lingkungan Python proyek sudah siap dipakai (SPEC-00).

Jalankan dari root repo:
    python scripts/check_env.py
(di Windows bisa juga: py scripts/check_env.py, atau .venv\\Scripts\\python.exe scripts/check_env.py)

Yang dicetak:
1. Versi Python dan lokasi interpreter yang sedang dipakai.
2. Versi paket utama (kalau belum terpasang, ditulis "BELUM TERPASANG", bukan crash).
3. Apakah GDAL terbaca lewat pyogrio (GDAL dibutuhkan semua operasi spasial).
4. Jika file .env ada: tes koneksi PostgreSQL dan cetak postgis_version().
   Password kosong tetap dicoba (server "trust" seperti Laragon butuh ini).
   Jika .env belum ada: koneksi DB DILEWATI dengan pesan jelas.

Skrip ini hanya alat diagnostik: selalu berakhir dengan exit code 0 dan tidak
pernah menampilkan traceback, supaya aman dijalankan kapan saja.
"""

from __future__ import annotations

import importlib
import importlib.metadata
import os
import platform
import sys
from pathlib import Path

# config.py ada di folder yang sama dengan skrip ini.
import config

# Windows kadang memakai encoding konsol lama (cp1252/cp437) yang gagal
# mencetak karakter non-ASCII (mis. pesan error dari PostgreSQL). Ganti
# karakter yang tidak bisa dicetak daripada membuat skrip crash.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT / ".env"

# (nama modul untuk di-import, nama paket di PyPI untuk membaca versi)
PAKET = [
    ("geopandas", "geopandas"),
    ("shapely", "shapely"),
    ("pyogrio", "pyogrio"),
    ("osmnx", "osmnx"),
    ("networkx", "networkx"),
    ("pandas", "pandas"),
    ("numpy", "numpy"),
    ("sqlalchemy", "sqlalchemy"),
    ("geoalchemy2", "geoalchemy2"),
    ("psycopg2", "psycopg2-binary"),
    ("dotenv", "python-dotenv"),
]

OK = "[OK]"
SKIP = "[SKIP]"
WARN = "[PERINGATAN]"
FAIL = "[GAGAL]"


def baca_versi(nama_modul: str, nama_paket: str) -> tuple[str, bool]:
    """Kembalikan (teks versi, terpasang?). Tidak pernah melempar exception."""
    try:
        importlib.import_module(nama_modul)
    except Exception as exc:  # ImportError, DLL gagal dimuat, dll.
        return f"BELUM TERPASANG ({type(exc).__name__})", False

    try:
        return importlib.metadata.version(nama_paket), True
    except importlib.metadata.PackageNotFoundError:
        return "terpasang (versi tidak diketahui)", True


def cek_gdal() -> str:
    """GDAL adalah pustaka inti di balik pyogrio (baca/tulis GeoPackage)."""
    try:
        import pyogrio
    except Exception as exc:
        return f"tidak terbaca ({type(exc).__name__})"

    versi = getattr(pyogrio, "__gdal_version_string__", None)
    if not versi:
        angka = getattr(pyogrio, "__gdal_version__", None)
        versi = ".".join(str(bagian) for bagian in angka) if angka else "versi tidak diketahui"
    return str(versi)


def cek_database() -> str:
    """Coba koneksi PostGIS bila .env tersedia. Kembalikan status singkat."""
    print("\n--- Koneksi PostgreSQL + PostGIS ---")

    # Tanpa .env, tidak ada kredensial -> lewati, jangan dianggap error.
    if not ENV_FILE.exists():
        print(f"{SKIP} File .env tidak ditemukan -> koneksi DB dilewati.")
        print("        Cara mengaktifkan: salin .env.example menjadi .env,")
        print("        isi PGPASSWORD, lalu jalankan ulang skrip ini.")
        return "dilewati (tanpa .env)"

    try:
        from dotenv import load_dotenv
        import psycopg2
    except Exception as exc:
        print(f"{SKIP} Pustaka DB belum terpasang ({type(exc).__name__}) -> koneksi DB dilewati.")
        return "dilewati (pustaka DB belum ada)"

    # load_dotenv tidak menimpa environment yang sudah ada, aman diulang.
    load_dotenv(ENV_FILE)

    parameter = {
        "host": os.getenv("PGHOST", "localhost"),
        "port": os.getenv("PGPORT", "5432"),
        "dbname": os.getenv("PGDATABASE", "sig_uas"),
        "user": os.getenv("PGUSER", "postgres"),
    }
    password = os.getenv("PGPASSWORD", "").strip()

    # Password kosong TETAP dicoba, tidak dilewati.
    # Kenapa aman? Kita mengirim parameter "password" secara eksplisit (walau
    # string kosong), sehingga libpq tidak membuka prompt interaktif yang bisa
    # membuat skrip menggantung. Prompt hanya muncul kalau password tidak
    # dikirim sama sekali. Ini dibutuhkan karena sebagian instalasi (mis.
    # Laragon) memakai autentikasi "trust": tidak ada password sama sekali.
    if not password:
        print(f"{SKIP} PGPASSWORD kosong di .env -> mencoba koneksi tanpa password.")
        print("        (Normal untuk server dengan autentikasi 'trust'.)")

    print(
        f"Menghubungi {parameter['user']}@{parameter['host']}:"
        f"{parameter['port']}/{parameter['dbname']} ..."
    )
    try:
        koneksi = psycopg2.connect(password=password, connect_timeout=5, **parameter)
    except Exception as exc:
        pesan = str(exc).strip().splitlines()[0] if str(exc).strip() else type(exc).__name__
        print(f"{FAIL} Koneksi gagal: {pesan}")
        if "does not exist" in pesan and "database" in pesan:
            print("        Database belum dibuat. Jalankan di psql/pgAdmin:")
            print(f'        CREATE DATABASE {parameter["dbname"]};')
        elif "authentication failed" in pesan:
            print("        Password di .env salah. Isi PGPASSWORD dengan password user PostgreSQL.")
        else:
            print("        Periksa: layanan PostgreSQL berjalan? host/port benar?")
        return "gagal tersambung"

    try:
        with koneksi.cursor() as kursor:
            kursor.execute("SELECT postgis_version();")
            versi_postgis = kursor.fetchone()[0]

            kursor.execute("SELECT to_regnamespace(%s) IS NOT NULL;", (config.PG_SCHEMA,))
            schema_ada = kursor.fetchone()[0]
    except Exception as exc:
        pesan = str(exc).strip().splitlines()[0] if str(exc).strip() else type(exc).__name__
        print(f"{FAIL} Terhubung, tetapi query PostGIS gagal: {pesan}")
        print("        Kemungkinan ekstensi PostGIS belum aktif di database ini.")
        print("        Jalankan di pgAdmin: CREATE EXTENSION IF NOT EXISTS postgis;")
        return "terhubung, PostGIS belum siap"
    finally:
        koneksi.close()

    print(f"{OK} Terhubung ke database. postgis_version() = {versi_postgis}")
    if schema_ada:
        print(f"{OK} Schema '{config.PG_SCHEMA}' sudah ada.")
    else:
        print(f"{WARN} Schema '{config.PG_SCHEMA}' belum ada (akan dibuat pada SPEC-03).")
    return "berhasil"


def main() -> int:
    print("=== CEK LINGKUNGAN PROYEK UAS SIG ===")
    print(f"Python     : {sys.version.split()[0]} ({platform.architecture()[0]}, {platform.system()})")
    print(f"Executable : {sys.executable}")
    print(f"Repo root  : {config.ROOT}")

    print("\n--- Versi paket utama ---")
    jumlah_terpasang = 0
    for nama_modul, nama_paket in PAKET:
        versi, terpasang = baca_versi(nama_modul, nama_paket)
        tanda = OK if terpasang else WARN
        print(f"{tanda} {nama_paket:<16} {versi}")
        if terpasang:
            jumlah_terpasang += 1

    print("\n--- GDAL ---")
    gdal = cek_gdal()
    print(f"{OK} GDAL (lewat pyogrio): {gdal}" if "tidak terbaca" not in gdal
          else f"{WARN} GDAL (lewat pyogrio): {gdal}")

    print("\n--- Konstanta penting dari config.py ---")
    print(f"CRS metrik : EPSG:{config.CRS_METRIC} (buffer/overlay/ukur luas)")
    print(f"CRS web    : EPSG:{config.CRS_WEB} (simpan & Leaflet)")
    print(f"Ambang     : {config.THRESHOLDS_M} meter")
    print(f"Wilayah    : {len(config.STUDY_AREAS)} kecamatan")

    status_db = cek_database()

    print("\n=== RINGKASAN VERIFIKASI ===")
    print(f"Python          : {sys.version.split()[0]}")
    print(f"Paket terpasang : {jumlah_terpasang}/{len(PAKET)}")
    print(f"GDAL (pyogrio)  : {gdal}")
    print(f"Database        : {status_db}")
    print("Catatan: skrip ini hanya melaporkan kondisi, tidak pernah menghentikan pekerjaan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
