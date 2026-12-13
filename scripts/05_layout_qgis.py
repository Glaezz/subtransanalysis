"""
05_layout_qgis.py
Membuat ulang layout peta QGIS secara otomatis, lalu mengekspor PNG 300 DPI.

Kenapa skrip ini ada?
- Layout manual di QGIS mudah "kotor" karena legenda otomatis mengambil semua
  layer proyek, bukan hanya layer yang tampil di peta.
- Skrip ini membuat layout baru dengan daftar layer dan daftar legenda yang
  eksplisit. Jadi legenda tidak mungkin lagi memuat layer yang tidak dipakai.
- Skrip tidak menyentuh layout manual yang sudah ada. Layout otomatis selalu
  diberi awalan "AUTO_".

Cara menjalankan:
1. Buka QGIS.
2. Buka project: 07_Project_QGIS/QGIS_Project.qgz
3. Menu Plugins > Python Console.
4. Klik ikon "Open Script", pilih file ini, lalu klik Run.
   Atau jalankan:
   exec(open(r"<path-repo>/scripts/05_layout_qgis.py", encoding="utf-8").read())

Output:
- 03_Layout_Peta/fig_3_1_lokasi.png
- 03_Layout_Peta/fig_4_1_buffer.png
- 03_Layout_Peta/fig_4_2_blindspot_garis.png
- 03_Layout_Peta/fig_4_3_blindspot_jalan.png
- 03_Layout_Peta/fig_4_4_kampus.png
- 03_Layout_Peta/fig_4_8_digitasi.png
- 03_Layout_Peta/Layout_Peta_Utama.png
- 03_Layout_Peta/Layout_Peta_Utama.pdf
- File lama otomatis dicadangkan ke 03_Layout_Peta/backup_lama/
"""

from pathlib import Path
import shutil
import sys

