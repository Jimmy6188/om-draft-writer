# -*- coding: utf-8 -*-
"""pptx 制作指示稿排版模板（A4 横向 · 双栏连续流 · 一步一列）。

用法：复制本文件为 build_<章节>.py，改 FIGDIR / OUT / STREAM 三处即可。
版式规则见 references/pptx-indicator-draft.md。

依赖：python-pptx、Pillow、lxml
    pip install -i https://mirrors.aliyun.com/pypi/simple python-pptx Pillow lxml
"""
import math, os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from PIL import Image
from lxml import etree

# ============ 改这里 ============
FIGDIR = r"<项目>/<章节名>_配图/"
OUT = r"<项目>/<车型>_用户手册_<章节名>_制作指示稿(占位XXX).pptx"
# ================================

PAGE_W, PAGE_H = 11.69, 8.27
MARGIN, GAP = 0.6, 0.55
TOP, BOTTOM = 0.5, 0.4
BODY_W = PAGE_W - 2 * MARGIN
COL_W = (BODY_W - GAP) / 2
COL_TOP, COL_H = TOP, PAGE_H - TOP - BOTTOM
IMG_MIN_H, IMG_CAP_H = 1.4, 0.30

RED = RGBColor(192, 0, 0)
GRAY = RGBColor(89, 89, 89)
INK = RGBColor(31, 35, 41)
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

prs = Presentation()
prs.slide_width = Inches(PAGE_W)
prs.slide_height = Inches(PAGE_H)
BLANK = prs.slide_layouts[6]


def set_font(run, name="宋体", size=12, bold=False, color=INK, highlight=None):
    f = run.font
    f.name = name; f.size = Pt(size); f.bold = bold
    f.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    if highlight:                                  # 顺序：solidFill → highlight → latin → ea
        hl = etree.SubElement(rPr, A + "highlight")
        etree.SubElement(hl, A + "srgbClr").set("val", highlight)
        latin = rPr.find(A + "latin")
        if latin is not None:
            latin.addprevious(hl)
    ea = rPr.find(A + "ea")
    if ea is None:
        ea = etree.SubElement(rPr, A + "ea")
    ea.set("typeface", name)


def para(tf, text, name="宋体", size=12, bold=False, color=INK, align=PP_ALIGN.LEFT,
         space_after=6, first=False, highlight=None, indent_hang=None):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    if indent_hang:
        pPr = p._pPr if p._pPr is not None else p._p.get_or_add_pPr()
        pPr.set("marL", str(Emu(Inches(indent_hang))))
        pPr.set("indent", str(Emu(-Inches(indent_hang))))
    r = p.add_run(); r.text = text
    set_font(r, name, size, bold, color, highlight)
    return p


def tbox(slide, x, y, w, h):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    return tf


SIZE = {"h1": 16, "h2": 14, "body": 12, "step": 12, "note": 10.5}


def est_h(kind, text, w):
    size = SIZE[kind]
    cpl = max(4, int(w / (size / 72.0)) - 1)
    lines = max(1, math.ceil(len(text) / cpl)) if text else 1
    return lines * (size / 72.0) * 1.45 + 0.10


def render(kind, text, slide, x, y, w):
    tf = tbox(slide, x, y, w, est_h(kind, text, w))
    if kind == "h1":
        para(tf, text, "黑体", 16, True, INK, first=True, space_after=10)
    elif kind == "h2":
        para(tf, text, "黑体", 14, True, INK, first=True, space_after=8)
    elif kind == "note":
        para(tf, text, "楷体", 10.5, False, GRAY, first=True)
    else:
        para(tf, text, "宋体", 12, False, INK, first=True)


def caption(slide, x, w, y, fn):
    """图下引用名称：只写文件名，黄底红字"""
    tf = tbox(slide, x - 0.05, y, w + 0.1, 0.3)
    para(tf, fn, "宋体", 9, True, RED, PP_ALIGN.CENTER, first=True, space_after=0, highlight="FFFF00")


