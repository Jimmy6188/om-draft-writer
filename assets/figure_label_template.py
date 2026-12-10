# -*- coding: utf-8 -*-
"""PIL 编号标注函数模板：在实车照片/3D 截图上画圆圈编号与引导线。

使用方法：复制本文件为 make_figures_<小节>.py，设置 FONT/素材路径，按图逐张标注；
标注后必须 Read 检查（标注点位置、引导线不遮挡主体、文字不出界）。
jfif 素材先经 scripts/jfif_to_png.py 转 PNG 再打开。
"""
from PIL import Image, ImageDraw, ImageFont
import os

FONT = r'C:\Windows\Fonts\simhei.ttf'   # Windows 黑体；macOS/Linux 需换成可用中文字体路径

def label(d, x, y, n, r=22, fs=26):
    """在 (x, y) 画圆圈并写入编号 n"""
    f = ImageFont.truetype(FONT, fs)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=(0, 0, 0), width=3)
    bb = d.textbbox((0, 0), str(n), font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text((x - w / 2 - bb[0], y - h / 2 - bb[1]), str(n), fill=(0, 0, 0), font=f)

def leader(d, pts, n, lx=None, ly=None, r=22, fs=26):
    """引导线 + 端点小圆点 + 标签；pts 形如 [(标注点), (折点1), ...]，末点为标签位置
    也可显式传 lx, ly 指定标签坐标（避免引导线末端压标签）"""
    d.line(pts, fill=(0, 0, 0), width=4, joint='curve')
    px, py = pts[0]
    d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(0, 0, 0))
    ex, ey = (lx, ly) if lx is not None else pts[-1]
    label(d, ex, ey, n, r, fs)

def crop_zoom(src, box, scale, dst):
    """裁剪 (x, y, w, h) 区域并放大 scale 倍，另存为局部细节图"""
    im = Image.open(src).convert('RGB')
    ox, oy, cw, ch = box
    crop = im.crop((ox, oy, ox + cw, oy + ch)).resize((cw * scale, ch * scale), Image.LANCZOS)
    crop.save(dst)
    return crop.size

def scale_pt(orig_w, ref_w):
    """坐标缩放：将参考分辨率 ref_w 下的坐标映射到实际原图宽度 orig_w"""
    s = orig_w / float(ref_w)
    return lambda x, y: (int(x * s), int(y * s))

# ============ 示例：单图标注 ============
# im = Image.open(SRC).convert('RGB')
# d = ImageDraw.Draw(im)
# leader(d, [(x, y), (折点x, 折点y), (标签x, 标签y)], 1, 标签x, 标签y, r=34, fs=40)
# im.save(OUT_PNG)

# ============ 示例：裁剪放大 + 局部标注 ============
# size = crop_zoom(SRC, (470, 330, 300, 230), 3, TMP_PNG)
# im3 = Image.open(TMP_PNG).convert('RGB')
# d3 = ImageDraw.Draw(im3)
# # 局部坐标 = (原图坐标 - 裁剪原点) * scale
# leader(d3, [((628-470)*3, (472-330)*3), (200, 300)], 1, 260, 330, r=32, fs=38)
# im3.save(OUT_PNG)

print('template ready')
