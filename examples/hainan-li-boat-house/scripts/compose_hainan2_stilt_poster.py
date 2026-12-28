#!/usr/bin/env python3
"""合成原生 2304x1728「海南黎族船型屋（高脚式）」超清母版 stilt-v1-final.png。

核心特征（高脚、不开窗、门居中）：
- 左图外观（stilt-exterior.jpg）：圆木高脚架空底座+垫石、居中正门与入户木梯、四周无窗草泥墙、圆拱低檐茅草顶。
- 右图横剖面（stilt-cross-section.jpg）：高脚架空竹木地板、左右侧柱紧贴草泥侧墙（柱墙合一）、横梁中央短脊柱承脊
  （地板中央畅通无阻）、正中敞开后门、左床榻、右灶台、无窗。
- 第 5 框矩形平面图：长边深低檐、四周无窗、左右短边正中开前门（带木梯）与后门、正中畅通穿堂虚线、
  上下长墙内侧对称双排 6 根侧柱（柱墙合一）、上榻下灶，三维空间 100% 严丝合缝。
- 全图所有中文字均为原生 2304x1728 矢量渲染，印刷级锐利零错字。
"""

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont


CASE_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = CASE_DIR.parent.parent
PAPER_TILE = REPO_ROOT / ".agents" / "skills" / "shouchaobao-poster" / "resources" / "paper-vintage-tile.png"
STILT_EXT_ART = CASE_DIR / "assets" / "stilt-exterior.jpg"
STILT_SEC_KINGPOST_ART = CASE_DIR / "assets" / "stilt-cross-section.jpg"
STILT_SEC_CENTERPOST_ART = CASE_DIR / "assets" / "stilt-cross-section-centerpost.jpg"
DETAILS_ART = CASE_DIR / "assets" / "art-details-2x2.jpg"
OUT_KINGPOST = CASE_DIR / "assets" / "stilt-v1-final.png"
OUT_CENTERPOST = CASE_DIR / "assets" / "stilt-v2-centerpost-final.png"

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
    strip = Image.open(PAPER_TILE).convert("RGB")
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