class Flow:
    """双栏连续流：内容跨栏/跨页接续；图片按需缩小以容纳后续警示块"""

    def __init__(self):
        self.slide = None
        self.new_page()

    def new_page(self):
        self.slide = prs.slides.add_slide(BLANK)
        self.col, self.y = 0, COL_TOP

    def x(self):
        return MARGIN + self.col * (COL_W + GAP)

    def remain(self):
        return COL_TOP + COL_H - self.y

    def next_col(self):
        if self.col == 0:
            self.col, self.y = 1, COL_TOP
        else:
            self.new_page()

    def text(self, kind, text, keep_next=0.0):
        h = est_h(kind, text, COL_W)
        guard = 1.2 if kind == "h2" else (1.0 if kind == "h1" else 0.0)
        if self.remain() < h + keep_next + guard:
            self.next_col()
        if self.y + h + keep_next > COL_TOP + COL_H:
            self.next_col()
        render(kind, text, self.slide, self.x(), self.y, COL_W)
        self.y += h

    def img(self, fn, rest_after=0.0):
        path = os.path.join(FIGDIR, fn)
        ar = Image.open(path).height / Image.open(path).width
        if self.y + COL_W * ar + IMG_CAP_H + rest_after > COL_TOP + COL_H:
            avail = self.remain() - IMG_CAP_H - rest_after
            if avail >= IMG_MIN_H:
                w, h = avail / ar, avail
            else:
                self.next_col()
                avail = min(self.remain() - IMG_CAP_H, COL_H - IMG_CAP_H)
                if avail / ar < COL_W:
                    w, h = avail / ar, avail
                else:
                    w, h = COL_W, COL_W * ar
        else:
            w, h = COL_W, COL_W * ar
        self.slide.shapes.add_picture(path, Inches(self.x() + (COL_W - w) / 2), Inches(self.y), Inches(w), Inches(h))
        self.y += h
        if self.y + IMG_CAP_H > COL_TOP + COL_H:
            self.next_col()
        caption(self.slide, self.x() + (COL_W - w) / 2, w, self.y + 0.02, fn)
        self.y += IMG_CAP_H

    def warn(self, items):
        """items: [("warn_t", "注意"), ("warn_i", "条目…")]；名称不带冒号。
        条目级续排：先放警示名称，再按剩余空间放入条目；放不下才换栏，换栏时重复警示名称。"""
        title = next((t for k, t in items if k == "warn_t"), None)
        entries = [t for k, t in items if k != "warn_t"]
        th = est_h("body", title, COL_W) if title else 0.0
        i = 0
        while i < len(entries):
            avail = self.remain()
            if avail < th + est_h("body", entries[i], COL_W):
                self.next_col()
                avail = self.remain()
            take, used = [], th
            while i < len(entries):
                eh = est_h("body", entries[i], COL_W)
                if used + eh > avail:
                    break
                take.append(entries[i]); used += eh; i += 1
            if not take:
                self.next_col()
                continue
            tf = tbox(self.slide, self.x(), self.y, COL_W, used)
            first = True
            if title:
                para(tf, title, "宋体", 12, True, RED, first=True, space_after=4)
                first = False
            for t in take:
                para(tf, "●  " + t, "宋体", 12, False, RED, space_after=4, indent_hang=0.22)
            self.y += used


# ============ 内容流（改这里） ============
STREAM = []
def T(kind, text): STREAM.append(("text", kind, text))
def I(fn):         STREAM.append(("img", fn))
def W(items):      STREAM.append(("warn", items))

T("h1", "XXX　<章节标题>（章节号占位）")
T("h2", "XXX.1　<小节标题>")
T("step", "1. <一步骤句>。")
I("<图片文件名.png>")
W([("warn_t", "注意"), ("warn_i", "<警示条目，照抄规范原文>")])

# ============ 执行 ============
flow = Flow()
for idx, atom in enumerate(STREAM):
    kind, payload = atom[0], atom[1]
    if kind == "text":
        keep = IMG_MIN_H + IMG_CAP_H if idx + 1 < len(STREAM) and STREAM[idx + 1][0] == "img" else 0.0
        flow.text(payload, atom[2], keep_next=keep)
    elif kind == "img":
        rest, j = 0.0, idx + 1
        while j < len(STREAM) and STREAM[j][0] == "warn":
            rest += sum(est_h("body", t, COL_W) for _, t in STREAM[j][1]); j += 1
        flow.img(payload, rest_after=rest)
    else:
        flow.warn(payload)

# 说明：2026-11-17 起原稿不加"制作说明（给 DTP）"页，首页即正文。
# DTP 交接信息（版式、图文对应、引用名含义、不排入元素、图号体系）改在交付说明中口头给出。

prs.save(OUT)
print("saved:", OUT, "slides:", len(prs.slides._sldIdLst))
