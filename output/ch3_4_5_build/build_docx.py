#!/usr/bin/env python3
"""
Trình biên dịch Markdown học thuật sang OpenXML (.docx) chuẩn Khoa CNTT - ĐH Kiến Trúc Hà Nội:
1. Xuất bản 3 tệp Word độc lập cho Chương 3, Chương 4, Chương 5.
2. Khôi phục chuẩn hóa tên tệp NFC cho các tệp .docx bị lệch NFD/NFC trên Linux.
3. Chèn trực tiếp Chương 3, Chương 4 (kèm 15 ảnh nghiệm thu thật) và Chương 5 vào tệp tổng
   'Docs/7.Tài liệu báo cáo/Báo cáo tốt nghiệp kỹ sư .docx' ngay sau Chương 2 và trước Tài liệu tham khảo,
   bật cờ tự động cập nhật Mục lục (w:updateFields).
"""
import os
import re
import shutil
import struct
import subprocess
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / "Docs/7.Tài liệu báo cáo"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_PKG_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
XML_NS = "http://www.w3.org/XML/1998/namespace"

ET.register_namespace("w", W_NS)
ET.register_namespace("wp", WP_NS)
ET.register_namespace("a", A_NS)
ET.register_namespace("pic", PIC_NS)
ET.register_namespace("r", R_NS)


def wtag(name: str) -> str:
    return f"{{{W_NS}}}{name}"


def clean_latex_math(text: str) -> str:
    """Chuyển biểu thức LaTeX inline sang ký hiệu Unicode học thuật sạch, tuyệt đối không để lộ mã nguồn LaTeX."""
    replacements = [
        (r"\rightarrow", "→"),
        (r"\leftarrow", "←"),
        (r"\leftrightarrow", "↔"),
        (r"\times", "×"),
        (r"\le", "≤"),
        (r"\ge", "≥"),
        (r"\neq", "≠"),
        (r"\pm", "±"),
        (r"\in", "∈"),
        (r"\%", "%"),
        (r"\_", "_"),
    ]

    def convert_math_span(match):
        expr = match.group(1).strip()
        expr = re.sub(r"\\text\{([^}]*)\}", r"\1", expr)
        for k, v in replacements:
            expr = expr.replace(k, v)
        expr = expr.replace("{", "").replace("}", "")
        expr = re.sub(r"\s+", " ", expr).strip()
        return expr

    return re.sub(r"\$([^$]+)\$", convert_math_span, text)


def make_rPr(font="Times New Roman", size_half_pt=26, bold=False, italic=False, color=None, fill_bg=None):
    rPr = ET.Element(wtag("rPr"))
    rFonts = ET.SubElement(rPr, wtag("rFonts"))
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        rFonts.set(wtag(attr), font)
    if bold:
        ET.SubElement(rPr, wtag("b"))
        ET.SubElement(rPr, wtag("bCs"))
    if italic:
        ET.SubElement(rPr, wtag("i"))
        ET.SubElement(rPr, wtag("iCs"))
    if color:
        c = ET.SubElement(rPr, wtag("color"))
        c.set(wtag("val"), color)
    sz = ET.SubElement(rPr, wtag("sz"))
    sz.set(wtag("val"), str(size_half_pt))
    szCs = ET.SubElement(rPr, wtag("szCs"))
    szCs.set(wtag("val"), str(size_half_pt))
    if fill_bg:
        shd = ET.SubElement(rPr, wtag("shd"))
        shd.set(wtag("val"), "clear")
        shd.set(wtag("color"), "auto")
        shd.set(wtag("fill"), fill_bg)
    return rPr


# Tokenizer cho inline markdown: hỗ trợ cả `gold.*` nằm bên trong **bold** hoặc *italic*
TOKEN_RE = re.compile(r"(\*\*(?:`[^`]+`|\*(?!\*)|[^*])+\*\*|`[^`]+`|\*(?:`[^`]+`|[^*])+\*)")


