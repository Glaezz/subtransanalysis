"""
07_buat_docx.py
Mengubah draf Markdown menjadi laporan DOCX formal, lalu (opsional) PDF.

Kenapa memakai python-docx?
- Memberi kendali penuh atas gaya paragraf, tabel, caption, orientasi halaman,
  nomor halaman, dan daftar isi.
- Tidak perlu memasang Pandoc atau aplikasi tambahan.

Cara menjalankan (dari root repo):
    .venv\\Scripts\\python.exe scripts\\07_buat_docx.py

Output:
    06_Laporan/Laporan_Akhir_3125600002_FiezaRausyanAlGhifari.docx
    06_Laporan/Laporan_Akhir_3125600002_FiezaRausyanAlGhifari.pdf

Catatan:
- Word dipakai lewat COM hanya untuk memperbarui field (daftar isi, nomor
  halaman, PAGEREF) dan mengekspor PDF. Skrip tetap dapat dijalankan ulang.
- Gambar diambil dari 03_Layout_Peta/Layout_Hasil_Analisis/ dan
  05_WebGIS/screenshot/. Skrip tidak mengubah data spasial.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_LINE_SPACING,
    WD_TAB_ALIGNMENT,
    WD_TAB_LEADER,
)
from docx.image.image import Image as DocxImage
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# ---------------------------------------------------------------------------
# 1. Konstanta path dan data laporan
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
SRC_MD = ROOT / "06_Laporan" / "draft_laporan_v2.md"
IMG_DIR = ROOT / "03_Layout_Peta" / "Layout_Hasil_Analisis"
WEB_IMG_DIR = ROOT / "05_WebGIS" / "screenshot"
OUT_DOCX = ROOT / "06_Laporan" / "Laporan_Akhir_3125600002_FiezaRausyanAlGhifari.docx"
OUT_PDF = ROOT / "06_Laporan" / "Laporan_Akhir_3125600002_FiezaRausyanAlGhifari.pdf"

NAMA = "Fieza Rausyan Al Ghifari"
NIM = "3125600002"
JUDUL = (
    "Analisis Blindspot Halte Angkutan Umum terhadap Permukiman "
    "dan Kampus di Surabaya Timur"
)

# Nomor halaman Romawi untuk front matter dan Arab untuk isi.
PAGE_FMT_FRONT = "lowerRoman"
PAGE_FMT_BODY = "decimal"

# State kecil untuk mencegah halaman kosong akibat page break ganda.
STATE = {"at_page_start": True}
BOOKMARK_ID = {"next": 1}


def mark_content() -> None:
    STATE["at_page_start"] = False


def mark_page_start() -> None:
    STATE["at_page_start"] = True


def ensure_new_page(doc: Document) -> None:
    """Tambah page break hanya bila halaman sekarang sudah berisi konten."""
    if not STATE["at_page_start"]:
        doc.add_page_break()
        mark_page_start()


# ---------------------------------------------------------------------------
# 2. Metadata tabel dan gambar
# ---------------------------------------------------------------------------
# Urutan tabel mengikuti urutan kemunculan di draf.
TABLE_BODY_META = [
    {
        "num": "2.1",
        "title": "Perbandingan dengan Penelitian Terdahulu",
        "bookmark": "_Tabel_2_1",
        "widths": [3.0, 4.0, 4.0, 3.0],
        "font": 8.5,
        "landscape": False,
        "source": "Sumber: El-Geneidy dkk. (2014); Oliver dkk. (2007); Isra dan Miro (2026), diolah penulis.",
    },
    {
        "num": "3.1",
        "title": "Sumber dan Jenis Data",
        "bookmark": "_Tabel_3_1",
        "widths": [1.0, 3.0, 2.0, 4.2, 3.8],
        "font": 8.0,
        "landscape": False,
        "source": "Sumber: OpenStreetMap (ODbL); BPS Kota Surabaya (2026).",
    },
    {
        "num": "3.2",
        "title": "Jumlah Fitur Hasil Pengolahan",
        "bookmark": "_Tabel_3_2",
        "widths": [4.0, 5.0, 5.0],
        "font": 9.0,
        "landscape": False,
        "source": "Sumber: laporan_kualitas_data.md (2026).",
    },
    {
        "num": "3.3",
        "title": "Alat dan Fungsinya",
        "bookmark": "_Tabel_3_3",
        "widths": [8.0, 6.0],
        "font": 9.0,
        "landscape": False,
        "source": "Sumber: dokumentasi proyek (2026).",
    },
    {
        "num": "4.1",
        "title": "Ringkasan Hasil Analisis",
        "bookmark": "_Tabel_4_1",
        "widths": [6.0, 3.0, 2.5, 2.5],
        "font": 9.0,
        "landscape": False,
        "source": "Sumber: stat_ringkasan.csv (analisis penulis, 2026).",
    },
    {
        "num": "4.2",
        "title": "Statistik per Kelurahan",
        "bookmark": "_Tabel_4_2",
        "widths": [1.0, 3.8, 1.2, 2.5, 2.5, 1.7, 2.5, 1.7, 2.5, 1.7, 2.5, 1.7],
        "font": 7.5,
        "landscape": True,
        "source": "Sumber: stat_kelurahan.csv (analisis penulis, 2026).",
    },
    {
        "num": "4.3",
        "title": "Lima Kampus dengan Jarak Garis Lurus Terjauh ke Halte",
        "bookmark": "_Tabel_4_3",
        "widths": [7.0, 4.0, 3.0],
        "font": 9.0,
        "landscape": False,
        "source": "Sumber: dokumentasi_database.md (2026).",
    },
    {
        "num": "4.4",
        "title": "Jumlah Penduduk dan Persentase Permukiman Terlayani Jalan Kaki 800 m",
        "bookmark": "_Tabel_4_4",
        "widths": [4.0, 3.5, 3.5, 3.0],
        "font": 8.5,
        "landscape": False,
        "source": "Sumber: penduduk_kelurahan.csv (BPS Kota Surabaya, 2026); stat_kelurahan.csv (analisis penulis, 2026).",
    },
]

TABLE_L_1 = {
    "num": "L.1",
    "title": "Keterangan Sumber Angka dan Berkas",
    "bookmark": "_Tabel_L_1",
    "widths": [6.5, 7.5],
    "font": 8.5,
    "landscape": False,
    "source": "Sumber: dokumentasi proyek (2026).",
}

# Urutan gambar mengikuti urutan kemunculan di DOCX, bukan nomor berkas.
FIGURES = [
    {
        "num": "3.1",
        "title": "Peta Lokasi Penelitian 13 Kelurahan",
        "file": IMG_DIR / "fig_3_1_lokasi.png",
        "bookmark": "_Gambar_3_1",
        "mode": "landscape",
        "source": "Sumber: analisis penulis (2026); © OpenStreetMap contributors (ODbL).",
    },
    {
        "num": "3.2",
        "title": "Diagram Alur Kerja Penelitian",
        "file": IMG_DIR / "fig_3_2_alur.png",
        "bookmark": "_Gambar_3_2",
        "mode": "portrait",
        "source": "Sumber: skrip repo dan dokumen perencanaan (2026).",
    },
    {
        "num": "4.1",
        "title": "Peta Layer Hasil Digitasi Dibanding OSM",
        "file": IMG_DIR / "fig_4_8_digitasi.png",
        "bookmark": "_Gambar_4_1",
        "mode": "landscape",
        "source": "Sumber: analisis penulis (2026); © OpenStreetMap contributors (ODbL).",
    },
    {
        "num": "4.2",
        "title": "Peta Buffer 400 m dan 800 m dari Halte",
        "file": IMG_DIR / "fig_4_1_buffer.png",
        "bookmark": "_Gambar_4_2",
        "mode": "landscape",
        "source": "Sumber: analisis penulis (2026); © OpenStreetMap contributors (ODbL).",
    },
    {
        "num": "4.3",
        "title": "Peta Blindspot Garis Lurus 800 m",
        "file": IMG_DIR / "fig_4_2_blindspot_garis.png",
        "bookmark": "_Gambar_4_3",
        "mode": "landscape",
        "source": "Sumber: analisis penulis (2026); © OpenStreetMap contributors (ODbL).",
    },
    {
        "num": "4.4",
        "title": "Peta Service Area dan Blindspot Jalan Kaki 800 m",
        "file": IMG_DIR / "fig_4_3_blindspot_jalan.png",
        "bookmark": "_Gambar_4_4",
        "mode": "landscape",
        "source": "Sumber: analisis penulis (2026); © OpenStreetMap contributors (ODbL).",
    },
    {
        "num": "4.5",
        "title": "Peta Status Kampus",
        "file": IMG_DIR / "fig_4_4_kampus.png",
        "bookmark": "_Gambar_4_5",
        "mode": "landscape",
        "source": "Sumber: analisis penulis (2026); © OpenStreetMap contributors (ODbL).",
    },
    {
        "num": "4.6",
        "title": "Tabel dan Query C PostGIS",
        "file": IMG_DIR / "fig_4_7_postgis.png",
        "bookmark": "_Gambar_4_6",
        "mode": "landscape",
        "source": "Sumber: database sig_uas; © OpenStreetMap contributors (ODbL).",
    },
    {
        "num": "4.7",
        "title": "Screenshot Peta Web Desktop",
        "file": WEB_IMG_DIR / "fig_4_5_web_desktop.png",
        "bookmark": "_Gambar_4_7",
        "mode": "landscape",
        "source": "Sumber: 05_WebGIS/source_code (2026).",
    },
    {
        "num": "4.8",
        "title": "Screenshot Peta Web Ponsel",
        "file": WEB_IMG_DIR / "fig_4_6_web_mobile.png",
        "bookmark": "_Gambar_4_8",
        "mode": "portrait",
        "source": "Sumber: 05_WebGIS/source_code (2026).",
    },
    {
        "num": "L.1",
        "title": "Peta Utama Hasil Analisis",
        "file": IMG_DIR / "Layout_Peta_Utama.png",
        "bookmark": "_Gambar_L_1",
        "mode": "landscape",
        "source": "Sumber: analisis penulis (2026); © OpenStreetMap contributors (ODbL).",
    },
]

FIGURES_BY_SECTION = {
    "3.1": ["3.1"],
    "3.5": ["3.2"],
    "4.1": ["4.1"],
    "4.2.1": ["4.2", "4.3"],
    "4.2.3": ["4.4", "4.5"],
    "4.2.4": ["4.6", "4.7", "4.8"],
}

FIG_BY_NUM = {f["num"]: f for f in FIGURES}
TABLE_LIST = TABLE_BODY_META + [TABLE_L_1]
TABLE_BY_NUM = {t["num"]: t for t in TABLE_LIST}
FIG_LIST = FIGURES


# ---------------------------------------------------------------------------
# 3. Parser Markdown sederhana (hanya sintaks yang dipakai draf)
# ---------------------------------------------------------------------------
def is_table_separator(line: str) -> bool:
    cells = split_table_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c.strip()) for c in cells)


def split_table_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def clean_text(text: str) -> str:
    """Buang kode sumber internal dan rapikan spasi/tanda baca."""
    text = text.replace("\u00a0", " ")
    text = text.replace("\\_", "_")

    # Kode sumber sering ditulis sebagai code span kosong, mis. `[S3]`.
    # Hapus seluruh span sebelum tag dihapus agar tidak menyisakan backtick.
    text = re.sub(
        r"`\s*\[(?:S[1-7]|P1|PERIKSA|REF-[^\]]+)\]\s*`",
        "",
        text,
    )

    # Kalimat yang akan rusak jika kode dihapus mentah-mentah.
    text = text.replace("Status kampus pada [S3] dihitung", "Status kampus dihitung")
    text = text.replace("Catatan kolom [S2]:", "Catatan:")

    text = re.sub(r"\s*\[S[1-7]\]", "", text)
    text = re.sub(r"\s*\[P1\]", "", text)
    text = re.sub(r"\s*\[PERIKSA\]", "", text)
    text = re.sub(r"\s*\[REF-[^\]]+\]", "", text)

    # Sisa pasangan backtick kosong (mis. setelah tag di dalamnya dihapus).
    text = re.sub(r"`\s*`", "", text)

    # Perbaiki penulisan istilah PostGIS yang salah diberi penanda Markdown.
    text = text.replace("ST*DWithin", "`ST_DWithin`")
    text = text.replace("_geometry*", "`geometry`")

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\s+([,.;:])", r"\1", text)
    text = text.strip()
    return text


def parse_table(lines: list[str]) -> dict:
    header = split_table_row(lines[0])
    align = split_table_row(lines[1])
    rows = [split_table_row(line) for line in lines[2:]]
    ncol = len(header)
    rows = [(row + [""] * ncol)[:ncol] for row in rows]
    alignments = []
    for a in (align + ["---"] * ncol)[:ncol]:
        a = a.strip()
        if a.startswith(":") and a.endswith(":"):
            alignments.append("center")
        elif a.endswith(":"):
            alignments.append("right")
        else:
            alignments.append("left")
    return {"header": header, "rows": rows, "alignments": alignments}


def parse_markdown(path: Path) -> list[tuple]:
    raw = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    lines = raw.split("\n")
    blocks: list[tuple] = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue

        # Bagian 4.0 adalah catatan audit internal; dipindah ke Lampiran 2.
        if line.startswith("### 4.0 "):
            i += 1
            while i < len(lines) and not lines[i].startswith("### 4.1 "):
                i += 1
            continue

        # Lampiran internal (A/B/C) tidak dipakai; lampiran formal dibuat manual.
        if line.startswith("## LAMPIRAN"):
            break

        # Judul draf di halaman pertama tidak dipakai karena sudah ada cover.
        if line.startswith("# "):
            i += 1
            continue

        m = re.match(r"^(#{2,6})\s+(.*)$", line)
        if m:
            blocks.append(("heading", len(m.group(1)), clean_text(m.group(2))))
            i += 1
            continue

        if line.startswith(">"):
            i += 1
            continue

        if line.startswith("---"):
            i += 1
            continue

        if line.startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            blocks.append(("code", "\n".join(code_lines)))
            continue

        if line.startswith("|") and i + 1 < len(lines) and is_table_separator(lines[i + 1]):
            table_lines = [line]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            blocks.append(("table", parse_table(table_lines)))
            continue

        m_num = re.match(r"^(\d+)\.\s+(.*)$", line)
        m_bul = re.match(r"^[-*]\s+(.*)$", line)
        if m_num or m_bul:
            ordered = bool(m_num)
            items: list[str] = []
            while i < len(lines):
                cur = lines[i]
                if not cur.strip():
                    break
                m2 = re.match(r"^(\d+)\.\s+(.*)$", cur)
                b2 = re.match(r"^[-*]\s+(.*)$", cur)
                if m2 and ordered:
                    items.append(clean_text(m2.group(2)))
                    i += 1
                    continue
                if b2 and not ordered:
                    items.append(clean_text(b2.group(1)))
                    i += 1
                    continue
                if cur.startswith("  ") or cur.startswith("\t"):
                    if items:
                        items[-1] = clean_text(items[-1] + " " + cur.strip())
                        i += 1
                        continue
                break
            blocks.append(("list", ordered, items))
            continue

        para_lines = [line.strip()]
        i += 1
        while i < len(lines):
            cur = lines[i]
            if not cur.strip():
                break
            if (
                cur.startswith("#")
                or cur.startswith("|")
                or cur.startswith(">")
                or cur.startswith("---")
                or cur.startswith("```")
                or re.match(r"^(\d+)\.\s+", cur)
                or re.match(r"^[-*]\s+", cur)
            ):
                break
            para_lines.append(cur.strip())
            i += 1
        blocks.append(("paragraph", clean_text(" ".join(para_lines))))
    return blocks


# ---------------------------------------------------------------------------
# 4. Gaya dan utilitas DOCX
# ---------------------------------------------------------------------------
def set_run_font(run, name: str = "Times New Roman", size: float | None = None) -> None:
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)
    rfonts.set(qn("w:eastAsia"), name)
    rfonts.set(qn("w:cs"), name)
    if size is not None:
        run.font.size = Pt(size)


def set_style_size(style, size: float = 12) -> None:
    """Atur ukuran huruf gaya tanpa menulis nama font di level gaya.

    Nama font ditulis sekali di docDefaults. Menulis w:rFonts di level gaya
    membuat Word menggantung saat mengekspor PDF pada dokumen ini.
    """
    style.font.size = Pt(size)


def set_doc_default_font(doc: Document, name: str = "Times New Roman", size: float = 12) -> None:
    """Pasang font utama di docDefaults, bukan di gaya Normal."""
    styles_el = doc.styles.element
    rpr = (
        styles_el.find(qn("w:docDefaults"))
        .find(qn("w:rPrDefault"))
        .find(qn("w:rPr"))
    )
    rfonts = rpr.get_or_add_rFonts()
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rfonts.get(qn(attr)) is not None:
            del rfonts.attrib[qn(attr)]
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)
    for tag in ("w:sz", "w:szCs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            rpr.append(el)
        el.set(qn("w:val"), str(int(round(size * 2))))


def strip_style_fonts(doc: Document) -> None:
    """Hapus w:rFonts dari semua definisi gaya agar hanya docDefaults yang berlaku."""
    for style in doc.styles:
        rpr = style.element.find(qn("w:rPr"))
        if rpr is None:
            continue
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is not None:
            rpr.remove(rfonts)


def set_paragraph_spacing(
    paragraph,
    before: float = 0,
    after: float = 0,
    line: float = 1.55,
) -> None:
    pf = paragraph.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if line == 1.0:
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    else:
        pf.line_spacing = line


def add_field(paragraph, instr: str, result: str = "") -> None:
    """Sisipkan field Word (PAGE, TOC, PAGEREF) sebagai beberapa run."""
    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "begin")
    run._r.append(fld)

    run = paragraph.add_run()
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = instr
    run._r.append(instr_el)

    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "separate")
    run._r.append(fld)

    if result:
        run = paragraph.add_run(result)
        set_run_font(run, "Times New Roman", 11)

    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "end")
    run._r.append(fld)


def add_bookmark(paragraph, name: str) -> None:
    bid = str(BOOKMARK_ID["next"])
    BOOKMARK_ID["next"] += 1
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), bid)
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), bid)

    # bookmarkStart harus berada setelah w:pPr, bukan sebelum properti paragraf.
    p = paragraph._p
    p_pr = p.pPr
    if p_pr is not None:
        p_pr.addnext(start)
    else:
        p.insert(0, start)
    p.append(end)


def add_page_number_footer(section) -> None:
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_paragraph_spacing(p, 0, 0, 1.0)
    add_field(p, " PAGE ", "1")


def set_page_number_format(section, fmt: str, start: int | None = None) -> None:
    sect_pr = section._sectPr
    pg_num = sect_pr.find(qn("w:pgNumType"))
    if pg_num is None:
        pg_num = OxmlElement("w:pgNumType")
        cols = sect_pr.find(qn("w:cols"))
        if cols is not None:
            cols.addprevious(pg_num)
        else:
            sect_pr.append(pg_num)
    pg_num.set(qn("w:fmt"), fmt)
    if start is None:
        if pg_num.get(qn("w:start")) is not None:
            del pg_num.attrib[qn("w:start")]
    else:
        pg_num.set(qn("w:start"), str(start))


def set_section_layout(
    section,
    landscape: bool = False,
    margins: tuple[float, float, float, float] = (4.0, 3.0, 4.0, 3.0),
) -> None:
    if landscape:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width = Cm(29.7)
        section.page_height = Cm(21.0)
    else:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
    top, bottom, left, right = margins
    section.top_margin = Cm(top)
    section.bottom_margin = Cm(bottom)
    section.left_margin = Cm(left)
    section.right_margin = Cm(right)
    section.header_distance = Cm(1.0)
    section.footer_distance = Cm(0.8)
    # Hanya sampul yang memakai footer halaman pertama yang berbeda.
    section.different_first_page_header_footer = False


def new_landscape_section(doc: Document, margins=(1.0, 1.0, 1.0, 1.0)):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_layout(sec, True, margins)
    set_page_number_format(sec, PAGE_FMT_BODY, None)
    sec.footer.is_linked_to_previous = True
    mark_page_start()
    return sec


def new_portrait_section(doc: Document):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_layout(sec, False, (4.0, 3.0, 4.0, 3.0))
    set_page_number_format(sec, PAGE_FMT_BODY, None)
    sec.footer.is_linked_to_previous = True
    mark_page_start()
    return sec


def _add_run(
    paragraph,
    text: str,
    size: float,
    bold: bool = False,
    italic: bool = False,
    code: bool = False,
) -> None:
    if not text:
        return
    run = paragraph.add_run(text)
    if code:
        set_run_font(run, "Consolas", max(7.5, size - 1.0))
        run.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
    else:
        set_run_font(run, "Times New Roman", size)
    if bold:
        run.bold = True
    if italic:
        run.italic = True


def _add_inline_nested(
    paragraph,
    text: str,
    size: float,
    bold: bool = False,
    italic: bool = False,
) -> None:
    """Format di dalam **tebal**: kode dan _miring_ tetap diproses."""
    pattern = re.compile(r"(`[^`\n]+`|(?<!\w)_(.+?)_(?!\w))")
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            _add_run(paragraph, text[pos : m.start()], size, bold, italic)
        token = m.group(0)
        if token.startswith("`"):
            _add_run(paragraph, token[1:-1], size, bold, italic, code=True)
        else:
            _add_run(paragraph, token[1:-1], size, bold, True)
        pos = m.end()
    if pos < len(text):
        _add_run(paragraph, text[pos:], size, bold, italic)


def add_inline_runs(paragraph, text: str, size: float = 12.0) -> None:
    """Ubah **tebal**, _miring_, dan `kode` menjadi run Word."""
    pattern = re.compile(
        r"(`[^`\n]+`|\*\*[^*\n]+\*\*|(?<!\w)_(.+?)_(?!\w)|(?<![\w*])\*[^*\n]+\*(?![\w*]))"
    )
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            _add_run(paragraph, text[pos : m.start()], size)
        token = m.group(0)
        if token.startswith("`") and token.endswith("`"):
            _add_run(paragraph, token[1:-1], size, code=True)
        elif token.startswith("**") and token.endswith("**"):
            _add_inline_nested(paragraph, token[2:-2], size, bold=True)
        elif token.startswith("_") and token.endswith("_"):
            _add_inline_nested(paragraph, token[1:-1], size, italic=True)
        else:
            _add_inline_nested(paragraph, token[1:-1], size, italic=True)
        pos = m.end()
    if pos < len(text):
        _add_run(paragraph, text[pos:], size)


def add_body_paragraph(doc: Document, text: str, style: str = "Normal") -> None:
    p = doc.add_paragraph(style=style)
    add_inline_runs(p, text, 12.0)
    mark_content()


def add_list(doc: Document, ordered: bool, items: list[str]) -> None:
    for idx, item in enumerate(items, start=1):
        p = doc.add_paragraph(style="List Para")
        prefix = f"{idx}. " if ordered else "• "
        run = p.add_run(prefix)
        set_run_font(run, "Times New Roman", 12)
        add_inline_runs(p, item, 12.0)
    mark_content()


# ---------------------------------------------------------------------------
# 5. Tabel
# ---------------------------------------------------------------------------
def set_cell_shading(cell, hex_color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tc_pr.insert_element_before(
        shd,
        "w:noWrap",
        "w:tcMar",
        "w:textDirection",
        "w:tcFitText",
        "w:vAlign",
        "w:hideMark",
        "w:headers",
        "w:cellIns",
        "w:cellDel",
        "w:cellMerge",
        "w:tcPrChange",
    )


def set_cell_margins(table, top: int = 30, left: int = 70, bottom: int = 30, right: int = 70) -> None:
    tbl_pr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tbl_pr.insert_element_before(
        mar,
        "w:tblLook",
        "w:tblCaption",
        "w:tblDescription",
        "w:tblPrChange",
    )


def set_table_borders(table, color: str = "A6A6A6", size: int = 4) -> None:
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(size))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.insert_element_before(
        borders,
        "w:shd",
        "w:tblLayout",
        "w:tblCellMar",
        "w:tblLook",
        "w:tblCaption",
        "w:tblDescription",
        "w:tblPrChange",
    )


def set_repeat_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.insert_element_before(
        header,
        "w:tblCellSpacing",
        "w:jc",
        "w:hidden",
        "w:ins",
        "w:del",
        "w:trPrChange",
    )


def prevent_row_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    tr_pr.insert_element_before(
        cant,
        "w:trHeight",
        "w:tblHeader",
        "w:tblCellSpacing",
        "w:jc",
        "w:hidden",
        "w:ins",
        "w:del",
        "w:trPrChange",
    )


def add_caption(
    doc: Document,
    label: str,
    num: str,
    title: str,
    bookmark: str,
    source: str = "",
    keep_with_next: bool = True,
) -> None:
    p = doc.add_paragraph(style="Caption")
    p.paragraph_format.keep_with_next = keep_with_next
    run = p.add_run(f"{label} {num} ")
    set_run_font(run, "Times New Roman", 10.5)
    run.bold = True
    add_inline_runs(p, title, 10.5)
    # Bookmark harus melingkupi teks caption, jadi pasang setelah run dibuat.
    add_bookmark(p, bookmark)
    mark_content()

    if source:
        p2 = doc.add_paragraph(style="Source Note")
        add_inline_runs(p2, source, 9.0)
        mark_content()


def add_table(doc: Document, table_data: dict, meta: dict) -> None:
    headers = [clean_text(h) for h in table_data["header"]]
    rows = [[clean_text(c) for c in row] for row in table_data["rows"]]
    ncol = len(headers)
    nrow = len(rows) + 1

    if meta.get("landscape"):
        new_landscape_section(doc, margins=(2.0, 2.0, 2.0, 2.0))

    add_caption(
        doc,
        "Tabel",
        meta["num"],
        meta["title"],
        meta["bookmark"],
        source="",
        keep_with_next=True,
    )

    table = doc.add_table(rows=nrow, cols=ncol)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    set_cell_margins(table)

    widths = meta["widths"]
    total_width = sum(widths)
    table.width = Cm(total_width)

    for col_idx, width in enumerate(widths):
        table.columns[col_idx].width = Cm(width)

    font_size = float(meta["font"])
    for r_idx, row_values in enumerate([headers] + rows):
        row = table.rows[r_idx]
        prevent_row_split(row)
        if r_idx == 0:
            set_repeat_header(row)
        for c_idx, value in enumerate(row_values):
            cell = row.cells[c_idx]
            cell.width = Cm(widths[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if r_idx == 0:
                set_cell_shading(cell, "D9E2F3")
            p = cell.paragraphs[0]
            align = table_data["alignments"][c_idx] if c_idx < len(table_data["alignments"]) else "left"
            if r_idx == 0:
                align = "center"
            p.alignment = {
                "left": WD_ALIGN_PARAGRAPH.LEFT,
                "center": WD_ALIGN_PARAGRAPH.CENTER,
                "right": WD_ALIGN_PARAGRAPH.RIGHT,
            }[align]
            set_paragraph_spacing(p, 0, 0, 1.0)
            p.paragraph_format.left_indent = Cm(0)
            p.paragraph_format.first_line_indent = Cm(0)
            add_inline_runs(p, value, font_size)
            if r_idx == 0:
                for run in p.runs:
                    run.bold = True

    # Sumber tabel diletakkan di bawah tabel, bukan di caption.
    p = doc.add_paragraph(style="Source Note")
    add_inline_runs(p, meta["source"], 9.0)
    mark_content()

    if meta.get("landscape"):
        new_portrait_section(doc)


# ---------------------------------------------------------------------------
# 6. Gambar
# ---------------------------------------------------------------------------
def fit_image(path: Path, max_w_cm: float, max_h_cm: float) -> tuple[int, int]:
    img = DocxImage.from_file(str(path))
    aspect = img.width / img.height
    max_w = Cm(max_w_cm)
    max_h = Cm(max_h_cm)
    if aspect >= max_w / max_h:
        width = max_w
        height = int(width / aspect)
    else:
        height = max_h
        width = int(height * aspect)
    return width, height


def add_figure_content(doc: Document, fig: dict) -> None:
    if not fig["file"].exists():
        raise FileNotFoundError(f"Gambar tidak ditemukan: {fig['file']}")

    if fig["mode"] == "landscape":
        max_w, max_h = 27.0, 17.5
    else:
        max_w, max_h = 14.0, 20.0

    width, height = fit_image(fig["file"], max_w, max_h)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_paragraph_spacing(p, 0, 4, 1.0)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(fig["file"]), width=width, height=height)
    mark_content()

    add_caption(
        doc,
        "Gambar",
        fig["num"],
        fig["title"],
        fig["bookmark"],
        source=fig["source"],
        keep_with_next=False,
    )


def render_figures(doc: Document, figures: list[dict]) -> None:
    """Kelompokkan gambar landscape/portrait agar tidak ada halaman kosong."""
    i = 0
    while i < len(figures):
        fig = figures[i]
        if fig["mode"] == "landscape":
            new_landscape_section(doc, margins=(1.0, 1.0, 1.0, 1.0))
            while i < len(figures) and figures[i]["mode"] == "landscape":
                add_figure_content(doc, figures[i])
                i += 1
                if i < len(figures) and figures[i]["mode"] == "landscape":
                    doc.add_page_break()
                    mark_page_start()
            new_portrait_section(doc)
        else:
            ensure_new_page(doc)
            while i < len(figures) and figures[i]["mode"] == "portrait":
                add_figure_content(doc, figures[i])
                i += 1
                if i < len(figures) and figures[i]["mode"] == "portrait":
                    ensure_new_page(doc)


def flush_figures(doc: Document, section_key: str | None) -> None:
    if not section_key:
        return
    nums = FIGURES_BY_SECTION.get(section_key, [])
    if not nums:
        return
    render_figures(doc, [FIG_BY_NUM[n] for n in nums])


# ---------------------------------------------------------------------------
# 7. Front matter dan isi
# ---------------------------------------------------------------------------
def add_cover(doc: Document) -> None:
    def line(text: str, size: float = 12, bold: bool = False, before: float = 0, after: float = 0):
        p = doc.add_paragraph(style="Cover")
        set_paragraph_spacing(p, before, after, 1.0)
        run = p.add_run(text)
        set_run_font(run, "Times New Roman", size)
        run.bold = bold
        return p

    line("LAPORAN TUGAS AKHIR", 14, True, 0, 12)
    line(JUDUL, 16, True, 6, 18)
    line("[LOGO INSTITUSI]", 12, False, 6, 18)
    line("Disusun oleh:", 12, False, 0, 4)
    line(NAMA, 12, True, 0, 0)
    line(f"NIM {NIM}", 12, False, 0, 18)
    line("PROGRAM STUDI [NAMA PROGRAM STUDI]", 12, True, 0, 0)
    line("JURUSAN [NAMA JURUSAN]", 12, True, 0, 0)
    line("POLITEKNIK ELEKTRONIKA NEGERI SURABAYA", 12, True, 0, 18)
    line("SURABAYA", 12, True, 0, 0)
    line("2026", 12, True, 0, 0)
    mark_content()


def add_front_title(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="Front Title")
    run = p.add_run(text)
    set_run_font(run, "Times New Roman", 14)
    run.bold = True
    mark_content()


def add_abstract(doc: Document) -> None:
    add_front_title(doc, "ABSTRAK")

    paragraphs = [
        "Penelitian ini mengukur blindspot first-mile/last-mile halte angkutan umum "
        "terhadap permukiman dan kampus di 13 kelurahan Kecamatan Sukolilo dan "
        "Mulyorejo, Surabaya Timur. Data halte, kampus, permukiman, batas kelurahan, "
        "dan jaringan jalan kaki diambil dari OpenStreetMap, sedangkan permukiman "
        "dilengkapi dengan digitasi manual. Analisis membandingkan buffer garis lurus "
        "dengan network service area pada ambang 400 m dan 800 m menggunakan "
        "EPSG:32749.",
        "Hasil menunjukkan bahwa pada ambang 800 m, 83,7% permukiman terlayani menurut "
        "garis lurus, tetapi hanya 57,1% menurut jalan kaki. Blindspot jalan kaki "
        "seluas 884,58 ha (42,9%), sedangkan blindspot garis lurus 336,38 ha (16,3%). "
        "Pada ambang 400 m, permukiman terlayani 54,2% menurut garis lurus dan 26,6% "
        "menurut jalan kaki; blindspot-nya 943,96 ha (45,8%) dan 1.513,51 ha (73,4%). "
        "Dari 32 kampus, 21 terlayani dalam 400 m, 6 terlayani pada 400-800 m, dan 5 "
        "berada di luar 800 m. Kelurahan dengan persentase permukiman terlayani jalan "
        "kaki 800 m terendah adalah Kalisari (16,0%), Medokan Semampir (30,1%), "
        "Kejawen Putih Tambak (43,6%), dan Keputih (44,7%).",
        "Hasil disajikan dalam geodatabase PostGIS dan peta web Leaflet. Penelitian "
        "menyimpulkan bahwa buffer garis lurus cenderung terlalu optimistis dan "
        "analisis berbasis jaringan jalan diperlukan untuk menilai akses halte.",
    ]
    for text in paragraphs:
        p = doc.add_paragraph(style="Abstract")
        add_inline_runs(p, text, 12.0)
        mark_content()

    p = doc.add_paragraph(style="Abstract")
    run = p.add_run("Kata kunci: ")
    set_run_font(run, "Times New Roman", 12)
    run.bold = True
    add_inline_runs(
        p,
        "blindspot halte, first-mile/last-mile, buffer, network service area, PostGIS, peta web",
        12.0,
    )
    mark_content()


def add_preface(doc: Document) -> None:
    add_front_title(doc, "KATA PENGANTAR")

    paragraphs = [
        "Puji syukur penulis panjatkan kepada Tuhan Yang Maha Esa karena atas rahmat-Nya "
        "laporan Tugas Akhir yang berjudul “Analisis Blindspot Halte Angkutan Umum "
        "terhadap Permukiman dan Kampus di Surabaya Timur” dapat diselesaikan. Laporan "
        "ini disusun untuk memenuhi tugas mata kuliah Sistem Informasi Geografis.",
        "Penulis mengucapkan terima kasih kepada pihak-pihak yang telah membantu "
        "penyusunan laporan ini, khususnya:",
    ]
    for text in paragraphs:
        p = doc.add_paragraph(style="Normal")
        add_inline_runs(p, text, 12.0)
        mark_content()

    add_list(
        doc,
        True,
        [
            "[Nama dosen pengampu] selaku dosen pengampu mata kuliah Sistem Informasi Geografis;",
            "[Nama pihak yang membantu] yang telah memberikan masukan dan data pendukung;",
            "rekan-rekan yang membantu proses digitasi dan pemeriksaan data.",
        ],
    )

    p = doc.add_paragraph(style="Normal")
    add_inline_runs(
        p,
        "Penulis menyadari bahwa laporan ini masih memiliki keterbatasan. Kritik dan "
        "saran yang membangun sangat diharapkan untuk perbaikan pada penulisan "
        "selanjutnya.",
        12.0,
    )
    mark_content()

    for text in ("Surabaya, 14 Desember 2026", "Penulis,", "", ""):
        p = doc.add_paragraph(style="Signature")
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        set_paragraph_spacing(p, 0, 0, 1.0)
        if text:
            run = p.add_run(text)
            set_run_font(run, "Times New Roman", 12)
        mark_content()

    for text, bold in ((NAMA, True), (f"NIM {NIM}", False)):
        p = doc.add_paragraph(style="Signature")
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        set_paragraph_spacing(p, 0, 0, 1.0)
        run = p.add_run(text)
        set_run_font(run, "Times New Roman", 12)
        run.bold = bold
        mark_content()


def add_two_column_list(doc: Document, entries: list[tuple[str, str]]) -> None:
    """Daftar Tabel/Gambar: kolom judul + nomor halaman (field PAGEREF)."""
    table = doc.add_table(rows=len(entries), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.width = Cm(14.0)

    # Hilangkan garis tabel.
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tbl_pr.insert_element_before(
        borders,
        "w:shd",
        "w:tblLayout",
        "w:tblCellMar",
        "w:tblLook",
        "w:tblCaption",
        "w:tblDescription",
        "w:tblPrChange",
    )
    set_cell_margins(table, 10, 0, 10, 0)

    for r_idx, (label, bookmark) in enumerate(entries):
        row = table.rows[r_idx]
        prevent_row_split(row)
        left, right = row.cells
        left.width = Cm(13.0)
        right.width = Cm(1.0)
        left.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        right.vertical_alignment = WD_ALIGN_VERTICAL.TOP

        p_left = left.paragraphs[0]
        p_left.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_paragraph_spacing(p_left, 0, 3, 1.0)
        p_left.paragraph_format.left_indent = Cm(0)
        p_left.paragraph_format.first_line_indent = Cm(0)
        add_inline_runs(p_left, label, 11.0)

        p_right = right.paragraphs[0]
        p_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        set_paragraph_spacing(p_right, 0, 3, 1.0)
        p_right.paragraph_format.left_indent = Cm(0)
        p_right.paragraph_format.first_line_indent = Cm(0)
        add_field(p_right, f" PAGEREF {bookmark} \\h ", "1")
    mark_content()


def add_toc(doc: Document) -> None:
    add_front_title(doc, "DAFTAR ISI")
    p = doc.add_paragraph(style="TOC Entry")
    set_paragraph_spacing(p, 0, 0, 1.0)
    add_field(p, ' TOC \\o "1-3" \\h \\z \\u ', "Daftar isi akan diperbarui oleh Microsoft Word.")
    mark_content()


def add_list_of_tables(doc: Document) -> None:
    add_front_title(doc, "DAFTAR TABEL")
    entries = [
        (f"Tabel {t['num']} {t['title']}", t["bookmark"]) for t in TABLE_LIST
    ]
    add_two_column_list(doc, entries)


def add_list_of_figures(doc: Document) -> None:
    add_front_title(doc, "DAFTAR GAMBAR")
    entries = [
        (f"Gambar {f['num']} {f['title']}", f["bookmark"]) for f in FIG_LIST
    ]
    add_two_column_list(doc, entries)


def add_appendix(doc: Document) -> None:
    ensure_new_page(doc)
    p = doc.add_heading("LAMPIRAN", level=1)
    mark_content()

    # Lampiran 1: peta utama.
    p = doc.add_heading("Lampiran 1. Peta Utama Hasil Analisis", level=2)
    mark_content()
    p = doc.add_paragraph(style="Normal")
    add_inline_runs(
        p,
        "Peta utama menggabungkan layer halte, buffer 400 m dan 800 m, blindspot, "
        "serta status kampus dalam satu layout A4 landscape. Peta ini merupakan "
        "ringkasan visual dari hasil analisis pada Bab IV.",
        12.0,
    )
    mark_content()
    render_figures(doc, [FIG_BY_NUM["L.1"]])

    # Lampiran 2: keterangan sumber angka.
    p = doc.add_heading("Lampiran 2. Keterangan Sumber Angka dan Berkas", level=2)
    mark_content()
    p = doc.add_paragraph(style="Normal")
    add_inline_runs(
        p,
        "Angka pada Bab IV berasal dari berkas berikut. Kode sumber internal tidak "
        "ditampilkan di badan laporan, tetapi nama berkas tetap dicantumkan agar "
        "hasil dapat ditelusuri dan dijalankan ulang.",
        12.0,
    )
    mark_content()

    meta = TABLE_L_1
    add_caption(
        doc,
        "Tabel",
        meta["num"],
        meta["title"],
        meta["bookmark"],
        source="",
        keep_with_next=True,
    )

    source_rows = [
        ("04_Hasil_Analisis/Analisis_Lainnya/stat_ringkasan.csv", "Ringkasan luas buffer, service area, dan blindspot."),
        ("04_Hasil_Analisis/Analisis_Lainnya/stat_kelurahan.csv", "Statistik luas dan persentase terlayani per kelurahan."),
        ("04_Hasil_Analisis/dokumentasi_analisis.md", "Catatan metode, angka, dan hasil analisis."),
        ("01_Data/Metadata/laporan_kualitas_data.md", "Pemeriksaan kualitas dan kelengkapan data."),
        ("02_Geodatabase/dokumentasi_database.md", "Skema, attribute join, spatial join, dan query PostGIS."),
        ("05_WebGIS/README.md", "Dokumentasi peta web dan layer yang ditampilkan."),
        ("05_WebGIS/source_code/data/ringkasan.json", "Angka ringkasan untuk panel peta web."),
        ("01_Data/Raw_Data/penduduk_kelurahan.csv", "Data penduduk dan luas wilayah (BPS Kota Surabaya, 2026)."),
    ]
    table = doc.add_table(rows=len(source_rows) + 1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    set_cell_margins(table)
    table.width = Cm(14.0)
    table.columns[0].width = Cm(6.5)
    table.columns[1].width = Cm(7.5)

    headers = ["Berkas", "Isi/Kegunaan"]
    for c_idx, text in enumerate(headers):
        cell = table.rows[0].cells[c_idx]
        cell.width = Cm(meta["widths"][c_idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "D9E2F3")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_paragraph_spacing(p, 0, 0, 1.0)
        run = p.add_run(text)
        set_run_font(run, "Times New Roman", 8.5)
        run.bold = True
    set_repeat_header(table.rows[0])
    prevent_row_split(table.rows[0])

    for r_idx, (berkas, keterangan) in enumerate(source_rows, start=1):
        row = table.rows[r_idx]
        prevent_row_split(row)
        for c_idx, text in enumerate((berkas, keterangan)):
            cell = row.cells[c_idx]
            cell.width = Cm(meta["widths"][c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            set_paragraph_spacing(p, 0, 0, 1.0)
            p.paragraph_format.left_indent = Cm(0)
            p.paragraph_format.first_line_indent = Cm(0)
            add_inline_runs(p, text, 8.5)
    mark_content()

    p = doc.add_paragraph(style="Source Note")
    add_inline_runs(p, meta["source"], 9.0)
    mark_content()

    p = doc.add_paragraph(style="Normal")
    add_inline_runs(
        p,
        "Catatan konsistensi: laporan_kualitas_data.md mencantumkan 17,989 km² sebagai "
        "jumlah luas poligon mentah yang masih saling tumpang tindih. Luas permukiman "
        "gabungan (dissolve) yang dipakai analisis adalah 1.518,94 ha (15,19 km²). "
        "Selisih sekitar 280 ha berasal dari tumpang tindih poligon OpenStreetMap; "
        "angka 1.518,94 ha yang dipakai di seluruh perhitungan.",
        12.0,
    )
    mark_content()

    # Lampiran 3: daftar berkas pendukung.
    p = doc.add_heading("Lampiran 3. Daftar Berkas Pendukung", level=2)
    mark_content()
    add_list(
        doc,
        False,
        [
            "`02_Geodatabase/dokumentasi_database.md` dan `sig_uas_dump.sql`",
            "`04_Hasil_Analisis/dokumentasi_analisis.md`",
            "`01_Data/Metadata/metadata_*.md` dan `laporan_kualitas_data.md`",
            "`05_WebGIS/README.md`",
            "`07_Project_QGIS/QGIS_Project.qgz`",
            "`03_Layout_Peta/Layout_Hasil_Analisis/` (peta PDF dan PNG 300 DPI)",
        ],
    )

    p = doc.add_paragraph(style="Source Note")
    add_inline_runs(
        p,
        "Atribusi data: © OpenStreetMap contributors (ODbL); data penduduk dan luas "
        "wilayah: BPS Kota Surabaya (2026).",
        9.5,
    )
    mark_content()


# ---------------------------------------------------------------------------
# 8. Gaya dokumen
# ---------------------------------------------------------------------------
def setup_styles(doc: Document) -> None:
    set_doc_default_font(doc)
    styles = doc.styles

    normal = styles["Normal"]
    set_style_size(normal, 12)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.first_line_indent = Cm(1.25)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.55

    h1 = styles["Heading 1"]
    set_style_size(h1, 14)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor(0, 0, 0)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.first_line_indent = Cm(0)
    h1.paragraph_format.space_before = Pt(0)
    h1.paragraph_format.space_after = Pt(18)
    h1.paragraph_format.line_spacing = 1.5
    h1.paragraph_format.keep_with_next = True

    h2 = styles["Heading 2"]
    set_style_size(h2, 12)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor(0, 0, 0)
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.paragraph_format.first_line_indent = Cm(0)
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.line_spacing = 1.5
    h2.paragraph_format.keep_with_next = True

    h3 = styles["Heading 3"]
    set_style_size(h3, 12)
    h3.font.bold = True
    h3.font.color.rgb = RGBColor(0, 0, 0)
    h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h3.paragraph_format.first_line_indent = Cm(0)
    h3.paragraph_format.space_before = Pt(10)
    h3.paragraph_format.space_after = Pt(4)
    h3.paragraph_format.line_spacing = 1.5
    h3.paragraph_format.keep_with_next = True

    h4 = styles["Heading 4"]
    set_style_size(h4, 12)
    h4.font.bold = True
    h4.font.italic = False
    h4.font.color.rgb = RGBColor(0, 0, 0)
    h4.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h4.paragraph_format.first_line_indent = Cm(0)
    h4.paragraph_format.space_before = Pt(8)
    h4.paragraph_format.space_after = Pt(4)
    h4.paragraph_format.line_spacing = 1.5
    h4.paragraph_format.keep_with_next = True

    def new_style(name: str, base: str = "Normal") -> object:
        # Beberapa nama (mis. Caption) sudah ada di template bawaan python-docx.
        if name in styles:
            st = styles[name]
        else:
            st = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = styles[base]
        return st

    cover = new_style("Cover")
    set_style_size(cover, 12)
    cover.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cover.paragraph_format.first_line_indent = Cm(0)
    cover.paragraph_format.line_spacing = 1.0

    front = new_style("Front Title")
    set_style_size(front, 14)
    front.font.bold = True
    front.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    front.paragraph_format.first_line_indent = Cm(0)
    front.paragraph_format.space_before = Pt(0)
    front.paragraph_format.space_after = Pt(18)
    front.paragraph_format.line_spacing = 1.0
    front.paragraph_format.keep_with_next = True

    abstract = new_style("Abstract")
    set_style_size(abstract, 12)
    abstract.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    abstract.paragraph_format.first_line_indent = Cm(1.25)
    abstract.paragraph_format.space_before = Pt(0)
    abstract.paragraph_format.space_after = Pt(6)
    abstract.paragraph_format.line_spacing = 1.15

    caption = new_style("Caption")
    set_style_size(caption, 10.5)
    caption.font.bold = False
    caption.font.italic = False
    caption.font.color.rgb = RGBColor(0, 0, 0)
    caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.first_line_indent = Cm(0)
    caption.paragraph_format.space_before = Pt(6)
    caption.paragraph_format.space_after = Pt(4)
    caption.paragraph_format.line_spacing = 1.0

    source = new_style("Source Note")
    set_style_size(source, 9)
    source.font.italic = True
    source.font.color.rgb = RGBColor(0x40, 0x40, 0x40)
    source.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    source.paragraph_format.first_line_indent = Cm(0)
    source.paragraph_format.space_before = Pt(2)
    source.paragraph_format.space_after = Pt(10)
    source.paragraph_format.line_spacing = 1.0

    listp = new_style("List Para")
    set_style_size(listp, 12)
    listp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    listp.paragraph_format.left_indent = Cm(0.75)
    listp.paragraph_format.first_line_indent = Cm(-0.5)
    listp.paragraph_format.space_before = Pt(0)
    listp.paragraph_format.space_after = Pt(2)
    listp.paragraph_format.line_spacing = 1.5

    ref = new_style("Reference")
    set_style_size(ref, 12)
    ref.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    ref.paragraph_format.left_indent = Cm(1.25)
    ref.paragraph_format.first_line_indent = Cm(-1.25)
    ref.paragraph_format.space_before = Pt(0)
    ref.paragraph_format.space_after = Pt(6)
    ref.paragraph_format.line_spacing = 1.0

    sig = new_style("Signature")
    set_style_size(sig, 12)
    sig.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    sig.paragraph_format.first_line_indent = Cm(0)
    sig.paragraph_format.space_before = Pt(0)
    sig.paragraph_format.space_after = Pt(0)
    sig.paragraph_format.line_spacing = 1.0

    toc = new_style("TOC Entry")
    set_style_size(toc, 12)
    toc.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    toc.paragraph_format.first_line_indent = Cm(0)
    toc.paragraph_format.space_before = Pt(0)
    toc.paragraph_format.space_after = Pt(0)
    toc.paragraph_format.line_spacing = 1.0

    # Nama font hanya boleh ada di docDefaults, bukan di definisi gaya.
    strip_style_fonts(doc)


# ---------------------------------------------------------------------------
# 9. Bangun dokumen
# ---------------------------------------------------------------------------
def build_docx() -> Path:
    if not SRC_MD.exists():
        raise FileNotFoundError(f"Sumber Markdown tidak ditemukan: {SRC_MD}")

    blocks = parse_markdown(SRC_MD)
    doc = Document()
    setup_styles(doc)
    doc.core_properties.title = JUDUL
    doc.core_properties.author = NAMA
    doc.core_properties.subject = "Laporan Tugas Akhir Sistem Informasi Geografis"
    doc.core_properties.comments = "Dibuat dengan scripts/07_buat_docx.py"

    # Bagian 1: sampul, tanpa nomor halaman.
    cover = doc.sections[0]
    set_section_layout(cover, False, (4.0, 3.0, 4.0, 3.0))
    cover.different_first_page_header_footer = True
    cover.first_page_footer.is_linked_to_previous = False
    add_cover(doc)

    # Bagian 2: front matter, angka Romawi.
    front = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_layout(front, False, (4.0, 3.0, 4.0, 3.0))
    set_page_number_format(front, PAGE_FMT_FRONT, 1)
    add_page_number_footer(front)
    mark_page_start()

    add_abstract(doc)
    doc.add_page_break()
    mark_page_start()
    add_preface(doc)
    doc.add_page_break()
    mark_page_start()
    add_toc(doc)
    doc.add_page_break()
    mark_page_start()
    add_list_of_tables(doc)
    doc.add_page_break()
    mark_page_start()
    add_list_of_figures(doc)

    # Bagian 3: isi utama, angka Arab mulai dari 1.
    main = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_layout(main, False, (4.0, 3.0, 4.0, 3.0))
    set_page_number_format(main, PAGE_FMT_BODY, 1)
    main.footer.is_linked_to_previous = True
    mark_page_start()

    current_section: str | None = None
    in_references = False
    table_idx = 0

    for block in blocks:
        kind = block[0]

        if kind == "heading":
            _, md_level, text = block
            level = {2: 1, 3: 2, 4: 3, 5: 4, 6: 4}.get(md_level, 4)

            # Gambar milik subbab sebelumnya disisipkan sebelum heading baru.
            flush_figures(doc, current_section)

            num_match = re.match(r"^(\d+(?:\.\d+)*)", text)
            current_section = num_match.group(1) if num_match else None

            if level == 1:
                ensure_new_page(doc)

            # Jangan pakai add_heading(teks) langsung: teks masih mengandung
            # penanda _miring_ dan `kode` dari Markdown.
            p = doc.add_paragraph(style=f"Heading {level}")
            add_inline_runs(p, text, 14.0 if level == 1 else 12.0)
            mark_content()

            if text.upper().startswith("DAFTAR PUSTAKA"):
                in_references = True
            continue

        if kind == "paragraph":
            text = block[1]
            if not text:
                continue
            if text.upper().startswith("TABEL "):
                continue
            if text.startswith("Gambar 3.2 versi siap cetak"):
                continue
            if in_references:
                if text.startswith("Atribusi data:"):
                    p = doc.add_paragraph(style="Source Note")
                    add_inline_runs(p, text, 9.5)
                else:
                    p = doc.add_paragraph(style="Reference")
                    add_inline_runs(p, text, 12.0)
                mark_content()
            else:
                add_body_paragraph(doc, text)
            continue

        if kind == "list":
            _, ordered, items = block
            add_list(doc, ordered, items)
            continue

        if kind == "table":
            table_data = block[1]
            if table_idx >= len(TABLE_BODY_META):
                raise RuntimeError(f"Metadata tabel kurang untuk tabel ke-{table_idx + 1}")
            meta = TABLE_BODY_META[table_idx]
            table_idx += 1
            add_table(doc, table_data, meta)
            continue

        # Blok kode (Mermaid) dilewati; diagram alur diganti gambar 3.2.
        if kind == "code":
            continue

    # Sisa gambar (bila ada) tidak perlu, karena semua sudah terpasang.
    add_appendix(doc)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    return OUT_DOCX


# ---------------------------------------------------------------------------
# 10. Update field dan ekspor PDF lewat Microsoft Word
# ---------------------------------------------------------------------------
def update_with_word(docx_path: Path, pdf_path: Path) -> int:
    """Perbarui field Word, simpan DOCX, ekspor PDF, dan kembalikan page count."""
    # Drive C: di komputer ini dapat penuh; arahkan temp Word ke drive proyek.
    temp_dir = ROOT / "cache" / "word_temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    common = f"""
