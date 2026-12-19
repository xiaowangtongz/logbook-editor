#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 production-docs 的生产版 Markdown 渲染为适合提交/打印的 DOCX。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.opc.constants import RELATIONSHIP_TYPE as RT

BASE = Path(__file__).resolve().parent
NAVY = RGBColor(0x0E, 0x3F, 0x53)
INK = RGBColor(0x24, 0x35, 0x3C)
GOLD = RGBColor(0xA8, 0x70, 0x23)
TEAL = RGBColor(0x0A, 0x72, 0x78)
MUTED = RGBColor(0x5E, 0x75, 0x7B)
BODY_FONT = "微软雅黑"
CODE_FONT = "Consolas"


def set_run_font(run, name=BODY_FONT, east=BODY_FONT, size=None, color=None, bold=None, italic=None):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)
    rfonts.set(qn("w:eastAsia"), east)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def shade(element_pr, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    element_pr.append(shd)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def shade_paragraph(p, fill):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def para_border_bottom(p, color="C9D8DC", size="6"):
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), color)
    pbdr.append(bottom)
    pPr.append(pbdr)


def para_left_border(p, color="D9A84A", size="18"):
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), size)
    left.set(qn("w:space"), "8")
    left.set(qn("w:color"), color)
    pbdr.append(left)
    pPr.append(pbdr)


def add_hyperlink(paragraph, url, text, size=None, color="0A7280", underline=True, bold=False):
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Arial")
    rFonts.set(qn("w:hAnsi"), "Arial")
    rFonts.set(qn("w:eastAsia"), BODY_FONT)
    rPr.append(rFonts)
    c = OxmlElement("w:color"); c.set(qn("w:val"), color); rPr.append(c)
    if underline:
        u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rPr.append(u)
    if bold:
        b = OxmlElement("w:b"); rPr.append(b)
    if size:
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rPr.append(sz)
        szcs = OxmlElement("w:szCs"); szcs.set(qn("w:val"), str(int(size * 2))); rPr.append(szcs)
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


TOKEN_RE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|<https?://[^>]+>)")


def add_inline(paragraph, text, size=10.5, color=INK, bold=False):
    text = text.replace("&nbsp;", " ")
    pos = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            r = paragraph.add_run(text[pos:m.start()])
            set_run_font(r, size=size, color=color, bold=bold)
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            r = paragraph.add_run(tok[2:-2])
            set_run_font(r, size=size, color=color, bold=True)
        elif tok.startswith("`") and tok.endswith("`"):
            r = paragraph.add_run(tok[1:-1])
            set_run_font(r, name=CODE_FONT, east=BODY_FONT, size=max(8.3, size - 1.0), color=RGBColor(0x7A, 0x3E, 0x12), bold=False)
        elif tok.startswith("["):
            mm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", tok)
            add_hyperlink(paragraph, mm.group(2), mm.group(1), size=size, color="0A7280", bold=bold)
        elif tok.startswith("<http"):
            url = tok[1:-1]
            add_hyperlink(paragraph, url, url, size=size, color="0A7280")
        pos = m.end()
    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        set_run_font(r, size=size, color=color, bold=bold)


def set_cell_margins(cell, top=70, start=100, bottom=70, end=100):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for m, v in [("top", top), ("start", start), ("bottom", bottom), ("end", end)]:
        node = tcMar.find(qn("w:" + m))
        if node is None:
            node = OxmlElement("w:" + m)
            tcMar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def style_table(table):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge, color in [("top", "B8CDD1"), ("bottom", "B8CDD1"), ("left", "B8CDD1"), ("right", "B8CDD1"), ("insideH", "D5E1E3"), ("insideV", "D5E1E3")]:
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "4"); el.set(qn("w:space"), "0"); el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def add_page_field(paragraph):
    run = paragraph.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
    set_run_font(run, size=8.5, color=MUTED)


def config_document(doc, title):
    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.15); sec.right_margin = Cm(2.15)
    sec.header_distance = Cm(0.8); sec.footer_distance = Cm(0.8)
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    normal.paragraph_format.line_spacing = 1.48
    normal.paragraph_format.space_after = Pt(5)
    for name in ["List Bullet", "List Number"]:
        st = doc.styles[name]
        st.font.name = BODY_FONT
        st._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
        st.font.size = Pt(10.5)
        st.paragraph_format.space_after = Pt(3)
        st.paragraph_format.line_spacing = 1.42
    # Header
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = hp.add_run("航海日志 · Logbook Editor　｜　千帆竞发主题版 v2.4.2")
    set_run_font(r, size=8, color=MUTED)
    para_border_bottom(hp, "E2C88E", "4")
    # Footer
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("让每一句高光有据可查　·　第 ")
    set_run_font(r, size=8.5, color=MUTED)
    add_page_field(fp)
    r = fp.add_run(" 页")
    set_run_font(r, size=8.5, color=MUTED)
    cp = doc.core_properties
    cp.title = title
    cp.subject = "HackFlows S1 · Agent 赛道 · 开放选题「自由探索」"
    cp.author = "航海日志 · Logbook Editor"
    cp.keywords = "AI Agent, AStudio Skill, Spark-X2.6, 可验证生成, 群像角色卡, 航海日志"
    cp.comments = "千帆竞发主题版 v2.4.2，基于真实公网系统与原生执行记录整理。"


