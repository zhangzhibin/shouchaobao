#!/usr/bin/env python3
"""合成原生 2304x1728「海南黎族船型屋」手抄报超清母版 v1-nano-composed.png。

管线设计：
- 复用《海南火山石古民居》同系列复古纸纹与 4:3 版式节奏（直接匹配 80x60cm @ 72 DPI）。
- Nano Banana 仅绘制纯白底无字淡彩手绘插画（art-hero-pair.jpg + art-details-2x2.jpg），
  通过近白拉白 + ImageChops.multiply 正片叠底无缝融入真实纸纹。
- 第 5 个细节框「矩形平面」由程序按实测柱网（狭长矩形、前后短边开门、3 中柱 + 6 侧柱）精准绘制。
- 全图所有中文标题与说明均使用系统高清矢量字体原生渲染，100% 零错字、印刷级锐利。
"""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent.parent
PAPER_SRC = ROOT / "hainan" / "assets" / "v4-hd-final.png"
HERO_ART = ROOT / "hainan2" / "assets" / "art-hero-pair.jpg"
CROSS_SECTION_ART = ROOT / "hainan2" / "assets" / "art-cross-section-v4.jpg"
DETAILS_ART = ROOT / "hainan2" / "assets" / "art-details-2x2.jpg"
OUT_PATH = ROOT / "hainan2" / "assets" / "v4-final.png"

FONT_SONGTI = "/System/Library/Fonts/Supplemental/Songti.ttc"
SONGTI_BLACK_IDX = 0
SONGTI_BOLD_IDX = 1

FONT_HEITI = "/System/Library/Fonts/STHeiti Medium.ttc"
HEITI_SC_IDX = 1

INK_DARK = (20, 16, 12)
INK_BODY = (24, 20, 16)
RESAMPLE_LANCZOS = getattr(Image, "Resampling", Image).LANCZOS

CANVAS_W = 2304
CANVAS_H = 1728


def make_vintage_paper(width: int, height: int) -> Image.Image:
    """从海南火山石母版的纯净纸面镜像平铺生成同系列复古纸底。"""
    src = Image.open(PAPER_SRC).convert("RGB")
    # 采样顶部居中无字无图的干净纸面 (1080, 76, 1860, 214)
    strip = src.crop((1080, 76, 1860, 214))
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


def lift_white_bg(img: Image.Image, lo: int = 230, hi: int = 247) -> Image.Image:
    """将纯白底插画中接近纯白的 JPEG 压缩微灰平滑推到 255，保证正片叠底无灰块边缘。"""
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
    """自动裁去四周纯白空白边，保留少量 pad。"""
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


def paste_watercolor_multiply(
    canvas: Image.Image,
    art: Image.Image,
    target_box: tuple[int, int, int, int],
    valign: str = "center",
    sharpen: bool = False,
) -> tuple[int, int, int, int]:
    """去白底、等比缩放并用正片叠底融合到复古纸底上。返回实际粘贴区域。"""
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


