#!/usr/bin/env python3
import json
import pathlib
import re
import zipfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[2]
REPORT = ROOT / "Docs/7.Tài liệu báo cáo"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"

files = [
    REPORT / "03_Chuong_3_Hien_Thuc_Hoa_He_Thong.docx",
    REPORT / "04_Chuong_4_Kiem_Thu_Danh_Gia_Va_Truc_Quan_Hoa.docx",
    REPORT / "05_Chuong_5_Ket_Luan_Va_Huong_Phat_Trien.docx",
    REPORT / "Báo cáo tốt nghiệp kỹ sư .docx",
]

summary = {}
for f in files:
    print("==================================================")
    print(f"VALIDATING: {f.name} ({f.stat().st_size / 1024:.1f} KB)")
    with zipfile.ZipFile(f, "r") as z:
        assert z.testzip() is None, "Corrupt ZIP!"
        names = set(z.namelist())
        for n in names:
            if n.endswith(".xml") or n.endswith(".rels"):
                ET.fromstring(z.read(n))
        rels = ET.fromstring(z.read("word/_rels/document.xml.rels"))
        rid_map = {r.attrib["Id"]: r.attrib["Target"] for r in rels}

        doc = ET.fromstring(z.read("word/document.xml"))
        body = doc.find(f"{{{W_NS}}}body")

        blips = body.findall(f".//{{{A_NS}}}blip")
        for b in blips:
            rid = b.attrib[f"{{{R_NS}}}embed"]
            assert rid in rid_map, f"Missing rId {rid}"
            target = "word/" + rid_map[rid].lstrip("/")
            assert target in names, f"Missing media {target}"
            assert len(z.read(target)) > 100, f"Empty media {target}"

        doc_prs = [int(d.attrib["id"]) for d in body.findall(f".//{{{WP_NS}}}docPr") if "id" in d.attrib]
        tbls = body.findall(f"{{{W_NS}}}tbl")
        all_paras = ["".join(t.text or "" for t in p.findall(f".//{{{W_NS}}}t")) for p in body.findall(f".//{{{W_NS}}}p")]
        full_txt = "\n".join(all_paras)
        words = len(full_txt.split())
        chapters = [t.strip() for t in all_paras if re.match(r"^CHƯƠNG\s+[1-5]:", t.strip())]

        print(f"  Words: {words:,} | Tables/Codeboxes: {len(tbls)} | Embedded images: {len(blips)} | Unique docPrs: {len(set(doc_prs))}/{len(doc_prs)}")
        print(f"  Chapters in body: {chapters}")

        if f.name.startswith("0"):
            for bad in ["**", "\\text{", "<br>", "![", "```"]:
                cnt = full_txt.count(bad)
                assert cnt == 0, f"Leaked token {bad!r} ({cnt}x) in {f.name}!"
            print("  Zero leaked Markdown/LaTeX tokens: PASS")

        summary[f.name] = {
            "size_kb": round(f.stat().st_size / 1024, 1),
            "words": words,
            "tables_and_codeboxes": len(tbls),
            "embedded_images": len(blips),
            "chapters": chapters,
        }

out_json = pathlib.Path(__file__).parent / "validation.json"
out_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print("VALIDATION PASSED 100% ->", out_json)