def add_heading(doc, text, level, first_title=False):
    p = doc.add_paragraph()
    if level == 1:
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if first_title else WD_ALIGN_PARAGRAPH.LEFT
        size = 24 if first_title else 15
        r = p.add_run(text)
        set_run_font(r, size=size, color=NAVY, bold=True)
        p.paragraph_format.keep_with_next = True
        if not first_title:
            p.paragraph_format.space_before = Pt(15)
            para_border_bottom(p, "E2C88E", "8")
        return p
    if level == 2:
        p.paragraph_format.space_before = Pt(13)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        set_run_font(r, size=13.2, color=TEAL if text.startswith("给") else NAVY, bold=True)
        return p
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size=11, color=GOLD, bold=True)
    return p


def render(md_path: Path, out_path: Path):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    doc = Document()
    config_document(doc, md_path.stem)
    i = 0; first_h1 = True; title_seen = False
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1; continue
        if line.startswith("# "):
            add_heading(doc, line[2:].strip(), 1, first_title=first_h1); first_h1 = False; title_seen = True; i += 1; continue
        if line.startswith("## "):
            add_heading(doc, line[3:].strip(), 2); i += 1; continue
        if line.startswith("### "):
            add_heading(doc, line[4:].strip(), 3); i += 1; continue
        if line.strip() == "---":
            p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(3); para_border_bottom(p, "DCE7E8", "5"); i += 1; continue
        # Fenced plain-text field: render as a soft shaded copy box for easy visual review.
        if line.strip().startswith("```"):
            i += 1; block = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i].rstrip()); i += 1
            if i < len(lines): i += 1
            for ln in block:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.25); p.paragraph_format.right_indent = Cm(0.15)
                p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.38
                shade_paragraph(p, "F1F7F6")
                if ln.strip():
                    r = p.add_run(ln)
                    set_run_font(r, size=10.0, color=INK)
                else:
                    p.add_run(" ")
            doc.add_paragraph().paragraph_format.space_after = Pt(1)
            continue
        # Blockquote group
        if line.startswith(">"):
            group = []
            while i < len(lines) and lines[i].startswith(">"):
                group.append(lines[i].lstrip("> ").rstrip()); i += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.15); p.paragraph_format.right_indent = Cm(0.1)
            p.paragraph_format.space_before = Pt(5); p.paragraph_format.space_after = Pt(7)
            p.paragraph_format.line_spacing = 1.38
            shade_paragraph(p, "FFF7E4"); para_left_border(p, "D9A84A", "18")
            for k, g in enumerate(group):
                if not g: continue
                if k: p.add_run("\n")
                add_inline(p, g.replace("  ", " "), size=10, color=RGBColor(0x4F, 0x43, 0x2D))
            continue
        # Markdown table
        if line.strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            raw = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                raw.append(lines[i].strip()); i += 1
            rows = []
            for ri, row in enumerate(raw):
                if ri == 1 and re.match(r"^\|?[\s:|-]+\|?$", row): continue
                cells = [c.strip() for c in row.strip().strip("|").split("|")]
                rows.append(cells)
            cols = max(len(r) for r in rows)
            table = doc.add_table(rows=len(rows), cols=cols)
            style_table(table)
            for ri, row in enumerate(rows):
                for ci in range(cols):
                    cell = table.cell(ri, ci)
                    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                    set_cell_margins(cell)
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.line_spacing = 1.25
                    txt = row[ci] if ci < len(row) else ""
                    if ri == 0:
                        shade_cell(cell, "0E4657")
                        add_inline(p, txt, size=9.2, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True)
                    else:
                        if ri % 2 == 0: shade_cell(cell, "F2F8F8")
                        add_inline(p, txt, size=8.9, color=INK, bold=False)
            doc.add_paragraph().paragraph_format.space_after = Pt(1)
            continue
        # Bullets / numbered lists
        m_b = re.match(r"^[-*]\s+(.*)$", line)
        m_n = re.match(r"^(\d+)\.\s+(.*)$", line)
        if m_b or m_n:
            is_bullet = bool(m_b)
            text0 = m_b.group(1) if is_bullet else m_n.group(2)
            text0 = re.sub(r"^\[x\]\s*", "☑ 已办　", text0, flags=re.I)
            text0 = re.sub(r"^\[ \]\s*", "☐ 待办　", text0)
            # group consecutive list items to keep them tight
            p = doc.add_paragraph(style="List Bullet" if is_bullet else "List Number")
            p.paragraph_format.space_after = Pt(2.5)
            p.paragraph_format.line_spacing = 1.4
            if not is_bullet: p.paragraph_format.left_indent = Cm(0.68)
            add_inline(p, text0, size=10.2, color=INK)
            i += 1; continue
        # plain paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        add_inline(p, line.strip(), size=10.5, color=INK)
        i += 1
    # Keep tables rows together where possible
    for table in doc.tables:
        for row in table.rows:
            trPr = row._tr.get_or_add_trPr()
            cant = OxmlElement("w:cantSplit"); trPr.append(cant)
    doc.save(str(out_path))


def main():
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    targets = ["01_作品简介", "02_项目介绍_完整版", "03_一页案例卡_生产版", "04_提交信息速填卡", "06_生产上线与验收记录", "07_PPT路演讲解词_千帆竞发版", "08_HackFlows-2026_项目表单填写稿"]
    for stem in targets:
        src = BASE / (stem + ".md"); dst = BASE / (stem + ".docx")
        if not src.exists():
            print("missing", src); continue
        render(src, dst)
        print("built", dst.name, dst.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
