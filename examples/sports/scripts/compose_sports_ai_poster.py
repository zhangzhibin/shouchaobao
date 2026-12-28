#!/usr/bin/env python3
"""原生 300 DPI 竖版 A4（2480×3508 px）小学四年级「健康运动·跳绳」AI 手绘插画 + 矢量排版版。

管线设计：
1. 纯白底无字 AI 马克笔手绘插画（art-hero-jumper.jpg + art-icons-2x2.jpg）采用外围连通白底泛洪抠图
   （保留白衬衫、白袜、白鞋底、白心电线与白水滴 100% 不透明，仅外围纯白背景透明并羽化 1.2px）。
2. 彩虹跑道与双层手绘感边框通过 Chrome W3C SVG 原生 2480×3508 渲染。
3. 顶部粗描边撞色主标题、板块标题、加粗关键词正文与右下角空白署名线全部用系统高清中文字体原生渲染。
"""

from __future__ import annotations

from collections import deque
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont


CASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = CASE_DIR / "assets"
OUTPUT_DIR = CASE_DIR / "output"

HERO_ART = ASSETS_DIR / "art-hero-jumper.jpg"
ICONS_ART = ASSETS_DIR / "art-icons-2x2.jpg"

W, H = 2480, 3508  # 竖版 A4: 21.0 x 29.7 cm @ 300 DPI
RESAMPLE = getattr(Image, "Resampling", Image).LANCZOS
RESAMPLE_BICUBIC = getattr(Image, "Resampling", Image).BICUBIC

FONT_HIRA = "/System/Library/Fonts/Hiragino Sans GB.ttc"
HIRA_W6 = 2
FONT_HEITI = "/System/Library/Fonts/STHeiti Medium.ttc"
HEITI_SC = 1


def find_cleanest_split(img: Image.Image, axis: str) -> int:
    rgb = img.convert("RGB")
    w, h = rgb.size
    pix = rgb.load()
    if axis == "x":
        best_x, best_cnt = w // 2, 10**9
        for x in range(int(w * 0.42), int(w * 0.58)):
            cnt = sum(1 for y in range(0, h, 2) if min(pix[x, y]) < 242)
            if cnt < best_cnt:
                best_cnt, best_x = cnt, x
        return best_x
    best_y, best_cnt = h // 2, 10**9
    for y in range(int(h * 0.42), int(h * 0.58)):
        cnt = sum(1 for x in range(0, w, 2) if min(pix[x, y]) < 242)
        if cnt < best_cnt:
            best_cnt, best_y = cnt, y
    return best_y


def auto_trim_white(img: Image.Image, thr: int = 242, pad: int = 10) -> Image.Image:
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


def flood_cutout_white_bg(
    img: Image.Image,
    thr: int = 236,
    extra_seed_fracs: list[tuple[float, float]] | None = None,
) -> Image.Image:
    """从四条边缘（及可选的封闭镂空内种子点）连通泛洪去除纯白背景，保留主体内部白衬衫/白袜/白鞋底不透明。"""
    rgb = img.convert("RGB")
    w, h = rgb.size
    pix = rgb.load()
    visited = bytearray(w * h)
    q: deque[tuple[int, int]] = deque()

    def is_bg(x: int, y: int) -> bool:
        r, g, b = pix[x, y]
        return r >= thr and g >= thr and b >= thr

    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            if not visited[idx] and is_bg(x, y):
                visited[idx] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            if not visited[idx] and is_bg(x, y):
                visited[idx] = 1
                q.append((x, y))

    if extra_seed_fracs:
        for fx, fy in extra_seed_fracs:
            sx, sy = int(w * fx), int(h * fy)
            if 0 <= sx < w and 0 <= sy < h:
                idx = sy * w + sx
                if not visited[idx] and is_bg(sx, sy):
                    visited[idx] = 1
                    q.append((sx, sy))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not visited[nidx] and is_bg(nx, ny):
                    visited[nidx] = 1
                    q.append((nx, ny))

    # Alpha: 0 for exterior white, 255 for foreground; slight 1px choke + soft edge
    alpha = Image.new("L", (w, h), 255)
    apix = alpha.load()
    for y in range(h):
        row_off = y * w
        for x in range(w):
            if visited[row_off + x]:
                apix[x, y] = 0

    # 轻度收缩 1px 并柔化边缘，避免白毛边
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)
    return rgba