def draw_rectangular_floor_plan(canvas: Image.Image, box: tuple[int, int, int, int]) -> None:
    """在第 5 细节框内绘制与外观+横剖面 100% 一致的黎族船型屋「狭长矩形平面图」。

    三维空间严格对应关系（人站在左端前门面向右端后门，与右图横剖面视角一致）：
    - 长边（上下）外挑宽厚茅草低檐，短边（左右）挑檐较浅；
    - 中轴水平线：3 根落地大主柱（戈额），不阻挡门洞；
    - 上下两侧：各 3 根对称矮柱（戈定）；
    - 下半部（剖面右侧）：前门 → 畅通通道 → 后门（前后对开门直通穿堂风）；
    - 上半部（剖面左侧）：前墙上侧开小窗，室内前部为床榻、后部为灶台。
    """
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0

    # 建筑主体矩形尺寸（两侧留足「前门/后门」与长边深挑檐呼吸感）
    plan_w = 242
    plan_h = 114
    rx0 = round(cx - plan_w / 2)
    ry0 = round(cy - plan_h / 2)
    rx1 = rx0 + plan_w
    ry1 = ry0 + plan_h

    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # 1. 外圈茅草低檐投影：上下两条长边深垂宽厚(26px)，左右两短边较浅(9px)
    eave_pad_x = 9
    eave_pad_y = 26
    od.rounded_rectangle(
        (rx0 - eave_pad_x, ry0 - eave_pad_y, rx1 + eave_pad_x, ry1 + eave_pad_y),
        radius=16,
        fill=(214, 198, 172, 110),
        outline=(146, 128, 102, 185),
        width=2,
    )

    # 2. 室内夯土地坪底色（标准狭长矩形）
    wall_t = 9
    od.rectangle((rx0, ry0, rx1, ry1), fill=(236, 226, 208, 240))

    # 3. 室内功能家具示意（严格对应横剖面：剖面左侧 = 平面上半部，剖面右侧 = 平面下半部通道）
    #    - 上左（前左侧）：竹床榻（与侧柱、中柱均留出清晰间距不重叠）
    bed_box = (rx0 + wall_t + 14, ry0 + wall_t + 16, rx0 + round(plan_w * 0.43), round(cy) - 11)
    od.rectangle(bed_box, fill=(214, 194, 162, 225), outline=(128, 104, 78, 210), width=2)
    # 床板细纹
    for bx in range(bed_box[0] + 10, bed_box[2] - 4, 10):
        od.line((bx, bed_box[1] + 2, bx, bed_box[3] - 2), fill=(156, 132, 104, 150), width=1)

    #    - 上右（后左侧）：灶台/火塘
    hearth_box = (rx0 + round(plan_w * 0.62), ry0 + wall_t + 16, rx1 - wall_t - 14, round(cy) - 11)
    od.rectangle(hearth_box, fill=(208, 186, 158, 220), outline=(128, 104, 78, 210), width=2)
    hcx = (hearth_box[0] + hearth_box[2]) / 2.0
    hcy = (hearth_box[1] + hearth_box[3]) / 2.0
    od.ellipse((hcx - 7, hcy - 7, hcx + 7, hcy + 7), fill=(134, 102, 76, 210), outline=(66, 48, 34, 220), width=1)

    # 4. 矩形草泥外墙实体
    wall_fill = (164, 138, 108, 255)
    wall_ink = (48, 38, 30, 255)

    # 前门/后门位于下半部通道轴线（避开中轴落地柱，与剖面右侧通道和后门 100% 对应）
    corridor_y = round((cy + (ry1 - wall_t)) / 2.0)  # 下半部通道中心线
    door_h = 30
    door_y0 = corridor_y - door_h // 2
    door_y1 = door_y0 + door_h

    # 前墙小窗位于上半部（与左图外观“门左小窗”100% 对应）
    win_cy = round((ry0 + wall_t + cy) / 2.0)
    win_h = 20
    win_y0 = win_cy - win_h // 2
    win_y1 = win_y0 + win_h

    # 顶长墙与底长墙
    od.rectangle((rx0, ry0, rx1, ry0 + wall_t), fill=wall_fill, outline=wall_ink, width=2)
    od.rectangle((rx0, ry1 - wall_t, rx1, ry1), fill=wall_fill, outline=wall_ink, width=2)

    # 左短边墙（前墙：含上侧小窗 + 下侧前门）
    od.rectangle((rx0, ry0, rx0 + wall_t, win_y0), fill=wall_fill, outline=wall_ink, width=2)
    od.rectangle((rx0, win_y1, rx0 + wall_t, door_y0), fill=wall_fill, outline=wall_ink, width=2)
    od.rectangle((rx0, door_y1, rx0 + wall_t, ry1), fill=wall_fill, outline=wall_ink, width=2)
    # 小窗木栅示意
    od.rectangle((rx0 + 2, win_y0, rx0 + wall_t - 2, win_y1), fill=(235, 224, 204, 240), outline=(88, 70, 52, 230), width=1)
    od.line((rx0 + wall_t // 2, win_y0, rx0 + wall_t // 2, win_y1), fill=(88, 70, 52, 220), width=1)

    # 右短边墙（后墙：含下侧后门）
    od.rectangle((rx1 - wall_t, ry0, rx1, door_y0), fill=wall_fill, outline=wall_ink, width=2)
    od.rectangle((rx1 - wall_t, door_y1, rx1, ry1), fill=wall_fill, outline=wall_ink, width=2)

    # 前后门门槛与畅通通风虚线（沿下半部通道无遮挡直通）
    od.rectangle((rx0 + 2, door_y0, rx0 + wall_t - 2, door_y1), fill=(218, 198, 168, 225), outline=(112, 90, 68, 200), width=1)
    od.rectangle((rx1 - wall_t + 2, door_y0, rx1 - 2, door_y1), fill=(218, 198, 168, 225), outline=(112, 90, 68, 200), width=1)
    xx = rx0 + wall_t + 8
    while xx < rx1 - wall_t - 8:
        od.line((xx, corridor_y, min(xx + 10, rx1 - wall_t - 8), corridor_y), fill=(96, 134, 142, 165), width=2)
        xx += 17

    # 5. 核心立柱点位：中轴 3 根落地大主柱（戈额）+ 上下两侧各 3 根对称侧柱（戈定）
    col_xs = [
        rx0 + round(plan_w * 0.24),
        rx0 + round(plan_w * 0.50),
        rx0 + round(plan_w * 0.76),
    ]
    r_main = 7
    for px in col_xs:
        od.ellipse((px - r_main, cy - r_main, px + r_main, cy + r_main), fill=(94, 66, 42, 255), outline=(34, 24, 16, 255), width=2)
    # 侧柱紧贴草泥长墙内侧一线（柱墙合一，与 v4 横剖面 100% 同步）
    r_side = 5
    for px in col_xs:
        for py in (ry0 + wall_t + 2, ry1 - wall_t - 2):
            od.ellipse((px - r_side, py - r_side, px + r_side, py + r_side), fill=(134, 100, 68, 255), outline=(42, 32, 22, 255), width=2)

    # 极简清晰标注（前门 / 后门对齐门洞高度，另注小字「中柱」「榻/灶」不显拥挤）
    mini_font = ImageFont.truetype(FONT_HEITI, 19, index=HEITI_SC_IDX)
    for label, lx, ly in (
        ("前门", rx0 - 33, corridor_y),
        ("后门", rx1 + 33, corridor_y),
    ):
        bb = od.textbbox((0, 0), label, font=mini_font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        od.text((lx - tw / 2 - bb[0], ly - th / 2 - bb[1]), label, font=mini_font, fill=(68, 56, 44, 240))

    # 顶部挑檐边居中极小注记「宽檐」示意长边深檐
    tiny_font = ImageFont.truetype(FONT_HEITI, 16, index=HEITI_SC_IDX)
    for label, lx, ly in (("长边低檐", cx, ry0 - eave_pad_y // 2),):
        bb = od.textbbox((0, 0), label, font=tiny_font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        od.text((lx - tw / 2 - bb[0], ly - th / 2 - bb[1]), label, font=tiny_font, fill=(104, 88, 70, 220))

    composited = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    canvas.paste(composited)


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: tuple[int, int, int, int],
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int] = INK_BODY,
) -> None:
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = x0 + (x1 - x0 - tw) / 2.0 - bb[0]
    ty = y0 + (y1 - y0 - th) / 2.0 - bb[1]
    draw.text((tx, ty), text, font=font, fill=fill)


def build_poster() -> None:
    canvas = make_vintage_paper(CANVAS_W, CANVAS_H)

    # 1. 外边框（与海南火山石古民居保持同系列位置与线色）
    frame_overlay = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame_overlay)
    fd.rectangle((54, 48, 2250, 1677), outline=(194, 184, 172, 235), width=3)
    canvas = Image.alpha_composite(canvas.convert("RGBA"), frame_overlay).convert("RGB")

    # 2. 顶部主副标题
    draw = ImageDraw.Draw(canvas)
    font_title = ImageFont.truetype(FONT_SONGTI, 108, index=SONGTI_BLACK_IDX)
    font_sub = ImageFont.truetype(FONT_SONGTI, 48, index=SONGTI_BOLD_IDX)
    draw.text((112, 92), "海南黎族船型屋", font=font_title, fill=INK_DARK)
    draw.text((116, 222), "倒扣船篷里的海岛生存智慧", font=font_sub, fill=(28, 24, 20))

    # 3. 上排两张主图：左图外观来自 art-hero-pair.jpg 左半，右图采用中柱落地+前后对开门的 art-cross-section-v2.jpg
    hero = Image.open(HERO_ART).convert("RGB")
    hw, hh = hero.size
    hero_split_x = round(hw * 0.538)  # 723/1344, nonwhite=0
    hero_left = hero.crop((0, 0, hero_split_x, hh))
    hero_right = Image.open(CROSS_SECTION_ART).convert("RGB")

    paste_watercolor_multiply(canvas, hero_left, (108, 338, 1200, 902), valign="bottom", sharpen=True)
    paste_watercolor_multiply(canvas, hero_right, (1245, 345, 2175, 902), valign="bottom", sharpen=True)

    # 4. 右上角横剖面说明小字（呼应火山石古民居右上角排版）
    draw = ImageDraw.Draw(canvas)
    font_gable_title = ImageFont.truetype(FONT_SONGTI, 44, index=SONGTI_BOLD_IDX)
    font_gable_sub = ImageFont.truetype(FONT_HEITI, 30, index=HEITI_SC_IDX)
    draw_centered_text(draw, "横剖面示意", (1855, 202, 2215, 256), font_gable_title, fill=INK_DARK)
    draw_centered_text(draw, "中柱顶脊，低檐近地。", (1855, 264, 2215, 302), font_gable_sub, fill=INK_BODY)
    draw_centered_text(draw, "（分落地式与高脚式）", (1855, 308, 2215, 346), font_gable_sub, fill=INK_BODY)

    # 5. 中排 5 个等宽细节框（1 × 5 横排，x=114..2201, y=948..1322）
    #    按实测纯白分界列裁切（上行 x=619, 下行 x=547），杜绝相邻小图串边
    det = Image.open(DETAILS_ART).convert("RGB")
    dw, dh = det.size
    top_split_x = round(dw * 0.537)    # 619/1152, nonwhite=0
    bot_split_x = round(dw * 0.475)    # 547/1152, nonwhite=0
    mid_y = round(dh * 0.505)
    det_crops = [
        det.crop((0, 0, top_split_x, mid_y)),          # 圆拱茅草顶
        det.crop((top_split_x, 0, dw, mid_y)),         # 藤条捆扎
        det.crop((0, mid_y, bot_split_x, dh)),         # 草泥竹编墙
        det.crop((bot_split_x, mid_y, dw, dh)),        # 高脚架空
        None,                                           # 矩形平面（程序绘制）
    ]
    cards = [
        ("圆拱茅草顶", "层层叠铺，防雨隔热。"),
        ("藤条捆扎", "不用铁钉，柔韧抗风。"),
        ("草泥竹编墙", "竹骨抹泥，透气防潮。"),
        ("高脚架空", "高脚式离地防潮防虫。"),
        ("矩形平面", "中柱支顶，前后对开门。"),
    ]

    x_left, x_right = 114, 2201
    card_gap = 24
    card_w = (x_right - x_left - card_gap * 4) / 5.0  # 398.2 px
    card_y0, card_y1 = 948, 1322

    # 先绘卡片柔和背景框
    cards_overlay = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cards_overlay)
    card_rects = []
    for i in range(5):
        cx0 = round(x_left + i * (card_w + card_gap))
        cx1 = x_right if i == 4 else round(cx0 + card_w)
        card_rects.append((cx0, card_y0, cx1, card_y1))
        cd.rounded_rectangle(
            (cx0, card_y0, cx1, card_y1),
            radius=12,
            fill=(249, 245, 239, 105),
            outline=(192, 182, 170, 225),
            width=2,
        )
    canvas = Image.alpha_composite(canvas.convert("RGBA"), cards_overlay).convert("RGB")

    # 贴入 4 张手绘细节图 + 绘制第 5 张矩形平面图 + 写入标题与说明
    font_card_title = ImageFont.truetype(FONT_SONGTI, 38, index=SONGTI_BOLD_IDX)
    font_card_cap = ImageFont.truetype(FONT_HEITI, 28, index=HEITI_SC_IDX)

    for i, ((title, caption), (cx0, cy0, cx1, cy1)) in enumerate(zip(cards, card_rects)):
        art_box = (cx0 + 18, cy0 + 74, cx1 - 18, cy1 - 64)
        if det_crops[i] is not None:
            paste_watercolor_multiply(canvas, det_crops[i], art_box, valign="center", sharpen=False)
        else:
            draw_rectangular_floor_plan(canvas, art_box)

        draw = ImageDraw.Draw(canvas)
        draw.text((cx0 + 22, cy0 + 18), title, font=font_card_title, fill=INK_DARK)
        draw_centered_text(draw, caption, (cx0 + 8, cy1 - 52, cx1 - 8, cy1 - 14), font_card_cap, fill=INK_BODY)

    # 6. 底部「如何适应海岛环境？」+ 5 条浅米色半透明圆角胶囊（3 + 2 两行）
    draw = ImageDraw.Draw(canvas)
    font_sec = ImageFont.truetype(FONT_SONGTI, 46, index=SONGTI_BOLD_IDX)
    draw.text((114, 1340), "如何适应海岛环境？", font=font_sec, fill=INK_DARK)

    pill_overlay = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill_overlay)
    font_pill = ImageFont.truetype(FONT_HEITI, 33, index=HEITI_SC_IDX)
    pill_fill = (229, 219, 206, 172)
    pill_outline = (203, 190, 173, 228)
    pill_text_color = (22, 18, 14, 255)

    total_w = x_right - x_left
    gap_x = 22
    gap_y = 14
    row_h = 66
    row1_y0 = 1410
    row2_y0 = row1_y0 + row_h + gap_y

    row1_items = [
        "抗风｜圆拱低檐，利于分散台风风力。",
        "隔热｜厚层茅草阻挡强烈日晒。",
        "防潮｜高脚架空或抬高夯土地坪。",
    ]
    row2_items = [
        "通风｜前后开门，利于室内空气流通。",
        "排水｜大弧度茅草坡面快速泄水。",
    ]

    def layout_pills(items: list[str], y0: int) -> None:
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

    layout_pills(row1_items, row1_y0)
    layout_pills(row2_items, row2_y0)
    canvas = Image.alpha_composite(canvas.convert("RGBA"), pill_overlay).convert("RGB")

    # 7. 底部结语与右下声明
    draw = ImageDraw.Draw(canvas)
    font_closing = ImageFont.truetype(FONT_SONGTI, 42, index=SONGTI_BOLD_IDX)
    font_disc = ImageFont.truetype(FONT_HEITI, 28, index=HEITI_SC_IDX)
    draw.text((116, 1584), "就地取材，体现黎族先民顺应自然的营造智慧。", font=font_closing, fill=INK_DARK)

    disc_text = "示意图｜参考海南黎族船型屋测绘与图文资料，非精确复原。"
    dbb = draw.textbbox((0, 0), disc_text, font=font_disc)
    dtw, dth = dbb[2] - dbb[0], dbb[3] - dbb[1]
    draw.text((x_right - dtw - dbb[0], 1592 + (40 - dth) / 2 - dbb[1]), disc_text, font=font_disc, fill=(32, 28, 24))

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_PATH, format="PNG", optimize=True)
    print(f"Saved: {OUT_PATH} ({canvas.size[0]}x{canvas.size[1]}px)")


if __name__ == "__main__":
    build_poster()
