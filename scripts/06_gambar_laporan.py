"""
06_gambar_laporan.py
Membuat dua gambar pelengkap laporan:
1. 03_Layout_Peta/Layout_Hasil_Analisis/fig_3_2_alur.png  -> diagram alur kerja
2. 03_Layout_Peta/Layout_Hasil_Analisis/fig_4_7_postgis.png -> bukti tabel/query PostGIS

Kenapa memakai matplotlib?
- QGIS Python sudah menyertakan matplotlib, jadi tidak perlu memasang paket
  baru di .venv.
- Angka pada gambar PostGIS diambil langsung dari database sig_uas, bukan
  ditulis manual. Kalau data berubah, gambar ikut berubah.

Cara menjalankan (dari root repo):
& 'C:\\Program Files\\QGIS 3.44.16\\bin\\python-qgis-ltr.bat' scripts\\06_gambar_laporan.py

Catatan: skrip ini hanya membuat gambar. Skrip tidak mengubah database.
"""

from pathlib import Path
import os

import matplotlib

matplotlib.use("Agg")  # backend tanpa jendela, aman untuk skrip
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
import psycopg2

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import config  # noqa: E402


OUT_DIR = config.LAYOUT / "Layout_Hasil_Analisis"
OUT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. Baca .env tanpa python-dotenv (QGIS Python tidak selalu punya paket itu)
# ---------------------------------------------------------------------------
def baca_env():
    env = {}
    path = ROOT / ".env"
    if not path.exists():
        raise RuntimeError(
            "File .env tidak ditemukan. Salin .env.example menjadi .env lalu isi "
            "kredensial PostgreSQL."
        )
    for baris in path.read_text(encoding="utf-8").splitlines():
        baris = baris.strip()
        if not baris or baris.startswith("#") or "=" not in baris:
            continue
        kunci, nilai = baris.split("=", 1)
        env[kunci.strip()] = nilai.strip().strip('"').strip("'")
    return env


def koneksi_db():
    env = baca_env()
    return psycopg2.connect(
        host=env.get("PGHOST", "localhost"),
        port=env.get("PGPORT", "5432"),
        dbname=env.get("PGDATABASE", "sig_uas"),
        user=env.get("PGUSER", "postgres"),
        password=env.get("PGPASSWORD", ""),
    )


# ---------------------------------------------------------------------------
# 2. Diagram alur kerja
# ---------------------------------------------------------------------------
WARNA = {
    "skrip": ("#dbeafe", "#1d4ed8"),
    "data": ("#f3f4f6", "#374151"),
    "manual": ("#ffedd5", "#c2410c"),
    "output": ("#dcfce7", "#15803d"),
    "web": ("#ede9fe", "#6d28d9"),
}


def kotak(ax, x, y, w, h, teks, jenis="skrip", ukuran=8, tebal="normal"):
    isi, garis = WARNA[jenis]
    kotak = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=1.2,
        edgecolor=garis,
        facecolor=isi,
        zorder=2,
    )
    ax.add_patch(kotak)
    ax.text(
        x + w / 2,
        y + h / 2,
        teks,
        ha="center",
        va="center",
        fontsize=ukuran,
        color="#111827",
        linespacing=1.15,
        fontweight=tebal,
        zorder=3,
    )


def panah(ax, x1, y1, x2, y2, rad=0.0):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=10,
            linewidth=1.1,
            color="#374151",
            connectionstyle=f"arc3,rad={rad}",
            zorder=1,
        )
    )


