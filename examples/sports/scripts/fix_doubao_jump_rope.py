#!/usr/bin/env python3
"""对豆包单绳原图 doubao-jump-rope-v2.jpg（1344x1792）做最小侵入原地精修：
- 原文件只读不覆盖，另存无损母版 assets/doubao-jump-rope-v2-fixed.png；
- 将板块一中紧跟重复行「2. 提神护眼：」下方的真实原笔迹第 4、5 行（含横格线）整体无损上移 1 格，
  并用第 6 行空白横格纸面无缝补齐原第 5 行位置；零重绘假字体，100% 保留原图画风统一感。
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


CASE_DIR = Path(__file__).resolve().parent.parent
SRC_IMG = CASE_DIR / "assets" / "doubao-jump-rope-v2.jpg"
FIXED_PNG = CASE_DIR / "assets" / "doubao-jump-rope-v2-fixed.png"


def paste_soft(dst: Image.Image, patch: Image.Image, xy: tuple[int, int], feather: int = 3) -> None:
    if feather <= 0:
        dst.paste(patch, xy)
        return
    mask = Image.new("L", patch.size, 0)
    md = ImageDraw.Draw(mask)
    md.rectangle((feather, feather, patch.width - feather - 1, patch.height - feather - 1), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=feather / 2.0))
    dst.paste(patch, xy, mask)


def main() -> None:
    orig = Image.open(SRC_IMG).convert("RGB")
    out = orig.copy()

    # 板块一内部横格实测坐标（x=148..698，严格位于左右绿框内侧安全区）：
    # 第 3 行（重复「2. 提神护眼：」）横线 y≈747
    # 第 4 行（「2. 提神护眼：课间跳一跳，放松」）横线 y≈821
    # 第 5 行（「眼睛好心情。」）横线 y≈894
    # 第 6 行（纯空白横格）横线 y≈964
    x0, x1 = 148, 698

    # 1. 取原第 4、5 行完整文字+横格带（y=758..904，高 146px），整体上移 73px 精准对齐第 3、4 格
    rows_45 = orig.crop((x0, 758, x1, 904))
    paste_soft(out, rows_45, (x0, 685), feather=2)

    # 2. 取原第 6 行干净空白横格带（y=904..977，高 73px），覆盖原第 5 行残留文字区（y=831..904）
    blank_row6 = orig.crop((x0, 904, x1, 977))
    paste_soft(out, blank_row6, (x0, 831), feather=2)

    FIXED_PNG.parent.mkdir(parents=True, exist_ok=True)
    out.save(FIXED_PNG, format="PNG", optimize=True)
    print(f"Saved fixed master PNG: {FIXED_PNG} ({out.size[0]}x{out.size[1]}px)")


if __name__ == "__main__":
    main()
