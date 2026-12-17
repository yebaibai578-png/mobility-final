"""把 docs/*.md 合成一份排版好的 Word 文档。

用法：
  python tools/build_docx.py                 # 目录页码留空（第一遍，用于量页码）
  python tools/build_docx.py pages.json      # 第二遍，把量好的页码填进目录

排版：A4，正文宋体小四、1.5 倍行距、首行缩进 2 字符；标题黑体；
表格用网格线、小号字；代码块等宽字体；页眉页脚、目录页码。
"""

import json
import os
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = Path(os.environ.get("DOCX_OUT") or (DOCS / "数科242-2024210222084-叶睿-开发文档.docx"))

TITLES = [
    "一、引言", "二、需求分析", "三、总体设计", "四、详细设计", "五、数据库设计",
    "六、关键功能实现", "七、系统测试", "八、总结与心得", "九、参考文献", "十、附录",
]

SONG, HEI, EN = "宋体", "宋体", "Times New Roman"

pages: dict[str, str] = {}
if len(sys.argv) > 1 and Path(sys.argv[1]).exists():
    pages = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))


def set_run(run, east=SONG, ascii_font=EN, size=None, bold=None):
    run.font.name = ascii_font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    if size is not None:
        run.font.size = size
    if bold is not None:
        run.font.bold = bold


def style_font(style, east, ascii_font=EN, size=None, bold=None):
    style.font.name = ascii_font
    if size is not None:
        style.font.size = size
    if bold is not None:
        style.font.bold = bold
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)


def clean(text: str) -> str:
    text = text.replace("**", "").replace("`", "")
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1（\2）", text)
    return text.strip()


def add_page_field(par):
    run = par.add_run()
    b = OxmlElement("w:fldChar")
    b.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    run._r.append(b)
    run._r.append(instr)
    run._r.append(e)
    set_run(run, size=Pt(9))


def add_shading(par, fill="F2F2F2"):
    ppr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    spacing = ppr.find(qn("w:spacing"))
    if spacing is not None:
        spacing.addprevious(shd)
    else:
        ppr.append(shd)


doc = Document()

sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.6)
sec.top_margin = sec.bottom_margin = Cm(2.5)

normal = doc.styles["Normal"]
style_font(normal, SONG, size=Pt(12))
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(0)

for name, size in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12), ("Heading 4", 12)):
    st = doc.styles[name]
    style_font(st, HEI, HEI, size=Pt(size), bold=True)
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.paragraph_format.first_line_indent = Pt(0)
    st.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 8)
    st.paragraph_format.space_after = Pt(6)


