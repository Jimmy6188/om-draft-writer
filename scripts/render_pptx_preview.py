# -*- coding: utf-8 -*-
"""pptx 近似渲染器（PowerPoint COM 导出被环境限制时的替代验收手段）。

从生成的 pptx 读取真实形状几何与文本，用 PIL 画出接近实际的页面，
用于检查：文字溢出栏宽、图片压字、图注位置、跨栏跨页接续。

用法：python render_pptx_preview.py <pptx> <输出目录>
"""
import os, sys, math
from pptx import Presentation
from pptx.util import Emu
from PIL import Image, ImageDraw, ImageFont

FONTS = {
    ("宋体", False): r'C:\Windows\Fonts\simsun.ttc',
    ("宋体", True): r'C:\Windows\Fonts\simhei.ttf',
    ("黑体", False): r'C:\Windows\Fonts\simhei.ttf',
    ("黑体", True): r'C:\Windows\Fonts\simhei.ttf',
    ("楷体", False): r'C:\Windows\Fonts\simkai.ttf',
    ("楷体", True): r'C:\Windows\Fonts\simhei.ttf',
}
SCALE = 140  # px per inch


def font_for(name, bold, size_pt):
    path = FONTS.get((name, bold)) or FONTS[("宋体", False)]
    try:
        return ImageFont.truetype(path, int(size_pt / 72.0 * SCALE))
    except Exception:
        return ImageFont.truetype(r'C:\Windows\Fonts\simhei.ttf', int(size_pt / 72.0 * SCALE))


def rgb(color, default=(31, 35, 41)):
    try:
        if color and color.type is not None:
            return tuple(color.rgb)
    except Exception:
        pass
    return default


def wrap(draw, text, font, max_w):
    """按像素宽度折行（中文逐字，西文按空格）"""
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        t = cur + ch
        if draw.textlength(t, font=font) > max_w and cur:
            lines.append(cur); cur = ch
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def render(pptx, outdir):
    os.makedirs(outdir, exist_ok=True)
    prs = Presentation(pptx)
    W = int(prs.slide_width / 914400 * SCALE)
    H = int(prs.slide_height / 914400 * SCALE)
    issues = []
    for idx, slide in enumerate(prs.slides, 1):
        img = Image.new("RGB", (W, H), (255, 255, 255))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W - 1, H - 1], outline=(200, 200, 200), width=2)
        for sh in slide.shapes:
            L = sh.left / 914400 * SCALE; T = sh.top / 914400 * SCALE
            Wd = sh.width / 914400 * SCALE; Ht = sh.height / 914400 * SCALE
            if sh.shape_type == 13:  # picture
                try:
                    blob = sh.image.blob
                    import io
                    pim = Image.open(io.BytesIO(blob)).convert("RGB")
                    pim = pim.resize((max(1, int(Wd)), max(1, int(Ht))))
                    img.paste(pim, (int(L), int(T)))
                except Exception as e:
                    d.rectangle([L, T, L + Wd, T + Ht], outline=(255, 0, 0), width=2)
                continue
            if not sh.has_text_frame:
                continue
            tf = sh.text_frame
            if not tf.text.strip():
                continue
            # 逐段落绘制
            y = T
            for p in tf.paragraphs:
                runs = p.runs
                if not runs:
                    continue
                r = runs[0]
                fname = r.font.name or "宋体"
                fsize = (r.font.size.pt if r.font.size else 12)
                fbold = bool(r.font.bold)
                col = rgb(r.font.color)
                fnt = font_for(fname, fbold, fsize)
                text = "".join(x.text for x in runs)
                maxw = max(10, int(Wd))
                lines = wrap(d, text, fnt, maxw)
                lh = int(fsize / 72.0 * SCALE * 1.45)
                if p.alignment is not None and str(p.alignment).startswith("CENTER"):
                    for ln in lines:
                        tw = d.textlength(ln, font=fnt)
                        d.text((L + (maxw - tw) / 2, y), ln, fill=col, font=fnt)
                        y += lh
                else:
                    for ln in lines:
                        d.text((L, y), ln, fill=col, font=fnt)
                        y += lh
                y += int(6 / 72.0 * SCALE)
            # 溢出检测
            if y > T + Ht + 6:
                issues.append(f"slide{idx}: 文本框内容超出框高（估 {y - T:.0f}px > {Ht:.0f}px）: {tf.text[:30]!r}")
            if y > H:
                issues.append(f"slide{idx}: 内容超出页面下边界: {tf.text[:30]!r}")
            if L < -1 or L + Wd > W + 1:
                issues.append(f"slide{idx}: 文本框超出页面: {tf.text[:30]!r}")
        out = os.path.join(outdir, f"slide{idx}.png")
        img.save(out)
        print("rendered:", out)
    if issues:
        print("\n--- 几何问题 ---")
        for x in issues:
            print(" *", x)
    else:
        print("\n几何检查：无溢出/越界问题")


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
