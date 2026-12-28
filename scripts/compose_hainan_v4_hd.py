#!/usr/bin/env python3
"""重制原生 2304x1728 超清印刷母版 v4-hd-final.png。

核心改进：
1. 以原生 2304x1728 的 v2-final.png 为超清底图，保留锐利的大标题、正屋、细节框标题与插画、
   手写体底部标题、结语以及底部 5 条 3+2 矢量胶囊。
2. 局部无损移植 v4-ai.jpg 的整齐「人」字形山墙（仅五边形檐下石墙内侧，LANCZOS 2x + 轻度锐化）。
3. 将全图所有小字（5 个细节框底部说明、右上角两行小字、右下角免责声明）统一用系统高清中文字体
   STHeiti Medium 矢量重排，彻底消除 AI 放大产生的糊字与畸变字（垒、檐、精、确、紧等）。
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent.parent
V2_PATH = ROOT / "hainan" / "assets" / "v2-final.png"
V4_AI_PATH = ROOT / "hainan" / "assets" / "v4-ai.jpg"
OUT_PATH = ROOT / "hainan" / "assets" / "v4-hd-final.png"

FONT_HEITI_MEDIUM = "/System/Library/Fonts/STHeiti Medium.ttc"
FONT_HEITI_INDEX = 1  # Heiti SC Medium
INK_COLOR = (22, 18, 14)

RESAMPLE_LANCZOS = getattr(Image, "Resampling", Image).LANCZOS

# 右图山墙檐下五边形精确坐标（与 build_gable_guide.py 保持一致）
GABLE_POLY = [
    (1332, 899),
    (1332, 563),
    (1745, 367),
    (2158, 565),
    (2158, 899),
]


def make_paper_patch(src: Image.Image, src_box: tuple[int, int, int, int], width: int, height: int) -> Image.Image:
    """镜像平铺真实无字纸纹条带，避免纯色色块补丁。"""
    strip = src.crop(src_box).convert("RGB")
    sw, sh = strip.size
    tile = Image.new("RGB", (width, height))
    y = 0
    row_idx = 0
    while y < height:
        x = 0
        col_idx = 0
        while x < width:
            part = strip
            if col_idx % 2 == 1:
                part = part.transpose(Image.FLIP_LEFT_RIGHT)
            if row_idx % 2 == 1:
                part = part.transpose(Image.FLIP_TOP_BOTTOM)
            tile.paste(part, (x, y))
            x += sw
            col_idx += 1
        y += sh
        row_idx += 1
    return tile


def paste_with_feather(dst: Image.Image, patch: Image.Image, xy: tuple[int, int], feather: int = 5) -> None:
    if feather <= 0:
        dst.paste(patch, xy)
        return
    mask = Image.new("L", patch.size, 0)
    md = ImageDraw.Draw(mask)
    inset = feather
    md.rectangle((inset, inset, max(inset, patch.width - inset - 1), max(inset, patch.height - inset - 1)), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=feather / 2.0))
    dst.paste(patch, xy, mask)


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: tuple[int, int, int, int],
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int] = INK_COLOR,
) -> None:
    x0, y0, x1, y1 = box
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = x0 + (x1 - x0 - tw) / 2.0 - bbox[0]
    ty = y0 + (y1 - y0 - th) / 2.0 - bbox[1]
    draw.text((tx, ty), text, font=font, fill=fill)


def draw_right_aligned_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    x_right: int,
    y_box: tuple[int, int],
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int] = INK_COLOR,
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    y0, y1 = y_box
    tx = x_right - tw - bbox[0]
    ty = y0 + (y1 - y0 - th) / 2.0 - bbox[1]
    draw.text((tx, ty), text, font=font, fill=fill)


def build_v4_hd() -> None:
    base = Image.open(V2_PATH).convert("RGB")
    v4_up = Image.open(V4_AI_PATH).convert("RGB").resize(base.size, RESAMPLE_LANCZOS)

    # 1. 局部无损移植 v4-ai 的整齐「人」字形山墙石墙内部（仅屋檐下沿五边形内）
    v4_sharp = v4_up.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=3))
    poly_mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(poly_mask).polygon(GABLE_POLY, fill=255)
    poly_mask = poly_mask.filter(ImageFilter.GaussianBlur(radius=1.4))
    base.paste(v4_sharp, (0, 0), poly_mask)
    # 轻微重勾山墙左右外边与底边暗墨线，保持原生 2304x1728 锐利轮廓
    ImageDraw.Draw(base).line(
        [(1332, 563), (1332, 899), (2158, 899), (2158, 565)],
        fill=(32, 28, 24),
        width=3,
    )

    draw = ImageDraw.Draw(base)

    # 2. 统一高清重排 5 个细节框底部说明（统一字号 28px，确保框 4 15 字两侧留白充足不碰框）
    #    内框精确 x 范围（实测竖边框：115/491, 530/912, 950/1335, 1374/1835, 1835/2200）
    caption_font = ImageFont.truetype(FONT_HEITI_MEDIUM, 28, index=FONT_HEITI_INDEX)
    # 先用各自框内无字纸纹块清理旧文字
    boxes = [
        # (inner_x0, inner_x1, clear_box, sample_strip_box, text)
        (115, 491, (124, 1261, 480, 1313), (124, 1266, 154, 1310), "垫高木柱，防潮防虫。"),
        (530, 912, (542, 1261, 900, 1313), (540, 1266, 570, 1310), "就地取材，交错垒筑。"),
        (950, 1335, (964, 1261, 1322, 1313), (964, 1266, 1020, 1310), "利于排水。"),
        (1374, 1835, (1382, 1261, 1826, 1313), (1400, 1254, 1445, 1266), "开窗较小，利于防风，通风采光。"),
        (1835, 2200, (1846, 1261, 2190, 1313), (1844, 1266, 1864, 1310), "屋檐下储水，方便使用。"),
    ]
    for ix0, ix1, cbox, sbox, text in boxes:
        patch = make_paper_patch(base, sbox, cbox[2] - cbox[0], cbox[3] - cbox[1])
        paste_with_feather(base, patch, (cbox[0], cbox[1]), feather=4)
        draw_centered_text(draw, text, (ix0, 1268, ix1, 1306), caption_font, fill=INK_COLOR)

    # 3. 高清重排右上角山墙小字（保留上方原生手写体「人字形山墙」，仅替换下方两行）
    #    原 bbox: "石块抬升，咬合更紧。" (1914,297,2215,336), "（仅部分民居）" (1998,344,2185,381)
    #    无字背景采样自右上干净纸面 (2120, 130, 2230, 195)
    g_clear = (1904, 289, 2228, 389)
    g_patch = make_paper_patch(base, (2060, 120, 2210, 185), g_clear[2] - g_clear[0], g_clear[3] - g_clear[1])
    paste_with_feather(base, g_patch, (g_clear[0], g_clear[1]), feather=5)

    gable_font = ImageFont.truetype(FONT_HEITI_MEDIUM, 31, index=FONT_HEITI_INDEX)
    draw_centered_text(draw, "石块抬升，咬合更紧。", (1904, 294, 2228, 336), gable_font, fill=INK_COLOR)
    draw_centered_text(draw, "（仅部分民居）", (1904, 342, 2228, 384), gable_font, fill=INK_COLOR)

    # 4. 高清重排右下角免责声明（原 bbox: 1675,1594,2200,1629）
    #    无字背景采样自底部右侧空白纸面 (1200, 1590, 1550, 1635)
    d_clear = (1620, 1584, 2214, 1640)
    d_patch = make_paper_patch(base, (1200, 1588, 1550, 1636), d_clear[2] - d_clear[0], d_clear[3] - d_clear[1])
    paste_with_feather(base, d_patch, (d_clear[0], d_clear[1]), feather=5)

    disclaimer_font = ImageFont.truetype(FONT_HEITI_MEDIUM, 29, index=FONT_HEITI_INDEX)
    draw_right_aligned_text(
        draw,
        "示意图｜参考海南日报等资料，非精确复原。",
        x_right=2201,
        y_box=(1590, 1632),
        font=disclaimer_font,
        fill=INK_COLOR,
    )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    base.save(OUT_PATH, format="PNG", optimize=True)
    print(f"Saved: {OUT_PATH} ({base.size[0]}x{base.size[1]}px)")


if __name__ == "__main__":
    build_v4_hd()