def cover_par(text, size=14, bold=False, east=SONG, space_before=0, space_after=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    set_run(r, east, HEI if east == HEI else EN, Pt(size), bold)
    return p


# ---------------- 封面 ----------------
cover_par("杭州师范大学  数学学院", 18, True, HEI, 60, 10)
cover_par("2026—2027 学年第一学期期末考试", 13, False, SONG, 0, 60)
cover_par("《移动项目开发》课程", 16, True, HEI, 0, 8)
cover_par("开发文档", 30, True, HEI, 0, 80)
cover_par("项目名称：考期——期末复习排程小程序", 14, False, SONG, 0, 20)
cover_par("专业班级：数据科学与大数据技术 数科242", 14, False, SONG, 0, 20)
cover_par("学　　号：2024210222084　　姓　名：叶睿", 14, False, SONG, 0, 20)
cover_par("指导教师：＿＿＿＿＿＿", 14, False, SONG, 0, 20)
cover_par("2026 年 12 月", 14, False, SONG, 40, 0)

# ---------------- 第二节：目录 + 正文 ----------------
sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
sec2.header.is_linked_to_previous = False
sec2.footer.is_linked_to_previous = False

hp = sec2.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
hr = hp.add_run("杭州师范大学《移动项目开发》期末考核 · 开发文档")
set_run(hr, SONG, EN, Pt(9))

fp = sec2.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r1 = fp.add_run("第 ")
set_run(r1, SONG, EN, Pt(9))
add_page_field(fp)
r2 = fp.add_run(" 页")
set_run(r2, SONG, EN, Pt(9))

# 页码从 1 开始
sectPr = sec2._sectPr
pg = OxmlElement("w:pgNumType")
pg.set(qn("w:start"), "1")
cols = sectPr.find(qn("w:cols"))
if cols is not None:
    cols.addprevious(pg)
else:
    sectPr.append(pg)

# 目录
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
r = p.add_run("目　录")
set_run(r, HEI, HEI, Pt(16), True)
p.paragraph_format.space_after = Pt(12)

for title in TITLES:
    para = doc.add_paragraph()
    para.paragraph_format.first_line_indent = Pt(0)
    para.paragraph_format.line_spacing = 1.5
    para.paragraph_format.tab_stops.add_tab_stop(
        Cm(15.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )
    run = para.add_run(title + "\t" + str(pages.get(title, "")))
    set_run(run, SONG, EN, Pt(12))

doc.add_page_break()


def add_body(text: str):
    para = doc.add_paragraph()
    para.paragraph_format.first_line_indent = Pt(24)
    run = para.add_run(text)
    set_run(run, SONG, EN, Pt(12))
    return para


def add_code(lines):
    for line in lines:
        para = doc.add_paragraph()
        para.paragraph_format.first_line_indent = Pt(0)
        para.paragraph_format.line_spacing = 1.0
        para.paragraph_format.space_after = Pt(0)
        run = para.add_run(line if line.strip() else " ")
        set_run(run, SONG, "Consolas", Pt(9))
        add_shading(para)


def add_table(rows):
    if not rows:
        return
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    table = doc.add_table(rows=len(rows), cols=ncol)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    size = Pt(9) if ncol >= 5 else Pt(10.5)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            cell.text = ""
            para = cell.paragraphs[0]
            para.paragraph_format.first_line_indent = Pt(0)
            para.paragraph_format.line_spacing = 1.0
            run = para.add_run(val)
            set_run(run, SONG, EN, size, bold=(ri == 0))
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(6)


md_files = sorted(DOCS.glob("[0-9][0-9]-*.md"))
for path in md_files:
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            add_code(code)
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            doc.add_heading(clean(m.group(2)), level=len(m.group(1)))
            i += 1
            continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", line)
        if m:
            caption, rel = m.group(1), m.group(2)
            img_path = DOCS / rel
            if img_path.exists():
                pic_par = doc.add_paragraph()
                pic_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pic_par.paragraph_format.first_line_indent = Pt(0)
                pic_par.paragraph_format.space_before = Pt(6)
                pic_par.paragraph_format.space_after = Pt(0)
                pic_par.paragraph_format.keep_with_next = True
                pic_par.add_run().add_picture(str(img_path), width=Cm(9))
                cap_par = doc.add_paragraph()
                cap_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cap_par.paragraph_format.first_line_indent = Pt(0)
                cap_par.paragraph_format.space_after = Pt(12)
                cr = cap_par.add_run(caption)
                set_run(cr, SONG, EN, Pt(10.5))
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            cells = [[clean(c.strip()) for c in r.strip("|").split("|")] for r in rows]
            cells = [
                r for r in cells
                if not (r and all(re.fullmatch(r":?-{2,}:?", c or "") for c in r))
            ]
            add_table(cells)
            continue
        if not line.strip() or re.fullmatch(r"-{3,}", line.strip()):
            i += 1
            continue
        text = clean(line)
        if text.startswith("- "):
            text = "• " + text[2:]
        elif re.match(r"^\d+\.\s", text):
            text = text.replace(". ", "．", 1)
        add_body(text)
        i += 1

doc.core_properties.title = "考期——期末复习排程小程序 开发文档"
doc.save(OUT)
print("已生成:", OUT)
