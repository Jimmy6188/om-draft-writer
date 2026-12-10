# -*- coding: utf-8 -*-
"""生成图片缩略拼图，用于整体筛查素材（选图/裁图前的第一步）。

用法：
  python make_figure_grid.py <图片目录或文件列表> [--cols 4] [--cell 256] [--out grid.png]

输出一张网格拼图（缩略图带文件名角标），用 Read 打开快速判断哪张值得细看。
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

EXT = ('.png', '.jpg', '.jpeg', '.jfif', '.bmp')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('path')
    ap.add_argument('--cols', type=int, default=4)
    ap.add_argument('--cell', type=int, default=256)
    ap.add_argument('--out', default='grid.png')
    args = ap.parse_args()

    if os.path.isdir(args.path):
        files = [os.path.join(args.path, n) for n in sorted(os.listdir(args.path))
                 if n.lower().endswith(EXT)]
    else:
        files = [f.strip() for f in open(args.path, encoding='utf-8') if f.strip()]
    if not files:
        sys.exit('没有可用的图片')

    try:
        font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 18)
    except Exception:
        font = None

    cell, cols = args.cell, args.cols
    rows = (len(files) + cols - 1) // cols
    grid = Image.new('RGB', (cols * cell, rows * cell), (40, 40, 40))
    d = ImageDraw.Draw(grid)
    for i, f in enumerate(files):
        r, c = divmod(i, cols)
        try:
            im = Image.open(f).convert('RGB')
            im.thumbnail((cell - 8, cell - 8))
            grid.paste(im, (c * cell + 4, r * cell + 4))
            if font:
                d.text((c * cell + 6, r * cell + 6), os.path.basename(f)[:30],
                       fill=(255, 255, 0), font=font)
        except Exception as e:
            d.text((c * cell + 6, r * cell + 6), 'ERR ' + os.path.basename(f),
                   fill=(255, 0, 0), font=font if font else None)
    grid.save(args.out)
    print('GRID OK:', os.path.abspath(args.out), grid.size)


if __name__ == '__main__':
    main()
