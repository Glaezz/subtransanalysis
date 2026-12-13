"""
06_gambar_laporan.py
Membuat dua gambar pelengkap laporan:
1. 03_Layout_Peta/fig_3_2_alur.png  -> diagram alur kerja
2. 03_Layout_Peta/fig_4_7_postgis.png -> bukti tabel/query PostGIS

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


OUT_DIR = config.LAYOUT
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
    fig, ax = plt.subplots(figsize=(9, 13.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(-2.3, 15)
    ax.axis("off")

    ax.text(
        5, 14.55, "Alur Kerja Penelitian",
        ha="center", va="center", fontsize=18, fontweight="bold", color="#111827",
    )
    ax.text(
        5, 14.05, "Dari data OpenStreetMap hingga PostGIS dan peta web",
        ha="center", va="center", fontsize=10, color="#4b5563",
    )

    # Baris 1-4: data dasar
    kotak(ax, 3.5, 13.0, 2.9, 0.65, "scripts/config.py\nwilayah, ambang 400/800 m, CRS 32749")
    kotak(ax, 3.5, 11.8, 2.9, 0.65, "01_fetch_osm.py\nunduh & bersihkan OSM")
    kotak(ax, 1.2, 10.6, 2.2, 0.75, "Raw_Data/*.geojson", "data")
    kotak(ax, 4.5, 10.6, 2.6, 0.75, "Processed_Data/layers.gpkg", "data")
    kotak(ax, 4.5, 9.3, 2.6, 0.75, "Digitasi manual QGIS\n(pekerjaan mahasiswa)", "manual")
    kotak(ax, 4.5, 8.1, 2.6, 0.75, "01c_pisahkan_digitasi.py\npisahkan permukiman_digitasi")
    kotak(ax, 3.5, 6.8, 2.9, 0.65, "02_analysis.py")

    # Baris 5: tiga operasi geoprocessing
    kotak(ax, 0.9, 5.4, 2.2, 0.85, "Buffer 400/800 m\njarak garis lurus", "output")
    kotak(ax, 3.4, 5.4, 2.2, 0.85, "Overlay intersection/\ndifference\nterlayani vs blindspot", "output")
    kotak(ax, 5.9, 5.4, 2.2, 0.85, "Network service area\nmulti_source_dijkstra\n+ buffer 50 m", "output")
    kotak(
        ax, 2.8, 4.0, 3.8, 0.9,
        "analysis.gpkg\n(buffer.gpkg, overlay.gpkg, network.gpkg)\n+ stat_ringkasan.csv, stat_kelurahan.csv",
        "data", 7.5,
    )

    # Baris 6: dua cabang publikasi
    ax.text(2.3, 3.85, "Basis data", ha="center", va="center", fontsize=9, fontweight="bold", color="#1f2937")
    ax.text(7.2, 3.85, "Web GIS", ha="center", va="center", fontsize=9, fontweight="bold", color="#1f2937")

    kotak(ax, 1.0, 2.6, 2.6, 0.75, "03_load_postgis.py\nsql/01_schema, 02_joins, 03_queries")
    kotak(ax, 1.0, 1.3, 2.6, 0.8, "PostGIS schema sig_uas\n10 tabel + view + query", "data")
    kotak(ax, 1.0, 0.0, 2.6, 0.7, "02_Geodatabase/sig_uas_dump.sql", "data")

    kotak(ax, 5.9, 2.6, 2.6, 0.75, "04_export_web.py")
    kotak(ax, 5.9, 1.3, 2.6, 0.8, "05_WebGIS/source_code/data\n8 GeoJSON + ringkasan.json", "data")
    kotak(ax, 5.9, 0.0, 2.6, 0.8, "index.html + app.js + style.css\nLeaflet + Turf.js", "web")
    kotak(ax, 5.9, -1.3, 2.6, 0.7, "GitHub Pages\npeta web online", "web")

    # Panah alur utama
    panah(ax, 4.95, 13.0, 4.95, 12.45)
    panah(ax, 4.2, 11.8, 2.3, 11.35)
    panah(ax, 5.6, 11.8, 5.8, 11.35)
    panah(ax, 5.8, 10.6, 5.8, 10.05)
    panah(ax, 5.8, 9.3, 5.8, 8.85)
    # F -> D: kembali ke layers.gpkg, melengkung di kiri agar tidak menabrak E
    panah(ax, 4.5, 8.45, 4.5, 11.0, rad=0.45)
    # D -> G: melengkung di kanan agar tidak menabrak E/F
    panah(ax, 7.1, 10.95, 6.4, 7.15, rad=-0.45)

    panah(ax, 4.5, 6.8, 2.0, 6.25)
    panah(ax, 4.95, 6.8, 4.5, 6.25)
    panah(ax, 5.4, 6.8, 7.0, 6.25)

    panah(ax, 2.0, 5.4, 3.5, 4.9)
    panah(ax, 4.5, 5.4, 4.7, 4.9)
    panah(ax, 7.0, 5.4, 5.9, 4.9)

    # Cabang PostGIS dan WebGIS
    panah(ax, 3.6, 4.0, 2.3, 3.35)
    panah(ax, 5.8, 4.0, 7.2, 3.35)
    panah(ax, 2.3, 2.6, 2.3, 2.1)
    panah(ax, 2.3, 1.3, 2.3, 0.7)
    panah(ax, 7.2, 2.6, 7.2, 2.1)
    panah(ax, 7.2, 1.3, 7.2, 0.8)
    panah(ax, 7.2, 0.0, 7.2, -0.6)

    # Legenda warna
    legenda = [
        (0.4, "Skrip", "skrip"),
        (1.7, "Data", "data"),
        (3.0, "Manual", "manual"),
        (4.3, "Output analisis", "output"),
        (5.9, "Web", "web"),
    ]
    for x, teks, jenis in legenda:
        isi, garis = WARNA[jenis]
        ax.add_patch(
            Rectangle((x, -1.9), 0.18, 0.18, facecolor=isi, edgecolor=garis, linewidth=1)
        )
        ax.text(x + 0.24, -1.81, teks, fontsize=7.5, va="center", color="#374151")

    ax.text(
        9.8, -2.15,
        "Sumber: skrip repo dan dokumen perencanaan (2026).",
        ha="right", va="bottom", fontsize=7.5, color="#6b7280",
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
