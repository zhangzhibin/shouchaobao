#!/usr/bin/env python3
"""通用 100% 原分辨率文字与高度对齐审计拼图工具。

用法：
  # 生成 100% 局部文字检查拼图（标题、右上小字、细节框标题与说明、底部胶囊与声明）
  python3 audit_crops.py <poster.png_or_jpg> <audit_text.png>

  # 额外输出带 50px 红色水平参考线的上排双主图高度核对图（检查外观与剖面屋脊/墙高/檐高是否对齐）
  python3 audit_crops.py <poster.png_or_jpg> <audit_text.png> --hero-grid <hero_grid.png>
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from PIL import Image, ImageDraw


def build_text_audit(img: Image.Image, out_path: Path) -> None:
    w, h = img.size
    # 按相对比例适配 2304x1728 或其他 4:3 画幅
    sx, sy = w / 2304.0, h / 1728.0
    zones = [
        ("title", (round(90 * sx), round(80 * sy), round(1200 * sx), round(300 * sy))),
        ("right_label", (round(1820 * sx), round(185 * sy), round(2240 * sx), round(390 * sy))),
        ("box_titles", (round(100 * sx), round(950 * sy), round(2220 * sx), round(1035 * sy))),
        ("box_captions", (round(100 * sx), round(1255 * sy), round(2220 * sx), round(1322 * sy))),
        ("bottom_all", (round(100 * sx), round(1325 * sy), round(2220 * sx), round(1655 * sy))),
    ]

    crops = [img.crop(box) for _, box in zones]
    sheet_w = max(c.width for c in crops) + 20
    sheet_h = sum(c.height + 16 for c in crops) + 16
    sheet = Image.new("RGB", (sheet_w, sheet_h), (255, 255, 255))

    y = 12
    for c in crops:
        sheet.paste(c, (10, y))
        y += c.height + 16

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG", optimize=True)
    print(f"Saved text audit sheet: {out_path} ({sheet.size[0]}x{sheet.size[1]}px)")


def build_hero_grid(img: Image.Image, out_path: Path, step: int = 50) -> None:
    w, h = img.size
    sx, sy = w / 2304.0, h / 1728.0
    y0, y1 = round(300 * sy), round(920 * sy)
    x0, x1 = round(90 * sx), round(2220 * sx)
    strip = img.crop((x0, y0, x1, y1)).copy()
    dr = ImageDraw.Draw(strip)
    for dy in range(0, strip.height, step):
        dr.line((0, dy, strip.width, dy), fill=(220, 60, 60), width=1)
        dr.text((6, dy + 2), str(y0 + dy), fill=(190, 20, 20))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    strip.save(out_path, format="PNG", optimize=True)
    print(f"Saved hero height grid: {out_path} ({strip.size[0]}x{strip.size[1]}px)")


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 100% 原分辨率文字审计拼图与主图水平高度参考网。")
    parser.add_argument("input", type=Path, help="待审计海报路径")
    parser.add_argument("output", type=Path, help="文字审计拼图输出路径（PNG）")
    parser.add_argument("--hero-grid", type=Path, default=None, help="可选：主图 50px 水平参考网输出路径（PNG）")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Error: input image not found: {args.input}", file=sys.stderr)
        return 1

    img = Image.open(args.input).convert("RGB")
    build_text_audit(img, args.output)
    if args.hero_grid:
        build_hero_grid(img, args.hero_grid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