def append_inline_runs(p_el, text: str, base_size=26, base_bold=False, base_italic=False, base_color=None):
    text = clean_latex_math(text)
    # Strip markdown links [label](url) -> label
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    pos = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            plain = text[pos : m.start()]
            if plain:
                r = ET.SubElement(p_el, wtag("r"))
                r.append(make_rPr("Times New Roman", base_size, base_bold, base_italic, base_color))
                t = ET.SubElement(r, wtag("t"))
                t.set(f"{{{XML_NS}}}space", "preserve")
                t.text = plain
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            inner = tok[2:-2]
            # Handle nested `code` inside **bold**
            sub_pos = 0
            for cm in re.finditer(r"`([^`]+)`", inner):
                if cm.start() > sub_pos:
                    r = ET.SubElement(p_el, wtag("r"))
                    r.append(make_rPr("Times New Roman", base_size, True, base_italic, base_color))
                    t = ET.SubElement(r, wtag("t"))
                    t.set(f"{{{XML_NS}}}space", "preserve")
                    t.text = inner[sub_pos : cm.start()]
                r = ET.SubElement(p_el, wtag("r"))
                r.append(make_rPr("Courier New", max(20, base_size - 3), True, base_italic, "1B365D", "F2F4F7"))
                t = ET.SubElement(r, wtag("t"))
                t.set(f"{{{XML_NS}}}space", "preserve")
                t.text = cm.group(1)
                sub_pos = cm.end()
            if sub_pos < len(inner):
                r = ET.SubElement(p_el, wtag("r"))
                r.append(make_rPr("Times New Roman", base_size, True, base_italic, base_color))
                t = ET.SubElement(r, wtag("t"))
                t.set(f"{{{XML_NS}}}space", "preserve")
                t.text = inner[sub_pos:]
        elif tok.startswith("`") and tok.endswith("`"):
            inner = tok[1:-1]
            r = ET.SubElement(p_el, wtag("r"))
            r.append(make_rPr("Courier New", max(20, base_size - 3), base_bold, False, "1B365D", "F2F4F7"))
            t = ET.SubElement(r, wtag("t"))
            t.set(f"{{{XML_NS}}}space", "preserve")
            t.text = inner
        elif tok.startswith("*") and tok.endswith("*"):
            inner = tok[1:-1]
            r = ET.SubElement(p_el, wtag("r"))
            r.append(make_rPr("Times New Roman", base_size, base_bold, True, base_color))
            t = ET.SubElement(r, wtag("t"))
            t.set(f"{{{XML_NS}}}space", "preserve")
            t.text = inner
        pos = m.end()
    if pos < len(text):
        tail = text[pos:]
        if tail:
            r = ET.SubElement(p_el, wtag("r"))
            r.append(make_rPr("Times New Roman", base_size, base_bold, base_italic, base_color))
            t = ET.SubElement(r, wtag("t"))
            t.set(f"{{{XML_NS}}}space", "preserve")
            t.text = tail


def make_chapter_title(text: str, page_break: bool = True):
    p = ET.Element(wtag("p"))
    pPr = ET.SubElement(p, wtag("pPr"))
    if page_break:
        ET.SubElement(pPr, wtag("pageBreakBefore"))
    ET.SubElement(pPr, wtag("keepNext"))
    ol = ET.SubElement(pPr, wtag("outlineLvl"))
    ol.set(wtag("val"), "0")
    sp = ET.SubElement(pPr, wtag("spacing"))
    sp.set(wtag("before"), "280")
    sp.set(wtag("after"), "240")
    jc = ET.SubElement(pPr, wtag("jc"))
    jc.set(wtag("val"), "center")

    if ":" in text:
        part1, part2 = text.split(":", 1)
        r1 = ET.SubElement(p, wtag("r"))
        r1.append(make_rPr("Times New Roman", 32, True, False, "1B365D"))
        t1 = ET.SubElement(r1, wtag("t"))
        t1.text = part1.strip() + ":"
        ET.SubElement(r1, wtag("br"))
        r2 = ET.SubElement(p, wtag("r"))
        r2.append(make_rPr("Times New Roman", 32, True, False, "1B365D"))
        t2 = ET.SubElement(r2, wtag("t"))
        t2.text = part2.strip()
    else:
        r = ET.SubElement(p, wtag("r"))
        r.append(make_rPr("Times New Roman", 32, True, False, "1B365D"))
        t = ET.SubElement(r, wtag("t"))
        t.text = text.strip()
    return p


def make_heading(text: str, level: int):
    p = ET.Element(wtag("p"))
    pPr = ET.SubElement(p, wtag("pPr"))
    ET.SubElement(pPr, wtag("keepNext"))
    ol = ET.SubElement(pPr, wtag("outlineLvl"))
    ol.set(wtag("val"), str(min(level, 3)))
    sp = ET.SubElement(pPr, wtag("spacing"))
    if level == 1:
        sp.set(wtag("before"), "280")
        sp.set(wtag("after"), "120")
        append_inline_runs(p, text, base_size=28, base_bold=True, base_color="1B365D")
    else:
        sp.set(wtag("before"), "200")
        sp.set(wtag("after"), "80")
        append_inline_runs(p, text, base_size=26, base_bold=True, base_color="000000")
    return p


def make_body_paragraph(text: str, first_line_dxa=567, left_dxa=0):
    p = ET.Element(wtag("p"))
    pPr = ET.SubElement(p, wtag("pPr"))
    sp = ET.SubElement(pPr, wtag("spacing"))
    sp.set(wtag("before"), "40")
    sp.set(wtag("after"), "80")
    sp.set(wtag("line"), "312")
    sp.set(wtag("lineRule"), "auto")
    ind = ET.SubElement(pPr, wtag("ind"))
    ind.set(wtag("left"), str(left_dxa))
    ind.set(wtag("firstLine"), str(first_line_dxa))
    jc = ET.SubElement(pPr, wtag("jc"))
    jc.set(wtag("val"), "both")
    append_inline_runs(p, text, base_size=26)
    return p


