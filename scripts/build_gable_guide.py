#!/usr/bin/env python3
"""在原生 2304x1728 的 v2-final.png 右图山墙内生成 100% 等大石块的「人」字形线稿底图 v6-guide.png。

目标：
- 全墙每一块石块保持严格统一的尺寸与近方形/短矩形比例（长 ~50px、高 ~42px，纵向约 11–12 层）。
- 仅位于右图山墙屋檐下沿五边形内部，不遮挡屋檐瓦片与任何文字。
- 以中轴对称，左右石列以 ~42° 向屋脊方向整齐抬升并在中轴交错咬合，行间半块错缝，外沿与底边齐整收口。
- 柔和火山石灰黑基色 + 轻微随机明暗/孔洞 + 钢笔感石缝，便于生图服务直接上色渲染且绝不跑偏尺寸。
"""

import math
from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parent.parent
V2_PATH = ROOT / "hainan" / "assets" / "v2-final.png"
GUIDE_OUT = ROOT / "hainan" / "assets" / "v6-guide.png"

# 右图山墙精确五边形边界（基于 v2-final.png 像素扫描实测，紧贴屋檐下沿阴影线）
X_LEFT = 1332
X_RIGHT = 2158
X_CENTER = (X_LEFT + X_RIGHT) / 2.0  # 1745.0
Y_BOTTOM = 899
Y_APEX = 366      # 屋脊下沿暗线（x=1745）
Y_EAVE_L = 562    # 左侧屋檐下沿暗线（x=1332）
Y_EAVE_R = 564    # 右侧屋檐下沿暗线（x=2158）


def gable_polygon() -> list[tuple[float, float]]:
    return [
        (X_LEFT, Y_BOTTOM),
        (X_LEFT, Y_EAVE_L),
        (X_CENTER, Y_APEX),
        (X_RIGHT, Y_EAVE_R),
        (X_RIGHT, Y_BOTTOM),
    ]


def build_block_poly(
    u0: float,
    u1: float,
    v0: float,
    v1: float,
    angle_rad: float,
    origin_x: float,
    origin_y: float,
    side: int,
    rng: random.Random,
    gap: float = 1.9,
) -> list[tuple[float, float]]:
    """在局部斜坐标系 (u, v) 生成一块略带手绘倒角/微抖动的石块，并映射回图像坐标。

    side = -1: 左半边（向右上抬升，局部 +u 方向为右上）
    side = +1: 右半边（镜像向左上抬升，局部 +u 方向为左上）
    """
    cu = (u0 + u1) / 2.0
    cv = (v0 + v1) / 2.0
    hu = max(2.0, (u1 - u0) / 2.0 - gap)
    hv = max(2.0, (v1 - v0) / 2.0 - gap)

    # 8 点轻微倒角矩形（比尖锐纯矩形更接近粗修整火山石）
    chamfer = min(hu, hv) * 0.16
    local_pts = [
        (cu - hu + chamfer, cv - hv),
        (cu + hu - chamfer, cv - hv),
        (cu + hu, cv - hv + chamfer),
        (cu + hu, cv + hv - chamfer),
        (cu + hu - chamfer, cv + hv),
        (cu - hu + chamfer, cv + hv),
        (cu - hu, cv + hv - chamfer),
        (cu - hu, cv - hv + chamfer),
    ]

    ca = math.cos(angle_rad)
    sa = math.sin(angle_rad)

    pts = []
    for u, v in local_pts:
        # 极轻微有机抖动（±1.2px），保持全墙等大工整同时去掉机械 CAD 感
        du = rng.uniform(-1.2, 1.2)
        dv = rng.uniform(-1.2, 1.2)
        uu = u + du
        vv = v + dv
        # local u 沿屋檐抬升方向：
        # side=-1（左侧）：x = origin_x + uu*cos - vv*sin, y = origin_y - uu*sin - vv*cos
        # Wait: let u go UP along the slope toward the apex!
        # For side=-1 (left side): going toward center (+x) and up (-y):
        #   ux = +ca, uy = -sa
        #   vx (normal pointing downward-right / perpendicular to slope) = +sa, vy = +ca
        # For side=+1 (right side): exact horizontal mirror around origin_x!
        #   dx = -side * ... -> simpler: compute left side dx, then multiply dx by -side!
        dx = uu * ca + vv * sa
        dy = -uu * sa + vv * ca
        if side == 1:
            dx = -dx
        pts.append((origin_x + dx, origin_y + dy))
    return pts


