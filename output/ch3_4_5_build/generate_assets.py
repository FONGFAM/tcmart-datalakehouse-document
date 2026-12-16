#!/usr/bin/env python3
"""
Sinh bộ 5 sơ đồ kỹ thuật chuẩn xuất bản cho Chương 3 (SVG + PNG sử dụng FreeType2 + DejaVuSans tiếng Việt)
và sao chép chuẩn hóa tên 15 ảnh chụp nghiệm thu thực tế từ audit_20261209_images sang Hình ảnh/Chuong_4/.
"""
import ctypes
import html
import math
import shutil
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / "Docs/7.Tài liệu báo cáo"
CH3_IMG_DIR = REPORT_DIR / "Hình ảnh/Chuong_3"
CH4_IMG_DIR = REPORT_DIR / "Hình ảnh/Chuong_4"
AUDIT_IMG_DIR = ROOT / "Docs/6. Test/0.common/audit_20261209_images"

CH3_IMG_DIR.mkdir(parents=True, exist_ok=True)
CH4_IMG_DIR.mkdir(parents=True, exist_ok=True)

FONT_REG = b"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = b"/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

NAVY = (27, 54, 93)       # #1B365D
SLATE = (90, 108, 125)    # #5A6C7D
LIGHT_BLUE = (235, 243, 249)  # #EBF3F9
LIGHT_GRAY = (242, 244, 247)  # #F2F4F7
SOFT_GREEN = (234, 247, 238)  # #EAF7EE
SOFT_WARN = (254, 246, 230)   # #FEF6E6
SOFT_RED = (253, 237, 237)    # #FDEDED
WHITE = (255, 255, 255)
TEXT_DARK = (20, 28, 36)

ft = ctypes.CDLL("libfreetype.so.6")
ft.FT_Get_Char_Index.restype = ctypes.c_uint


class FT_GlyphRec(ctypes.Structure):
    _fields_ = [
        ("library", ctypes.c_void_p),
        ("clazz", ctypes.c_void_p),
        ("format", ctypes.c_int),
        ("advance_x", ctypes.c_long),
        ("advance_y", ctypes.c_long),
    ]


class FT_Bitmap(ctypes.Structure):
    _fields_ = [
        ("rows", ctypes.c_uint),
        ("width", ctypes.c_uint),
        ("pitch", ctypes.c_int),
        ("buffer", ctypes.POINTER(ctypes.c_ubyte)),
        ("num_grays", ctypes.c_ushort),
        ("pixel_mode", ctypes.c_ubyte),
        ("palette_mode", ctypes.c_ubyte),
        ("palette", ctypes.c_void_p),
    ]


class FT_BitmapGlyphRec(ctypes.Structure):
    _fields_ = [
        ("root", FT_GlyphRec),
        ("left", ctypes.c_int),
        ("top", ctypes.c_int),
        ("bitmap", FT_Bitmap),
    ]


_FT_LIB = ctypes.c_void_p()
ft.FT_Init_FreeType(ctypes.byref(_FT_LIB))
_FACES = {}


def get_face(bold: bool, px_size: int):
    key = (bold, px_size)
    if key not in _FACES:
        face = ctypes.c_void_p()
        ft.FT_New_Face(_FT_LIB, FONT_BOLD if bold else FONT_REG, 0, ctypes.byref(face))
        ft.FT_Set_Pixel_Sizes(face, 0, px_size)
        _FACES[key] = face
    return _FACES[key]