def draw_stilt_rectangular_floor_plan(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    center_posts: bool = False,
) -> None:
    """绘制与高脚、无窗、门居中外观+横剖面 100% 对应的「狭长矩形平面图」。

    三维空间严格对应（左前右后，与右图横剖面视角一致）：
    - 长边（上下）外挑宽厚「长边低檐」，短边（左右）较浅；
    - 四周草泥墙完全无窗；
    - 左右短边正中开「前门」（外接木梯踏步示意）与「后门」；
    - 室内正中畅通无柱（横梁上短脊柱不落地），虚线贯通居中穿堂通道；
    - 上下长墙内侧紧贴对称双排 6 根侧柱（柱墙合一）；
    - 上半部（剖面左侧）布置竹床榻，下半部（剖面右侧）布置灶台与置物架。
    """
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2.0 + 4.0  # 微右偏给左侧「木梯+前门」留足空间
    cy = (y0 + y1) / 2.0

    plan_w = 224
    plan_h = 114
    rx0 = round(cx - plan_w / 2)
    ry0 = round(cy - plan_h / 2)
    rx1 = rx0 + plan_w
    ry1 = ry0 + plan_h

    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # 1. 外圈茅草低檐投影：上下长边宽厚(26px)，左右短边较浅(11px)
    eave_pad_x = 11
    eave_pad_y = 26
    od.rounded_rectangle(
        (rx0 - eave_pad_x, ry0 - eave_pad_y, rx1 + eave_pad_x, ry1 + eave_pad_y),
        radius=16,
        fill=(214, 198, 172, 110),
        outline=(146, 128, 102, 185),
        width=2,
    )

    # 2. 室内架空竹木地板底色（淡木纹感）
    wall_t = 9
    od.rectangle((rx0, ry0, rx1, ry1), fill=(236, 224, 200, 242))
    # 极淡的纵向竹木地板条纹
    for fy in range(ry0 + wall_t + 8, ry1 - wall_t - 4, 12):
        od.line((rx0 + wall_t + 2, fy, rx1 - wall_t - 2, fy), fill=(214, 198, 172, 95), width=1)

    # 3. 室内家具（严格对应高脚横剖面：左床榻=平面上方，右灶台+架=平面下方，中间居中通道畅通）
    #    - 上半部（剖面左侧）：竹床榻
    bed_box = (rx0 + wall_t + 16, ry0 + wall_t + 12, rx0 + round(plan_w * 0.56), round(cy) - 18)
    od.rectangle(bed_box, fill=(214, 192, 158, 232), outline=(124, 100, 74, 215), width=2)
    for bx in range(bed_box[0] + 10, bed_box[2] - 4, 10):
        od.line((bx, bed_box[1] + 2, bx, bed_box[3] - 2), fill=(156, 132, 104, 150), width=1)

    #    - 下半部（剖面右侧）：灶台（近前右）+ 置物架（近后右）
    hearth_box = (rx0 + wall_t + 22, round(cy) + 18, rx0 + round(plan_w * 0.48), ry1 - wall_t - 12)
    od.rectangle(hearth_box, fill=(208, 184, 154, 228), outline=(124, 100, 74, 215), width=2)
    hcx = (hearth_box[0] + hearth_box[2]) / 2.0
    hcy = (hearth_box[1] + hearth_box[3]) / 2.0
    od.ellipse((hcx - 7, hcy - 7, hcx + 7, hcy + 7), fill=(122, 92, 68, 220), outline=(58, 42, 30, 230), width=1)

    shelf_box = (rx0 + round(plan_w * 0.60), round(cy) + 21, rx1 - wall_t - 16, ry1 - wall_t - 12)
    od.rectangle(shelf_box, fill=(218, 198, 168, 225), outline=(124, 100, 74, 210), width=2)

    # 4. 四周草泥外墙（完全无窗！仅左右短边正中开居中前门与后门）
    wall_fill = (164, 138, 108, 255)
    wall_ink = (48, 38, 30, 255)
    door_h = 30
    door_y0 = round(cy) - door_h // 2
    door_y1 = door_y0 + door_h

    # 顶长墙与底长墙（无窗全封闭）
    od.rectangle((rx0, ry0, rx1, ry0 + wall_t), fill=wall_fill, outline=wall_ink, width=2)
    od.rectangle((rx0, ry1 - wall_t, rx1, ry1), fill=wall_fill, outline=wall_ink, width=2)
    # 左短边墙（正中前门，无窗）
    od.rectangle((rx0, ry0, rx0 + wall_t, door_y0), fill=wall_fill, outline=wall_ink, width=2)
    od.rectangle((rx0, door_y1, rx0 + wall_t, ry1), fill=wall_fill, outline=wall_ink, width=2)
    # 右短边墙（正中后门，无窗）
    od.rectangle((rx1 - wall_t, ry0, rx1, door_y0), fill=wall_fill, outline=wall_ink, width=2)
    od.rectangle((rx1 - wall_t, door_y1, rx1, ry1), fill=wall_fill, outline=wall_ink, width=2)

    # 居中前后门门槛与畅通居中通风虚线（无挡门中柱）
    od.rectangle((rx0 + 2, door_y0, rx0 + wall_t - 2, door_y1), fill=(218, 198, 168, 230), outline=(112, 90, 68, 200), width=1)
    od.rectangle((rx1 - wall_t + 2, door_y0, rx1 - 2, door_y1), fill=(218, 198, 168, 230), outline=(112, 90, 68, 200), width=1)
    xx = rx0 + wall_t + 8
    while xx < rx1 - wall_t - 8:
        od.line((xx, cy, min(xx + 10, rx1 - wall_t - 8), cy), fill=(96, 134, 142, 175), width=2)
        xx += 17

    # 前门外侧入户木梯示意（3 级踏步）
    lad_x1 = rx0 - 2
    lad_x0 = rx0 - 18
    od.rectangle((lad_x0, door_y0 + 3, lad_x1, door_y1 - 3), fill=(208, 184, 148, 230), outline=(92, 72, 50, 230), width=1)
    for lx in (lad_x0 + 5, lad_x0 + 11):
        od.line((lx, door_y0 + 3, lx, door_y1 - 3), fill=(92, 72, 50, 220), width=1)

    # 5. 承重柱点位（与高脚横剖面 100% 同步）：
    #    - 上下长墙内侧对称双排 6 根侧柱（柱墙合一）
    #    - center_posts=True 时，室内中轴增绘 3 根落地大中柱（戈额，避开前后门洞位于室内中段）
    col_xs = [
        rx0 + round(plan_w * 0.24),
        rx0 + round(plan_w * 0.50),
        rx0 + round(plan_w * 0.76),
    ]
    r_side = 5
    for px in col_xs:
        for py in (ry0 + wall_t + 2, ry1 - wall_t - 2):
            od.ellipse((px - r_side, py - r_side, px + r_side, py + r_side), fill=(112, 82, 54, 255), outline=(38, 28, 18, 255), width=2)
    if center_posts:
        r_main = 7
        for px in col_xs:
            od.ellipse((px - r_main, cy - r_main, px + r_main, cy + r_main), fill=(92, 64, 40, 255), outline=(32, 22, 14, 255), width=2)

    # 极简清晰标注
    mini_font = ImageFont.truetype(FONT_HEITI, 18, index=HEITI_SC_IDX)
    for label, lx, ly in (
        ("前门", lad_x0 - 24, cy),
        ("后门", rx1 + 31, cy),
    ):
        bb = od.textbbox((0, 0), label, font=mini_font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        od.text((lx - tw / 2 - bb[0], ly - th / 2 - bb[1]), label, font=mini_font, fill=(68, 56, 44, 240))

    tiny_font = ImageFont.truetype(FONT_HEITI, 16, index=HEITI_SC_IDX)
    bb = od.textbbox((0, 0), "长边低檐", font=tiny_font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    od.text((cx - tw / 2 - bb[0], ry0 - eave_pad_y // 2 - th / 2 - bb[1]), "长边低檐", font=tiny_font, fill=(104, 88, 70, 220))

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


def build_poster(variant: str = "centerpost") -> None:
    is_center = variant == "centerpost"
    sec_path = STILT_SEC_CENTERPOST_ART if is_center else STILT_SEC_KINGPOST_ART
    out_path = OUT_CENTERPOST if is_center else OUT_KINGPOST

    canvas = make_vintage_paper(CANVAS_W, CANVAS_H)

    # 1. 外边框（同系列一致）
    frame_overlay = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame_overlay)
    fd.rectangle((54, 48, 2250, 1677), outline=(194, 184, 172, 235), width=3)
    canvas = Image.alpha_composite(canvas.convert("RGBA"), frame_overlay).convert("RGB")

    # 2. 顶部主副标题
    draw = ImageDraw.Draw(canvas)
    font_title = ImageFont.truetype(FONT_SONGTI, 108, index=SONGTI_BLACK_IDX)
    font_sub = ImageFont.truetype(FONT_SONGTI, 48, index=SONGTI_BOLD_IDX)
    draw.text((112, 92), "海南黎族船型屋", font=font_title, fill=INK_DARK)
    draw.text((116, 222), "倒扣船篷里的海岛生存智慧（高脚式）", font=font_sub, fill=(28, 24, 20))

    # 3. 上排两张高脚式主图（严格对齐同一地平基线 y=905）
    stilt_ext = Image.open(STILT_EXT_ART).convert("RGB")
    stilt_sec = Image.open(sec_path).convert("RGB")
    paste_watercolor_multiply(canvas, stilt_ext, (112, 302, 1185, 906), valign="bottom", sharpen=True)
    paste_watercolor_multiply(canvas, stilt_sec, (1240, 328, 2180, 902), valign="bottom", sharpen=True)

    # 4. 右上角横剖面说明小字
    draw = ImageDraw.Draw(canvas)
    font_gable_title = ImageFont.truetype(FONT_SONGTI, 44, index=SONGTI_BOLD_IDX)
    font_gable_sub = ImageFont.truetype(FONT_HEITI, 30, index=HEITI_SC_IDX)
    draw_centered_text(draw, "横剖面示意", (1845, 198, 2215, 252), font_gable_title, fill=INK_DARK)
    sub_line1 = "高脚架空，中柱顶脊。" if is_center else "高脚架空，低檐近地。"
    draw_centered_text(draw, sub_line1, (1845, 260, 2215, 298), font_gable_sub, fill=INK_BODY)
    draw_centered_text(draw, "（无窗、前后居中开门）", (1845, 304, 2215, 342), font_gable_sub, fill=INK_BODY)

    # 5. 中排 5 个等宽细节框（复用 4 张高精手绘小图 + 第 5 框高脚无窗居中门平面图）
    det = Image.open(DETAILS_ART).convert("RGB")
    dw, dh = det.size
    top_split_x = round(dw * 0.537)
    bot_split_x = round(dw * 0.475)
    mid_y = round(dh * 0.505)
    det_crops = [
        det.crop((0, 0, top_split_x, mid_y)),
        det.crop((top_split_x, 0, dw, mid_y)),
        det.crop((0, mid_y, bot_split_x, dh)),
        det.crop((bot_split_x, mid_y, dw, dh)),
        None,
    ]
    plan_caption = "中柱支顶，居中对开门。" if is_center else "无窗方正，居中对开门。"
    cards = [
        ("圆拱茅草顶", "层层叠铺，防雨隔热。"),
        ("藤条捆扎", "不用铁钉，柔韧抗风。"),
        ("草泥竹编墙", "竹骨抹泥，无窗避风。"),
        ("高脚架空", "木柱离地，防潮防虫。"),
        ("矩形平面", plan_caption),
    ]

    x_left, x_right = 114, 2201
    card_gap = 24
    card_w = (x_right - x_left - card_gap * 4) / 5.0
    card_y0, card_y1 = 948, 1322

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

    font_card_title = ImageFont.truetype(FONT_SONGTI, 38, index=SONGTI_BOLD_IDX)
    font_card_cap = ImageFont.truetype(FONT_HEITI, 28, index=HEITI_SC_IDX)

    for i, ((title, caption), (cx0, cy0, cx1, cy1)) in enumerate(zip(cards, card_rects)):
        art_box = (cx0 + 18, cy0 + 74, cx1 - 18, cy1 - 64)
        if det_crops[i] is not None:
            paste_watercolor_multiply(canvas, det_crops[i], art_box, valign="center", sharpen=False)
        else:
            draw_stilt_rectangular_floor_plan(canvas, art_box, center_posts=is_center)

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
        "防潮｜高脚架空地板，隔绝地面湿气。",
    ]
    row2_items = [
        "通风｜前后居中开门，利于室内空气流通。",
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

    disc_text = "示意图｜参考海南黎族高脚船型屋图文资料，非精确复原。"
    dbb = draw.textbbox((0, 0), disc_text, font=font_disc)
    dtw, dth = dbb[2] - dbb[0], dbb[3] - dbb[1]
    draw.text((x_right - dtw - dbb[0], 1592 + (40 - dth) / 2 - dbb[1]), disc_text, font=font_disc, fill=(32, 28, 24))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG", optimize=True)
    print(f"Saved: {out_path} ({canvas.size[0]}x{canvas.size[1]}px)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=("kingpost", "centerpost"), default="centerpost")
    args = parser.parse_args()
    build_poster(variant=args.variant)