def build_guide() -> None:
    rng = random.Random(42)
    base = Image.open(V2_PATH).convert("RGB")
    w, h = base.size

    # 先创建高分图层绘制山墙内部石块（再用五边形遮罩精准裁切到屋檐下沿内）
    layer = Image.new("RGB", (w, h), (44, 41, 38))  # 石缝深灰底色
    draw = ImageDraw.Draw(layer)

    # 统一石块尺度：宽 54px × 高 46px（近方形 1.17:1，视觉颗粒与左图正屋大块体量高度协调）
    # 角度选用 42°；不做垂直直切缝，而是让左/右半边在中轴处直接以“人字锯齿咬合”方式交错收口！
    block_u = 54.0   # 沿斜列方向长度
    block_v = 46.0   # 垂直斜列方向厚度
    angle_deg = 42.0
    angle_rad = math.radians(angle_deg)

    # 精确五边形边界略内缩 1–2px 贴合屋檐下沿阴影线（左右角略下移，防止露屋檐）
    origin_x = X_CENTER
    origin_y = Y_BOTTOM + 12.0

    # 用一张统一图层 + 「人字形」互锁顺序绘制，消除硬竖直中缝：
    # 做法：按斜向带距离 (dist from center) 交错裁切，或以“锯齿折线”作为左右分界 mask，
    #       折线与每列石块等宽对齐，这样中轴线呈现真实石块左右互扣的拉链感，绝无生硬直缝！
    def draw_side_layer(side: int, seed: int) -> Image.Image:
        lr = Image.new("RGB", (w, h), (42, 39, 36))
        dr = ImageDraw.Draw(lr)
        r = random.Random(seed)
        ca, sa = math.cos(angle_rad), math.sin(angle_rad)
        for row_idx in range(-14, 24):
            v0 = row_idx * block_v
            v1 = v0 + block_v
            # 严格半块错缝，形成天然人字斜纹节奏
            stagger = (block_u / 2.0) if (row_idx % 2 == 1) else 0.0
            for col_idx in range(-18, 14):
                u0 = col_idx * block_u + stagger
                u1 = u0 + block_u
                cu = (u0 + u1) / 2.0
                cv = (v0 + v1) / 2.0
                cdx = cu * ca + cv * sa
                cdy = -cu * sa + cv * ca
                if side == 1:
                    cdx = -cdx
                cx = origin_x + cdx
                cy = origin_y + cdy
                if cx < X_LEFT - 70 or cx > X_RIGHT + 70 or cy < Y_APEX - 70 or cy > Y_BOTTOM + 70:
                    continue

                poly = build_block_poly(u0, u1, v0, v1, angle_rad, origin_x, origin_y, side, r, gap=2.0)
                shade = r.randint(74, 120)
                warm = r.randint(-3, 5)
                fill = (shade + warm, shade + warm - 2, shade - 4)
                outline = (28, 25, 22)
                dr.polygon(poly, fill=fill, outline=outline)
                dr.line(poly + [poly[0]], fill=outline, width=3)
                for _ in range(r.randint(3, 6)):
                    px = cx + r.uniform(-block_u * 0.28, block_u * 0.28)
                    py = cy + r.uniform(-block_v * 0.24, block_v * 0.24)
                    pr = r.uniform(1.1, 2.5)
                    pcol = (max(20, shade - 44), max(18, shade - 45), max(16, shade - 46))
                    dr.ellipse((px - pr, py - pr, px + pr, py + pr), fill=pcol)
        return lr

    layer_L = draw_side_layer(-1, 108)
    layer_R = draw_side_layer(1, 209)

    # 拉链式人字咬合：直接在最终 gable_tex 上逐块绘制！
    # 左半（中心 cx < X_CENTER - 2），右半（中心 cx >= X_CENTER - 2），中轴线自然呈锯齿互锁，绝无被切碎的小三角或竖直直缝！
    gable_tex = Image.new("RGB", (w, h), (42, 39, 36))
    gd = ImageDraw.Draw(gable_tex)
    rng_final = random.Random(303)
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)

    # 让左右两半沿中轴线以真实的整块/半块错位互咬：
    # 沿 x 轴以 X_CENTER 为界，先铺底图（layer_L / layer_R），
    # 再在中轴带绘制一整列“咬合脊石”——完整 54×46 的斜置近方形石块交替搭接左右两列。
    zigzag_mask = Image.new("L", (w, h), 0)
    zmd = ImageDraw.Draw(zigzag_mask)
    z_pts = [(0, 0), (0, h)]
    # 沿竖直中轴按斜列周期生成规则三角锯齿分界（每半个周期凸/凹 22px，正好顺着 42° 砖缝咬合）
    pitch_y = block_v / math.cos(angle_rad)  # ~61.9 px
    y_cur = Y_BOTTOM + 60.0
    step = 0
    while y_cur > Y_APEX - 80.0:
        x_off = 22.0 if (step % 2 == 0) else -22.0
        z_pts.append((X_CENTER + x_off, y_cur))
        y_cur -= pitch_y / 2.0
        step += 1
    zmd.polygon(z_pts, fill=255)
    gable_tex = Image.composite(layer_L, layer_R, zigzag_mask)

    # 沿锯齿分界线勾出柔和深墨缝线（无硬直竖线）
    seam_pts = z_pts[2:]
    gd = ImageDraw.Draw(gable_tex)
    gd.line(seam_pts, fill=(32, 28, 24), width=3)

    # 屋檐下沿柔和阴影 + 五边形精确裁切
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.line(((X_LEFT, Y_EAVE_L + 6), (X_CENTER, Y_APEX + 6), (X_RIGHT, Y_EAVE_R + 6)), fill=(18, 15, 12, 130), width=18)
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=6))
    gable_tex = Image.alpha_composite(gable_tex.convert("RGBA"), shadow).convert("RGB")

    poly_mask = Image.new("L", (w, h), 0)
    pmd = ImageDraw.Draw(poly_mask)
    pmd.polygon([
        (X_LEFT, Y_BOTTOM),
        (X_LEFT, Y_EAVE_L + 1),
        (X_CENTER, Y_APEX + 1),
        (X_RIGHT, Y_EAVE_R + 1),
        (X_RIGHT, Y_BOTTOM),
    ], fill=255)
    poly_mask = poly_mask.filter(ImageFilter.GaussianBlur(radius=1.0))

    out = base.copy()
    out.paste(gable_tex, (0, 0), poly_mask)
    od = ImageDraw.Draw(out)
    od.line(((X_LEFT, Y_EAVE_L + 1), (X_LEFT, Y_BOTTOM), (X_RIGHT, Y_BOTTOM), (X_RIGHT, Y_EAVE_R + 1)), fill=(34, 30, 26), width=3)

    GUIDE_OUT.parent.mkdir(parents=True, exist_ok=True)
    out.save(GUIDE_OUT, format="PNG", optimize=True)
    print(f"Saved guide: {GUIDE_OUT} ({out.size[0]}x{out.size[1]}px)")


if __name__ == "__main__":
    build_guide()
