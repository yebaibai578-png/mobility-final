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
cover_par("杭州师范大学  数学学院", 18, True, HEI, 50, 8)
cover_par("2026—2027 学年第 一 学期期末考试", 13, False, SONG, 0, 36)
cover_par("《移动项目开发》课程期末考核", 16, True, HEI, 0, 6)
cover_par("开发文档", 28, True, HEI, 0, 50)
cover_par("项目名称：考期——期末复习排程小程序", 14, False, SONG, 0, 14)
cover_par("任课教师：马国春", 14, False, SONG, 0, 14)
cover_par("班　级：数据科学与大数据技术 数科242", 14, False, SONG, 0, 14)
cover_par("学　号：2024210222084　　姓　名：叶睿　　得分：＿＿", 14, False, SONG, 0, 14)
cover_par("考核方法：软件开发 + 开发文档 + 现场答辩（40% + 30% + 30%）", 12, False, SONG, 0, 40)
cover_par("2026 年 12 月", 14, False, SONG, 0, 0)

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

# ---------------- 题目、摘要、关键词（按课程论文格式样本） ----------------
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
tp.paragraph_format.first_line_indent = Pt(0)
tp.paragraph_format.space_before = Pt(6)
tp.paragraph_format.space_after = Pt(6)
tr = tp.add_run("考期——期末复习排程小程序")
set_run(tr, SONG, EN, Pt(16), True)  # 三号宋体加粗

sp = doc.add_paragraph()
sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
sp.paragraph_format.first_line_indent = Pt(0)
sp.paragraph_format.space_after = Pt(18)
sr = sp.add_run("——《移动项目开发》期末考核开发文档")
set_run(sr, SONG, EN, Pt(14), True)  # 四号宋体加粗

ABSTRACT = (
    "针对大学生期末复习中计划粗糙、计划中断后不会重排、难以判断复习进度等问题，"
    "本文设计并实现了一个微信小程序“考期”及其后端服务。系统按“权重×剩余量”把各科复习量"
    "分摊到每天，支持完成/部分完成/未完成三态打卡并记录实际用时，基于近7天完成速度预测考前"
    "能否复习完。后端采用 FastAPI + SQLite，使用 JWT 与 bcrypt 完成鉴权和密码保护，所有接口"
    "按用户隔离。系统包含 6 个页面、21 个接口，并通过 43 项接口测试，覆盖空输入、网络失败、"
    "非法输入和重复提交四类边界情况。"
)

KAI, WU = "楷体", Pt(10.5)  # 五号楷体
ap = doc.add_paragraph()
ap.paragraph_format.first_line_indent = Pt(21)
ap.paragraph_format.line_spacing = 1.5
ar = ap.add_run("摘要：")
set_run(ar, KAI, EN, WU, True)
ar2 = ap.add_run(ABSTRACT)
set_run(ar2, KAI, EN, WU)

kp = doc.add_paragraph()
kp.paragraph_format.first_line_indent = Pt(21)
kp.paragraph_format.line_spacing = 1.5
kr = kp.add_run("关键词：")
set_run(kr, KAI, EN, WU, True)
kr2 = kp.add_run("期末复习； 排程算法； 微信小程序； FastAPI； 数据统计")
set_run(kr2, KAI, EN, WU)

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
