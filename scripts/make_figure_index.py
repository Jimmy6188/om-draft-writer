# -*- coding: utf-8 -*-
"""生成/校验配图清单（DTP 找图用）。

用法：
    python make_figure_index.py 配图目录 [--out 配图清单.csv] [--check]

行为：
    - 扫描目录内图片（png/jpg/jpeg），按文件名排序生成：序号 / 文件名 / 来源 / 对应小节
    - 来源自动推断：以 "PPT-第N页" 开头 → 客户PPT第N页；否则 → 客户UI图/自备素材
    - --check：只校验现有清单与目录是否一致（缺文件/多余文件）
"""
import sys, os, csv, argparse
from pathlib import Path

EXTS = {".png", ".jpg", ".jpeg", ".gif", ".bmp"}


def infer_source(name):
    if name.startswith("PPT-第"):
        try:
            n = name.split("第")[1].split("页")[0]
            return f"客户PPT第{n}页"
        except Exception:
            return "客户PPT"
    return "客户UI图/自备素材"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--out", default="")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    folder = Path(a.folder)
    files = sorted([p.name for p in folder.iterdir() if p.suffix.lower() in EXTS])
    out = Path(a.out) if a.out else folder / "配图清单.csv"

    if a.check:
        if not out.exists():
            sys.exit(f"清单不存在：{out}")
        with open(out, encoding="utf-8-sig") as f:
            listed = [r[1] for r in list(csv.reader(f))[1:] if len(r) > 1]
        missing = [x for x in listed if x not in files]
        extra = [x for x in files if x not in listed]
        print(f"清单 {len(listed)} 条 / 目录 {len(files)} 张")
        print("清单有但目录缺：", missing or "无")
        print("目录有但清单缺：", extra or "无")
        sys.exit(0 if not missing and not extra else 1)

    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f)
        wr.writerow(["序号", "文件名", "来源", "对应小节/说明"])
        for i, name in enumerate(files, 1):
            wr.writerow([i, name, infer_source(name), ""])
    print(f"已生成：{out}（{len(files)} 张）")


if __name__ == "__main__":
    main()
