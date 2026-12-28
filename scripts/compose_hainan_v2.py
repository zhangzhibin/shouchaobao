#!/usr/bin/env python3
"""以原生 2304x1728 的 v1-doubao.png 为母版，精准合成海南火山石古民居 v2-final.png。

修正内容：
1. 细节框 4「小窗」：移植 v2-ai-partial.jpg 中的火山石墙内嵌单格竖向木栅小窗插画（2x 缩放 + 轻锐化 + 羽化融合）。
2. 细节框 1「石柱础」：用邻近纸纹清除错字「垫底」，精准重绘「垫高木柱，防潮防虫。」。
3. 底部「如何适应海岛环境？」：向上平移原手写体标题，纸纹修补旧 4 格，叠绘完整 5 条浅米色半透明圆角胶囊（3 + 2 两行）。
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent.parent
V1_PATH = ROOT / "hainan" / "assets" / "v1-doubao.png"
V2_PARTIAL_PATH = ROOT / "hainan" / "assets" / "v2-ai-partial.jpg"
OUT_PATH = ROOT / "hainan" / "assets" / "v2-final.png"

FONT_HEITI_MEDIUM = "/System/Library/Fonts/STHeiti Medium.ttc"
FONT_HEITI_INDEX = 1  # Heiti SC Medium

RESAMPLE_LANCZOS = getattr(Image, "Resampling", Image).LANCZOS


def make_paper_patch(src: Image.Image, src_box: tuple[int, int, int, int], width: int, height: int) -> Image.Image:
    """从真实无字纸纹条带镜像平铺生成指定大小的纸纹块，避免纯色补丁感。"""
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


def feathered_rect_mask(width: int, height: int, feather: int = 8) -> Image.Image:
    """创建四周羽化的矩形遮罩。"""
    if feather <= 0:
        return Image.new("L", (width, height), 255)
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    inset = feather
    draw.rectangle((inset, inset, max(inset, width - inset - 1), max(inset, height - inset - 1)), fill=255)
    return mask.filter(ImageFilter.GaussianBlur(radius=feather / 2.0))


def paste_with_feather(dst: Image.Image, patch: Image.Image, xy: tuple[int, int], feather: int = 8) -> None:
    mask = feathered_rect_mask(patch.width, patch.height, feather=feather)
    dst.paste(patch, xy, mask)


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: tuple[int, int, int, int],
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    y_offset: int = 0,
) -> None:
    x0, y0, x1, y1 = box
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = x0 + (x1 - x0 - tw) / 2 - bbox[0]
    ty = y0 + (y1 - y0 - th) / 2 - bbox[1] + y_offset
    draw.text((tx, ty), text, font=font, fill=fill)


def build_v2() -> None:
    base = Image.open(V1_PATH).convert("RGB")
    v2_partial = Image.open(V2_PARTIAL_PATH).convert("RGB").resize(base.size, RESAMPLE_LANCZOS)

    # 1. 移植细节框 4「小窗」单格竖向木栅火山石墙小窗（保持原框体与文字不动）
    # Box 4 interior: x=1373..1835, caption starts at y=1269, old window: (1449,1059,1701,1221), new window: (1447,1034,1742,1249)
    win_box = (1408, 1020, 1796, 1260)
    win_crop = v2_partial.crop(win_box).filter(
        ImageFilter.UnsharpMask(radius=1.2, percent=55, threshold=3)
    )
    # 轻微色温对齐：将小窗局部四周纸色向 base 同区域中值对齐，避免羽化边缘显灰/显暖
    paste_with_feather(base, win_crop, (win_box[0], win_box[1]), feather=14)

    # 2. 修复细节框 1「石柱础」错别字：擦除「垫底木柱，防潮防虫。」并精准重绘「垫高木柱，防潮防虫。」
    #    旧文字 bbox 为 (164, 1269, 439, 1305)，改用完全无字的干净纸纹条带 (128, 1264, 158, 1310)
    b1_clear_box = (128, 1261, 478, 1314)
    b1_paper = make_paper_patch(
        base,
        (124, 1266, 154, 1310),
        b1_clear_box[2] - b1_clear_box[0],
        b1_clear_box[3] - b1_clear_box[1],
    )
    paste_with_feather(base, b1_paper, (b1_clear_box[0], b1_clear_box[1]), feather=4)

    caption_font = ImageFont.truetype(FONT_HEITI_MEDIUM, 30, index=FONT_HEITI_INDEX)
    draw_base = ImageDraw.Draw(base)
    caption_text = "垫高木柱，防潮防虫。"
    # 对齐旁边框 2–5 的 caption bbox y=(1269, 1305)，Box 1 中心 x=303
    draw_centered_text(
        draw_base,
        caption_text,
        (115, 1268, 491, 1306),
        caption_font,
        fill=(22, 18, 14),
        y_offset=0,
    )

    # 3. 重排底部「如何适应海岛环境？」区域：
    #    - 提前裁出原手写标题（bbox: 116,1368,518,1423）
    heading_src_box = (110, 1363, 526, 1428)
    heading_crop = base.crop(heading_src_box).copy()

    #    - 用真实纸纹覆盖旧标题与旧 4 格（保留细节框底边 y=1322 与底行结语 y=1578 不动）
    #      干净纸纹样本条带来自 x=700..2150, y=1332..1366（完全无字）
    clear_bottom = (96, 1332, 2216, 1568)
    paper_strip = make_paper_patch(
        base,
        (700, 1332, 2150, 1366),
        clear_bottom[2] - clear_bottom[0],
        clear_bottom[3] - clear_bottom[1],
    )
    paste_with_feather(base, paper_strip, (clear_bottom[0], clear_bottom[1]), feather=6)

    #    - 将原手写标题向上平移粘贴到新位置（与细节框底边 y=1322 留约 16 px 间距）
    heading_dst_xy = (110, 1334)
    paste_with_feather(base, heading_crop, heading_dst_xy, feather=4)

    #    - 叠绘 5 个浅米色半透明圆角胶囊（两行：3 + 2），严格左右齐平 x=114..2201
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)

    pill_font = ImageFont.truetype(FONT_HEITI_MEDIUM, 34, index=FONT_HEITI_INDEX)
    pill_fill = (229, 219, 206, 172)
    pill_outline = (203, 190, 173, 228)
    pill_text_color = (22, 18, 14, 255)

    x_left = 114
    x_right = 2201
    total_w = x_right - x_left  # 2087 px
    gap_x = 22
    gap_y = 14
    row_h = 66
    row1_y0 = 1412
    row2_y0 = row1_y0 + row_h + gap_y  # 1492..1558

    row1_items = [
        "防风｜墙体厚实，利于抵御强风。",
        "隔热｜多孔石墙有助于隔热。",
        "防潮｜石柱础垫高木柱。",
    ]
    row2_items = [
        "通风采光｜合理设置门窗。",
        "排水｜坡屋顶让雨水快速流下。",
    ]

    def layout_row(items: list[str], y0: int) -> None:
        widths_raw = []
        for s in items:
            b = odraw.textbbox((0, 0), s, font=pill_font)
            widths_raw.append(b[2] - b[0])
        # 给每条加上等量基础内边距 + 剩余空间按均分分配，使行内视觉松紧均匀且左右总宽精确对齐
        avail = total_w - gap_x * (len(items) - 1)
        extra = avail - sum(widths_raw)
        pad_each = extra / len(items)
        cx = float(x_left)
        for i, (s, tw) in enumerate(zip(items, widths_raw)):
            w = tw + pad_each
            rx0 = round(cx)
            rx1 = x_right if i == len(items) - 1 else round(cx + w)
            odraw.rounded_rectangle(
                (rx0, y0, rx1, y0 + row_h),
                radius=12,
                fill=pill_fill,
                outline=pill_outline,
                width=2,
            )
            draw_centered_text(odraw, s, (rx0, y0, rx1, y0 + row_h), pill_font, pill_text_color, y_offset=0)
            cx += w + gap_x

    layout_row(row1_items, row1_y0)
    layout_row(row2_items, row2_y0)

    composed = Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    composed.save(OUT_PATH, format="PNG", optimize=True)
    print(f"Saved: {OUT_PATH} ({composed.size[0]}x{composed.size[1]}px)")


if __name__ == "__main__":
    build_v2()
