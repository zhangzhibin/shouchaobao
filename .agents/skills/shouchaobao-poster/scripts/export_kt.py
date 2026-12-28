#!/usr/bin/env python3
"""导出手抄报成图为 KT 板印刷用 JPG（精确物理尺寸 + DPI + 高质量 RGB）。"""

from __future__ import annotations

import argparse
from pathlib import Path
import statistics
import sys

from PIL import Image, ImageChops


RESAMPLE_LANCZOS = getattr(Image, "Resampling", Image).LANCZOS


def sample_paper_color(img: Image.Image, patch: int = 24) -> tuple[int, int, int]:
    """从图片四角采样并取中位数 RGB 作为留白纸色。"""
    w, h = img.size
    pw = max(1, min(patch, w // 4))
    ph = max(1, min(patch, h // 4))
    boxes = [
        (0, 0, pw, ph),
        (w - pw, 0, w, ph),
        (0, h - ph, pw, h),
        (w - pw, h - ph, w, h),
    ]
    rs, gs, bs = [], [], []
    rgb = img.convert("RGB")
    for box in boxes:
        crop = rgb.crop(box)
        for r, g, b in crop.getdata():
            rs.append(r)
            gs.append(g)
            bs.append(b)
    return (
        int(statistics.median(rs)),
        int(statistics.median(gs)),
        int(statistics.median(bs)),
    )


def convert_to_rgb(img: Image.Image) -> Image.Image:
    """将带透明通道或其他模式图片安全转换为 RGB。"""
    if img.mode == "RGB":
        return img
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.split()[-1])
        return bg
    return img.convert("RGB")


def whiten_paper_background(
    img: Image.Image,
    white_threshold: int | None = None,
    max_chroma: int = 18,
) -> tuple[Image.Image, int]:
    """色度保护型纸面纯白校准：仅将高亮度、低饱和度的灰/米白底纸平滑拉至严格 (255,255,255)，
    完整保留浅蓝/嫩黄/肤色等浅彩色与浅灰横格线，适合家用/办公 A4 打印机零底色省墨直打。
    """
    rgb = img.convert("RGB")
    bg_rgb = sample_paper_color(rgb)
    bg_min = min(bg_rgb)
    hi_thr = white_threshold if white_threshold is not None else max(218, min(244, bg_min - 12))
    lo_thr = max(0, hi_thr - 14)

    r, g, b = rgb.split()
    c_max = ImageChops.lighter(ImageChops.lighter(r, g), b)
    c_min = ImageChops.darker(ImageChops.darker(r, g), b)
    chroma = ImageChops.subtract(c_max, c_min)

    lut_luma = [
        0 if v <= lo_thr else (255 if v >= hi_thr else round((v - lo_thr) * 255 / (hi_thr - lo_thr)))
        for v in range(256)
    ]
    c_hi = max_chroma + 14
    lut_chroma = [
        255 if v <= max_chroma else (0 if v >= c_hi else round((c_hi - v) * 255 / (c_hi - max_chroma)))
        for v in range(256)
    ]

    luma_mask = c_min.point(lut_luma)
    chroma_mask = chroma.point(lut_chroma)
    whiten_mask = ImageChops.multiply(luma_mask, chroma_mask)
    pure_white = Image.new("RGB", rgb.size, (255, 255, 255))
    return Image.composite(pure_white, rgb, whiten_mask), hi_thr


def export_kt(
    input_path: Path,
    output_path: Path,
    width_cm: float,
    height_cm: float,
    dpi: int,
    quality: int,
    fit: str,
    pure_white: bool = False,
    white_threshold: int | None = None,
) -> None:
    target_w = round(width_cm / 2.54 * dpi)
    target_h = round(height_cm / 2.54 * dpi)

    with Image.open(input_path) as raw:
        img = convert_to_rgb(raw)
        whiten_note = ""
        if pure_white:
            img, used_thr = whiten_paper_background(img, white_threshold=white_threshold)
            whiten_note = f", pure_white(thr={used_thr})"
        src_w, src_h = img.size
        src_ratio = src_w / src_h
        dst_ratio = target_w / target_h
        ratio_diff = abs(src_ratio - dst_ratio) / dst_ratio

        if ratio_diff <= 0.01 or fit == "stretch":
            canvas = img.resize((target_w, target_h), RESAMPLE_LANCZOS)
            mode_used = "direct-resize" if ratio_diff <= 0.01 else "stretch"
        elif fit == "cover":
            scale = max(target_w / src_w, target_h / src_h)
            new_w = round(src_w * scale)
            new_h = round(src_h * scale)
            resized = img.resize((new_w, new_h), RESAMPLE_LANCZOS)
            left = (new_w - target_w) // 2
            top = (new_h - target_h) // 2
            canvas = resized.crop((left, top, left + target_w, top + target_h))
            mode_used = "cover"
        else:
            scale = min(target_w / src_w, target_h / src_h)
            new_w = round(src_w * scale)
            new_h = round(src_h * scale)
            resized = img.resize((new_w, new_h), RESAMPLE_LANCZOS)
            bg_color = (255, 255, 255) if pure_white else sample_paper_color(img)
            canvas = Image.new("RGB", (target_w, target_h), bg_color)
            left = (target_w - new_w) // 2
            top = (target_h - new_h) // 2
            canvas.paste(resized, (left, top))
            mode_used = f"contain(bg={bg_color})"

        # 二次纯白锁定，消除 LANCZOS 缩放后背景极微小的 ±1 振铃
        if pure_white:
            canvas, _ = whiten_paper_background(canvas, white_threshold=max(246, (white_threshold or 246)))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(
        output_path,
        format="JPEG",
        quality=quality,
        subsampling=0,
        optimize=True,
        dpi=(dpi, dpi),
    )

    size_kb = output_path.stat().st_size / 1024
    print(f"Input : {input_path} ({src_w}x{src_h}px)")
    print(f"Output: {output_path}")
    print(f"Print : {width_cm:g} x {height_cm:g} cm @ {dpi} DPI")
    print(f"Pixels: {target_w} x {target_h} px ({mode_used}{whiten_note}, ratio_diff={ratio_diff:.4%})")
    print(f"Format: RGB JPEG (quality={quality}, subsampling=0), {size_kb:.1f} KB")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="导出手抄报为指定 KT 板或纸张尺寸与 DPI 的印刷级 JPG。")
    parser.add_argument("input", type=Path, help="输入图片路径（PNG/JPG/WEBP 等）")
    parser.add_argument("output", type=Path, help="输出 JPG 路径")
    parser.add_argument("--width-cm", type=float, default=80.0, help="宽度（厘米），默认 80")
    parser.add_argument("--height-cm", type=float, default=60.0, help="高度（厘米），默认 60")
    parser.add_argument("--dpi", type=int, default=72, help="分辨率 DPI，默认 72（A4/A3 纸质打印建议 300）")
    parser.add_argument("--quality", type=int, default=95, help="JPEG 质量（1-100），默认 95")
    parser.add_argument(
        "--fit",
        choices=("contain", "cover", "stretch"),
        default="contain",
        help="当比例差异 > 1%% 时的适配方式，默认 contain（自动取纸色或纯白留白）",
    )
    parser.add_argument(
        "--pure-white",
        action="store_true",
        help="家用/办公白纸打印机直打模式：色度保护型纸面纯白校准至 (255,255,255)，消除底灰与白边接缝",
    )
    parser.add_argument(
        "--white-threshold",
        type=int,
        default=None,
        help="可选：手动指定纯白提亮亮度阈值（0-255，默认按四角纸色自动计算）",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.input.is_file():
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        return 1
    if args.width_cm <= 0 or args.height_cm <= 0 or args.dpi <= 0:
        print("Error: width-cm, height-cm, and dpi must be positive.", file=sys.stderr)
        return 1
    if not (1 <= args.quality <= 100):
        print("Error: quality must be between 1 and 100.", file=sys.stderr)
        return 1

    export_kt(
        input_path=args.input,
        output_path=args.output,
        width_cm=args.width_cm,
        height_cm=args.height_cm,
        dpi=args.dpi,
        quality=args.quality,
        fit=args.fit,
        pure_white=args.pure_white,
        white_threshold=args.white_threshold,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
