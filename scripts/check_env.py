# -*- coding: utf-8 -*-
"""依赖自检：确认本机环境满足 om-draft-writer 运行要求。

用法：python check_env.py
输出：逐项 OK / MISSING；结尾给出缺失项安装建议。不安装任何包。
"""
import importlib
import shutil
import sys

PY_DEPS = [
    ('fitz', 'pymupdf'),
    ('openpyxl', 'openpyxl'),
    ('PIL', 'Pillow'),
    ('docx', 'python-docx'),
]

def main():
    all_ok = True
    print('== Python 依赖 ==')
    for mod, pkg in PY_DEPS:
        try:
            importlib.import_module(mod)
            print('OK   %s' % pkg)
        except ImportError:
            print('MISS %s  (pip install %s)' % (pkg, pkg))
            all_ok = False

    print('== officecli（可选，docx 结构验收用）==')
    if shutil.which('officecli'):
        print('OK   officecli 在 PATH 中')
    else:
        print('MISS officecli 不在 PATH（验收走降级阶梯 b/c）')

    print('== Word COM（可选，docx 转 PDF 视觉检查用）==')
    try:
        import win32com.client  # noqa
        print('OK   pywin32 可用')
    except ImportError:
        # ps1 脚本走 New-Object -ComObject，不依赖 pywin32；只提示 PowerShell 路径
        print('INFO 未装 pywin32；转 PDF 走 scripts/convert_docx_pdf.ps1（需本机已装 Word）')

    print('== 结论 ==')
    if all_ok:
        print('核心依赖齐备，可用。')
    else:
        print('缺失核心依赖：请在隔离 venv 中安装后重试（不要全局 pip install）。')
        sys.exit(1)

if __name__ == '__main__':
    main()
