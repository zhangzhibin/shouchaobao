#!/usr/bin/env python3
"""通用 4:3（2304x1728）淡彩科普手抄报合成引擎（配置驱动，零案例硬编码）。

工作方式：
1. 读取 JSON 配置文件（见 templates/poster-config.example.json）。
2. 使用内置复古纸纹底图（resources/paper-vintage-tile.png）镜像平铺生成 2304x1728 画布与细边框。
3. 对纯白底无字插画自动裁白边、拉白压缩微灰底，并通过 ImageChops.multiply 正片叠底无缝融纸。
   - 支持双联主图自动扫描纯白零像素列裁切（split_pair: "left" / "right"）。
   - 支持 2x2 细节图网格自动扫描纯白分界列裁切（grid_2x2_cell: 0..3）。
   - 也支持直接指定独立单图或自定义比例裁切 crop_frac: [x0, y0, x1, y1]。
4. 使用系统高清中文字体在原生 2304x1728 上矢量渲染全部标题、卡片说明、底部 3+2 胶囊与页脚声明。
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont


SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PAPER_TILE = SKILL_ROOT / "resources" / "paper-vintage-tile.png"

RESAMPLE_LANCZOS = getattr(Image, "Resampling", Image).LANCZOS

DEFAULT_SONGTI = "/System/Library/Fonts/Supplemental/Songti.ttc"
DEFAULT_HEITI = "/System/Library/Fonts/STHeiti Medium.ttc"
FALLBACK_CJK_FONTS = [
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Medium.ttc",
]

INK_DARK = (20, 16, 12)
INK_BODY = (24, 20, 16)


def load_font(path: str, size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    candidates = [(path, index)] + [(fp, 0) for fp in FALLBACK_CJK_FONTS]
    for fp, idx in candidates:
        if Path(fp).is_file():
            try:
                return ImageFont.truetype(fp, size, index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(fp, size, index=0)
                except Exception:
                    continue
    raise FileNotFoundError(f"No usable CJK font found (tried {path} and system fallbacks).")


def make_vintage_paper(width: int, height: int, tile_path: Path | None) -> Image.Image:
    if tile_path and tile_path.is_file():
        strip = Image.open(tile_path).convert("RGB")
        sw, sh = strip.size
        paper = Image.new("RGB", (width, height))
        y = 0
        row = 0
        while y < height:
            x = 0
            col = 0
            while x < width:
                part = strip
                if col % 2 == 1:
                    part = part.transpose(Image.FLIP_LEFT_RIGHT)
                if row % 2 == 1:
                    part = part.transpose(Image.FLIP_TOP_BOTTOM)
                paper.paste(part, (x, y))
                x += sw
                col += 1
            y += sh
            row += 1
        return paper
    return Image.new("RGB", (width, height), (242, 237, 231))


def lift_white_bg(img: Image.Image, lo: int = 228, hi: int = 246) -> Image.Image:
    """将纯白底插画中接近纯白的压缩微灰平滑推至 255，保证正片叠底无灰框。"""
    lut = []
    for i in range(256):
        if i <= lo:
            lut.append(i)
        elif i >= hi:
            lut.append(255)
        else:
            t = (i - lo) / (hi - lo)
            lut.append(round(lo + t * (255 - lo)))
    return img.convert("RGB").point(lut * 3)


def auto_trim_white(img: Image.Image, thr: int = 244, pad: int = 6) -> Image.Image:
    rgb = img.convert("RGB")
    w, h = rgb.size
    pix = rgb.load()
    min_x, min_y, max_x, max_y = w, h, -1, -1
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r, g, b = pix[x, y]
            if r < thr or g < thr or b < thr:
                if x < min_x:
                    min_x = x
                if y < min_y:
                    min_y = y
                if x > max_x:
                    max_x = x
                if y > max_y:
                    max_y = y
    if max_x < min_x:
        return rgb
    return rgb.crop((
        max(0, min_x - pad),
        max(0, min_y - pad),
        min(w, max_x + pad + 1),
        min(h, max_y + pad + 1),
    ))


def find_cleanest_split_x(img: Image.Image, x_lo: float, x_hi: float, y_lo: float = 0.0, y_hi: float = 1.0) -> int:
    """在指定水平比例区间内查找非白像素最少的纯白分界列，防止相邻拼图串边。"""
    rgb = img.convert("RGB")
    w, h = rgb.size
    pix = rgb.load()
    y0, y1 = int(h * y_lo), int(h * y_hi)
    best_x = round(w * (x_lo + x_hi) / 2.0)
    best_cnt = 10**9
    for x in range(int(w * x_lo), int(w * x_hi)):
        cnt = sum(1 for y in range(y0, y1, 2) if min(pix[x, y]) < 244)
        if cnt < best_cnt:
            best_cnt = cnt
            best_x = x
            if cnt == 0:
                break
    return best_x


def find_cleanest_split_y(img: Image.Image, y_lo: float, y_hi: float) -> int:
    rgb = img.convert("RGB")
    w, h = rgb.size
    pix = rgb.load()
    best_y = round(h * (y_lo + y_hi) / 2.0)
    best_cnt = 10**9
    for y in range(int(h * y_lo), int(h * y_hi)):
        cnt = sum(1 for x in range(0, w, 2) if min(pix[x, y]) < 244)
        if cnt < best_cnt:
            best_cnt = cnt
            best_y = y
            if cnt == 0:
                break
    return best_y


def resolve_path(base_dir: Path, raw_path: str) -> Path:
    p = Path(raw_path)
    return p if p.is_absolute() else (base_dir / p).resolve()


def load_art_spec(spec: dict[str, Any], base_dir: Path) -> Image.Image:
    """根据配置加载并裁切单个插画（支持单图、双联自动切分、2x2 网格自动切分、crop_frac）。"""
    img_path = resolve_path(base_dir, spec["image"])
    img = Image.open(img_path).convert("RGB")
    w, h = img.size

    if "crop_frac" in spec and spec["crop_frac"]:
        fx0, fy0, fx1, fy1 = spec["crop_frac"]
        return img.crop((round(w * fx0), round(h * fy0), round(w * fx1), round(h * fy1)))

    if "split_pair" in spec:
        sx = find_cleanest_split_x(img, 0.42, 0.58)
        if spec["split_pair"] == "left":
            return img.crop((0, 0, sx, h))
        return img.crop((sx, 0, w, h))

    if "grid_2x2_cell" in spec:
        cell = int(spec["grid_2x2_cell"])
        mid_y = find_cleanest_split_y(img, 0.44, 0.56)
        if cell in (0, 1):
            sx = find_cleanest_split_x(img, 0.42, 0.58, 0.0, mid_y / h)
            return img.crop((0, 0, sx, mid_y)) if cell == 0 else img.crop((sx, 0, w, mid_y))
        sx = find_cleanest_split_x(img, 0.42, 0.58, mid_y / h, 1.0)
        return img.crop((0, mid_y, sx, h)) if cell == 2 else img.crop((sx, mid_y, w, h))

    return img


def paste_watercolor_multiply(
    canvas: Image.Image,
    art: Image.Image,
    target_box: tuple[int, int, int, int],
    valign: str = "center",
    sharpen: bool = False,
) -> tuple[int, int, int, int]:
    trimmed = auto_trim_white(art)
    cleaned = lift_white_bg(trimmed, lo=228, hi=246)
    x0, y0, x1, y1 = target_box
    bw, bh = x1 - x0, y1 - y0
    scale = min(bw / cleaned.width, bh / cleaned.height)
    nw = max(1, round(cleaned.width * scale))
    nh = max(1, round(cleaned.height * scale))
    resized = cleaned.resize((nw, nh), RESAMPLE_LANCZOS)
    if sharpen:
        resized = resized.filter(ImageFilter.UnsharpMask(radius=1.0, percent=45, threshold=3))

    px = x0 + (bw - nw) // 2
    if valign == "bottom":
        py = y1 - nh
    elif valign == "top":
        py = y0
    else:
        py = y0 + (bh - nh) // 2

    region = canvas.crop((px, py, px + nw, py + nh))
    blended = ImageChops.multiply(region, resized)
    canvas.paste(blended, (px, py))
    return (px, py, px + nw, py + nh)


def normalize_text(text: str) -> str:
    """规范化部分系统宋体缺字的符号（如日文片假名中点 U+30FB -> 标准中点 U+00B7）。"""
    return text.replace("\u30fb", "\u00b7")


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: tuple[int, int, int, int],
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int] | tuple[int, int, int] = INK_BODY,
) -> None:
    text = normalize_text(text)
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = x0 + (x1 - x0 - tw) / 2.0 - bb[0]
    ty = y0 + (y1 - y0 - th) / 2.0 - bb[1]
    draw.text((tx, ty), text, font=font, fill=fill)


def compose_from_config(cfg: dict[str, Any], base_dir: Path, output_override: Path | None = None) -> Path:
    style = cfg.get("style", {})
    canvas_w = int(style.get("canvas_width", 2304))
    canvas_h = int(style.get("canvas_height", 1728))

    paper_raw = style.get("paper_tile")
    paper_tile = resolve_path(base_dir, paper_raw) if paper_raw else DEFAULT_PAPER_TILE
    canvas = make_vintage_paper(canvas_w, canvas_h, paper_tile)

    # 1. 外边框
    frame_overlay = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    ImageDraw.Draw(frame_overlay).rectangle(
        (54, 48, canvas_w - 54, canvas_h - 51),
        outline=(194, 184, 172, 235),
        width=3,
    )
    canvas = Image.alpha_composite(canvas.convert("RGBA"), frame_overlay).convert("RGB")

    # 字体配置
    songti_path = style.get("title_font", DEFAULT_SONGTI)
    heiti_path = style.get("body_font", DEFAULT_HEITI)
    font_title = load_font(songti_path, int(style.get("title_size", 108)), index=0)
    font_sub = load_font(songti_path, int(style.get("subtitle_size", 48)), index=1)
    font_sec = load_font(songti_path, int(style.get("section_size", 46)), index=1)
    font_card_title = load_font(songti_path, int(style.get("card_title_size", 38)), index=1)
    font_closing = load_font(songti_path, int(style.get("closing_size", 42)), index=1)

    font_gable_title = load_font(songti_path, int(style.get("right_label_title_size", 44)), index=1)
    font_gable_sub = load_font(heiti_path, int(style.get("right_label_sub_size", 30)), index=1)
    font_card_cap = load_font(heiti_path, int(style.get("card_caption_size", 28)), index=1)
    font_pill = load_font(heiti_path, int(style.get("pill_size", 33)), index=1)
    font_disc = load_font(heiti_path, int(style.get("disclaimer_size", 28)), index=1)

    # 2. 顶部主副标题
    draw = ImageDraw.Draw(canvas)
    draw.text((112, 92), normalize_text(cfg["title"]), font=font_title, fill=INK_DARK)
    if cfg.get("subtitle"):
        draw.text((116, 222), normalize_text(cfg["subtitle"]), font=font_sub, fill=(28, 24, 20))

    # 3. 上排主图（支持双主图 left + right）
    hero = cfg.get("hero", {})
    if "left" in hero:
        left_art = load_art_spec(hero["left"], base_dir)
        lbox = tuple(hero["left"].get("box", [108, 320, 1195, 904]))
        paste_watercolor_multiply(canvas, left_art, lbox, valign=hero["left"].get("valign", "bottom"), sharpen=hero["left"].get("sharpen", True))
    if "right" in hero:
        right_art = load_art_spec(hero["right"], base_dir)
        rbox = tuple(hero["right"].get("box", [1240, 340, 2180, 904]))
        paste_watercolor_multiply(canvas, right_art, rbox, valign=hero["right"].get("valign", "bottom"), sharpen=hero["right"].get("sharpen", True))

    # 右上角副图说明
    rlabel = hero.get("right_label")
    if rlabel:
        draw = ImageDraw.Draw(canvas)
        lx0, lx1 = rlabel.get("x_range", [1845, 2215])
        y_cur = int(rlabel.get("y_start", 198))
        if rlabel.get("title"):
            draw_centered_text(draw, rlabel["title"], (lx0, y_cur, lx1, y_cur + 54), font_gable_title, fill=INK_DARK)
            y_cur += 62
        for line in rlabel.get("lines", []):
            draw_centered_text(draw, line, (lx0, y_cur, lx1, y_cur + 38), font_gable_sub, fill=INK_BODY)
            y_cur += 44

    # 4. 中排细节卡片（默认 1×N 等宽横排，支持 3–6 张）
    x_left, x_right = 114, canvas_w - 103
    details = cfg.get("details", [])
    if details:
        n = len(details)
        card_gap = 24
        card_w = (x_right - x_left - card_gap * (n - 1)) / float(n)
        card_y0, card_y1 = 948, 1322

        cards_overlay = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cards_overlay)
        rects = []
        for i in range(n):
            cx0 = round(x_left + i * (card_w + card_gap))
            cx1 = x_right if i == n - 1 else round(cx0 + card_w)
            rects.append((cx0, card_y0, cx1, card_y1))
            cd.rounded_rectangle(
                (cx0, card_y0, cx1, card_y1),
                radius=12,
                fill=(249, 245, 239, 105),
                outline=(192, 182, 170, 225),
                width=2,
            )
        canvas = Image.alpha_composite(canvas.convert("RGBA"), cards_overlay).convert("RGB")

        for item, (cx0, cy0, cx1, cy1) in zip(details, rects):
            if item.get("image"):
                art = load_art_spec(item, base_dir)
                art_box = (cx0 + 18, cy0 + 74, cx1 - 18, cy1 - 64)
                paste_watercolor_multiply(canvas, art, art_box, valign="center", sharpen=item.get("sharpen", False))

            draw = ImageDraw.Draw(canvas)
            draw.text((cx0 + 22, cy0 + 18), normalize_text(item["title"]), font=font_card_title, fill=INK_DARK)
            if item.get("caption"):
                draw_centered_text(draw, item["caption"], (cx0 + 8, cy1 - 52, cx1 - 8, cy1 - 14), font_card_cap, fill=INK_BODY)

    # 5. 底部总结区（标题 + 两行半透明浅米色胶囊）
    bottom = cfg.get("bottom", {})
    if bottom:
        draw = ImageDraw.Draw(canvas)
        if bottom.get("heading"):
            draw.text((x_left, 1340), normalize_text(bottom["heading"]), font=font_sec, fill=INK_DARK)

        pill_overlay = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill_overlay)
        pill_fill = (229, 219, 206, 172)
        pill_outline = (203, 190, 173, 228)
        pill_text_color = (22, 18, 14, 255)

        total_w = x_right - x_left
        gap_x, gap_y, row_h = 22, 14, 66
        rows = [r for r in (bottom.get("row1"), bottom.get("row2")) if r]
        y_start = 1410

        for r_idx, items in enumerate(rows):
            y0 = y_start + r_idx * (row_h + gap_y)
            raw_ws = [pd.textbbox((0, 0), s, font=font_pill)[2] - pd.textbbox((0, 0), s, font=font_pill)[0] for s in items]
            avail = total_w - gap_x * (len(items) - 1)
            pad_each = (avail - sum(raw_ws)) / len(items)
            cx = float(x_left)
            for idx, (s, tw) in enumerate(zip(items, raw_ws)):
                w = tw + pad_each
                rx0 = round(cx)
                rx1 = x_right if idx == len(items) - 1 else round(cx + w)
                pd.rounded_rectangle((rx0, y0, rx1, y0 + row_h), radius=12, fill=pill_fill, outline=pill_outline, width=2)
                draw_centered_text(pd, s, (rx0, y0, rx1, y0 + row_h), font_pill, fill=pill_text_color)
                cx += w + gap_x

        canvas = Image.alpha_composite(canvas.convert("RGBA"), pill_overlay).convert("RGB")

    # 6. 页脚结语与免责声明
    footer = cfg.get("footer", {})
    draw = ImageDraw.Draw(canvas)
    if footer.get("closing"):
        draw.text((116, 1584), normalize_text(footer["closing"]), font=font_closing, fill=INK_DARK)
    if footer.get("disclaimer"):
        disc = normalize_text(footer["disclaimer"])
        dbb = draw.textbbox((0, 0), disc, font=font_disc)
        dtw, dth = dbb[2] - dbb[0], dbb[3] - dbb[1]
        draw.text((x_right - dtw - dbb[0], 1592 + (40 - dth) / 2 - dbb[1]), disc, font=font_disc, fill=(32, 28, 24))

    out_path = output_override or resolve_path(base_dir, cfg.get("output", "assets/poster-final.png"))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG", optimize=True)
    print(f"Composed poster: {out_path} ({canvas.size[0]}x{canvas.size[1]}px)")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="根据 JSON 配置合成原生 2304x1728 科普手抄报母版 PNG。")
    parser.add_argument("config", type=Path, help="手抄报 JSON 配置文件路径")
    parser.add_argument("-o", "--output", type=Path, default=None, help="覆盖配置中的输出 PNG 路径")
    args = parser.parse_args()

    if not args.config.is_file():
        print(f"Error: config file not found: {args.config}", file=sys.stderr)
        return 1

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    compose_from_config(cfg, base_dir=args.config.resolve().parent, output_override=args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