from qgis.core import (
    QgsApplication,
    QgsCategorizedSymbolRenderer,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsFillSymbol,
    QgsGeometryGeneratorSymbolLayer,
    QgsLayoutExporter,
    QgsLayoutItemLabel,
    QgsLayoutItemLegend,
    QgsLayoutItemMap,
    QgsLayoutItemPicture,
    QgsLayoutItemScaleBar,
    QgsLayoutPoint,
    QgsLayoutSize,
    QgsLegendStyle,
    QgsLineSymbol,
    QgsMarkerSymbol,
    QgsPalLayerSettings,
    QgsPrintLayout,
    QgsProject,
    QgsRasterLayer,
    QgsRendererCategory,
    QgsSingleSymbolRenderer,
    QgsSymbol,
    QgsTextFormat,
    QgsUnitTypes,
    QgsVectorLayer,
    QgsVectorLayerSimpleLabeling,
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QFont


# Kalau skrip dijalankan lewat python-qgis-ltr.bat (di luar QGIS GUI),
# QGIS belum punya application object. Kalau dijalankan dari Python Console
# QGIS, object ini sudah ada, jadi jangan dibuat dua kali.
_app = QgsApplication.instance()
_owned_app = False
if _app is None:
    _app = QgsApplication([], False)
    _app.initQgis()
    _owned_app = True


# ---------------------------------------------------------------------------
# 1. Cari root repo dan buka project QGIS yang benar
# ---------------------------------------------------------------------------
# Skrip sengaja mencari project dari lokasi file skrip, bukan hardcode path
# Windows. Jadi repo tetap bisa dipindah/di-clone tanpa mengubah isi skrip.
project = QgsProject.instance()


def cari_project():
    """Cari 07_Project_QGIS/QGIS_Project.qgz dari lokasi skrip atau cwd."""
    kandidat = []

    # Saat skrip dijalankan sebagai file (mis. lewat python-qgis-ltr.bat),
    # __file__ tersedia.
    try:
        kandidat.append(
            Path(__file__).resolve().parents[1]
            / "07_Project_QGIS"
            / "QGIS_Project.qgz"
        )
    except NameError:
        pass

    # Saat skrip di-paste/exec di QGIS Python Console, __file__ bisa tidak ada.
    kandidat.append(Path.cwd() / "07_Project_QGIS" / "QGIS_Project.qgz")

    for path in kandidat:
        if path.exists():
            return path.resolve()

    raise RuntimeError(
        "Tidak menemukan 07_Project_QGIS/QGIS_Project.qgz. "
        "Buka project itu dulu di QGIS, lalu jalankan skrip ini lagi."
    )


project_path = cari_project()

# Kalau QGIS sedang membuka project lain, pindah ke project yang benar.
# project.read() tidak mengubah data layer; hanya memuat project .qgz.
if not project.fileName() or Path(project.fileName()).resolve() != project_path:
    if not project.read(str(project_path)):
        raise RuntimeError(f"Gagal membuka project QGIS: {project_path}")

ROOT = project_path.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

# config.py dipakai supaya path dan CRS tidak ditulis ulang di banyak tempat.
import config  # noqa: E402


# ---------------------------------------------------------------------------
# 2. Siapkan folder output dan cadangan file lama
# ---------------------------------------------------------------------------
OUT_DIR = config.LAYOUT
BACKUP_DIR = OUT_DIR / "backup_lama"
OUT_DIR.mkdir(parents=True, exist_ok=True)
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

FILE_NAMES = [
    "fig_3_1_lokasi.png",
    "fig_4_1_buffer.png",
    "fig_4_2_blindspot_garis.png",
    "fig_4_3_blindspot_jalan.png",
    "fig_4_4_kampus.png",
    "fig_4_8_digitasi.png",
    "Layout_Peta_Utama.png",
    "Layout_Peta_Utama.pdf",
]

# Cadangkan file lama HANYA kalau cadangannya belum ada. Dengan begitu,
# menjalankan skrip dua kali tidak menimpa cadangan asli dengan hasil otomatis.
for name in FILE_NAMES:
    src = OUT_DIR / name
    dst = BACKUP_DIR / name
    if src.exists() and not dst.exists():
        shutil.copy2(src, dst)
        print(f"[backup] {name} -> backup_lama/{name}")


# ---------------------------------------------------------------------------
# 3. Pastikan semua layer yang dibutuhkan ada di project
# ---------------------------------------------------------------------------
def get_layer(name):
    """Ambil layer berdasarkan nama. Gagal jelas kalau layer tidak ada."""
    layers = project.mapLayersByName(name)
    if not layers:
        tersedia = [layer.name() for layer in project.mapLayers().values()]
        raise RuntimeError(
            f"Layer wajib tidak ditemukan: {name}. "
            f"Layer yang ada: {tersedia}"
        )
    return layers[0]


def ensure_vector(name, gpkg_path, layername=None):
    """Tambahkan layer dari GeoPackage kalau belum ada di project."""
    if project.mapLayersByName(name):
        return get_layer(name)

    layername = layername or name
    uri = f"{gpkg_path}|layername={layername}"
    layer = QgsVectorLayer(uri, name, "ogr")
    if not layer.isValid():
        raise RuntimeError(f"Gagal memuat layer {name} dari {gpkg_path}")
    project.addMapLayer(layer)
    print(f"[layer] ditambahkan: {name}")
    return layer


# Layer dasar hasil SPEC-01.
for layer_name in [
    "kelurahan",
    "halte",
    "kampus",
    "permukiman",
    "permukiman_digitasi",
    "jalan_walk",
]:
    ensure_vector(layer_name, config.LAYERS_GPKG)

# Layer hasil analisis SPEC-02.
for layer_name in [
    "buffer_400",
    "buffer_800",
    "blindspot_garis_800",
    "service_area_800",
    "blindspot_jalan_800",
    "kampus_status",
]:
    ensure_vector(layer_name, config.ANALYSIS_GPKG)

# Basemap OSM. Biasanya sudah ada di project; kalau belum, tambahkan.
if not project.mapLayersByName("OpenStreetMap"):
    osm_uri = (
        "type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        "&zmax=19&zmin=0"
    )
    osm = QgsRasterLayer(osm_uri, "OpenStreetMap", "wms")
    if not osm.isValid():
        raise RuntimeError("Gagal membuat layer basemap OpenStreetMap.")
    project.addMapLayer(osm)
    print("[layer] ditambahkan: OpenStreetMap")

# Project QGIS memakai CRS meter supaya scale bar akurat.
project.setCrs(QgsCoordinateReferenceSystem(f"EPSG:{config.CRS_METRIC}"))


# ---------------------------------------------------------------------------
# 4. Gaya layer: warna dibuat konsisten dan mudah dibaca
# ---------------------------------------------------------------------------
def set_fill_style(layer_name, rgba, outline, outline_width=0.4):
    """Gaya polygon: isi transparan + garis tepi."""
    layer = get_layer(layer_name)
    symbol = QgsFillSymbol.createSimple(
        {
            "outline_color": outline,
            "outline_width": str(outline_width),
            "outline_width_unit": "MM",
        }
    )
    symbol.setColor(QColor(*rgba))
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    layer.triggerRepaint()


def set_line_style(layer_name, color, width=0.35):
    """Gaya garis untuk jaringan jalan kaki."""
    layer = get_layer(layer_name)
    symbol = QgsLineSymbol.createSimple(
        {"color": color, "width": str(width), "width_unit": "MM"}
    )
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    layer.triggerRepaint()


def set_marker_style(layer_name, color, outline, outline_width, size, shape="circle"):
    """Gaya titik untuk halte dan kampus."""
    layer = get_layer(layer_name)
    symbol = QgsMarkerSymbol.createSimple(
        {
            "name": shape,
            "outline_color": outline,
            "outline_width": str(outline_width),
            "outline_width_unit": "MM",
            "size": str(size),
            "size_unit": "MM",
        }
    )
    symbol.setColor(QColor(color))
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    layer.triggerRepaint()


def set_label(
    layer_name,
    field,
    size,
    color,
    placement,
    expression=False,
    distance=0.0,
):
    """Label sederhana dengan halo putih supaya tetap terbaca di atas peta."""
    layer = get_layer(layer_name)

    text_format = QgsTextFormat()
    font = QFont("Arial")
    font.setPointSizeF(size)
    text_format.setFont(font)
    text_format.setSize(size)
    text_format.setColor(QColor(color))

    buffer = text_format.buffer()
    buffer.setEnabled(True)
    buffer.setSize(1.0)
    buffer.setColor(QColor("white"))
    text_format.setBuffer(buffer)

    settings = QgsPalLayerSettings()
    settings.fieldName = field
    settings.isExpression = expression
    settings.placement = placement
    settings.dist = distance
    settings.distUnits = QgsUnitTypes.RenderMillimeters
    settings.setFormat(text_format)

    layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    layer.setLabelsEnabled(True)
    layer.triggerRepaint()


# Warna sengaja dipilih supaya maknanya konsisten:
# oranye = buffer 400, biru = buffer 800, merah = blindspot,
# hijau = area yang terlayani, abu-abu = permukiman OSM.
set_fill_style("kelurahan", (0, 0, 0, 0), "#333333", 0.6)
set_fill_style("buffer_400", (255, 165, 0, 80), "#e67e22", 0.5)
set_fill_style("buffer_800", (52, 152, 219, 65), "#2980b9", 0.5)
set_fill_style("blindspot_garis_800", (231, 76, 60, 190), "#c0392b", 0.4)
set_fill_style("service_area_800", (46, 204, 113, 70), "#27ae60", 0.5)
set_fill_style("blindspot_jalan_800", (231, 76, 60, 190), "#c0392b", 0.4)
set_fill_style("permukiman", (189, 195, 199, 120), "#95a5a6", 0.3)
set_fill_style("permukiman_digitasi", (243, 156, 18, 150), "#d35400", 0.5)

set_line_style("jalan_walk", "#7f8c8d", 0.35)
set_marker_style("halte", "#111111", "#ffffff", 0.3, 2.2)
set_marker_style("kampus", "#34495e", "#ffffff", 0.2, 3.0, "square")

# Kampus diberi tiga warna sesuai status layanan halte.
# Layer kampus_status berupa poligon. Supaya di peta tampil sebagai titik,
# geometri poligon diubah menjadi centroid lewat geometry generator. Dengan
# cara ini data asli tidak diubah dan tetap satu layer.
def simbol_titik_kampus(warna):
    marker = QgsMarkerSymbol.createSimple(
        {
            "name": "circle",
            "outline_color": "#ffffff",
            "outline_width": "0.4",
            "outline_width_unit": "MM",
            "size": "4.0",
            "size_unit": "MM",
        }
    )
    marker.setColor(QColor(warna))

    generator = QgsGeometryGeneratorSymbolLayer.create({})
    generator.setGeometryExpression("centroid($geometry)")
    generator.setSymbolType(QgsSymbol.Marker)
    generator.setSubSymbol(marker)

    symbol = QgsFillSymbol.createSimple({})
    symbol.changeSymbolLayer(0, generator)
    return symbol


kampus_layer = get_layer("kampus_status")
kategori = []
for nilai, label, warna in [
    ("terlayani_400", "Terlayani 400 m", "#1a9850"),
    ("terlayani_800", "Terlayani 800 m", "#fdae61"),
    ("blindspot", "Blindspot", "#d73027"),
]:
    kategori.append(
        QgsRendererCategory(nilai, simbol_titik_kampus(warna), label)
    )

kampus_layer.setRenderer(QgsCategorizedSymbolRenderer("status", kategori))
kampus_layer.triggerRepaint()

# Label kelurahan dan nama kampus.
set_label(
    "kelurahan",
    "kelurahan",
    8,
    "#222222",
    QgsPalLayerSettings.Horizontal,
)
# Hanya kampus blindspot yang diberi label. Kalau semua kampus dilabeli,
# peta menjadi penuh dan nama kampus saling menimpa.
set_label(
    "kampus_status",
    "CASE WHEN \"status\" = 'blindspot' THEN \"nama\" ELSE '' END",
    7,
    "#111111",
    QgsPalLayerSettings.AroundPoint,
    expression=True,
    distance=3.0,
)

# Basemap dibuat agak pudar supaya layer analisis tetap menonjol.
get_layer("OpenStreetMap").setOpacity(0.55)


# ---------------------------------------------------------------------------
# 5. Resep layout: layer peta dan legenda ditulis eksplisit
# ---------------------------------------------------------------------------
# "layers" = layer yang digambar di peta, urut dari bawah ke atas.
# "legend" = layer yang boleh muncul di legenda. Layer yang tidak ada di sini
#            tidak akan pernah masuk legenda, walau ada di project.
MAPS = [
    {
        "layout": "AUTO_3_1_Lokasi",
        "title": "Peta Lokasi Penelitian 13 Kelurahan",
        "layers": ["OpenStreetMap", "kelurahan", "kampus", "halte"],
        "legend": ["kelurahan", "kampus", "halte"],
        "legend_h": 58,
        "file": "fig_3_1_lokasi.png",
    },
    {
        "layout": "AUTO_4_1_Buffer",
        "title": "Buffer 400 m dan 800 m dari Halte",
        "layers": [
            "OpenStreetMap",
            "buffer_400",
            "buffer_800",
            "kelurahan",
            "halte",
        ],
        "legend": ["buffer_400", "buffer_800", "kelurahan", "halte"],
        "legend_h": 72,
        "file": "fig_4_1_buffer.png",
    },
    {
        "layout": "AUTO_4_2_Blindspot_Garis",
        "title": "Blindspot Garis Lurus 800 m",
        "layers": [
            "OpenStreetMap",
            "permukiman",
            "blindspot_garis_800",
            "kelurahan",
            "halte",
        ],
        "legend": ["permukiman", "blindspot_garis_800", "kelurahan", "halte"],
        "legend_h": 72,
        "file": "fig_4_2_blindspot_garis.png",
    },
    {
        "layout": "AUTO_4_3_Blindspot_Jalan",
        "title": "Service Area dan Blindspot Jalan Kaki 800 m",
        "layers": [
            "OpenStreetMap",
            "jalan_walk",
            "service_area_800",
            "blindspot_jalan_800",
            "kelurahan",
            "halte",
        ],
        "legend": [
            "jalan_walk",
            "service_area_800",
            "blindspot_jalan_800",
            "kelurahan",
            "halte",
        ],
        "legend_h": 86,
        "file": "fig_4_3_blindspot_jalan.png",
    },
    {
        "layout": "AUTO_4_4_Kampus",
        "title": "Status Kampus terhadap Layanan Halte",
        "layers": [
            "OpenStreetMap",
            "service_area_800",
            "halte",
            "kampus_status",
            "kelurahan",
        ],
        "legend": ["kampus_status", "service_area_800", "halte", "kelurahan"],
        "legend_h": 92,
        "file": "fig_4_4_kampus.png",
    },
    {
        "layout": "AUTO_4_8_Digitasi",
        "title": "Perbandingan Permukiman OSM dan Hasil Digitasi",
        "layers": [
            "OpenStreetMap",
            "permukiman",
            "permukiman_digitasi",
            "kelurahan",
        ],
        "legend": ["permukiman", "permukiman_digitasi", "kelurahan"],
        "legend_h": 58,
        "file": "fig_4_8_digitasi.png",
    },
    {
        "layout": "AUTO_Utama",
        "title": "Peta Hasil Analisis Blindspot Halte Surabaya",
        "layers": [
            "OpenStreetMap",
            "buffer_800",
            "service_area_800",
            "blindspot_jalan_800",
            "halte",
            "kampus_status",
            "kelurahan",
        ],
        "legend": [
            "blindspot_jalan_800",
            "service_area_800",
            "buffer_800",
            "kampus_status",
            "halte",
            "kelurahan",
        ],
        "legend_h": 96,
        "file": "Layout_Peta_Utama.png",
        "pdf": "Layout_Peta_Utama.pdf",
    },
]

# Nama legenda dibuat lebih manusiawi. Kunci = nama layer asli.
LEGEND_LABELS = {
    "kelurahan": "Batas Kelurahan",
    "halte": "Halte",
    "kampus": "Kampus",
    "buffer_400": "Buffer 400 m",
    "buffer_800": "Buffer 800 m",
    "blindspot_garis_800": "Blindspot Garis 800 m",
    "service_area_800": "Service Area 800 m",
    "blindspot_jalan_800": "Blindspot Jalan 800 m",
    "permukiman": "Permukiman OSM",
    "permukiman_digitasi": "Permukiman Digitasi",
    "jalan_walk": "Jalan Kaki",
    "kampus_status": "Status Kampus",
}


# ---------------------------------------------------------------------------
# 6. Fungsi pembuat layout
# ---------------------------------------------------------------------------
def extent_studi():
    """Ambil extent 13 kelurahan, pindahkan ke meter, beri margin 300 m."""
    kelurahan = get_layer("kelurahan")
    tujuan = QgsCoordinateReferenceSystem(f"EPSG:{config.CRS_METRIC}")
    transform = QgsCoordinateTransform(kelurahan.crs(), tujuan, project)
    extent = transform.transformBoundingBox(kelurahan.extent())
    extent.grow(300)  # 300 m supaya batas kelurahan tidak menempel tepi peta
    return extent, tujuan


def add_label(layout, text, x, y, w, h, size=10, bold=False, align=Qt.AlignLeft):
    """Tambahkan label/teks ke layout. Satuan semua milimeter."""
    label = QgsLayoutItemLabel(layout)
    label.setText(text)

    text_format = QgsTextFormat()
    font = QFont("Arial")
    font.setPointSizeF(size)
    font.setBold(bold)
    text_format.setFont(font)
    text_format.setSize(size)
    text_format.setColor(QColor("#111111"))
    label.setTextFormat(text_format)

    label.setHAlign(align)
    label.setVAlign(Qt.AlignVCenter)

    layout.addLayoutItem(label)
    label.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    label.attemptResize(QgsLayoutSize(w, h, QgsUnitTypes.LayoutMillimeters))
    return label


def add_legend(layout, map_item, legend_names, height):
    """Buat legenda bersih: hanya layer di legend_names."""
    legend = QgsLayoutItemLegend(layout)
    legend.setId("legend")
    legend.setLinkedMap(map_item)
    legend.setTitle("Legenda")
    legend.setColumnCount(1)
    legend.setBoxSpace(2)
    legend.setBackgroundEnabled(True)
    legend.setBackgroundColor(QColor(255, 255, 255, 235))
    legend.setFrameEnabled(True)
    legend.setFrameStrokeColor(QColor("#999999"))
    legend.setResizeToContents(False)
    legend.setStyleFont(QgsLegendStyle.Title, QFont("Arial", 11))
    legend.setStyleFont(QgsLegendStyle.SymbolLabel, QFont("Arial", 8))

    layout.addLayoutItem(legend)
    legend.attemptMove(QgsLayoutPoint(227, 26, QgsUnitTypes.LayoutMillimeters))
    legend.attemptResize(QgsLayoutSize(65, height, QgsUnitTypes.LayoutMillimeters))

    # Auto update HARUS dimatikan sebelum isi legenda diedit. Kalau tidak,
    # QGIS akan mengembalikan semua layer proyek ke legenda.
    legend.setAutoUpdateModel(False)

    model = legend.model()
    root = model.rootGroup()
    for node in list(root.findLayers()):
        layer = node.layer()
        if layer is None or layer.name() not in legend_names:
            root.removeChildNode(node)

    # Urutkan legenda sesuai urutan di MAPS. Node asli dihapus, lalu node
    # clone dimasukkan kembali. Ini hanya mengubah urutan tampilan legenda,
    # bukan urutan layer di project.
    node_klon = {
        node.layer().name(): node.clone()
        for node in root.findLayers()
        if node.layer() is not None
    }
    for node in list(root.findLayers()):
        root.removeChildNode(node)
    for name in legend_names:
        if name in node_klon:
            root.addChildNode(node_klon[name])

    # Ganti nama teknis layer dengan label yang mudah dibaca.
    # - node.setCustomProperty("legend/title-label", ...) mengubah judul layer
    #   (dipakai oleh layer dengan legenda berkategori seperti kampus_status).
    # - setUserLabel() mengubah teks satu entri legenda (dipakai layer biasa).
    # Jangan memakai node.setName(): di QGIS 3.44 itu bisa mengganti nama layer
    # asli di project.
    for node in root.findLayers():
        layer = node.layer()
        if not layer or layer.name() not in LEGEND_LABELS:
            continue

        label = LEGEND_LABELS[layer.name()]
        node.setCustomProperty("legend/title-label", label)

        legend_nodes = model.layerLegendNodes(node)
        if len(legend_nodes) == 1:
            legend_nodes[0].setUserLabel(label)

    legend.updateLegend()
    return legend


def add_scale_bar(layout, map_item):
    """Scale bar meter yang selalu terhubung ke map item."""
    scale = QgsLayoutItemScaleBar(layout)
    scale.setStyle("Line Ticks Up")
    scale.setLinkedMap(map_item)
    scale.setUnits(QgsUnitTypes.DistanceMeters)
    scale.applyDefaultSize(QgsUnitTypes.DistanceMeters)
    scale.setNumberOfSegments(2)
    scale.setNumberOfSegmentsLeft(0)
    scale.setUnitsPerSegment(1000)
    scale.setUnitLabel("m")

    text_format = QgsTextFormat()
    font = QFont("Arial")
    font.setPointSizeF(7.5)
    text_format.setFont(font)
    text_format.setSize(7.5)
    text_format.setColor(QColor("#111111"))
    scale.setTextFormat(text_format)

    layout.addLayoutItem(scale)
    scale.attemptMove(QgsLayoutPoint(20, 190, QgsUnitTypes.LayoutMillimeters))
    return scale


def add_north_arrow(layout, map_item):
    """Panah utara memakai SVG bawaan QGIS."""
    svg_path = (
        Path(QgsApplication.pkgDataPath())
        / "svg"
        / "arrows"
        / "NorthArrow_02.svg"
    )
    if not svg_path.exists():
        raise RuntimeError(f"SVG panah utara tidak ditemukan: {svg_path}")

    north = QgsLayoutItemPicture(layout)
    north.setPicturePath(str(svg_path))
    north.setLinkedMap(map_item)
    north.setNorthMode(QgsLayoutItemPicture.GridNorth)
    north.setResizeMode(QgsLayoutItemPicture.Zoom)
    north.setSvgFillColor(QColor("#111111"))
    north.setSvgStrokeColor(QColor("#111111"))
    north.setFrameEnabled(False)
    north.setBackgroundEnabled(False)

    layout.addLayoutItem(north)
    north.attemptMove(QgsLayoutPoint(197, 26, QgsUnitTypes.LayoutMillimeters))
    north.attemptResize(QgsLayoutSize(12, 12, QgsUnitTypes.LayoutMillimeters))
    return north


def build_layout(spec):
    """Buat satu layout A4 landscape lengkap."""
    manager = project.layoutManager()
    old = manager.layoutByName(spec["layout"])
    if old:
        manager.removeLayout(old)

    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName(spec["layout"])
    manager.addLayout(layout)

    # A4 landscape: 297 x 210 mm.
    page = layout.pageCollection().page(0)
    page.setPageSize(QgsLayoutSize(297, 210, QgsUnitTypes.LayoutMillimeters))

    extent, crs = extent_studi()

    map_item = QgsLayoutItemMap(layout)
    map_item.setId("map")
    map_item.setCrs(crs)
    map_item.setLayers([get_layer(name) for name in spec["layers"]])
    map_item.setBackgroundEnabled(True)
    map_item.setBackgroundColor(QColor("white"))
    map_item.setFrameEnabled(True)
    map_item.setFrameStrokeColor(QColor("#555555"))

    layout.addLayoutItem(map_item)
    map_item.attemptMove(QgsLayoutPoint(10, 20, QgsUnitTypes.LayoutMillimeters))
    # Ukuran map HARUS diatur sebelum setExtent(). Kalau item masih berukuran
    # nol, QGIS 3.44 menghasilkan extent dengan nilai Y = nan (peta kosong).
    map_item.attemptResize(QgsLayoutSize(212, 168, QgsUnitTypes.LayoutMillimeters))
    map_item.setExtent(extent)
    # setExtent() bisa mengubah tinggi item agar rasio peta terjaga. Panggil
    # attemptResize() sekali lagi supaya peta tetap muat di halaman A4.
    map_item.attemptResize(QgsLayoutSize(212, 168, QgsUnitTypes.LayoutMillimeters))
    map_item.refresh()

    add_label(
        layout,
        spec["title"],
        10,
        5,
        277,
        12,
        18,
        True,
        Qt.AlignHCenter,
    )
    add_legend(layout, map_item, spec["legend"], spec["legend_h"])
    add_scale_bar(layout, map_item)
    add_north_arrow(layout, map_item)
    add_label(
        layout,
        "Sumber: analisis penulis (2026); "
        "© OpenStreetMap contributors (ODbL)",
        10,
        200,
        277,
        8,
        7.5,
        False,
        Qt.AlignLeft,
    )

    return layout


# ---------------------------------------------------------------------------
# 7. Buat semua layout, simpan project, lalu ekspor
# ---------------------------------------------------------------------------
# Hapus hanya layout otomatis dari run sebelumnya. Layout manual tidak disentuh.
manager = project.layoutManager()
for layout in list(manager.layouts()):
    if layout.name().startswith("AUTO_"):
        manager.removeLayout(layout)

layout_results = []
for spec in MAPS:
    layout = build_layout(spec)
    layout_results.append((layout, spec))
    print(f"[layout] dibuat: {spec['layout']}")

# Simpan layout ke QGIS_Project.qgz sebelum ekspor. Kalau ekspor gagal,
# layout tetap tersimpan dan bisa dibuka lagi di QGIS.
if not project.write():
    raise RuntimeError("Gagal menyimpan project QGIS.")
print(f"[project] disimpan: {project_path}")


def export_png(layout, path):
    """Ekspor layout ke PNG 300 DPI."""
    layout.refresh()
    # Hapus file lama dulu. Kalau tidak, driver PNG GDAL bisa mencoba membuka
    # file yang sudah ada dan menulis error "update access to existing datasets".
    if path.exists():
        path.unlink()
    exporter = QgsLayoutExporter(layout)
    settings = QgsLayoutExporter.ImageExportSettings()
    settings.dpi = 300
    hasil = exporter.exportToImage(str(path), settings)
    if hasil != QgsLayoutExporter.Success:
        raise RuntimeError(f"Gagal ekspor PNG: {path}")
    print(f"[png] {path.name} ({path.stat().st_size / 1024:.0f} KB)")


def export_pdf(layout, path):
    """Ekspor layout ke PDF."""
    layout.refresh()
    if path.exists():
        path.unlink()
    exporter = QgsLayoutExporter(layout)
    settings = QgsLayoutExporter.PdfExportSettings()
    settings.dpi = 300
    hasil = exporter.exportToPdf(str(path), settings)
    if hasil != QgsLayoutExporter.Success:
        raise RuntimeError(f"Gagal ekspor PDF: {path}")
    print(f"[pdf] {path.name} ({path.stat().st_size / 1024:.0f} KB)")


print("\n[ekspor] mulai...")
for layout, spec in layout_results:
    png_path = OUT_DIR / spec["file"]
    export_png(layout, png_path)

    if spec.get("pdf"):
        pdf_path = OUT_DIR / spec["pdf"]
        export_pdf(layout, pdf_path)


# ---------------------------------------------------------------------------
# 8. Ringkasan verifikasi
# ---------------------------------------------------------------------------
print("\n=== RINGKASAN LAYOUT QGIS ===")
print(f"Project        : {project_path}")
print(f"Jumlah layout  : {len(layout_results)}")
print(f"Folder output  : {OUT_DIR}")
print(f"Cadangan lama  : {BACKUP_DIR}")
print("\nFile yang dihasilkan:")
for _, spec in layout_results:
    png_path = OUT_DIR / spec["file"]
    print(f"- {png_path.name}: {png_path.stat().st_size / 1024:.0f} KB")
    if spec.get("pdf"):
        pdf_path = OUT_DIR / spec["pdf"]
        print(f"- {pdf_path.name}: {pdf_path.stat().st_size / 1024:.0f} KB")

print("\nSelesai. Buka QGIS, cek layout AUTO_*, lalu bandingkan PNG baru")
print("dengan cadangan di 03_Layout_Peta/backup_lama/.")

# Tutup QGIS engine hanya kalau skrip ini yang membuatnya.
if _owned_app:
    _app.exitQgis()