def make_list_paragraph(prefix: str, text: str, indent_level: int = 0):
    p = ET.Element(wtag("p"))
    pPr = ET.SubElement(p, wtag("pPr"))
    sp = ET.SubElement(pPr, wtag("spacing"))
    sp.set(wtag("before"), "30")
    sp.set(wtag("after"), "70")
    sp.set(wtag("line"), "300")
    sp.set(wtag("lineRule"), "auto")
    ind = ET.SubElement(pPr, wtag("ind"))
    left = 420 + indent_level * 320
    ind.set(wtag("left"), str(left))
    ind.set(wtag("hanging"), "260")
    jc = ET.SubElement(pPr, wtag("jc"))
    jc.set(wtag("val"), "both")

    r_pre = ET.SubElement(p, wtag("r"))
    r_pre.append(make_rPr("Times New Roman", 26, True, False, "1B365D"))
    t_pre = ET.SubElement(r_pre, wtag("t"))
    t_pre.set(f"{{{XML_NS}}}space", "preserve")
    t_pre.text = prefix + " "

    append_inline_runs(p, text, base_size=26)
    return p


def make_caption_paragraph(text: str, is_table: bool):
    p = ET.Element(wtag("p"))
    pPr = ET.SubElement(p, wtag("pPr"))
    if is_table:
        ET.SubElement(pPr, wtag("keepNext"))
    sp = ET.SubElement(pPr, wtag("spacing"))
    sp.set(wtag("before"), "200" if is_table else "80")
    sp.set(wtag("after"), "80" if is_table else "200")
    jc = ET.SubElement(pPr, wtag("jc"))
    jc.set(wtag("val"), "left" if is_table else "center")
    append_inline_runs(p, text, base_size=24, base_bold=True, base_italic=True, base_color="1B365D")
    return p


def make_code_block_table(code_lines):
    """Đóng khung khối mã nguồn trong bảng 1 ô nền xám nhạt, viền trái xanh đậm chuyên nghiệp."""
    tbl = ET.Element(wtag("tbl"))
    tblPr = ET.SubElement(tbl, wtag("tblPr"))
    tblW = ET.SubElement(tblPr, wtag("tblW"))
    tblW.set(wtag("type"), "dxa")
    tblW.set(wtag("w"), "9065")
    tblLayout = ET.SubElement(tblPr, wtag("tblLayout"))
    tblLayout.set(wtag("type"), "fixed")

    tblGrid = ET.SubElement(tbl, wtag("tblGrid"))
    gc = ET.SubElement(tblGrid, wtag("gridCol"))
    gc.set(wtag("w"), "9065")

    tr = ET.SubElement(tbl, wtag("tr"))
    trPr = ET.SubElement(tr, wtag("trPr"))
    ET.SubElement(trPr, wtag("cantSplit"))
    tc = ET.SubElement(tr, wtag("tc"))
    tcPr = ET.SubElement(tc, wtag("tcPr"))
    tcW = ET.SubElement(tcPr, wtag("tcW"))
    tcW.set(wtag("type"), "dxa")
    tcW.set(wtag("w"), "9065")
    shd = ET.SubElement(tcPr, wtag("shd"))
    shd.set(wtag("val"), "clear")
    shd.set(wtag("fill"), "F4F6F9")

    tcBorders = ET.SubElement(tcPr, wtag("tcBorders"))
    for edge, sz, col in [("top", "4", "D0D7DE"), ("right", "4", "D0D7DE"), ("bottom", "4", "D0D7DE"), ("left", "18", "1B365D")]:
        b = ET.SubElement(tcBorders, wtag(edge))
        b.set(wtag("val"), "single")
        b.set(wtag("sz"), sz)
        b.set(wtag("space"), "0")
        b.set(wtag("color"), col)

    tcMar = ET.SubElement(tcPr, wtag("tcMar"))
    for edge, val in [("top", "100"), ("bottom", "100"), ("left", "140"), ("right", "120")]:
        m = ET.SubElement(tcMar, wtag(edge))
        m.set(wtag("w"), val)
        m.set(wtag("type"), "dxa")

    for line in code_lines:
        p = ET.SubElement(tc, wtag("p"))
        pPr = ET.SubElement(p, wtag("pPr"))
        sp = ET.SubElement(pPr, wtag("spacing"))
        sp.set(wtag("before"), "0")
        sp.set(wtag("after"), "20")
        sp.set(wtag("line"), "250")
        sp.set(wtag("lineRule"), "auto")
        jc = ET.SubElement(pPr, wtag("jc"))
        jc.set(wtag("val"), "left")
        r = ET.SubElement(p, wtag("r"))
        is_comment = line.lstrip().startswith("#") or line.lstrip().startswith("--")
        r.append(make_rPr("Courier New", 20, False, is_comment, "4A607A" if is_comment else "111827"))
        t = ET.SubElement(r, wtag("t"))
        t.set(f"{{{XML_NS}}}space", "preserve")
        t.text = line if line else " "
    return tbl


