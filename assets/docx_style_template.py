# -*- coding: utf-8 -*-
"""python-docx 样式系统模板：UTV/SSV 用户手册小节初稿排版。

使用方法：复制本文件为 build_docx_<小节>.py，仅修改 WORK/FIG/OUTPATH 与"正文"部分
（示例正文保留仅供参照格式，须删除后按 writing-style.md 与 terminology.md 重新撰写）。
生成后用 word skill 的 audit.py 验收（循环至退出码 0），再转 PDF 做视觉检查。
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---- 使用方必改：路径与常量 ----
WORK = r'<工作目录>'                  # 存放 figures/ 的目录
FIG = os.path.join(WORK, 'figures')
OUTPATH = r'<项目主目录>\<小节名>（初稿）.docx'
SECTION_NO = '5.XX'                   # 未定稿编号用占位（与已交付稿一致）
FIG_START = 23                        # 图号从已交付稿最大图号 +1 连续编号

HEI, SONG, KAI, TNR = '黑体', '宋体', '楷体', 'Times New Roman'
RED, AMBER, BLUE = (192, 0, 0), (197, 90, 0), (31, 78, 121)

doc = Document()

# ---- 页面：A4 / 2.5cm ----
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.5)
sec.left_margin = sec.right_margin = Cm(2.5)

# ---- 基础样式 ----
def set_run_font(run, cn=SONG, en=TNR, size=12, bold=False, color=None, italic=False):
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.append(rf)
    rf.set(qn('w:eastAsia'), cn)
    rf.set(qn('w:ascii'), en)
    rf.set(qn('w:hAnsi'), en)

def set_first_line_chars(p, chars=200):
    pPr = p._p.get_or_add_pPr()
    ind = pPr.find(qn('w:ind'))
    if ind is None:
        ind = OxmlElement('w:ind'); pPr.append(ind)
    ind.set(qn('w:firstLineChars'), str(chars))
    ind.set(qn('w:firstLine'), '480')

normal = doc.styles['Normal']
normal.font.name = TNR
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn('w:eastAsia'), SONG)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)

def cfg_heading(style_name, size, before, after):
    st = doc.styles[style_name]
    st.font.name = TNR; st.font.size = Pt(size); st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), HEI)
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.line_spacing = 1.3
    st.paragraph_format.keep_with_next = True

cfg_heading('Heading 1', 16, 14, 8)
cfg_heading('Heading 2', 14, 12, 6)
cfg_heading('Heading 3', 12, 9, 4)

# ---- 辅助函数 ----
def h(level, text):
    p = doc.add_heading(level=level)
    r = p.add_run(text)
    set_run_font(r, cn=HEI, size={1: 16, 2: 14, 3: 12}[level], bold=True, color=(0, 0, 0))
    return p

def body(text, indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        set_first_line_chars(p, 200)
    r = p.add_run(text)
    set_run_font(r, size=12)
    return p

def body_mixed(parts, indent=True):
    """parts: list of (text, bold, color)；用于段内强调/前缀标签"""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        set_first_line_chars(p, 200)
    for text, bold, color in parts:
        r = p.add_run(text)
        set_run_font(r, size=12, bold=bold, color=color)
    return p

def step_item(num, text):
    """操作步骤：悬挂编号（如 '1.'）"""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.98)
    p.paragraph_format.first_line_indent = Cm(-0.68)
    r1 = p.add_run(num + '  ')
    set_run_font(r1, size=12, bold=True)
    r2 = p.add_run(text)
    set_run_font(r2, size=12)
    return p

def bullet(text):
    """并列注意事项（— 前缀）"""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.74)
    p.paragraph_format.first_line_indent = Cm(-0.37)
    r0 = p.add_run('—  ')
    set_run_font(r0, size=12)
    r = p.add_run(text)
    set_run_font(r, size=12)
    return p

def warn_block(tag, items):
    """警告块（危险/警告/注意/注释）：以原稿图片形式为准，整块红色。
    tag ∈ {危险, 警告, 注意, 注释}；items 可 str 或 list。
    标题行：'××：' 红色加粗；条目：'●  ' 红色圆点 + 红色正文，悬挂缩进。"""
    if isinstance(items, str):
        items = [items]
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    rt = p.add_run('%s：' % tag)
    set_run_font(rt, size=12, bold=True, color=RED)
    for it in items:
        pp = doc.add_paragraph()
        pp.paragraph_format.line_spacing = 1.5
        pp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pp.paragraph_format.left_indent = Cm(0.74)
        pp.paragraph_format.first_line_indent = Cm(-0.37)
        pp.paragraph_format.space_after = Pt(2)
        r0 = pp.add_run('●  ')
        set_run_font(r0, size=12, color=RED)
        rr = pp.add_run(it)
        set_run_font(rr, size=12, color=RED)
    return p

def note_line(text):
    """待确认/编者说明：楷体小字，'注：' 开头"""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.4
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.space_before = Pt(2)
    r = p.add_run(text)
    set_run_font(r, cn=KAI, size=10.5, color=(90, 90, 90))
    return p

def add_figure(filename, width_cm, caption, legend=None, ref=False):
    """插图 + 图题（图下居中）。ref=True 时加'参考示意图'说明行"""
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    run = p.add_run()
    run.add_picture(os.path.join(FIG, filename), width=Cm(width_cm))
    cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(4)
    cap.paragraph_format.space_after = Pt(2 if legend else 8)
    rc = cap.add_run(caption)
    set_run_font(rc, size=10.5, bold=True)
    if legend:
        lg = doc.add_paragraph(); lg.alignment = WD_ALIGN_PARAGRAPH.CENTER
        lg.paragraph_format.space_after = Pt(8)
        rl = lg.add_run(legend)
        set_run_font(rl, size=9)
    if ref:
        rf = doc.add_paragraph(); rf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rf.paragraph_format.space_after = Pt(8)
        rr = rf.add_run('（参考示意图，正式版须替换为本车照片或三维图）')
        set_run_font(rr, cn=KAI, size=9, color=(120, 120, 120))

# ---- 待确认事项表（文末） ----
def add_pending_table(rows, heads=('序号', '待确认事项', '初稿处理方式', '对应小节')):
    """rows: list of (str, str, str, str)；自动套表头浅灰/居中/禁止行拆分/跨页重复表头"""
    table = doc.add_table(rows=1, cols=len(heads))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = [Cm(1.1), Cm(6.2), Cm(6.4), Cm(2.3)]
    hdr = table.rows[0].cells
    for c, t in zip(hdr, heads):
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(t); set_run_font(r, cn=HEI, size=10.5, bold=True)
        tcPr = c._tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:fill'), 'D9D9D9')
        tcPr.append(shd)
    for row in rows:
        cells = table.add_row().cells
        for i, (c, val) in enumerate(zip(cells, row)):
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i in (0, len(heads) - 1) else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val); set_run_font(r, size=10.5)
    fix_tr_props(table)
    for r_ in table.rows:
        for i, c in enumerate(r_.cells):
            c.width = widths[i]
            tcPr = c._tc.get_or_add_tcPr()
            mar = OxmlElement('w:tcMar')
            for side, v in (('top', '60'), ('bottom', '60'), ('start', '108'), ('end', '108')):
                e = OxmlElement('w:' + side); e.set(qn('w:w'), v); e.set(qn('w:type'), 'dxa'); mar.append(e)
            tcPr.append(mar)
    for r_ in table.rows:
        for c in r_.cells:
            fix_tcpr_order(c)
    return table

def fix_tcpr_order(cell):
    """按 OOXML schema 顺序重排 w:tcPr 子元素（audit 报 E_*TC*ORDER 时调用）"""
    tcPr = cell._tc.get_or_add_tcPr()
    order = ['w:tcW', 'w:gridSpan', 'w:hMerge', 'w:vMerge',
             'w:tcBorders', 'w:shd', 'w:noWrap', 'w:tcMar',
             'w:textDirection', 'w:tcFitText', 'w:vAlign']
    found = {}
    for tag in order:
        el = tcPr.find(qn(tag))
        if el is not None:
            found[tag] = el
            tcPr.remove(el)
    for tag in order:
        if tag in found:
            tcPr.append(found[tag])

def fix_tr_props(tbl):
    """表头跨页重复 + 所有行禁止跨页拆分（cantSplit 须在 tblHeader 之前）"""
    for idx, row in enumerate(tbl.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement('w:cantSplit'))
        if idx == 0:
            th = OxmlElement('w:tblHeader'); th.set(qn('w:val'), 'true')
            trPr.append(th)

# ================= 正文（示例骨架，须按 writing-style.md 重写） =================
h(1, '%s  <小节标题>' % SECTION_NO)
body('本节介绍……（引言：范围 + 定位）')

h(2, '%s.1  <分节一>' % SECTION_NO)
body('正文……（图 %d）' % (FIG_START,))
add_figure('fig%d.png' % FIG_START, 14.5,
           '图 %d  <图题>' % FIG_START,
           '1.×××  2.×××  3.×××')

h(2, '%s.2  <分节二>' % SECTION_NO)
step_item('1.', '操作步骤一……')
warn_block('警告', ['警告内容……'])
note_line('注：……以实车为准，待工程确认后补充。')

h(2, '附：初稿待确认事项（供评审与工程确认）')
body('以下事项目前缺乏本车正式资料佐证，初稿中已按行业通用方式编写并在正文相应位置标注；正式定稿前请逐项确认并替换相关内容、图片。', indent=False)
add_pending_table([
    ('1', '<待确认事项>', '<初稿处理方式>', '%s.1' % SECTION_NO),
])

doc.save(OUTPATH)
print('SAVED:', OUTPATH)