$ErrorActionPreference = 'Stop'
$env:TEMP = '{str(temp_dir)}'
$env:TMP = '{str(temp_dir)}'
$docx = '{str(docx_path)}'
$pdf = '{str(pdf_path)}'
"""

    # Sesi 1: perbarui field lalu simpan DOCX. Jangan ekspor PDF di sesi ini;
    # Word kadang menggantung bila Save() dan SaveAs2(PDF) dilakukan berurutan.
    ps_update = common + """
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($docx, $false, $false)
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
    $doc.Repaginate()
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
    $doc.Save()
    Write-Output ("PAGES=" + $doc.ComputeStatistics(2))
    $doc.Close($false)
} finally {
    if ($null -ne $doc) {
        try { [System.Runtime.InteropServices.Marshal]::ReleaseComObject($doc) | Out-Null } catch {}
    }
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
"""

    # Sesi 2: buka kembali DOCX yang sudah berisi field terbaru, lalu ekspor PDF.
    ps_export = common + """
Start-Sleep -Seconds 1
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($docx, $false, $false)
    $pages = $doc.ComputeStatistics(2)
    if (Test-Path $pdf) { Remove-Item $pdf -Force }
    $doc.SaveAs2($pdf, 17)
    Write-Output ("PAGES=" + $pages)
    $doc.Close($false)
} finally {
    if ($null -ne $doc) {
        try { [System.Runtime.InteropServices.Marshal]::ReleaseComObject($doc) | Out-Null } catch {}
    }
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
"""

    def run_ps(script: str) -> str:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", script],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(result.stdout)
            print(result.stderr)
            raise RuntimeError("Word gagal memperbarui field atau mengekspor PDF.")
        return result.stdout

    out_update = run_ps(ps_update)
    out_export = run_ps(ps_export)
    pages = 0
    for output in (out_update, out_export):
        for line in output.splitlines():
            if line.strip().startswith("PAGES="):
                pages = int(line.strip().split("=", 1)[1])
    return pages


def verify(docx_path: Path, pdf_path: Path) -> None:
    doc = Document(docx_path)
    print("\nVerifikasi DOCX")
    print(f"- Berkas       : {docx_path}")
    print(f"- Ukuran       : {docx_path.stat().st_size / 1024:.0f} KB")
    print(f"- Paragraf     : {len(doc.paragraphs)}")
    print(f"- Tabel         : {len(doc.tables)}")
    print(f"- Gambar inline : {len(doc.inline_shapes)}")
    print(f"- Section       : {len(doc.sections)}")
    print(f"- PDF           : {pdf_path} ({pdf_path.stat().st_size / 1024:.0f} KB)")

    # Cek gambar yang dirujuk benar-benar ada.
    missing = [str(f["file"]) for f in FIGURES if not f["file"].exists()]
    if missing:
        print("- Gambar hilang :")
        for m in missing:
            print(f"  {m}")
    else:
        print("- Semua gambar ditemukan.")


def main() -> int:
    print("[1/3] Membaca Markdown dan membangun DOCX ...")
    docx_path = build_docx()
    print(f"[ok] {docx_path}")

    print("[2/3] Memperbarui field dan mengekspor PDF lewat Word ...")
    pages = update_with_word(docx_path, OUT_PDF)
    print(f"[ok] PDF: {OUT_PDF} ({pages} halaman)")

    print("[3/3] Memeriksa hasil ...")
    verify(docx_path, OUT_PDF)
    return 0


if __name__ == "__main__":
    sys.exit(main())