def parse_md_table(table_lines):
    rows = []
    aligns = []
    for idx, ln in enumerate(table_lines):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if idx == 1 and all(re.match(r"^:?-{2,}:?$", c) for c in cells):
            for c in cells:
                if c.startswith(":") and c.endswith(":"):
                    aligns.append("center")
                elif c.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            continue
        rows.append(cells)
    ncols = max(len(r) for r in rows)
    while len(aligns) < ncols:
        aligns.append("left")
    norm_rows = [r + [""] * (ncols - len(r)) for r in rows]
    return norm_rows, aligns


def make_word_table(rows, aligns):
    ncols = len(rows[0])
    total_dxa = 9065
    # Tính trọng số độ rộng thông minh theo độ dài nội dung cột
    weights = []
    for j in range(ncols):
        max_len = max(len(re.sub(r"[*`]", "", rows[i][j])) for i in range(len(rows)))
        # Căn bậc 0.65 để cột ngắn không quá hẹp và cột dài không nuốt hết bảng
        w = max(8.0, (max_len + 4) ** 0.68)
        weights.append(w)
    sum_w = sum(weights)
    col_widths = [max(750, int(round(total_dxa * w / sum_w))) for w in weights]
    diff = total_dxa - sum(col_widths)
    biggest = max(range(ncols), key=lambda k: col_widths[k])
    col_widths[biggest] += diff

    tbl = ET.Element(wtag("tbl"))
    tblPr = ET.SubElement(tbl, wtag("tblPr"))
    tblW = ET.SubElement(tblPr, wtag("tblW"))
    tblW.set(wtag("type"), "dxa")
    tblW.set(wtag("w"), str(total_dxa))
    tblLayout = ET.SubElement(tblPr, wtag("tblLayout"))
    tblLayout.set(wtag("type"), "fixed")

    tblGrid = ET.SubElement(tbl, wtag("tblGrid"))
    for w in col_widths:
        gc = ET.SubElement(tblGrid, wtag("gridCol"))
        gc.set(wtag("w"), str(w))

    for r_idx, row in enumerate(rows):
        tr = ET.SubElement(tbl, wtag("tr"))
        trPr = ET.SubElement(tr, wtag("trPr"))
        ET.SubElement(trPr, wtag("cantSplit"))
        if r_idx == 0:
            ET.SubElement(trPr, wtag("tblHeader"))

        for c_idx, cell_text in enumerate(row):
            tc = ET.SubElement(tr, wtag("tc"))
            tcPr = ET.SubElement(tc, wtag("tcPr"))
            tcW = ET.SubElement(tcPr, wtag("tcW"))
            tcW.set(wtag("type"), "dxa")
            tcW.set(wtag("w"), str(col_widths[c_idx]))
            vAlign = ET.SubElement(tcPr, wtag("vAlign"))
            vAlign.set(wtag("val"), "center")

            if r_idx == 0:
                shd = ET.SubElement(tcPr, wtag("shd"))
                shd.set(wtag("val"), "clear")
                shd.set(wtag("fill"), "EBF3F9")
            elif r_idx % 2 == 0:
                shd = ET.SubElement(tcPr, wtag("shd"))
                shd.set(wtag("val"), "clear")
                shd.set(wtag("fill"), "FAFBFD")

            tcBorders = ET.SubElement(tcPr, wtag("tcBorders"))
            for edge in ("top", "left", "bottom", "right"):
                b = ET.SubElement(tcBorders, wtag(edge))
                b.set(wtag("val"), "single")
                b.set(wtag("sz"), "4")
                b.set(wtag("space"), "0")
                b.set(wtag("color"), "A0B8D0")

            tcMar = ET.SubElement(tcPr, wtag("tcMar"))
            for edge, val in [("top", "75"), ("bottom", "75"), ("left", "95"), ("right", "95")]:
                m = ET.SubElement(tcMar, wtag(edge))
                m.set(wtag("w"), val)
                m.set(wtag("type"), "dxa")

            p = ET.SubElement(tc, wtag("p"))
            pPr = ET.SubElement(p, wtag("pPr"))
            sp = ET.SubElement(pPr, wtag("spacing"))
            sp.set(wtag("before"), "20")
            sp.set(wtag("after"), "20")
            sp.set(wtag("line"), "255")
            sp.set(wtag("lineRule"), "auto")
            jc = ET.SubElement(pPr, wtag("jc"))
            jc.set(wtag("val"), "center" if r_idx == 0 else aligns[c_idx])

            append_inline_runs(
                p,
                cell_text,
                base_size=22,
                base_bold=(r_idx == 0),
                base_color="1B365D" if r_idx == 0 else "000000",
            )
    return tbl


