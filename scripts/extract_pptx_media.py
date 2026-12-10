# -*- coding: utf-8 -*-
"""从客户 pptx 中提取内嵌图片（按幻灯片映射，避免按文件名猜）。

用法：
    python extract_pptx_media.py 客户操作指南.pptx 输出目录 [--prefix PPT] [--min-px 200] [--map]

输出：
    1) 图片复制为 "<prefix>-第N页-<序号>.<ext>"
    2) --map 时打印/保存 页-媒体 映射表（csv），便于核对来源

说明：
    - 只取该页 rels 实际引用的 media，排除多页复用的背景图（默认按出现页数≥3 视为背景跳过）。
    - 低分辨率图（如 110×110 二维码）会给出警告：印刷需高清源图。
"""
import sys, os, csv, shutil, zipfile, tempfile, re, argparse
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("缺少 Pillow：pip install -i https://mirrors.aliyun.com/pypi/simple Pillow")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("outdir")
    ap.add_argument("--prefix", default="PPT")
    ap.add_argument("--min-px", type=int, default=200)
    ap.add_argument("--map", action="store_true")
    a = ap.parse_args()

    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(a.pptx) as z:
        z.extractall(tmp)

    slides = sorted((tmp / "ppt" / "slides").glob("slide*.xml"),
                    key=lambda p: int(re.search(r"slide(\d+)", p.name).group(1)))
    # 统计媒体被引用页数
    usage = {}
    rel_map = {}
    for sp in slides:
        rels = tmp / "ppt" / "slides" / "_rels" / (sp.name + ".rels")
        if not rels.exists():
            continue
        txt = rels.read_text(encoding="utf-8")
        media = re.findall(r'Target="[^"]*media/([^"]+)"', txt)
        n = int(re.search(r"slide(\d+)", sp.name).group(1))
        rel_map[n] = media
        for m in media:
            usage[m] = usage.get(m, 0) + 1

    rows = []
    for n, media in sorted(rel_map.items()):
        k = 0
        for m in media:
            if usage.get(m, 0) >= 3:          # 背景/母版复用图
                continue
            src = tmp / "ppt" / "media" / m
            if not src.exists():
                continue
            k += 1
            dst = out / f"{a.prefix}-第{n}页-{k}{src.suffix.lower()}"
            shutil.copy2(src, dst)
            try:
                w, h = Image.open(src).size
                warn = f"  ⚠ 分辨率低({w}×{h})，印刷需高清源图" if min(w, h) < a.min_px else ""
            except Exception:
                warn = ""
            print(f"{dst.name}  ← {m}{warn}")
            rows.append([n, m, dst.name, f"{w}x{h}" if 'w' in dir() else ""])

    if a.map:
        fp = out / "PPT媒体映射.csv"
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            wr = csv.writer(f); wr.writerow(["幻灯片页", "原媒体文件", "导出文件名", "像素"]); wr.writerows(rows)
        print("映射表：", fp)

    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
