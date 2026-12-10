# -*- coding: utf-8 -*-
"""将 jfif/jpg 素材转换为 PNG（Read 工具无法直接读取二进制 jfif，必须先转换）。

用法：
  python jfif_to_png.py <文件或目录> [--outdir <输出目录>]

目录模式：转换目录下全部 .jfif/.jpg/.jpeg；输出到 --outdir（缺省为同目录）。
"""
import argparse
import os
import sys

from PIL import Image

EXT = ('.jfif', '.jpg', '.jpeg')


def convert(src, outdir):
    im = Image.open(src).convert('RGB')
    dst = os.path.join(outdir, os.path.splitext(os.path.basename(src))[0] + '.png')
    im.save(dst, 'PNG')
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('path')
    ap.add_argument('--outdir', default=None)
    args = ap.parse_args()

    path = os.path.abspath(args.path)
    if not os.path.exists(path):
        sys.exit('路径不存在: ' + path)

    if os.path.isfile(path):
        outdir = os.path.abspath(args.outdir) if args.outdir else os.path.dirname(path)
        os.makedirs(outdir, exist_ok=True)
        print('OK ->', convert(path, outdir))
        return

    outdir = os.path.abspath(args.outdir) if args.outdir else path
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for name in sorted(os.listdir(path)):
        if name.lower().endswith(EXT):
            p = os.path.join(path, name)
            dst = convert(p, outdir)
            print('OK ->', dst)
            n += 1
    print('converted', n, 'file(s)')


if __name__ == '__main__':
    main()