def read_png_size(png_path: Path):
    data = png_path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a valid PNG: {png_path}")
    w, h = struct.unpack("!II", data[16:24])
    return w, h


def make_image_paragraph(rid: str, pic_id: int, png_path: Path, alt_text: str):
    px_w, px_h = read_png_size(png_path)
    max_cx = 5760000  # ~16.0 cm in EMU (1 inch = 914400 EMU)
    max_cy = 6600000  # ~18.3 cm max height
    cx = max_cx
    cy = int(round(cx * px_h / px_w))
    if cy > max_cy:
        cy = max_cy
        cx = int(round(cy * px_w / px_h))

    p = ET.Element(wtag("p"))
    pPr = ET.SubElement(p, wtag("pPr"))
    ET.SubElement(pPr, wtag("keepNext"))
    sp = ET.SubElement(pPr, wtag("spacing"))
    sp.set(wtag("before"), "160")
    sp.set(wtag("after"), "60")
    jc = ET.SubElement(pPr, wtag("jc"))
    jc.set(wtag("val"), "center")

    r = ET.SubElement(p, wtag("r"))
    drawing = ET.SubElement(r, wtag("drawing"))
    inline = ET.SubElement(drawing, f"{{{WP_NS}}}inline")
    for dist in ("distT", "distB", "distL", "distR"):
        inline.set(dist, "0")
    extent = ET.SubElement(inline, f"{{{WP_NS}}}extent")
    extent.set("cx", str(cx))
    extent.set("cy", str(cy))
    eff = ET.SubElement(inline, f"{{{WP_NS}}}effectExtent")
    for k in ("l", "t", "r", "b"):
        eff.set(k, "0")
    docPr = ET.SubElement(inline, f"{{{WP_NS}}}docPr")
    docPr.set("id", str(pic_id))
    docPr.set("name", f"Picture {pic_id}")
    docPr.set("descr", alt_text)
    cNv = ET.SubElement(inline, f"{{{WP_NS}}}cNvGraphicFramePr")
    locks = ET.SubElement(cNv, f"{{{A_NS}}}graphicFrameLocks")
    locks.set("noChangeAspect", "1")

    graphic = ET.SubElement(inline, f"{{{A_NS}}}graphic")
    gData = ET.SubElement(graphic, f"{{{A_NS}}}graphicData")
    gData.set("uri", PIC_NS)
    pic = ET.SubElement(gData, f"{{{PIC_NS}}}pic")
    nvPicPr = ET.SubElement(pic, f"{{{PIC_NS}}}nvPicPr")
    cNvPr = ET.SubElement(nvPicPr, f"{{{PIC_NS}}}cNvPr")
    cNvPr.set("id", str(pic_id))
    cNvPr.set("name", png_path.name)
    ET.SubElement(nvPicPr, f"{{{PIC_NS}}}cNvPicPr")

    blipFill = ET.SubElement(pic, f"{{{PIC_NS}}}blipFill")
    blip = ET.SubElement(blipFill, f"{{{A_NS}}}blip")
    blip.set(f"{{{R_NS}}}embed", rid)
    stretch = ET.SubElement(blipFill, f"{{{A_NS}}}stretch")
    ET.SubElement(stretch, f"{{{A_NS}}}fillRect")

    spPr = ET.SubElement(pic, f"{{{PIC_NS}}}spPr")
    xfrm = ET.SubElement(spPr, f"{{{A_NS}}}xfrm")
    off = ET.SubElement(xfrm, f"{{{A_NS}}}off")
    off.set("x", "0")
    off.set("y", "0")
    ext = ET.SubElement(xfrm, f"{{{A_NS}}}ext")
    ext.set("cx", str(cx))
    ext.set("cy", str(cy))
    prst = ET.SubElement(spPr, f"{{{A_NS}}}prstGeom")
    prst.set("prst", "rect")
    ET.SubElement(prst, f"{{{A_NS}}}avLst")

    return p


class ImageRegistry:
    def __init__(self, start_rid: int, start_media_idx: int, start_pic_id: int = 5000):
        self.next_rid = start_rid
        self.next_media = start_media_idx
        self.next_pic_id = start_pic_id
        self.added_images = []  # list of (rid, media_rel_path, fs_path)

    def register(self, fs_path: Path):
        rid = f"rId{self.next_rid}"
        self.next_rid += 1
        media_name = f"media/image_gen_{self.next_media}.png"
        self.next_media += 1
        pic_id = self.next_pic_id
        self.next_pic_id += 1
        self.added_images.append((rid, media_name, fs_path))
        return rid, pic_id


