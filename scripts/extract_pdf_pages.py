# -*- coding: utf-8 -*-
"""提取 PDF 指定页的文字并渲染页面 PNG（用于竞品文档章节提取）。

用法：
  python extract_pdf_pages.py <pdf路径> --pages 64 65 66 [--outdir <输出目录>]

输出：<输出目录>/<书文件名>_p64.txt 与 _p64.png；页码为 PDF 物理页序（1 起）。
依赖：pymupdf（import fitz；deprecation 警告可忽略）。
"""
import argparse
import os
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf')
    ap.add_argument('--pages', nargs='+', type=int, required=True)
    ap.add_argument('--outdir', default=None)
    ap.add_argument('--dpi', type=int, default=150)
    args = ap.parse_args()

    pdf = os.path.abspath(args.pdf)
    if not os.path.exists(pdf):
        sys.exit('PDF 不存在: ' + pdf)
    outdir = os.path.abspath(args.outdir) if args.outdir else os.path.dirname(pdf)
    os.makedirs(outdir, exist_ok=True)

    try:
        import fitz  # pymupdf
    except ImportError:
        sys.exit('缺少 pymupdf：pip install pymupdf')

    stem = os.path.splitext(os.path.basename(pdf))[0]
    doc = fitz.open(pdf)
    total = doc.page_count
    for pno in args.pages:
        if pno < 1 or pno > total:
            print('跳过越界页码 %d（共 %d 页）' % (pno, total), file=sys.stderr)
            continue
        page = doc[pno - 1]
        text = page.get_text('text')
        txt_path = os.path.join(outdir, '%s_p%d.txt' % (stem, pno))
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write('===== %s 第 %d 页 =====\n' % (stem, pno))
            f.write(text)
        pix = page.get_pixmap(dpi=args.dpi)
        png_path = os.path.join(outdir, '%s_p%d.png' % (stem, pno))
        pix.save(png_path)
        print('OK p%d -> %s / %s' % (pno, txt_path, png_path))
    doc.close()


if __name__ == '__main__':
    main()
