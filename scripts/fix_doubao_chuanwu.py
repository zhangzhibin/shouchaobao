#!/usr/bin/env python3
"""对原版「船屋.jpg」（2048x1152，假JPG真PNG）做第 3 档无损原地精修。

修复内容（不改动原文件 hainan2/船屋.jpg，另存新文件）：
1. 修复全部 8 处文字/乱码/标点：
   - 清除右上角太阳图标下极小乱码；「通阳隔热」→「遮阳隔热」
   - 「隔阳保雨，」→「遮阳防雨，」
   - 「加强穿室风，散热除湿」→「加强穿堂风，散热除湿」
   - 「穿楼通风」→「穿堂通风」（同色青蓝重绘）
   - 「主屋：排水防雨雨」→「屋檐：排水防雨」
   - 「宽屋楼」→「宽屋檐」
   - 统一底排标点：去掉第 1 框末尾冒号与第 5 框末尾英文句点
2. 修复 3 条指错引线：
   - 清除「宽挑檐」指到地面斜坡的错线，改指左侧挑檐
   - 清除「山墙通风口」指到地面斜坡的错线，改指右侧山墙通风口
   - 清除「架空地板」左侧绕到窗台的错线，保留中间指向架空地板的主引线
3. 替换底部第 2 框（木柱高架）与第 3 框（竹木门窗）错配小图，保留原棕色圆角框风格。
4. 导出真 72 DPI RGB JPG（原 16:9 尺寸 + 90x60cm / 80x60cm KT 板适配版）。
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent.parent
SRC_IMG = ROOT / "hainan2" / "船屋.jpg"
CARDS23_IMG = ROOT / "hainan2" / "assets" / "doubao-fix-cards23.jpg"
FIXED_PNG = ROOT / "hainan2" / "assets" / "chuanwu-doubao-fixed.png"
FIXED_16X9_JPG = ROOT / "hainan2" / "output" / "chuanwu-doubao-fixed-16x9-72dpi.jpg"

FONT_HIRA = "/System/Library/Fonts/Hiragino Sans GB.ttc"
HIRA_W6_IDX = 2  # Hiragino Sans GB W6 (与原图粗黑体极为接近)

INK_DARK = (26, 22, 18)
INK_BLUE = (33, 84, 104)
LINE_DARK = (46, 38, 30)
CARD_BORDER = (112, 80, 56)

RESAMPLE_LANCZOS = getattr(Image, "Resampling", Image).LANCZOS


def make_paper_patch(src: Image.Image, sample_box: tuple[int, int, int, int], width: int, height: int) -> Image.Image:
    strip = src.crop(sample_box).convert("RGB")
    sw, sh = strip.size
    tile = Image.new("RGB", (width, height))
    y = 0
    r = 0
    while y < height:
        x = 0
        c = 0
        while x < width:
            part = strip
            if c % 2 == 1:
                part = part.transpose(Image.FLIP_LEFT_RIGHT)
            if r % 2 == 1:
                part = part.transpose(Image.FLIP_TOP_BOTTOM)
            tile.paste(part, (x, y))
            x += sw
            c += 1
        y += sh
        r += 1
    return tile


def paste_feather(dst: Image.Image, patch: Image.Image, xy: tuple[int, int], feather: int = 4) -> None:
    if feather <= 0:
        dst.paste(patch, xy)
        return
    mask = Image.new("L", patch.size, 0)
    md = ImageDraw.Draw(mask)
    inset = feather
    md.rectangle((inset, inset, max(inset, patch.width - inset - 1), max(inset, patch.height - inset - 1)), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=feather / 2.0))
    dst.paste(patch, xy, mask)


def clean_with_paper(dst: Image.Image, src_ref: Image.Image, target_box: tuple[int, int, int, int], sample_box: tuple[int, int, int, int], feather: int = 4) -> None:
    x0, y0, x1, y1 = target_box
    patch = make_paper_patch(src_ref, sample_box, x1 - x0, y1 - y0)
    paste_feather(dst, patch, (x0, y0), feather=feather)


def draw_centered(draw: ImageDraw.ImageDraw, text: str, box: tuple[int, int, int, int], font: ImageFont.FreeTypeFont, fill: tuple[int, int, int]) -> None:
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = x0 + (x1 - x0 - tw) / 2.0 - bb[0]
    ty = y0 + (y1 - y0 - th) / 2.0 - bb[1]
    draw.text((tx, ty), text, font=font, fill=fill)


def auto_trim_white(img: Image.Image, thr: int = 245, pad: int = 0) -> Image.Image:
    rgb = img.convert("RGB")
    w, h = rgb.size
    pix = rgb.load()
    min_x, min_y, max_x, max_y = w, h, -1, -1
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r, g, b = pix[x, y]
            if r < thr or g < thr or b < thr:
                min_x = min(min_x, x)
                min_y = min(min_y, y)
                max_x = max(max_x, x)
                max_y = max(max_y, y)
    if max_x < min_x:
        return rgb
    return rgb.crop((max(0, min_x - pad), max(0, min_y - pad), min(w, max_x + pad + 1), min(h, max_y + pad + 1)))


def paste_rounded_card(dst: Image.Image, panel: Image.Image, card_box: tuple[int, int, int, int], radius: int = 16) -> None:
    x0, y0, x1, y1 = card_box
    cw, ch = x1 - x0, y1 - y0
    trimmed = auto_trim_white(panel, thr=245, pad=0)
    # Cover-fit resize into card_box
    scale = max(cw / trimmed.width, ch / trimmed.height)
    nw, nh = round(trimmed.width * scale), round(trimmed.height * scale)
    resized = trimmed.resize((nw, nh), RESAMPLE_LANCZOS)
    left = (nw - cw) // 2
    top = (nh - ch) // 2
    cropped = resized.crop((left, top, left + cw, top + ch))

    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=radius, fill=255)
    dst.paste(cropped, (x0, y0), mask)

    # 重绘与原卡片一致的细腻棕色圆角边框
    ov = Image.new("RGBA", dst.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((x0, y0, x1 - 1, y1 - 1), radius=radius, outline=(*CARD_BORDER, 235), width=2)
    comp = Image.alpha_composite(dst.convert("RGBA"), ov).convert("RGB")
    dst.paste(comp)


def run_fix() -> None:
    orig = Image.open(SRC_IMG).convert("RGB")
    im = orig.copy()

    # 100% 纯净空白纸纹采样区（严格避开标题、副标题、屋顶挑檐与任何图元）
    PAPER_L = (20, 140, 175, 265)
    PAPER_R = (1030, 235, 1210, 355)
    PAPER_B = (40, 750, 280, 815)
    PAPER_UR = (1975, 220, 2035, 340)

    # ------------------------------------------------------------------
    # 1. 左侧「宽挑檐」：修正「隔阳保雨」→「遮阳防雨」 + 擦除错引线并重指挑檐
    # ------------------------------------------------------------------
    clean_with_paper(im, orig, (48, 474, 240, 608), PAPER_L, feather=4)
    clean_with_paper(im, orig, (140, 580, 195, 616), PAPER_L, feather=3)

    draw = ImageDraw.Draw(im)
    f_label = ImageFont.truetype(FONT_HIRA, 27, index=HIRA_W6_IDX)
    draw_centered(draw, "宽挑檐：", (38, 480, 212, 514), f_label, INK_DARK)
    draw_centered(draw, "遮阳防雨，", (38, 520, 212, 554), f_label, INK_DARK)
    draw_centered(draw, "降低室内温度", (32, 560, 218, 594), f_label, INK_DARK)

    # 指向左侧挑檐的干净细引线
    draw.line([(186, 496), (242, 496)], fill=LINE_DARK, width=2)
    draw.ellipse((239, 493, 245, 499), fill=LINE_DARK)

    # ------------------------------------------------------------------
    # 2. 右侧「山墙通风口」：修正「穿室风」→「穿堂风」 + 彻底擦除下方错引线并重指山墙通风口
    # ------------------------------------------------------------------
    clean_with_paper(im, orig, (905, 476, 1178, 566), PAPER_R, feather=4)
    # 彻底擦除原水平横线 (918..1085, 558..610) 与右侧斜坡上方小弯钩 (1040..1074, 606..627)
    clean_with_paper(im, orig, (918, 558, 1085, 610), PAPER_R, feather=3)
    clean_with_paper(im, orig, (1040, 606, 1074, 626), PAPER_R, feather=2)

    draw = ImageDraw.Draw(im)
    draw_centered(draw, "山墙通风口：", (930, 482, 1152, 516), f_label, INK_DARK)
    draw_centered(draw, "加强穿堂风，散热除湿", (900, 522, 1182, 556), f_label, INK_DARK)

    # 重绘指向右侧山墙通风口（x=874, y=482）的干净折线引线
    draw.line([(952, 497), (892, 497), (874, 482)], fill=LINE_DARK, width=2)
    draw.ellipse((871, 479, 877, 485), fill=LINE_DARK)

    # ------------------------------------------------------------------
    # 3. 底部「架空地板」：彻底清除左侧绕到窗台的错位分支引线，仅保留原中间垂直主引线 (x=595)
    # ------------------------------------------------------------------
    # 清除空白纸面段及文字左侧横线残端 (295..354, 624..726)
    clean_with_paper(im, orig, (295, 624, 354, 726), PAPER_B, feather=3)
    # 清除护栏、墙面与架空底缝上的错线细段（从紧邻右侧同高度干净结构平移修补）
    for sy0, sy1 in ((560, 584), (584, 608), (608, 626)):
        patch_w = orig.crop((334, sy0, 358, sy1))
        paste_feather(im, patch_w, (304, sy0), feather=2)
    # 保留原图 x=595 处正确垂直引线，仅在其顶端 (595, 624) 补一颗干净小圆点，绝不画第二条重线
    draw = ImageDraw.Draw(im)
    draw.ellipse((592, 621, 598, 627), fill=LINE_DARK)

    # ------------------------------------------------------------------
    # 4. 右上角气候图标区：清除太阳下乱码，将「通阳隔热」改为「遮阳隔热」
    # ------------------------------------------------------------------
    clean_with_paper(im, orig, (1770, 358, 1876, 412), PAPER_UR, feather=3)
    draw = ImageDraw.Draw(im)
    f_icon = ImageFont.truetype(FONT_HIRA, 21, index=HIRA_W6_IDX)
    draw_centered(draw, "遮阳隔热", (1772, 381, 1874, 408), f_icon, INK_DARK)

    # ------------------------------------------------------------------
    # 5. 右图平面中央：「穿楼通风」→「穿堂通风」（扩大清理框 y=510..578，零残影）
    # ------------------------------------------------------------------
    clean_with_paper(im, orig, (1522, 510, 1656, 578), (1658, 510, 1720, 578), feather=4)
    draw = ImageDraw.Draw(im)
    f_plan_blue = ImageFont.truetype(FONT_HIRA, 28, index=HIRA_W6_IDX)
    draw_centered(draw, "穿堂通风", (1526, 524, 1652, 570), f_plan_blue, INK_BLUE)

    # ------------------------------------------------------------------
    # 6. 右图正下方：「主屋：排水防雨雨」→「屋檐：排水防雨」
    # ------------------------------------------------------------------
    clean_with_paper(im, orig, (1516, 650, 1672, 728), (1320, 660, 1460, 730), feather=4)
    draw = ImageDraw.Draw(im)
    f_plan_sub = ImageFont.truetype(FONT_HIRA, 26, index=HIRA_W6_IDX)
    draw_centered(draw, "屋檐：", (1516, 654, 1672, 686), f_plan_sub, INK_DARK)
    draw_centered(draw, "排水防雨", (1516, 690, 1672, 722), f_plan_sub, INK_DARK)

    # ------------------------------------------------------------------
    # 7. 替换底部第 2 框（木柱高架）与第 3 框（竹木门窗）错配配图
    # ------------------------------------------------------------------
    sheet = Image.open(CARDS23_IMG).convert("RGB")
    sw, sh = sheet.size
    left_panel = sheet.crop((0, 0, sw // 2, sh))
    right_panel = sheet.crop((sw // 2, 0, sw, sh))
    paste_rounded_card(im, left_panel, (500, 834, 786, 1008), radius=16)
    paste_rounded_card(im, right_panel, (885, 834, 1172, 1007), radius=16)

    # ------------------------------------------------------------------
    # 8. 底部 5 框文字纠错与标点统一
    #    - 框 1：「茅草屋面叠铺：」→「茅草屋面叠铺」
    #    - 框 4：「宽屋楼」→「宽屋檐」
    #    - 框 5：「低矮抗风轮廓.」→「低矮抗风轮廓」
    # ------------------------------------------------------------------
    f_card = ImageFont.truetype(FONT_HIRA, 30, index=HIRA_W6_IDX)

    clean_with_paper(im, orig, (140, 1024, 376, 1068), PAPER_B, feather=3)
    draw = ImageDraw.Draw(im)
    draw_centered(draw, "茅草屋面叠铺", (116, 1027, 401, 1065), f_card, INK_DARK)

    clean_with_paper(im, orig, (1320, 1024, 1510, 1068), PAPER_B, feather=3)
    draw = ImageDraw.Draw(im)
    draw_centered(draw, "宽屋檐", (1271, 1027, 1556, 1065), f_card, INK_DARK)

    clean_with_paper(im, orig, (1682, 1024, 1912, 1068), PAPER_B, feather=3)
    draw = ImageDraw.Draw(im)
    draw_centered(draw, "低矮抗风轮廓", (1654, 1027, 1938, 1065), f_card, INK_DARK)

    # 保存无损母版 PNG 与原生 16:9 真 72 DPI RGB JPG
    FIXED_PNG.parent.mkdir(parents=True, exist_ok=True)
    FIXED_16X9_JPG.parent.mkdir(parents=True, exist_ok=True)
    im.save(FIXED_PNG, format="PNG", optimize=True)
    im.save(
        FIXED_16X9_JPG,
        format="JPEG",
        quality=95,
        subsampling=0,
        optimize=True,
        dpi=(72, 72),
    )
    print(f"Saved PNG: {FIXED_PNG} ({im.size[0]}x{im.size[1]})")
    print(f"Saved JPG: {FIXED_16X9_JPG} ({FIXED_16X9_JPG.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    run_fix()