def hex_color(rgb):
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        row = bytes([255, 255, 255]) * w
        self.buf = bytearray(row * h)
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            '<rect width="100%" height="100%" fill="#ffffff"/>',
        ]

    def _set_px(self, x: int, y: int, rgb, alpha: float = 1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            idx = (y * self.w + x) * 3
            if alpha >= 0.999:
                self.buf[idx] = rgb[0]
                self.buf[idx + 1] = rgb[1]
                self.buf[idx + 2] = rgb[2]
            elif alpha > 0.001:
                inv = 1.0 - alpha
                self.buf[idx] = int(self.buf[idx] * inv + rgb[0] * alpha)
                self.buf[idx + 1] = int(self.buf[idx + 1] * inv + rgb[1] * alpha)
                self.buf[idx + 2] = int(self.buf[idx + 2] * inv + rgb[2] * alpha)

    def fill_rect(self, x: int, y: int, w: int, h: int, fill):
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(self.w, int(x + w))
        y1 = min(self.h, int(y + h))
        if x1 <= x0 or y1 <= y0:
            return
        span = bytes(fill) * (x1 - x0)
        nbytes = len(span)
        for yy in range(y0, y1):
            start = (yy * self.w + x0) * 3
            self.buf[start : start + nbytes] = span

    def stroke_rect(self, x: int, y: int, w: int, h: int, color, thickness: int = 2):
        self.fill_rect(x, y, w, thickness, color)
        self.fill_rect(x, y + h - thickness, w, thickness, color)
        self.fill_rect(x, y, thickness, h, color)
        self.fill_rect(x + w - thickness, y, thickness, h, color)

    def rect(self, x, y, w, h, fill=WHITE, outline=NAVY, thickness=2, rx=6):
        self.fill_rect(x, y, w, h, fill)
        if outline:
            self.stroke_rect(x, y, w, h, outline, thickness)
        self.svg.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{hex_color(fill)}" stroke="{hex_color(outline) if outline else "none"}" stroke-width="{thickness}"/>'
        )

    def draw_seg(self, x0, y0, x1, y1, color=NAVY, thickness=2, dash=False):
        dx = x1 - x0
        dy = y1 - y0
        steps = int(max(abs(dx), abs(dy)))
        if steps == 0:
            return
        r = max(0, thickness // 2)
        for s in range(steps + 1):
            if dash and (s // 9) % 2 == 1:
                continue
            xx = int(round(x0 + dx * s / steps))
            yy = int(round(y0 + dy * s / steps))
            for oy in range(-r, r + 1):
                for ox in range(-r, r + 1):
                    self._set_px(xx + ox, yy + oy, color)

    def fill_triangle(self, p0, p1, p2, color=NAVY):
        minx = max(0, int(min(p0[0], p1[0], p2[0])))
        maxx = min(self.w - 1, int(max(p0[0], p1[0], p2[0])) + 1)
        miny = max(0, int(min(p0[1], p1[1], p2[1])))
        maxy = min(self.h - 1, int(max(p0[1], p1[1], p2[1])) + 1)

        def edge(a, b, c):
            return (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])

        area = edge(p0, p1, p2)
        if abs(area) < 1e-5:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                pt = (xx + 0.5, yy + 0.5)
                w0 = edge(p1, p2, pt)
                w1 = edge(p2, p0, pt)
                w2 = edge(p0, p1, pt)
                if (area > 0 and w0 >= 0 and w1 >= 0 and w2 >= 0) or (
                    area < 0 and w0 <= 0 and w1 <= 0 and w2 <= 0
                ):
                    self._set_px(xx, yy, color)

    def arrow_line(self, pts, color=NAVY, thickness=2, dash=False, arrow=True, label=None):
        for a, b in zip(pts, pts[1:]):
            self.draw_seg(a[0], a[1], b[0], b[1], color, thickness, dash)
        pts_str = " ".join(f"{p[0]},{p[1]}" for p in pts)
        dash_attr = ' stroke-dasharray="8 6"' if dash else ""
        self.svg.append(
            f'<polyline points="{pts_str}" fill="none" stroke="{hex_color(color)}" stroke-width="{thickness}"{dash_attr}/>'
        )
        if arrow and len(pts) >= 2:
            a, b = pts[-2], pts[-1]
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            sz = 11
            p1 = (b[0] - sz * math.cos(ang - 0.45), b[1] - sz * math.sin(ang - 0.45))
            p2 = (b[0] - sz * math.cos(ang + 0.45), b[1] - sz * math.sin(ang + 0.45))
            self.fill_triangle(b, p1, p2, color)
            self.svg.append(
                f'<polygon points="{b[0]},{b[1]} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{hex_color(color)}"/>'
            )
        if label:
            lx, ly, ltxt = label
            self.text_block(lx, ly, ltxt, size=15, bold=True, color=NAVY, max_w=260, align="center")

    def measure_text(self, s: str, size: int, bold: bool) -> float:
        face = get_face(bold, size)
        total = 0.0
        for ch in s:
            ft.FT_Load_Char(face, ord(ch), 4)
            slot = ctypes.c_void_p(ctypes.cast(face, ctypes.POINTER(ctypes.c_void_p))[19])
            g = ctypes.c_void_p()
            ft.FT_Get_Glyph(slot, ctypes.byref(g))
            bg = ctypes.cast(g, ctypes.POINTER(FT_BitmapGlyphRec)).contents
            total += bg.root.advance_x / 65536.0
            ft.FT_Done_Glyph(g)
        return total

    def wrap_lines(self, text: str, max_w: int, size: int, bold: bool):
        lines = []
        for para in text.split("\n"):
            words = para.split(" ")
            cur = ""
            for w in words:
                trial = (cur + " " + w).strip() if cur else w
                if cur and self.measure_text(trial, size, bold) > max_w:
                    lines.append(cur)
                    cur = w
                else:
                    cur = trial
            lines.append(cur)
        return lines

    def draw_text_line(self, x: float, baseline_y: float, s: str, size: int, bold: bool, color):
        face = get_face(bold, size)
        pen_x = x
        for ch in s:
            ft.FT_Load_Char(face, ord(ch), 4)
            slot = ctypes.c_void_p(ctypes.cast(face, ctypes.POINTER(ctypes.c_void_p))[19])
            g = ctypes.c_void_p()
            ft.FT_Get_Glyph(slot, ctypes.byref(g))
            bg = ctypes.cast(g, ctypes.POINTER(FT_BitmapGlyphRec)).contents
            bmp = bg.bitmap
            gx0 = int(round(pen_x)) + bg.left
            gy0 = int(round(baseline_y)) - bg.top
            for r in range(bmp.rows):
                row_off = r * abs(bmp.pitch)
                for c in range(bmp.width):
                    val = bmp.buffer[row_off + c]
                    if val > 0:
                        self._set_px(gx0 + c, gy0 + r, color, val / 255.0)
            pen_x += bg.root.advance_x / 65536.0
            ft.FT_Done_Glyph(g)

    def text_block(self, cx: float, top_y: float, text: str, size=18, bold=False, color=TEXT_DARK, max_w=400, align="center"):
        lines = self.wrap_lines(text, max_w, size, bold)
        line_h = size * 1.34
        for idx, line in enumerate(lines):
            lw = self.measure_text(line, size, bold)
            by = top_y + idx * line_h + size * 0.92
            if align == "center":
                tx = cx - lw / 2.0
                anchor = "middle"
                svg_x = cx
            else:
                tx = cx
                anchor = "start"
                svg_x = cx
            self.draw_text_line(tx, by, line, size, bold, color)
            self.svg.append(
                f'<text x="{svg_x:.1f}" y="{by:.1f}" font-family="DejaVu Sans, Arial, sans-serif" '
                f'font-size="{size}" font-weight="{"bold" if bold else "normal"}" '
                f'text-anchor="{anchor}" fill="{hex_color(color)}">{html.escape(line)}</text>'
            )
        return len(lines) * line_h

    def box(self, x, y, w, h, title, body="", fill=WHITE, outline=NAVY, header_fill=None, size_t=17, size_b=15):
        self.rect(x, y, w, h, fill=fill, outline=outline, thickness=2)
        if header_fill and body:
            t_lines = self.wrap_lines(title, w - 16, size_t, True)
            hh = max(38, int(len(t_lines) * size_t * 1.34 + 14))
            self.rect(x, y, w, hh, fill=header_fill, outline=outline, thickness=2)
            self.text_block(x + w / 2, y + 7, title, size=size_t, bold=True, color=NAVY, max_w=w - 16)
            b_lines = self.wrap_lines(body, w - 22, size_b, False)
            bh = len(b_lines) * size_b * 1.34
            by = y + hh + max(6, (h - hh - bh) / 2)
            self.text_block(x + w / 2, by, body, size=size_b, bold=False, color=TEXT_DARK, max_w=w - 22)
        elif body:
            t_lines = self.wrap_lines(title, w - 20, size_t, True)
            b_lines = self.wrap_lines(body, w - 20, size_b, False)
            th = len(t_lines) * size_t * 1.34
            bh = len(b_lines) * size_b * 1.34
            tot = th + 6 + bh
            sy = y + max(6, (h - tot) / 2)
            self.text_block(x + w / 2, sy, title, size=size_t, bold=True, color=NAVY, max_w=w - 20)
            self.text_block(x + w / 2, sy + th + 6, body, size=size_b, bold=False, color=TEXT_DARK, max_w=w - 20)
        else:
            t_lines = self.wrap_lines(title, w - 20, size_t, True)
            th = len(t_lines) * size_t * 1.34
            sy = y + max(6, (h - th) / 2)
            self.text_block(x + w / 2, sy, title, size=size_t, bold=True, color=NAVY, max_w=w - 20)

    def group(self, x, y, w, h, title, header_fill=LIGHT_BLUE):
        t_lines = self.wrap_lines(title, w - 24, 17, True)
        gh = max(40, int(len(t_lines) * 17 * 1.34 + 14))
        self.rect(x, y, w, h, fill=WHITE, outline=SLATE, thickness=2)
        self.rect(x, y, w, gh, fill=header_fill, outline=SLATE, thickness=2)
        self.text_block(x + w / 2, y + 8, title, size=17, bold=True, color=NAVY, max_w=w - 24)

    def save(self, stem_path: Path):
        # Save SVG
        svg_path = stem_path.with_suffix(".svg")
        svg_path.write_text("\n".join(self.svg + ["</svg>"]), encoding="utf-8")
        # Save PNG (24-bit RGB)
        png_path = stem_path.with_suffix(".png")
        raw_rows = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw_rows.append(0)  # filter type 0
            raw_rows.extend(self.buf[y * stride : (y + 1) * stride])

        def chunk(tag: bytes, data: bytes) -> bytes:
            return (
                struct.pack("!I", len(data))
                + tag
                + data
                + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            )

        ihdr = struct.pack("!IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        # 300 DPI = 11811 pixels/meter
        phys = struct.pack("!IIB", 11811, 11811, 1)
        idat = zlib.compress(bytes(raw_rows), level=6)
        png_bytes = (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"pHYs", phys)
            + chunk(b"IDAT", idat)
            + chunk(b"IEND", b"")
        )
        png_path.write_bytes(png_bytes)
        print(f"Saved {png_path.name} ({self.w}x{self.h})")


# ==============================================================================
# HÌNH 3.1: Kiến trúc triển khai vật lý 7 container theo 3 pha & mạng tcmart-network
# ==============================================================================
def build_fig_3_1():
    c = Canvas(1440, 760)
    c.text_block(720, 16, "KIẾN TRÚC TRIỂN KHAI 7 CONTAINER DOCKER THEO 3 PHA (MÁY TRẠM 16 GB RAM)", size=20, bold=True, color=NAVY, max_w=1380)

    # Phase 1
    c.group(30, 62, 420, 520, "PHA 1: make up-sources (2.00 GB)", LIGHT_BLUE)
    c.box(60, 130, 360, 170, "1. tcmart-mssql (:1433)", "SQL Server 2022 Developer\nCSDL nguồn retail_pos_db\n16 bảng 3NF CamelCase\nmem_limit: 1.50 GB (res: 1.00 GB)", header_fill=LIGHT_GRAY)
    c.box(60, 345, 360, 195, "2. tcmart-minio (:9000 / :9001)", "Object Storage chuẩn S3 API\n• tcmart-bronze (+ _commits)\n• tcmart-silver (Apache Iceberg)\n• tcmart-quarantine (JSONL + Audit)\nmem_limit: 0.50 GB (res: 0.25 GB)", header_fill=LIGHT_GRAY)

    # Phase 2
    c.group(480, 62, 510, 520, "PHA 2: make up-lakehouse (4.75 GB)", SOFT_GREEN)
    c.box(505, 118, 460, 135, "5. tcmart-airflow (:8080)", "Airflow 2.9.3 + PySpark 3.5 local[2] (512m/512m)\nNạp sẵn 6 Connector JAR offline (/opt/spark-jars)\nmem_limit: 2.50 GB (res: 1.00 GB)", header_fill=LIGHT_GRAY)
    c.box(505, 272, 220, 125, "4. tcmart-airflow-db", "PostgreSQL 15 (:5432)\nMetadata Airflow\nmem_limit: 0.25 GB", header_fill=LIGHT_GRAY)
    c.box(745, 272, 220, 125, "6. tcmart-steward", "Java 17 Spring (:8000)\nServer-Side + Cache 30s\nmem_limit: 0.50 GB", header_fill=LIGHT_GRAY)
    c.box(505, 418, 460, 140, "3. tcmart-clickhouse (:8123 / :9000)", "ClickHouse 24.3 Columnar OLAP (database gold)\n12 bảng Galaxy Schema (7 DIM + 5 FACT)\nAtomic Staging + EXCHANGE TABLES | mem_limit: 1.50 GB", header_fill=LIGHT_GRAY)

    # Phase 3
    c.group(1020, 62, 390, 520, "PHA 3: make up-bi (0.75 GB)", SOFT_WARN)
    c.box(1045, 130, 340, 210, "7. tcmart-superset (:8088)", "Apache Superset 3.1.0\nsuperset-init.sh tự nạp:\ntcmart_dashboards.zip\n4 Dashboards • 21 Charts\nmem_limit: 0.75 GB (res: 0.50 GB)", header_fill=LIGHT_GRAY)
    c.box(1045, 375, 340, 170, "Chiến lược Giải phóng RAM", "Trước khi bật Pha 3:\ndocker stop tcmart-airflow\ntcmart-airflow-db tcmart-mssql\ntcmart-steward\n-> Cụm BI chỉ tốn ~1.2 GB RAM", fill=SOFT_WARN, outline=SLATE)

    # Shared Bridge Network & .env bar at bottom
    c.rect(30, 615, 1380, 115, fill=LIGHT_BLUE, outline=NAVY, thickness=2)
    c.text_block(720, 628, "Mạng cầu nối nội bộ thống nhất: tcmart-network (external: true) & Quản trị bí mật: infra/.env (${VAR:?})", size=18, bold=True, color=NAVY, max_w=1320)
    c.text_block(720, 662, "Kết nối tên định danh nội bộ: tcmart-mssql:1433  •  tcmart-minio:9000  •  tcmart-clickhouse:8123  •  tcmart-airflow-db:5432\nTổng hạn mức cấu hình 7 container: 7.50 GB (Không chạy đồng thời Airflow/Spark Pha 2 và Superset Pha 3 -> 0 lần OOM)", size=15, bold=False, color=TEXT_DARK, max_w=1320)

    # Arrows between phases
    c.arrow_line([(420, 200), (505, 185)], color=NAVY, thickness=2)
    c.arrow_line([(420, 440), (505, 210)], color=NAVY, thickness=2)
    c.arrow_line([(420, 465), (745, 335)], color=SLATE, thickness=2, dash=True)
    c.arrow_line([(735, 253), (735, 272)], color=NAVY, thickness=2, arrow=False)
    c.arrow_line([(965, 488), (1045, 240)], color=NAVY, thickness=3)

    c.save(CH3_IMG_DIR / "Hinh_3_1_Kien_Truc_Container_3_Pha")


# ==============================================================================
# HÌNH 3.2: Lưu đồ thực thi cổng kiểm định DQ Gate & Vòng lặp khép kín Quarantine
# ==============================================================================
def build_fig_3_2():
    c = Canvas(1440, 760)
    c.text_block(720, 16, "LƯU ĐỒ THỰC THI CỔNG KIỂM ĐỊNH DQ GATE VÀ VÒNG LẶP KHÉP KÍN QUARANTINE", size=20, bold=True, color=NAVY, max_w=1380)

    c.box(40, 95, 270, 125, "1. Lô Bronze Hợp Lệ", "tcmart-bronze/<Table>/\nKiểm tra bắt buộc dấu chốt:\n_BATCH_COMMITTED", header_fill=LIGHT_BLUE)
    c.box(360, 95, 300, 125, "2. Làm Sạch & Khử Trùng", "UtilsCleaning.py:\n• clean_entity_name (giữ số quận)\n• Chuẩn hóa SĐT 0xxxxxxxxx\n• Chọn bản mới nhất theo PK", header_fill=LIGHT_BLUE)
    c.box(710, 95, 320, 125, "3. Động Cơ DQ Gate YAML", "config_data_quality.yml:\n• Miền giá trị (DQ_OD, DQ_CUST_02)\n• Đối soát liên bảng Orders/Detail\n• Không cắt ngầm (No Silent Cap)", header_fill=SOFT_WARN)
    c.box(1080, 95, 320, 125, "4. Tầng Silver (Đạt Chuẩn)", "Apache Iceberg 1.5.2\ntcmart_catalog.default.<TABLE>\nGiao dịch ACID MERGE INTO\nCập nhật row_hash", header_fill=SOFT_GREEN)

    c.arrow_line([(310, 157), (360, 157)])
    c.arrow_line([(660, 157), (710, 157)])
    c.arrow_line([(1030, 157), (1080, 157)], label=(1055, 65, "Đạt 100%"))

    # Quarantine & Steward row
    c.box(710, 320, 320, 145, "5. Sổ Cái Cách Ly Iceberg", "QuarantineStore.py:\nquarantine_records (status=OPEN)\nXuất nguyên tử tệp snapshot:\nquarantine_records/<TABLE>.jsonl", header_fill=SOFT_RED)
    c.box(1080, 320, 320, 145, "6. Bảo Trì Vòng Đời Tự Động", "MaintainQuarantineLifecycle.py:\n• Quá 30 ngày -> EXPIRED\n• Silver có bản mới -> OUTDATED\n• Kết xuất lại JSONL OPEN", header_fill=LIGHT_GRAY)
    c.box(220, 320, 420, 145, "7. Cổng Java 17 Data Steward (:8000)", "Truy cập nội bộ + X-Steward-User + Cache 30s\nPhân trang Server-Side (20 dòng/trang, 110.5 KB)\nBắt buộc nhập lý do giải trình (reason != empty)", header_fill=LIGHT_BLUE)

    c.arrow_line([(870, 220), (870, 320)], label=(945, 258, "Vi phạm DQ"))
    c.arrow_line([(1030, 392), (1080, 392)])
    c.arrow_line([(710, 392), (640, 392)])

    # Decisions row at bottom
    c.box(80, 555, 420, 150, "Nhánh A: Sửa Dữ Liệu (POST /api/edit)", "Ghi append-only JSON lên MinIO:\nsteward_decisions/<sha256>/<epoch_ms>.json\nTrạng thái: EDITED_PENDING_RECHECK\n-> Quay lại Bước 2-3 ở phiên chạy kế tiếp", fill=SOFT_GREEN, outline=NAVY)
    c.box(560, 555, 420, 150, "Nhánh B: Phê Duyệt Ngoại Lệ (/api/approve)", "Ghi action = 'ignore' kèm reason & decided_by\nĐóng cảnh báo vận hành có dấu vết kiểm toán\nNGUYÊN TẮC AN TOÀN: Tuyệt đối KHÔNG tự ý\nđẩy bản ghi vi phạm vượt rào vào Silver", fill=SOFT_WARN, outline=NAVY)
    c.box(1040, 555, 340, 150, "Nhánh C: Từ Chối (/api/reject)", "Ghi action = 'reject' kèm reason\nĐóng vĩnh viễn bản ghi rác\nLoại bỏ khỏi danh sách chờ\nxử lý OPEN", fill=SOFT_RED, outline=NAVY)

    c.arrow_line([(330, 465), (290, 555)])
    c.arrow_line([(430, 465), (770, 555)])
    c.arrow_line([(540, 465), (1210, 555)])
    # Loop back from Edit to Step 2
    c.arrow_line([(80, 630), (25, 630), (25, 265), (510, 265), (510, 220)], dash=True, label=(145, 236, "Tái kiểm định tự động"))

    c.save(CH3_IMG_DIR / "Hinh_3_2_Luong_DQ_Gate_Va_Quarantine_Closed_Loop")


# ==============================================================================
# HÌNH 3.3: Lưu đồ giải thuật đối soát chéo thanh toán điện tử POS - Fintech
# ==============================================================================
def build_fig_3_3():
    c = Canvas(1440, 700)
    c.text_block(720, 16, "GIẢI THUẬT ĐỐI SOÁT CHÉO THANH TOÁN ĐIỆN TỬ POS – FINTECH (ReconcileFintechPayments.py)", size=20, bold=True, color=NAVY, max_w=1380)

    c.box(45, 85, 390, 145, "Nguồn 1: Silver ORDER_PAYMENT", "Kết nối bảng PAYMENT_METHOD\nLọc cứng loại bỏ 100% method_code = 'CASH'\n(Fail-fast ValueError nếu thiếu method_code)\nKết quả: 32.208 giao dịch điện tử POS", header_fill=LIGHT_BLUE)
    c.box(45, 280, 390, 175, "Nguồn 2: Sao Kê CSV (VNPay / MoMo)", "ExtractFintechSettlement.py:\n• Kiểm tra đủ 11 cột Header chuẩn\n• Xác thực chữ ký băm MD5 từng dòng\n• Nạp Bronze & chuyển file sang archive/", header_fill=LIGHT_BLUE)

    c.box(505, 165, 340, 205, "Động Cơ Đối Soát PySpark", "Chuẩn hóa khóa tham chiếu:\npos_reference_id <-> transaction_code\nThực thi phép nối:\nFULL OUTER JOIN\nSo khớp gross_amount vs tender_amount_vnd\n(Dung sai số học <= 0.01 VNĐ)", header_fill=SOFT_WARN)

    c.arrow_line([(435, 157), (505, 230)])
    c.arrow_line([(435, 362), (505, 290)])

    # Outputs on right
    c.box(925, 80, 470, 130, "Trạng Thái 1: MATCHED_CLEAN (Khớp Chuẩn)", "Khớp mã tham chiếu, trạng thái SUCCESS\nvà |tender_amount_vnd - gross_amount| <= 0.01\n-> MERGE INTO Silver payment_reconciliation", fill=SOFT_GREEN, outline=NAVY)
    c.box(925, 240, 470, 235, "4 Trạng Thái Ngoại Lệ -> Quarantine JSONL", "• AMOUNT_MISMATCH: Khớp mã nhưng lệch số tiền\n• STATUS_CONFLICT: Xung đột SUCCESS vs FAILED\n• MISSING_IN_GATEWAY: Có trên POS, thiếu sao kê cổng\n• MISSING_IN_POS: Cổng đã trừ tiền, POS rớt mạng\n-> Ghi vào FINTECH_RECONCILIATION.jsonl (0 dòng CASH)", fill=SOFT_RED, outline=NAVY)

    c.arrow_line([(845, 230), (925, 145)])
    c.arrow_line([(845, 290), (925, 355)])

    # Invariant box at bottom
    c.rect(45, 520, 1350, 140, fill=LIGHT_GRAY, outline=NAVY, thickness=2)
    c.text_block(720, 535, "NGUYÊN TẮC BẢO TOÀN NGUỒN SỰ THẬT DUY NHẤT (SINGLE SOURCE OF TRUTH CHO FACT_PAYMENT)", size=18, bold=True, color=NAVY, max_w=1300)
    c.text_block(720, 572, "Job BuildFactPayment.py luôn đọc trực tiếp từ tcmart_catalog.default.ORDER_PAYMENT (42.290 giao dịch gồm cả CASH và điện tử),\ntuyệt đối không đọc từ bảng phụ payment_reconciliation — bảo đảm Run A == Run B v2 == 42.290 dòng, không mất giao dịch tiền mặt.", size=16, bold=False, color=TEXT_DARK, max_w=1300)

    c.save(CH3_IMG_DIR / "Hinh_3_3_Giai_Thuat_Doi_Soat_Fintech")


# ==============================================================================
# HÌNH 3.4: Tra cứu SCD Type 2 theo thời điểm sự kiện & Atomic Staging Swap
# ==============================================================================
def build_fig_3_4():
    c = Canvas(1440, 720)
    c.text_block(720, 16, "TRA CỨU KHÓA CHIỀU SCD TYPE 2 VÀ CÔNG BỐ NGUYÊN TỬ CLICKHOUSE (GoldPublish.py)", size=20, bold=True, color=NAVY, max_w=1380)

    c.group(35, 70, 655, 605, "CHẶNG A: TRA CỨU KHÓA THAY THẾ (UtilsSpark.lookup_dim_key)", LIGHT_BLUE)
    c.box(65, 135, 595, 130, "1. Quản Trị Phiên Bản Chiều (BuildDimensions.py)", "• Khởi tạo sẵn Unknown Member: surrogate_key = 0\n• So khớp mã băm MD5 row_hash trên thuộc tính cấu trúc\n• Đổi hash -> đóng bản cũ (is_current=0), mở bản mới (is_current=1)", header_fill=LIGHT_GRAY)
    c.box(65, 295, 595, 155, "2. Tra Cứu Point-in-Time Theo Thời Điểm Giao Dịch", "• Điều kiện kết nối: T_event thuộc [effective_from, effective_to)\n• Khóa ngoại nguồn IS NULL (khách vãng lai / không voucher) -> Key = 0\n• Khóa ngoại != NULL nhưng không khớp -> Ném ValueError (Fail-fast)", header_fill=SOFT_WARN)
    c.box(65, 480, 595, 165, "3. Ngoại Lệ Có Kiểm Soát: Quarantined Dimension Member", "• Đọc danh sách customer_id đang OPEN trong Quarantine (DQ_CUST_02)\n• Cho phép ánh xạ có kiểm soát vào customer_key = 0 kèm cảnh báo\n• Bảo toàn 100% doanh thu hóa đơn thực tế trên FACT_SALES", fill=SOFT_GREEN, outline=NAVY)

    c.arrow_line([(362, 265), (362, 295)])
    c.arrow_line([(362, 450), (362, 480)])

    c.group(730, 70, 675, 605, "CHẶNG B: CÔNG BỐ NGUYÊN TỬ ZERO-DOWNTIME (CLICKHOUSE)", SOFT_GREEN)
    c.box(760, 135, 615, 110, "Bước 1: Tạo Bảng Tạm Cô Lập Theo Phiên Chạy", "CREATE TABLE gold.<table>__stage_<uuid> AS gold.<table>\nNạp DataFrame qua ClickHouse JDBC (Bảng chính vẫn phục vụ BI bình thường)", header_fill=LIGHT_GRAY)
    c.box(760, 275, 615, 125, "Bước 2: Cổng Thẩm Định Hậu Nạp Trên Bảng Tạm", "• Kiểm tra tổng dòng count() khớp số bản ghi DataFrame\n• Kiểm tra duy nhất hạt dữ liệu: count() == uniqExact(primary_key)\n• Kiểm tra 0 dòng mang khóa thay thế NULL", header_fill=SOFT_WARN)
    c.box(760, 435, 295, 210, "Nhánh Đạt Chuẩn:\nHoán Đổi Nguyên Tử", "EXCHANGE TABLES\ngold.<table> AND\ngold.<table>__stage_<uuid>\n(Tức thời ở mức metadata)\nSau đó DROP bảng tạm", fill=SOFT_GREEN, outline=NAVY)
    c.box(1080, 435, 295, 210, "Nhánh Vi Phạm / Lỗi:\nHủy Bỏ An Toàn", "DROP TABLE\ngold.<table>__stage_<uuid>\nNém ngoại lệ dừng Task\nBảng gold.<table> đang chạy\nĐƯỢC BẢO TOÀN 100%", fill=SOFT_RED, outline=NAVY)

    c.arrow_line([(660, 372), (760, 190)])
    c.arrow_line([(1067, 245), (1067, 275)])
    c.arrow_line([(950, 400), (907, 435)])
    c.arrow_line([(1180, 400), (1227, 435)])

    c.save(CH3_IMG_DIR / "Hinh_3_4_SCD2_Lookup_Va_Atomic_Staging_Swap")


# ==============================================================================
# HÌNH 3.5: Đồ thị điều phối DAG Airflow & Kiến trúc Java 17 Spring Boot Steward
# ==============================================================================
def build_fig_3_5():
    c = Canvas(1440, 740)
    c.text_block(720, 16, "ĐIỀU PHỐI AIRFLOW DAG TUẦN TỰ VÀ KIẾN TRÚC ỨNG DỤNG JAVA 17 DATA STEWARD", size=20, bold=True, color=NAVY, max_w=1380)

    # Top half: Airflow DAG
    c.group(35, 65, 1370, 275, "LUỒNG ĐIỀU PHỐI DAG HÀNG NGÀY: tcmart_daily_incremental (max_active_runs = 1, Callbacks.py)", LIGHT_BLUE)
    t_boxes = [
        ("Task 1: run_pos_incremental", "RunPosPipeline.py\nChiếm khóa tệp độc quyền\n/tmp/tcmart_pos_pipeline.lock\nBronze -> Silver -> 12 bảng Gold"),
        ("Task 2: extract_fintech", "ExtractFintechSettlement.py\nQuét thư mục drop/\nKiểm tra Header & MD5\nĐẩy Bronze + lưu archive/"),
        ("Task 3: reconcile_fintech", "ReconcileFintechPayments.py\nLọc bỏ 100% CASH\nFull Outer Join đối soát\nXuất Quarantine JSONL"),
        ("Task 4: maintain_quarantine", "MaintainQuarantineLifecycle.py\nĐóng bản ghi > 30d (EXPIRED)\nĐóng bản ghi cũ (OUTDATED)\nLàm mới snapshot OPEN"),
    ]
    for idx, (tt, tb) in enumerate(t_boxes):
        bx = 60 + idx * 335
        c.box(bx, 130, 305, 175, tt, tb, header_fill=SOFT_GREEN if idx in (0, 3) else LIGHT_GRAY, size_t=16, size_b=14)
        if idx < 3:
            c.arrow_line([(bx + 305, 217), (bx + 335, 217)], thickness=3)

    # Bottom half: Java 17 Spring Boot Steward
    c.group(35, 375, 1370, 330, "KIẾN TRÚC PHÂN LỚP ỨNG DỤNG QUẢN TRỊ NGOẠI LỆ: JAVA 17 SPRING BOOT DATA STEWARD (:8000)", SOFT_WARN)
    c.box(60, 445, 290, 225, "1. Tầng Giao Diện & Kiểm Toán", "• Mở trực tiếp mạng nội bộ (:8000)\n• Định danh X-Steward-User + /health\n• Giao diện index.html + main.js\n• Ô nhập reason bắt buộc\n  (<= 300 ký tự) & kiểm tra JSON", header_fill=LIGHT_GRAY, size_t=16, size_b=14)
    c.box(395, 445, 310, 225, "2. QuarantineController.java", "• GET /?page=1&size=20&table=&q=\n• Tổng hợp 4 thẻ KPI server-side\n  (Giảm HTML 218.6MB -> 110.5KB)\n• POST /api/edit | /approve | /reject\n• Trả HTTP 400 nếu thiếu reason", header_fill=LIGHT_BLUE, size_t=16, size_b=14)
    c.box(750, 445, 305, 225, "3. MinioService.java", "• Đọc snapshot JSONL từ MinIO\n• Bộ đệm (Cache) 30 giây trong RAM\n  phản hồi < 0.9s cho >50.000 dòng\n• Tự gọi invalidateCache() ngay khi\n  ghi quyết định mới; lỗi -> HTTP 503", header_fill=LIGHT_BLUE, size_t=16, size_b=14)
    c.box(1100, 445, 280, 225, "4. MinIO tcmart-quarantine", "• quarantine_records/\n  <TABLE>.jsonl (Bản ghi OPEN)\n• steward_decisions/\n  <sha256>/<epoch_ms>.json\n  (Nhật ký bất biến append-only)", header_fill=SOFT_GREEN, size_t=16, size_b=14)

    c.arrow_line([(350, 557), (395, 557)])
    c.arrow_line([(705, 557), (750, 557)])
    c.arrow_line([(1055, 557), (1100, 557)])

    c.save(CH3_IMG_DIR / "Hinh_3_5_Airflow_DAG_Va_Java_Steward_Architecture")


def copy_ch4_evidence_images():
    mapping = [
        ("airflow_home_zero_running.png", "Hinh_4_01_Airflow_Home_Zero_Running.png"),
        ("airflow_full_load_grid.png", "Hinh_4_02_Airflow_Full_Load_Grid.png"),
        ("airflow_incremental_grid.png", "Hinh_4_03_Airflow_Incremental_Grid.png"),
        ("airflow_incremental_graph.png", "Hinh_4_04_Airflow_Incremental_Graph.png"),
        ("minio_bronze_clean.png", "Hinh_4_05_MinIO_Bronze_Clean.png"),
        ("minio_quarantine_jsonl.png", "Hinh_4_06_MinIO_Quarantine_JSONL.png"),
        ("clickhouse_5_facts.png", "Hinh_4_07_ClickHouse_5_Facts.png"),
        ("clickhouse_dim_store.png", "Hinh_4_08_ClickHouse_Dim_Store.png"),
        ("steward_main_kpi_clean.png", "Hinh_4_09_Steward_Main_KPI.png"),
        ("steward_pagination_clean.png", "Hinh_4_10_Steward_Pagination.png"),
        ("steward_modal_reason.png", "Hinh_4_11_Steward_Modal_Reason.png"),
        ("superset_dash1_tcmart.png", "Hinh_4_12_Superset_Dash1_Overview.png"),
        ("superset_dash2_doanhthu.png", "Hinh_4_13_Superset_Dash2_Revenue.png"),
        ("superset_dash3_sanpham.png", "Hinh_4_14_Superset_Dash3_Product.png"),
        ("superset_dash4_doisoat.png", "Hinh_4_15_Superset_Dash4_Audit.png"),
    ]
    for src_name, dst_name in mapping:
        src = AUDIT_IMG_DIR / src_name
        dst = CH4_IMG_DIR / dst_name
        shutil.copy2(src, dst)
        print(f"Copied {src_name} -> {dst_name}")


if __name__ == "__main__":
    build_fig_3_1()
    build_fig_3_2()
    build_fig_3_3()
    build_fig_3_4()
    build_fig_3_5()
    copy_ch4_evidence_images()
    print("ALL CHAPTER 3 & CHAPTER 4 ASSETS READY.")