def paste_sprite(canvas: Image.Image, sprite_rgba: Image.Image, target_box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = target_box
    bw, bh = x1 - x0, y1 - y0
    scale = min(bw / sprite_rgba.width, bh / sprite_rgba.height)
    nw = max(1, round(sprite_rgba.width * scale))
    nh = max(1, round(sprite_rgba.height * scale))
    resized = sprite_rgba.resize((nw, nh), RESAMPLE)
    px = x0 + (bw - nw) // 2
    py = y0 + (bh - nh) // 2
    base = canvas.convert("RGBA")
    base.alpha_composite(resized, (px, py))
    canvas.paste(base.convert("RGB"))


def build_frame_svg() -> str:
    """仅绘制清爽底纸、彩虹跑道、两个手绘感双层圆角框与横格线（插画与图标全部由 AI 手绘素材贴入）。"""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFFDF8"/>
      <stop offset="100%" stop-color="#FAFCFF"/>
    </linearGradient>
    <filter id="softShadow" x="-10%" y="-10%" width="125%" height="125%">
      <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#1E293B" flood-opacity="0.08"/>
    </filter>
  </defs>

  <rect width="{W}" height="{H}" fill="url(#bgGrad)"/>
  <g opacity="0.22">
    <circle cx="170" cy="180" r="34" fill="#FFE066"/>
    <circle cx="2320" cy="210" r="42" fill="#74C0FC"/>
    <circle cx="2230" cy="390" r="22" fill="#FFA94D"/>
    <circle cx="135" cy="480" r="20" fill="#8CE99A"/>
    <circle cx="2340" cy="1840" r="30" fill="#FFE066"/>
    <circle cx="150" cy="1860" r="26" fill="#74C0FC"/>
    <circle cx="240" cy="3360" r="28" fill="#8CE99A"/>
  </g>

  <!-- 顶部主标题两侧活力短线与小彩星 -->
  <g stroke="#26221F" stroke-width="7" stroke-linecap="round" fill="none">
    <path d="M 162 215 Q 192 175 232 162"/>
    <path d="M 150 278 Q 178 242 212 232"/>
    <path d="M 2295 190 Q 2332 225 2346 270"/>
    <path d="M 2260 250 Q 2296 278 2310 315"/>
  </g>
  <g stroke="#26221F" stroke-width="6" stroke-linejoin="round">
    <polygon points="245,420 259,452 294,455 267,478 275,512 245,494 215,512 223,478 196,455 231,452" fill="#FFD43B"/>
    <polygon points="2225,445 2237,472 2266,475 2244,494 2251,522 2225,507 2199,522 2206,494 2184,475 2213,472" fill="#FF8787"/>
  </g>

  <!-- 彩虹动感跑道（铺在跳绳主角脚下后方） -->
  <g stroke="#26221F" stroke-width="8" stroke-linejoin="round" stroke-linecap="round">
    <path d="M 1005 1745 C 1380 1445, 1790 1255, 2375 1190 L 2375 1278 C 1825 1345, 1455 1525, 1135 1785 Z" fill="#FF6B6B"/>
    <path d="M 1135 1785 C 1455 1525, 1825 1345, 2375 1278 L 2375 1368 C 1860 1438, 1525 1605, 1270 1830 Z" fill="#FFD43B"/>
    <path d="M 1270 1830 C 1525 1605, 1860 1438, 2375 1368 L 2375 1458 C 1900 1528, 1600 1685, 1400 1875 Z" fill="#4DABF7"/>
  </g>

  <!-- 板块一：草绿双层马克笔圆角框 -->
  <g filter="url(#softShadow)">
    <rect x="135" y="615" width="1125" height="965" rx="56" fill="#74C655" stroke="#26221F" stroke-width="9"/>
    <rect x="167" y="647" width="1061" height="901" rx="40" fill="#FFFFFF" stroke="#26221F" stroke-width="7"/>
  </g>
  <rect x="385" y="758" width="625" height="44" rx="22" fill="#FFF3BF"/>
  <g stroke="#CBD5C8" stroke-width="4" stroke-linecap="round">
    <line x1="228" y1="980" x2="1168" y2="980"/>
    <line x1="228" y1="1105" x2="1168" y2="1105"/>
    <line x1="228" y1="1275" x2="1168" y2="1275"/>
    <line x1="228" y1="1400" x2="1168" y2="1400"/>
  </g>

  <!-- 板块一右上小太阳点缀 -->
  <g transform="translate(1150, 560)" stroke="#26221F" stroke-width="7" stroke-linecap="round">
    <g stroke="#FF922B" stroke-width="8">
      <line x1="65" y1="4" x2="65" y2="20"/>
      <line x1="65" y1="110" x2="65" y2="126"/>
      <line x1="4" y1="65" x2="20" y2="65"/>
      <line x1="110" y1="65" x2="126" y2="65"/>
      <line x1="22" y1="22" x2="33" y2="33"/>
      <line x1="97" y1="97" x2="108" y2="108"/>
      <line x1="108" y1="22" x2="97" y2="33"/>
      <line x1="33" y1="97" x2="22" y2="108"/>
    </g>
    <circle cx="65" cy="65" r="38" fill="#FFD43B"/>
    <circle cx="53" cy="58" r="4.5" fill="#26221F" stroke="none"/>
    <circle cx="77" cy="58" r="4.5" fill="#26221F" stroke="none"/>
    <path d="M 52 73 Q 65 86 78 73" fill="none" stroke="#26221F" stroke-width="5"/>
  </g>

  <!-- 板块二：天蓝+活力橙双层运动跑道框 -->
  <g filter="url(#softShadow)">
    <rect x="135" y="1965" width="2210" height="1225" rx="60" fill="#4DABF7" stroke="#26221F" stroke-width="9"/>
    <rect x="163" y="1993" width="2154" height="1169" rx="46" fill="#FFA94D" stroke="#26221F" stroke-width="6"/>
    <rect x="184" y="2014" width="2112" height="1127" rx="36" fill="#FFFFFF" stroke="#26221F" stroke-width="7"/>
  </g>
  <rect x="820" y="2138" width="840" height="46" rx="23" fill="#D0EBFF"/>
  <g stroke="#C9D8E6" stroke-width="4" stroke-linecap="round">
    <line x1="255" y1="2405" x2="2220" y2="2405"/>
    <line x1="255" y1="2685" x2="2220" y2="2685"/>
    <line x1="255" y1="2965" x2="2220" y2="2965"/>
  </g>

  <!-- 页脚左下小彩星 -->
  <g stroke="#26221F" stroke-width="5.5" stroke-linejoin="round">
    <polygon points="180,3315 190,3338 215,3340 196,3356 202,3380 180,3367 158,3380 164,3356 145,3340 170,3338" fill="#FFD43B"/>
    <polygon points="248,3358 255,3373 272,3375 259,3386 263,3402 248,3393 233,3402 237,3386 224,3375 241,3373" fill="#4DABF7"/>
  </g>
</svg>
'''


def draw_playful_title(canvas: Image.Image, text: str, center_x: int, y_mid: int) -> None:
    font = ImageFont.truetype(FONT_HIRA, 186, index=HIRA_W6)
    colors = [
        (255, 209, 59),
        (255, 146, 43),
        (105, 219, 124),
        (77, 171, 247),
        (255, 146, 43),
        (255, 107, 107),
        (255, 209, 59),
        (77, 171, 247),
        (105, 219, 124),
        (255, 107, 107),
    ]
    tilts = [-3.5, 2.5, -2.0, 3.0, 0.0, -3.0, 2.5, -2.5, 3.2, -4.0]
    dy_offsets = [-8, 6, -4, 8, 46, -6, 6, -8, 4, -6]

    tmp_draw = ImageDraw.Draw(canvas)
    advances = []
    for ch in text:
        bb = tmp_draw.textbbox((0, 0), ch, font=font, stroke_width=13)
        w = bb[2] - bb[0]
        if ch in "，！":
            w = round(w * 0.68)
        advances.append(w)

    spacing = 8
    total_w = sum(advances) + spacing * (len(text) - 1)
    cur_x = center_x - total_w // 2

    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    for i, ch in enumerate(text):
        col = colors[i % len(colors)]
        tilt = tilts[i % len(tilts)]
        dy = dy_offsets[i % len(dy_offsets)]
        adv = advances[i]

        cell = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cell)
        bb = cd.textbbox((0, 0), ch, font=font, stroke_width=13)
        tx = (320 - (bb[2] - bb[0])) // 2 - bb[0]
        ty = (320 - (bb[3] - bb[1])) // 2 - bb[1]
        cd.text((tx + 8, ty + 10), ch, font=font, fill=(38, 34, 31, 68), stroke_width=13, stroke_fill=(38, 34, 31, 68))
        cd.text((tx, ty), ch, font=font, fill=(*col, 255), stroke_width=13, stroke_fill=(38, 34, 31, 255))

        if tilt != 0.0:
            cell = cell.rotate(tilt, resample=RESAMPLE_BICUBIC, expand=False)

        px = round(cur_x + adv / 2 - 160)
        py = round(y_mid - 160 + dy)
        overlay.alpha_composite(cell, (px, py))
        cur_x += adv + spacing

    composed = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    canvas.paste(composed)


def draw_centered_heading(draw: ImageDraw.ImageDraw, text: str, cx: int, y: int, font: ImageFont.FreeTypeFont) -> None:
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    draw.text((cx - tw // 2 - bb[0], y), text, font=font, fill=(34, 30, 26))


def erase_lower_rope(img: Image.Image) -> Image.Image:
    """精准擦除原跳绳素材下半圈多余绳弧及下侧动感短线，仅保留物理真实且构图饱满的头顶单根高拱跳绳。"""
    out = img.copy().convert("RGB")
    dr = ImageDraw.Draw(out)
    # 沿原图 864x1152 实测坐标精确勾勒下半圈绳弧外框，严格避开双橙手柄、双鞋与右侧小橙星
    poly = [
        (95, 582),
        (177, 582),
        (169, 618),
        (186, 685),
        (248, 862),
        (312, 962),
        (372, 998),
        (492, 998),
        (590, 945),
        (638, 872),
        (676, 755),
        (694, 634),
        (689, 607),
        (722, 607),
        (724, 715),
        (712, 762),
        (706, 822),
        (692, 955),
        (560, 1068),
        (195, 1068),
        (95, 845),
    ]
    dr.polygon(poly, fill=(255, 255, 255))
    return out


def compose() -> Path:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Chrome headless 渲染基础版面骨架（彩虹跑道 + 双层手绘框 + 浅灰横格线）
    svg_text = build_frame_svg()
    chrome_bin = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "sports_frame.html"
        png_path = Path(tmpdir) / "sports_frame.png"
        html_path.write_text(
            f'<!doctype html><html><head><meta charset="utf-8"><style>'
            f'html,body{{margin:0;padding:0;width:{W}px;height:{H}px;overflow:hidden;background:#FFFDF8;}}'
            f'svg{{display:block;width:{W}px;height:{H}px;}}'
            f'</style></head><body>{svg_text}</body></html>',
            encoding="utf-8",
        )
        subprocess.run(
            [
                chrome_bin,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                "--force-device-scale-factor=1",
                f"--window-size={W},{H}",
                f"--screenshot={png_path}",
                html_path.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        canvas = Image.open(png_path).convert("RGB")
        if canvas.size != (W, H):
            canvas = canvas.resize((W, H), RESAMPLE)

    # 2. 贴入 AI 手绘跳绳主角插画（先擦除下半圈多余绳弧只留头顶单根高拱，再做外围+头顶圈镂空泛洪抠图）
    hero_cleaned = erase_lower_rope(Image.open(HERO_ART))
    hero_raw = auto_trim_white(hero_cleaned, thr=242, pad=12)
    hero_rgba = flood_cutout_white_bg(
        hero_raw,
        thr=235,
        extra_seed_fracs=[
            (0.28, 0.25),  # 跳绳头顶弧左空隙
            (0.75, 0.22),  # 跳绳头顶弧右空隙
        ],
    )
    paste_sprite(canvas, hero_rgba, (1295, 520, 2385, 1815))

    # 3. 切分并贴入 4 枚 AI 手绘马克笔装饰图标
    icons_sheet = Image.open(ICONS_ART).convert("RGB")
    mx = find_cleanest_split(icons_sheet, "x")
    my = find_cleanest_split(icons_sheet, "y")
    iw, ih = icons_sheet.size
    icon_heart = flood_cutout_white_bg(auto_trim_white(icons_sheet.crop((0, 0, mx, my)), pad=8), thr=235)
    icon_rope = flood_cutout_white_bg(
        auto_trim_white(icons_sheet.crop((mx, 0, iw, my)), pad=8),
        thr=235,
        extra_seed_fracs=[(0.48, 0.44), (0.32, 0.56), (0.62, 0.36)],  # 跳绳卷中空镂空
    )
    icon_shoes = flood_cutout_white_bg(auto_trim_white(icons_sheet.crop((0, my, mx, ih)), pad=8), thr=235)
    icon_bottle = flood_cutout_white_bg(auto_trim_white(icons_sheet.crop((mx, my, iw, ih)), pad=8), thr=235)

    # 左上爱心（板块一左上角）
    paste_sprite(canvas, icon_heart, (105, 535, 345, 765))
    # 运动鞋（板块二左上角）
    paste_sprite(canvas, icon_shoes, (135, 1795, 515, 2065))
    # 彩色跳绳（板块二左下角，避开第 3 条文字「3.」）
    paste_sprite(canvas, icon_rope, (52, 3005, 332, 3260))
    # 运动水壶（板块二右下角）
    paste_sprite(canvas, icon_bottle, (2110, 2860, 2395, 3240))

    # 4. 渲染顶部粗描边撞色主标题
    draw_playful_title(canvas, "跳出活力，绳采飞扬！", center_x=W // 2, y_mid=290)

    # 5. 渲染全部原生 300 DPI 中文矢量文字
    draw = ImageDraw.Draw(canvas)
    f_sec = ImageFont.truetype(FONT_HIRA, 84, index=HIRA_W6)
    f_card1_key = ImageFont.truetype(FONT_HIRA, 60, index=HIRA_W6)
    f_body1 = ImageFont.truetype(FONT_HEITI, 62, index=HEITI_SC)
    f_tip_key = ImageFont.truetype(FONT_HIRA, 66, index=HIRA_W6)
    f_body2 = ImageFont.truetype(FONT_HEITI, 68, index=HEITI_SC)
    f_sig = ImageFont.truetype(FONT_HEITI, 54, index=HEITI_SC)

    ink = (34, 30, 26)
    ink_bold = (24, 20, 16)
    ink_sig = (68, 62, 56)

    # 板块一：【跳绳的好处】
    draw_centered_heading(draw, "【跳绳的好处】", cx=698, y=706, font=f_sec)
    for k1, v1, v2, y_line1, y_line2 in (
        ("1. 强健体魄：", "锻炼心肺耐力，", "助力骨骼生长。", 904, 1029),
        ("2. 提神护眼：", "课间跳一跳，", "放松眼睛好心情。", 1199, 1324),
    ):
        draw.text((234, y_line1), k1, font=f_card1_key, fill=ink_bold)
        kbb1 = draw.textbbox((234, y_line1), k1, font=f_card1_key)
        draw.text((kbb1[2] + 2, y_line1 + 2), v1, font=f_body1, fill=ink)
        draw.text((314, y_line2), v2, font=f_body1, fill=ink)

    # 板块二：【科学跳绳小贴士】
    draw_centered_heading(draw, "【科学跳绳小贴士】", cx=W // 2, y=2084, font=f_sec)
    tips = [
        ("1. 前脚掌落地：", "膝盖微屈轻跳，不用脚后跟砸地。", 2320),
        ("2. 手腕来摇绳：", "大臂贴紧身体，手腕发力更省力。", 2600),
        ("3. 热身与补水：", "跳前转腕转踝，跳后慢走小口喝水。", 2880),
    ]
    for key_txt, val_txt, ty in tips:
        x_start = 264
        draw.text((x_start, ty), key_txt, font=f_tip_key, fill=ink_bold)
        kbb = draw.textbbox((x_start, ty), key_txt, font=f_tip_key)
        draw.text((kbb[2] + 4, ty + 2), val_txt, font=f_body2, fill=ink)

    # 页脚右下角留白手写署名区
    sig_y = 3328
    sig_parts = [("班级：", 220), ("学号：", 150), ("姓名：", 240)]
    total_sig_w = 0
    part_widths = []
    gap_between = 56
    for lbl, line_w in sig_parts:
        lbb = draw.textbbox((0, 0), lbl, font=f_sig)
        lw = lbb[2] - lbb[0]
        part_widths.append((lbl, lw, line_w))
        total_sig_w += lw + line_w
    total_sig_w += gap_between * (len(sig_parts) - 1)

    sx = 2325 - total_sig_w
    for lbl, lw, line_w in part_widths:
        draw.text((sx, sig_y), lbl, font=f_sig, fill=ink_sig)
        lx0 = sx + lw + 6
        lx1 = lx0 + line_w
        draw.line((lx0, sig_y + 56, lx1, sig_y + 56), fill=(115, 108, 100), width=4)
        sx = lx1 + gap_between

    master_png = ASSETS_DIR / "jump-rope-v2-ai-a4-300dpi.png"
    canvas.save(master_png, format="PNG", optimize=True)
    print(f"Composed AI-illustrated master PNG: {master_png} ({canvas.size[0]}x{canvas.size[1]}px)")
    return master_png


if __name__ == "__main__":
    compose()
