"""
Konfigurasi tunggal proyek UAS SIG.

Kenapa semua konstanta dikumpulkan di sini?
- Agar aturan penting (CRS meter, ambang 400/800 m, wilayah studi) hanya
  ditulis SEKALI. Kalau salah satu berubah, cukup ubah file ini lalu jalankan
  ulang semua skrip dari tahap awal (lihat AGENTS.md aturan 3 & 6).
- Tidak ada kredensial di sini: password database hanya ada di file .env
  (lihat .env.example). File ini juga tidak memakai path absolut supaya aman
  dibuka di komputer lain.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# 1. Akar repo dan folder proyek
# ---------------------------------------------------------------------------
# ROOT dihitung dari posisi file ini (scripts/config.py), jadi tetap benar
# walau repo dipindah/di-clone ke komputer lain.
ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "01_Data"
DATA_RAW = DATA_DIR / "Raw_Data"
DATA_PROCESSED = DATA_DIR / "Processed_Data"
METADATA = DATA_DIR / "Metadata"

GEODATABASE = ROOT / "02_Geodatabase"
LAYOUT = ROOT / "03_Layout_Peta"

ANALYSIS_DIR = ROOT / "04_Hasil_Analisis"
ANALYSIS_BUFFER = ANALYSIS_DIR / "Analisis_Buffer"
ANALYSIS_OVERLAY = ANALYSIS_DIR / "Analisis_Overlay"
ANALYSIS_LAINNYA = ANALYSIS_DIR / "Analisis_Lainnya"

WEBGIS = ROOT / "05_WebGIS"
WEBGIS_SOURCE = WEBGIS / "source_code"
WEBGIS_SCREENSHOT = WEBGIS / "screenshot"

REPORT = ROOT / "06_Laporan"
QGIS_PROJECT = ROOT / "07_Project_QGIS"

# ---------------------------------------------------------------------------
# 2. Berkas utama yang dipakai lintas tahap
# ---------------------------------------------------------------------------
# layers.gpkg  : hasil pembersihan data OSM (SPEC-01)
# analysis.gpkg: hasil buffer/overlay/service area (SPEC-02)
LAYERS_GPKG = DATA_PROCESSED / "layers.gpkg"
ANALYSIS_GPKG = DATA_PROCESSED / "analysis.gpkg"

PENDUDUK_TEMPLATE_CSV = DATA_RAW / "penduduk_kelurahan_TEMPLATE.csv"
PENDUDUK_CSV = DATA_RAW / "penduduk_kelurahan.csv"

# Data mentah OSM (EPSG:4326, apa adanya hasil unduhan) - bukti sumber data.
# Disimpan supaya skrip bisa dijalankan ulang tanpa mengunduh lagi (SPEC-01).
RAW_OSM_HALTE = DATA_RAW / "osm_halte.geojson"
RAW_OSM_KAMPUS = DATA_RAW / "osm_kampus.geojson"
RAW_OSM_PERMUKIMAN = DATA_RAW / "osm_permukiman.geojson"
RAW_OSM_KELURAHAN = DATA_RAW / "osm_kelurahan.geojson"
RAW_OSM_JALAN = DATA_RAW / "osm_jalan_walk.geojson"
RAW_OSM_BANGUNAN = DATA_RAW / "osm_bangunan.geojson"
RAW_OSM_MASK = DATA_RAW / "osm_mask_nonpermukiman.geojson"

# Keluaran skrip bantu 01b (kandidat area digitasi permukiman) - bukan layer wajib.
KANDIDAT_PERMUKIMAN_GEOJSON = DATA_PROCESSED / "kandidat_permukiman.geojson"
KANDIDAT_PERMUKIMAN_CSV = DATA_PROCESSED / "kandidat_permukiman.csv"

# Cache unduhan osmnx (graf jalan kaki dsb.). Folder ini di-.gitignore.
CACHE_DIR = ROOT / "cache"

# ---------------------------------------------------------------------------
# 3. Wilayah studi
# ---------------------------------------------------------------------------
# Dua kecamatan di Surabaya Timur yang padat kampus (ITS, UNAIR, UPN, dll.).
# Format string alamat dipakai osmnx (geocode_to_gdf) di SPEC-01.
STUDY_AREAS = [
    "Kecamatan Sukolilo, Surabaya, Indonesia",
    "Kecamatan Mulyorejo, Surabaya, Indonesia",
]

# Margin di sekeliling wilayah studi agar halte di tepi batas tetap terhitung
# sebagai "halte terdekat" (kalau tidak, area pinggir akan tampak blindspot).
NETWORK_MARGIN_M = 1000

# ---------------------------------------------------------------------------
# 4. Sistem koordinat (CRS) - sering jadi sumber kesalahan
# ---------------------------------------------------------------------------
CRS_WEB = 4326     # EPSG:4326 WGS 84 (derajat) -> untuk penyimpanan & Leaflet
# EPSG:32749 = WGS 84 / UTM zona 49S (meter). Surabaya ada di zona ini.
# SEMUA buffer, overlay, jarak, dan luas WAJIB dihitung di CRS ini.
# Buffer dalam derajat = hasil salah (1 derajat != 1 meter).
CRS_METRIC = 32749

# ---------------------------------------------------------------------------
# 5. Ambang analisis
# ---------------------------------------------------------------------------
# 400 m kira-kira 5 menit jalan kaki, 800 m kira-kira 10 menit.
THRESHOLDS_M = [400, 800]

# ---------------------------------------------------------------------------
# 6. Database PostgreSQL/PostGIS
# ---------------------------------------------------------------------------
# Hanya nama schema; host/user/password dibaca dari .env oleh skrip.
PG_SCHEMA = "sig_uas"