def compile_markdown_to_elements(md_path: Path, img_reg: ImageRegistry, page_break_chapter: bool):
    """Chuyển toàn bộ tệp Markdown một chương thành danh sách các phần tử XML w:p và w:tbl."""
    lines = md_path.read_text(encoding="utf-8").splitlines()
    elements = []
    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        stripped = raw.strip()

        # Bỏ dòng trống hoặc thước kẻ ---
        if not stripped or stripped == "---":
            i += 1
            continue

        # Khối mã nguồn ```...```
        if stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing ```
            elements.append(make_code_block_table(code_lines))
            # Khoảng đệm nhỏ sau bảng code
            sp_p = ET.Element(wtag("p"))
            pPr = ET.SubElement(sp_p, wtag("pPr"))
            sp = ET.SubElement(pPr, wtag("spacing"))
            sp.set(wtag("before"), "0")
            sp.set(wtag("after"), "60")
            elements.append(sp_p)
            continue

        # Bảng Markdown | ... |
        if stripped.startswith("|") and stripped.endswith("|"):
            tbl_lines = []
            while i < n and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            rows, aligns = parse_md_table(tbl_lines)
            if rows:
                elements.append(make_word_table(rows, aligns))
                sp_p = ET.Element(wtag("p"))
                pPr = ET.SubElement(sp_p, wtag("pPr"))
                sp = ET.SubElement(pPr, wtag("spacing"))
                sp.set(wtag("before"), "0")
                sp.set(wtag("after"), "80")
                elements.append(sp_p)
            continue

        # Tiêu đề chương # CHƯƠNG ...
        if stripped.startswith("# "):
            elements.append(make_chapter_title(stripped[2:].strip(), page_break=page_break_chapter))
            i += 1
            continue

        # Mục lớn ## ...
        if stripped.startswith("## "):
            elements.append(make_heading(stripped[3:].strip(), level=1))
            i += 1
            continue

        # Tiểu mục ### ...
        if stripped.startswith("### "):
            elements.append(make_heading(stripped[4:].strip(), level=2))
            i += 1
            continue

        # Hình ảnh ![alt](path)
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_m:
            alt, rel_url = img_m.group(1), img_m.group(2)
            img_path = (md_path.parent / rel_url).resolve()
            if not img_path.exists():
                raise FileNotFoundError(f"Missing referenced image: {img_path}")
            rid, pic_id = img_reg.register(img_path)
            elements.append(make_image_paragraph(rid, pic_id, img_path, alt))
            i += 1
            # Kiểm tra dòng chú thích *Hình X.Y: ...* ngay kế tiếp
            if i < n and re.match(r"^\*Hình\s+\d+\.\d+.*\*$", lines[i].strip()):
                cap_txt = lines[i].strip()[1:-1].strip()
                elements.append(make_caption_paragraph(cap_txt, is_table=False))
                i += 1
            else:
                elements.append(make_caption_paragraph(alt, is_table=False))
            continue

        # Chú thích bảng *Bảng X.Y: ...* hoặc chú thích nghiêng *(Lưu ý...)*
        if stripped.startswith("*") and stripped.endswith("*") and not stripped.startswith("**"):
            inner = stripped[1:-1].strip()
            if inner.startswith("Bảng "):
                elements.append(make_caption_paragraph(inner, is_table=True))
            elif inner.startswith("Hình "):
                elements.append(make_caption_paragraph(inner, is_table=False))
            else:
                p = make_body_paragraph("", first_line_dxa=0)
                append_inline_runs(p, stripped, base_size=24, base_italic=True)
                elements.append(p)
            i += 1
            continue

        # Danh sách đánh số 1. ...
        num_m = re.match(r"^(\s*)(\d+\.)\s+(.*)$", raw)
        if num_m:
            indent_lvl = 1 if len(num_m.group(1)) >= 2 else 0
            elements.append(make_list_paragraph(num_m.group(2), num_m.group(3).strip(), indent_lvl))
            i += 1
            continue

        # Danh sách gạch đầu dòng - ...
        bul_m = re.match(r"^(\s*)[-*]\s+(.*)$", raw)
        if bul_m:
            indent_lvl = 1 if len(bul_m.group(1)) >= 2 else 0
            elements.append(make_list_paragraph("•", bul_m.group(2).strip(), indent_lvl))
            i += 1
            continue

        # Đoạn văn xuôi thông thường
        elements.append(make_body_paragraph(stripped))
        i += 1

    return elements


def ensure_png_content_type(ct_bytes: bytes) -> bytes:
    ET.register_namespace("", CT_NS)
    root = ET.fromstring(ct_bytes)
    has_png = any(
        el.tag.endswith("Default") and el.attrib.get("Extension", "").lower() == "png"
        for el in root
    )
    if not has_png:
        d = ET.Element(f"{{{CT_NS}}}Default")
        d.set("Extension", "png")
        d.set("ContentType", "image/png")
        root.insert(0, d)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def enable_update_fields(settings_bytes: bytes) -> bytes:
    root = ET.fromstring(settings_bytes)
    if root.find(wtag("updateFields")) is None:
        uf = ET.SubElement(root, wtag("updateFields"))
        uf.set(wtag("val"), "true")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def build_standalone_chapter_docx(template_docx: Path, md_path: Path, out_docx: Path):
    """Tạo tệp .docx độc lập cho từng chương dựa trên khung style chuẩn của Chương 2."""
    with zipfile.ZipFile(template_docx, "r") as zin:
        doc_root = ET.fromstring(zin.read("word/document.xml"))
        body = doc_root.find(wtag("body"))
        sectPr = body.find(wtag("sectPr"))
        # Xóa toàn bộ nội dung cũ, chỉ giữ sectPr định dạng trang A4 chuẩn
        for child in list(body):
            if child is not sectPr:
                body.remove(child)

        rels_root = ET.fromstring(zin.read("word/_rels/document.xml.rels"))
        # Gỡ các relationship ảnh cũ để tệp chương mới gọn nhẹ tuyệt đối
        for rel in list(rels_root):
            if rel.attrib.get("Type", "").endswith("/image"):
                rels_root.remove(rel)

        existing_rids = [
            int(r.attrib["Id"][3:])
            for r in rels_root
            if r.attrib.get("Id", "").startswith("rId") and r.attrib["Id"][3:].isdigit()
        ]
        start_rid = (max(existing_rids) if existing_rids else 10) + 1
        img_reg = ImageRegistry(start_rid=start_rid, start_media_idx=1, start_pic_id=3000)

        elements = compile_markdown_to_elements(md_path, img_reg, page_break_chapter=False)
        insert_pos = 0
        for el in elements:
            body.insert(insert_pos, el)
            insert_pos += 1

        for rid, media_rel, _ in img_reg.added_images:
            rel_el = ET.SubElement(rels_root, f"{{{REL_PKG_NS}}}Relationship")
            rel_el.set("Id", rid)
            rel_el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
            rel_el.set("Target", media_rel)

        ct_xml = ensure_png_content_type(zin.read("[Content_Types].xml"))
        # Bỏ các Override media cũ không còn dùng trong tệp độc lập
        ct_root = ET.fromstring(ct_xml)
        for ov in list(ct_root):
            if ov.tag.endswith("Override") and ov.attrib.get("PartName", "").startswith("/word/media/"):
                ct_root.remove(ov)
        ct_xml = ET.tostring(ct_root, encoding="utf-8", xml_declaration=True)

        with zipfile.ZipFile(out_docx, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename.startswith("word/media/"):
                    continue
                elif item.filename == "word/document.xml":
                    zout.writestr(item.filename, ET.tostring(doc_root, encoding="utf-8", xml_declaration=True))
                elif item.filename == "word/_rels/document.xml.rels":
                    zout.writestr(item.filename, ET.tostring(rels_root, encoding="utf-8", xml_declaration=True))
                elif item.filename == "[Content_Types].xml":
                    zout.writestr(item.filename, ct_xml)
                else:
                    zout.writestr(item, zin.read(item.filename))

            for _, media_rel, fs_path in img_reg.added_images:
                zout.writestr(f"word/{media_rel}", fs_path.read_bytes())

    print(f"Built standalone DOCX: {out_docx.name} (elements={len(elements)}, images={len(img_reg.added_images)})")


def normalize_nfd_docx_filenames():
    """Đưa 3 tệp .docx bị lệch chuẩn hóa NFD trên Linux về đúng tên NFC mà Git đang theo dõi."""
    for folder in [REPORT_DIR, ROOT / "Docs/Draft"]:
        for p in list(folder.glob("*.docx")):
            if p.name.startswith("~$"):
                continue
            nfc_name = unicodedata.normalize("NFC", p.name)
            if p.name != nfc_name:
                target = p.parent / nfc_name
                p.rename(target)
                print(f"Normalized filename NFD -> NFC: {target}")


def update_master_thesis_docx(master_docx: Path, ch_md_paths):
    """Chèn Chương 3, Chương 4 và Chương 5 vào Báo cáo tốt nghiệp kỹ sư .docx ngay trước TÀI LIỆU THAM KHẢO."""
    raw_master_bytes = subprocess.run(
        ["git", "-C", str(ROOT), "cat-file", "-p", f"HEAD:Docs/7.Tài liệu báo cáo/{master_docx.name}"],
        check=True,
        capture_output=True,
    ).stdout

    tmp_in = master_docx.parent / "_tmp_master_base.docx"
    tmp_in.write_bytes(raw_master_bytes)

    try:
        with zipfile.ZipFile(tmp_in, "r") as zin:
            doc_root = ET.fromstring(zin.read("word/document.xml"))
            body = doc_root.find(wtag("body"))

            # Tìm vị trí TÀI LIỆU THAM KHẢO ở cuối báo cáo
            tltk_idx = None
            for idx, child in enumerate(body):
                txt = "".join(t.text or "" for t in child.findall(f".//{wtag('t')}")).strip()
                if txt == "TÀI LIỆU THAM KHẢO" and idx > 400:
                    tltk_idx = idx
                    break
            if tltk_idx is None:
                raise RuntimeError("Khong tim thay muc TAI LIEU THAM KHAO trong Bao cao tong!")

            # Nếu ngay trước TÀI LIỆU THAM KHẢO là đoạn ngắt trang rỗng [632], chèn trước đoạn ngắt trang đó
            insert_idx = tltk_idx
            prev_txt = "".join(t.text or "" for t in body[tltk_idx - 1].findall(f".//{wtag('t')}")).strip()
            if not prev_txt:
                insert_idx = tltk_idx - 1

            # Cập nhật con số cũ '93 ca kiểm thử' trong phần Bố cục báo cáo ở Lời Mở Đầu thành '178 ca kiểm thử'
            for idx in range(45, 130):
                for t_el in body[idx].findall(f".//{wtag('t')}"):
                    if t_el.text and "93 ca kiểm thử" in t_el.text:
                        t_el.text = t_el.text.replace("93 ca kiểm thử", "176 ca kiểm thử")

            rels_root = ET.fromstring(zin.read("word/_rels/document.xml.rels"))
            existing_rids = [
                int(r.attrib["Id"][3:])
                for r in rels_root
                if r.attrib.get("Id", "").startswith("rId") and r.attrib["Id"][3:].isdigit()
            ]
            start_rid = (max(existing_rids) if existing_rids else 50) + 1
            img_reg = ImageRegistry(start_rid=start_rid, start_media_idx=101, start_pic_id=7000)

            all_new_elements = []
            for md_p in ch_md_paths:
                ch_els = compile_markdown_to_elements(md_p, img_reg, page_break_chapter=True)
                all_new_elements.extend(ch_els)

            for offset, el in enumerate(all_new_elements):
                body.insert(insert_idx + offset, el)

            for rid, media_rel, _ in img_reg.added_images:
                rel_el = ET.SubElement(rels_root, f"{{{REL_PKG_NS}}}Relationship")
                rel_el.set("Id", rid)
                rel_el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
                rel_el.set("Target", media_rel)

            ct_xml = ensure_png_content_type(zin.read("[Content_Types].xml"))
            settings_xml = enable_update_fields(zin.read("word/settings.xml"))

            with zipfile.ZipFile(master_docx, "w", compression=zipfile.ZIP_DEFLATED) as zout:
                for item in zin.infolist():
                    if item.filename == "word/document.xml":
                        zout.writestr(item.filename, ET.tostring(doc_root, encoding="utf-8", xml_declaration=True))
                    elif item.filename == "word/_rels/document.xml.rels":
                        zout.writestr(item.filename, ET.tostring(rels_root, encoding="utf-8", xml_declaration=True))
                    elif item.filename == "[Content_Types].xml":
                        zout.writestr(item.filename, ct_xml)
                    elif item.filename == "word/settings.xml":
                        zout.writestr(item.filename, settings_xml)
                    else:
                        zout.writestr(item, zin.read(item.filename))

                for _, media_rel, fs_path in img_reg.added_images:
                    zout.writestr(f"word/{media_rel}", fs_path.read_bytes())

        print(
            f"Updated Master Thesis DOCX: {master_docx.name} "
            f"(inserted_elements={len(all_new_elements)}, new_images={len(img_reg.added_images)})"
        )
    finally:
        if tmp_in.exists():
            tmp_in.unlink()


if __name__ == "__main__":
    normalize_nfd_docx_filenames()

    ch2_template = REPORT_DIR / "02_Chuong_2_Nghiep_Vu_Va_Thiet_Ke_He_Thong.docx"
    ch3_md = REPORT_DIR / "03_chuong_3_hien_thuc_hoa_he_thong.md"
    ch4_md = REPORT_DIR / "04_chuong_4_kiem_thu_danh_gia_va_truc_quan_hoa.md"
    ch5_md = REPORT_DIR / "05_chuong_5_ket_luan_va_huong_phat_trien.md"

    ch3_docx = REPORT_DIR / "03_Chuong_3_Hien_Thuc_Hoa_He_Thong.docx"
    ch4_docx = REPORT_DIR / "04_Chuong_4_Kiem_Thu_Danh_Gia_Va_Truc_Quan_Hoa.docx"
    ch5_docx = REPORT_DIR / "05_Chuong_5_Ket_Luan_Va_Huong_Phat_Trien.docx"

    build_standalone_chapter_docx(ch2_template, ch3_md, ch3_docx)
    build_standalone_chapter_docx(ch2_template, ch4_md, ch4_docx)
    build_standalone_chapter_docx(ch2_template, ch5_md, ch5_docx)

    master_path = REPORT_DIR / unicodedata.normalize("NFC", "Báo cáo tốt nghiệp kỹ sư .docx")
    update_master_thesis_docx(master_path, [ch3_md, ch4_md, ch5_md])
    print("ALL DOCX BUILDS COMPLETED SUCCESSFULLY.")