def gambar_alur():
    # Ukuran 7,5 x 10 inci sengaja dipilih agar teks tetap terbaca saat gambar
    # diperkecil menjadi satu halaman portrait A4 di laporan Word.
    fig, ax = plt.subplots(figsize=(7.5, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.axis("off")

    ax.text(
        5, 13.45, "Alur Kerja Penelitian",
        ha="center", va="center", fontsize=17, fontweight="bold", color="#111827",
    )
    ax.text(
        5, 12.95, "Dari data OpenStreetMap hingga PostGIS dan peta web",
        ha="center", va="center", fontsize=10, color="#4b5563",
    )

    # Alur utama: data mentah -> digitasi -> analisis spasial -> keluaran
    kotak(
        ax, 2.5, 11.75, 5.0, 0.78,
        "scripts/config.py + 01_fetch_osm.py\nkonfigurasi wilayah, unduh & bersihkan OSM",
        "skrip", 9.5,
    )
    kotak(
        ax, 2.5, 10.55, 5.0, 0.70,
        "01_Data/Raw_Data/*.geojson\nProcessed_Data/layers.gpkg",
        "data", 9.5,
    )
    kotak(
        ax, 2.5, 9.35, 5.0, 0.78,
        "Digitasi manual QGIS + 01c_pisahkan_digitasi.py\npermukiman_digitasi",
        "manual", 9.5,
    )
    kotak(
        ax, 2.5, 8.15, 5.0, 0.70,
        "02_analysis.py\nbuffer, overlay, network service area",
        "skrip", 9.5,
    )
    kotak(
        ax, 0.8, 6.65, 8.4, 0.95,
        "Analisis spasial pada EPSG:32749\n"
        "• Buffer 400/800 m   • Overlay intersection/difference\n"
        "• Network service area: multi_source_dijkstra + buffer 50 m",
        "output", 9.2,
    )
    kotak(
        ax, 1.2, 5.30, 7.6, 0.92,
        "analysis.gpkg + stat_ringkasan.csv + stat_kelurahan.csv\n"
        "(buffer.gpkg, overlay.gpkg, network.gpkg)",
        "data", 9.2,
    )

    # Dua cabang publikasi: PostGIS dan peta web
    ax.text(2.8, 4.85, "Basis data", ha="center", va="center",
            fontsize=10, fontweight="bold", color="#1f2937")
    ax.text(7.2, 4.85, "Web GIS", ha="center", va="center",
            fontsize=10, fontweight="bold", color="#1f2937")

    kotak(
        ax, 0.7, 3.55, 4.2, 0.85,
        "03_load_postgis.py\nsql/01_schema, 02_joins, 03_queries",
        "skrip", 9.0,
    )
    kotak(
        ax, 0.7, 2.30, 4.2, 0.85,
        "PostGIS schema sig_uas\n8 tabel geometri + view + query",
        "data", 9.0,
    )
    kotak(
        ax, 0.7, 1.15, 4.2, 0.72,
        "02_Geodatabase/sig_uas_dump.sql",
        "data", 9.0,
    )

    kotak(
        ax, 5.1, 3.55, 4.2, 0.85,
        "04_export_web.py\n8 GeoJSON + ringkasan.json",
        "skrip", 9.0,
    )
    kotak(
        ax, 5.1, 2.30, 4.2, 0.85,
        "05_WebGIS/source_code\nLeaflet 1.9 + Turf.js",
        "web", 9.0,
    )
    kotak(
        ax, 5.1, 1.15, 4.2, 0.72,
        "GitHub Pages\npeta web online",
        "web", 9.0,
    )

    # Panah alur utama
    panah(ax, 5.0, 11.75, 5.0, 11.25)
    panah(ax, 5.0, 10.55, 5.0, 10.13)
    panah(ax, 5.0, 9.35, 5.0, 8.85)
    panah(ax, 5.0, 8.15, 5.0, 7.60)
    panah(ax, 5.0, 6.65, 5.0, 6.22)

    # Cabang ke PostGIS dan web
    panah(ax, 3.4, 5.30, 2.8, 4.40)
    panah(ax, 6.6, 5.30, 7.2, 4.40)
    panah(ax, 2.8, 3.55, 2.8, 3.15)
    panah(ax, 2.8, 2.30, 2.8, 1.87)
    panah(ax, 7.2, 3.55, 7.2, 3.15)
    panah(ax, 7.2, 2.30, 7.2, 1.87)

    # Legenda warna
    legenda = [
        (0.8, "Skrip", "skrip"),
        (2.2, "Data", "data"),
        (3.5, "Manual", "manual"),
        (4.9, "Output analisis", "output"),
        (6.8, "Web", "web"),
    ]
    for x, teks, jenis in legenda:
        isi, garis = WARNA[jenis]
        ax.add_patch(
            Rectangle((x, 0.55), 0.20, 0.20, facecolor=isi, edgecolor=garis, linewidth=1)
        )
        ax.text(x + 0.27, 0.65, teks, fontsize=8.5, va="center", color="#374151")

    ax.text(
        9.2, 0.18,
        "Sumber: skrip repo dan dokumen perencanaan (2026).",
        ha="right", va="bottom", fontsize=8, color="#6b7280",
    )

    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
    out = OUT_DIR / "fig_3_2_alur.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[png] {out.name} ({out.stat().st_size / 1024:.0f} KB)")


# ---------------------------------------------------------------------------
# 3. Gambar bukti PostGIS
# ---------------------------------------------------------------------------
def fmt_int(nilai):
    return f"{int(nilai):,}".replace(",", ".")


def fmt_satu_desimal(nilai):
    return f"{float(nilai):.1f}".replace(".", ",")


def fmt_dua_desimal(nilai):
    return f"{float(nilai):.2f}".replace(".", ",")


def gambar_postgis():
    conn = koneksi_db()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT v.kelurahan, v.jumlah_penduduk, v.kepadatan_per_km2,
               ROUND((100 - s.persen_terlayani_jalan_800)::numeric, 1)
                   AS persen_blindspot_800
        FROM sig_uas.v_kelurahan_penduduk v
        JOIN sig_uas.stat_kelurahan s USING (kelurahan_id)
        ORDER BY v.jumlah_penduduk DESC, persen_blindspot_800 DESC
        LIMIT 5;
        """
    )
    hasil_query = cur.fetchall()

    cur.execute(
        """
        SELECT 'kelurahan' AS tabel, count(*) FROM sig_uas.kelurahan
        UNION ALL SELECT 'penduduk_kelurahan', count(*) FROM sig_uas.penduduk_kelurahan
        UNION ALL SELECT 'halte', count(*) FROM sig_uas.halte
        UNION ALL SELECT 'kampus', count(*) FROM sig_uas.kampus
        UNION ALL SELECT 'permukiman', count(*) FROM sig_uas.permukiman
        UNION ALL SELECT 'stat_kelurahan', count(*) FROM sig_uas.stat_kelurahan
        ORDER BY tabel;
        """
    )
    hasil_tabel = cur.fetchall()

    cur.execute(
        """
        SELECT sum(jumlah_penduduk), sum(luas_km2)
        FROM sig_uas.penduduk_kelurahan;
        """
    )
    total_penduduk, total_luas = cur.fetchone()

    cur.execute("SELECT postgis_version();")
    versi_postgis = cur.fetchone()[0]

    cur.close()
    conn.close()

    sql = (
        "SELECT v.kelurahan, v.jumlah_penduduk, v.kepadatan_per_km2,\n"
        "       ROUND((100 - s.persen_terlayani_jalan_800)::numeric,\n"
        "             1) AS persen_blindspot_800\n"
        "FROM v_kelurahan_penduduk v\n"
        "JOIN stat_kelurahan s USING (kelurahan_id)\n"
        "ORDER BY v.jumlah_penduduk DESC,\n"
        "         persen_blindspot_800 DESC\n"
        "LIMIT 5;"
    )

    fig = plt.figure(figsize=(10, 7.5))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.03, 0.95, "PostGIS — skema sig_uas", fontsize=19, fontweight="bold", color="#111827")
    ax.text(
        0.03, 0.905,
        f"PostgreSQL + PostGIS {versi_postgis.split(' ')[0]}; query dijalankan langsung dari database sig_uas.",
        fontsize=9.5, color="#4b5563",
    )

    # Panel SQL
    ax.add_patch(
        Rectangle((0.03, 0.33), 0.43, 0.51, facecolor="#f3f4f6", edgecolor="#d1d5db", linewidth=1)
    )
    ax.text(0.05, 0.80, "Query C — penduduk vs blindspot 800 m",
            fontsize=10, fontweight="bold", color="#1f2937")
    ax.text(
        0.05, 0.75, sql,
        family="monospace", fontsize=7.8, va="top", color="#111827", linespacing=1.35,
    )
    ax.text(
        0.05, 0.37,
        "Attribute join: kelurahan + penduduk_kelurahan (kelurahan_id)\n"
        "+ JOIN stat_kelurahan (kelurahan_id)",
        fontsize=8.2, va="bottom", color="#4b5563",
    )

    # Tabel hasil Query C
    ax.text(0.50, 0.80, "Hasil Query C", fontsize=11, fontweight="bold", color="#1f2937")
    sel = [
        [
            "Kelurahan",
            "Penduduk",
            "Kepadatan\n(jiwa/km²)",
            "Blindspot\n800 m (%)",
        ],
    ]
    for kelurahan, penduduk, kepadatan, persen in hasil_query:
        sel.append(
            [
                kelurahan,
                fmt_int(penduduk),
                fmt_int(kepadatan),
                fmt_satu_desimal(persen),
            ]
        )
    tabel = ax.table(
        cellText=sel[1:],
        colLabels=sel[0],
        cellLoc="center",
        colLoc="center",
        colWidths=[0.34, 0.18, 0.22, 0.26],
        bbox=[0.50, 0.53, 0.47, 0.23],
    )
    tabel.auto_set_font_size(False)
    tabel.set_fontsize(9)
    for (baris, kolom), sel_tabel in tabel.get_celld().items():
        sel_tabel.set_edgecolor("#d1d5db")
        if baris == 0:
            sel_tabel.set_facecolor("#e5e7eb")
            sel_tabel.set_text_props(weight="bold", color="#111827")
        else:
            sel_tabel.set_facecolor("#ffffff" if baris % 2 == 0 else "#f9fafb")

    # Tabel jumlah baris
    ax.text(0.03, 0.27, "Tabel utama di schema sig_uas", fontsize=10, fontweight="bold", color="#1f2937")
    isi_tabel = [[nama, fmt_int(jumlah)] for nama, jumlah in hasil_tabel]
    tabel2 = ax.table(
        cellText=isi_tabel,
        colLabels=["Tabel", "Jumlah baris"],
        cellLoc="center",
        colLoc="center",
        bbox=[0.03, 0.03, 0.43, 0.22],
    )
    tabel2.auto_set_font_size(False)
    tabel2.set_fontsize(8.5)
    for (baris, kolom), sel_tabel in tabel2.get_celld().items():
        sel_tabel.set_edgecolor("#d1d5db")
        if baris == 0:
            sel_tabel.set_facecolor("#e5e7eb")
            sel_tabel.set_text_props(weight="bold", color="#111827")
        else:
            sel_tabel.set_facecolor("#ffffff" if baris % 2 == 0 else "#f9fafb")

    kepadatan_agregat = total_penduduk / total_luas
    ax.text(
        0.50, 0.34,
        "Total 13 kelurahan: "
        f"{fmt_int(total_penduduk)} jiwa; luas BPS {fmt_dua_desimal(total_luas)} km²; "
        f"kepadatan agregat {fmt_int(round(kepadatan_agregat))} jiwa/km².",
        fontsize=9.5, color="#111827", va="bottom",
    )
    ax.text(
        0.50, 0.29,
        "Gambar dibuat otomatis oleh scripts/06_gambar_laporan.py.\n"
        "Angka diambil dari database, bukan diketik manual.",
        fontsize=8.3, color="#6b7280", va="bottom",
    )
    ax.text(
        0.97, 0.015,
        "Sumber: database sig_uas; © OpenStreetMap contributors (ODbL).",
        fontsize=7.5, color="#6b7280", ha="right", va="bottom",
    )

    out = OUT_DIR / "fig_4_7_postgis.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[png] {out.name} ({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    print("[1/2] Membuat diagram alur ...")
    gambar_alur()
    print("[2/2] Membuat gambar PostGIS ...")
    gambar_postgis()
    print("Selesai.")
