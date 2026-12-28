#!/usr/bin/env python3
"""原生 300 DPI 竖版 A4（2480×3508 px）小学四年级「健康运动·跳绳」全彩手抄报合成脚本。

纯本地矢量管线（零外部生图依赖）：
1. 生成高精 SVG 矢量插画层（彩虹动感跑道、红领巾跳绳小学生主角、健康爱心/跳绳/运动鞋/水壶装饰图标、
   双色手绘感圆角边框与浅灰横格线），通过 ImageMagick 渲染为原生 2480×3508 无损 PNG。
2. 使用 macOS 系统高清中文字体在 2480×3508 原生画布上渲染彩色粗描边趣味主标题、板块标题、
   清晰正文与右下角留白手写署名区。
3. 导出 300 DPI 真 RGB JPG，并支持输出 100% 原分辨率文字审计拼图。
"""

from __future__ import annotations

from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont


CASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = CASE_DIR / "assets"
OUTPUT_DIR = CASE_DIR / "output"

W, H = 2480, 3508  # 竖版 A4: 21.0 x 29.7 cm @ 300 DPI
RESAMPLE = getattr(Image, "Resampling", Image).LANCZOS
RESAMPLE_BICUBIC = getattr(Image, "Resampling", Image).BICUBIC

FONT_HIRA = "/System/Library/Fonts/Hiragino Sans GB.ttc"
HIRA_W6 = 2  # Bold, crisp simplified Chinese
HIRA_W3 = 0  # Clean medium-regular
FONT_HEITI = "/System/Library/Fonts/STHeiti Medium.ttc"
HEITI_SC = 1


def build_illustration_svg() -> str:
    """构建原生 2480×3508 童趣马克笔风格矢量插画与版面骨架 SVG（零文字）。"""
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

  <!-- 1. 清爽白底绘图纸 + 角落微淡活泼波点 -->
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

  <!-- 顶部主标题两侧活力装饰线条与小星星 -->
  <g stroke="#26221F" stroke-width="7" stroke-linecap="round" fill="none">
    <!-- 左上光晕短线 -->
    <path d="M 162 215 Q 192 175 232 162"/>
    <path d="M 150 278 Q 178 242 212 232"/>
    <!-- 右上光晕短线 -->
    <path d="M 2295 190 Q 2332 225 2346 270"/>
    <path d="M 2260 250 Q 2296 278 2310 315"/>
  </g>
  <!-- 顶部小彩星 -->
  <g stroke="#26221F" stroke-width="6" stroke-linejoin="round">
    <polygon points="245,420 259,452 294,455 267,478 275,512 245,494 215,512 223,478 196,455 231,452" fill="#FFD43B"/>
    <polygon points="2225,445 2237,472 2266,475 2244,494 2251,522 2225,507 2199,522 2206,494 2184,475 2213,472" fill="#FF8787"/>
  </g>

  <!-- 2. 彩虹动感能量跑道（从中部偏左下穿至右侧，连接左右两区） -->
  <g stroke="#26221F" stroke-width="8" stroke-linejoin="round" stroke-linecap="round">
    <!-- 红道 -->
    <path d="M 1010 1735 C 1380 1440, 1790 1245, 2375 1175 L 2375 1265 C 1825 1335, 1455 1515, 1140 1775 Z" fill="#FF6B6B"/>
    <!-- 黄道 -->
    <path d="M 1140 1775 C 1455 1515, 1825 1335, 2375 1265 L 2375 1358 C 1860 1428, 1525 1595, 1275 1820 Z" fill="#FFD43B"/>
    <!-- 蓝道 -->
    <path d="M 1275 1820 C 1525 1595, 1860 1428, 2375 1358 L 2375 1448 C 1900 1518, 1600 1675, 1405 1865 Z" fill="#4DABF7"/>
  </g>

  <!-- 3. 板块一外框（左中：草绿双层马克笔手绘框 + 浅灰横格线） -->
  <g filter="url(#softShadow)">
    <!-- 外绿厚边 -->
    <rect x="135" y="615" width="1125" height="965" rx="56" fill="#74C655" stroke="#26221F" stroke-width="9"/>
    <!-- 内白写字区 -->
    <rect x="167" y="647" width="1061" height="901" rx="40" fill="#FFFFFF" stroke="#26221F" stroke-width="7"/>
  </g>
  <!-- 板块一标题浅黄荧光笔底条 -->
  <rect x="385" y="758" width="625" height="44" rx="22" fill="#FFF3BF"/>
  <!-- 板块一内部浅灰横格线（共 4 条） -->
  <g stroke="#CBD5C8" stroke-width="4" stroke-linecap="round">
    <line x1="228" y1="980" x2="1168" y2="980"/>
    <line x1="228" y1="1105" x2="1168" y2="1105"/>
    <line x1="228" y1="1275" x2="1168" y2="1275"/>
    <line x1="228" y1="1400" x2="1168" y2="1400"/>
  </g>

  <!-- 板块一左上装饰：健康活力爱心（粗黑线马克笔风） -->
  <g transform="translate(155, 575)" stroke="#26221F" stroke-width="8" stroke-linejoin="round" stroke-linecap="round">
    <path d="M 85 138 C 35 102, 5 68, 12 34 C 19 2, 56 -6, 85 22 C 114 -6, 151 2, 158 34 C 165 68, 135 102, 85 138 Z" fill="#FF6B6B"/>
    <!-- 高光 -->
    <path d="M 38 35 Q 48 18 65 24" fill="none" stroke="#FFFFFF" stroke-width="6"/>
    <!-- 心电活力折线 -->
    <polyline points="28,68 58,68 70,40 86,96 102,52 114,68 142,68" fill="none" stroke="#FFFDF5" stroke-width="7"/>
    <!-- 旁边小绿叶 -->
    <path d="M 152 24 C 178 4, 212 10, 216 32 C 198 46, 168 42, 152 24 Z" fill="#69DB7C"/>
  </g>

  <!-- 板块一右上装饰：卡通太阳活力小徽章 -->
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

  <!-- 4. 主视觉插画：红领巾小学四年级跳绳少年（右中，动态腾空） -->
  <g id="hero-jumper" transform="translate(1310, 565)">
    <!-- 跳绳后半段（从左手绕过头顶到右手，亮天蓝+浅白高光） -->
    <path d="M 188 612 C 75 215, 295 36, 520 36 C 745 36, 945 215, 838 612"
          fill="none" stroke="#26221F" stroke-width="26" stroke-linecap="round"/>
    <path d="M 188 612 C 75 215, 295 36, 520 36 C 745 36, 945 215, 838 612"
          fill="none" stroke="#339AF0" stroke-width="14" stroke-linecap="round"/>
    <path d="M 335 72 C 455 34, 590 34, 705 72"
          fill="none" stroke="#A5D8FF" stroke-width="5" stroke-linecap="round"/>

    <!-- 脚下腾空椭圆柔和投影 -->
    <ellipse cx="515" cy="1095" rx="195" ry="28" fill="#1E293B" opacity="0.14"/>

    <!-- 身体与四肢（均带清晰粗黑马克笔描边） -->
    <g stroke="#26221F" stroke-width="9" stroke-linejoin="round" stroke-linecap="round">
      <!-- 后腿（左腿微曲腾空） -->
      <path d="M 458 765 C 430 855, 395 905, 430 965 L 482 950 C 465 900, 492 850, 510 770 Z" fill="#FFDFC4"/>
      <!-- 白袜（左） -->
      <path d="M 418 935 L 478 922 L 494 975 L 434 990 Z" fill="#FFFFFF"/>
      <!-- 运动鞋（左，橙蓝配色） -->
      <path d="M 420 978 C 378 982, 344 1004, 348 1034 C 352 1056, 408 1062, 488 1044 C 508 1038, 514 1010, 496 974 Z" fill="#FF922B"/>
      <path d="M 350 1028 C 388 1046, 444 1044, 502 1026 L 500 1042 C 440 1060, 382 1062, 348 1042 Z" fill="#FFFFFF"/>
      <path d="M 392 996 L 444 988" stroke="#339AF0" stroke-width="8"/>

      <!-- 前腿（右腿弯曲活力上抬） -->
      <path d="M 552 762 C 588 845, 622 895, 594 962 L 540 948 C 556 896, 536 845, 512 770 Z" fill="#FFDFC4"/>
      <!-- 白袜（右） -->
      <path d="M 542 925 L 602 938 L 588 990 L 528 978 Z" fill="#FFFFFF"/>
      <!-- 运动鞋（右） -->
      <path d="M 530 975 C 514 1012, 522 1038, 545 1046 C 625 1064, 682 1058, 686 1034 C 690 1004, 654 984, 608 978 Z" fill="#FF922B"/>
      <path d="M 526 1028 C 584 1046, 642 1048, 684 1030 L 686 1044 C 642 1062, 582 1062, 528 1044 Z" fill="#FFFFFF"/>
      <path d="M 588 990 L 640 998" stroke="#339AF0" stroke-width="8"/>

      <!-- 运动短裤（活力藏青/深蓝配白侧条） -->
      <path d="M 418 672 L 614 672 L 638 800 C 602 818, 558 818, 524 800 L 516 760 L 508 800 C 472 818, 428 818, 394 800 Z" fill="#3B5BDB"/>
      <line x1="428" y1="686" x2="408" y2="792" stroke="#FFFFFF" stroke-width="8"/>
      <line x1="604" y1="686" x2="624" y2="792" stroke="#FFFFFF" stroke-width="8"/>

      <!-- 左臂（上臂贴近身体、小臂微外展摇绳） -->
      <path d="M 405 510 C 345 545, 305 595, 250 612 L 268 662 C 335 648, 385 605, 422 572 Z" fill="#FFDFC4"/>
      <!-- 左袖 -->
      <path d="M 412 496 C 362 510, 326 544, 306 580 L 368 614 C 388 588, 412 568, 430 554 Z" fill="#FFFFFF"/>

      <!-- 右臂 -->
      <path d="M 626 510 C 686 545, 726 595, 780 612 L 762 662 C 695 648, 645 605, 608 572 Z" fill="#FFDFC4"/>
      <!-- 右袖 -->
      <path d="M 618 496 C 668 510, 704 544, 724 580 L 662 614 C 642 588, 618 568, 600 554 Z" fill="#FFFFFF"/>

      <!-- 白色校服 T 恤躯干 -->
      <path d="M 412 492 C 446 472, 584 472, 618 492 L 626 682 C 562 698, 468 698, 404 682 Z" fill="#FFFFFF"/>
      <!-- 校服领口 -->
      <path d="M 454 484 L 515 538 L 576 484" fill="none" stroke="#3B5BDB" stroke-width="8"/>

      <!-- 红领巾（飘逸动感） -->
      <path d="M 458 490 Q 515 524 572 490 L 542 544 L 488 544 Z" fill="#FA5252"/>
      <path d="M 505 538 C 482 595, 456 640, 444 662 L 502 645 L 522 552 Z" fill="#FA5252"/>
      <path d="M 520 542 C 546 595, 578 632, 602 652 L 552 662 L 516 555 Z" fill="#E03131"/>
      <circle cx="515" cy="536" r="16" fill="#FA5252"/>

      <!-- 双手与橙色跳绳手柄 -->
      <!-- 左手柄 -->
      <rect x="172" y="596" width="84" height="32" rx="14" transform="rotate(-14 214 612)" fill="#FF922B"/>
      <circle cx="256" cy="634" r="30" fill="#FFDFC4"/>
      <!-- 右手柄 -->
      <rect x="774" y="596" width="84" height="32" rx="14" transform="rotate(14 816 612)" fill="#FF922B"/>
      <circle cx="774" cy="634" r="30" fill="#FFDFC4"/>

      <!-- 脖子与圆润可爱的笑脸 -->
      <rect x="490" y="438" width="50" height="58" rx="18" fill="#FFDFC4"/>
      <!-- 耳朵 -->
      <circle cx="378" cy="348" r="28" fill="#FFDFC4"/>
      <circle cx="652" cy="348" r="28" fill="#FFDFC4"/>
      <!-- 脸蛋 -->
      <ellipse cx="515" cy="336" rx="138" ry="126" fill="#FFDFC4"/>
      <!-- 俏皮齐刘海黑棕色短发 -->
      <path d="M 372 332 C 362 232, 424 176, 515 174 C 610 172, 670 232, 658 332
               C 644 294, 622 274, 594 268 C 584 288, 566 294, 550 264
               C 526 290, 494 294, 474 266 C 454 290, 430 288, 418 268
               C 396 280, 382 298, 372 332 Z" fill="#4A2E1B"/>
      <!-- 头顶两缕开心翘起的小呆毛 -->
      <path d="M 505 176 C 492 138, 526 126, 540 156 C 556 134, 582 146, 568 178" fill="#4A2E1B"/>
      <!-- 眉毛 -->
      <path d="M 434 294 Q 460 278 486 292" fill="none" stroke="#26221F" stroke-width="7"/>
      <path d="M 544 292 Q 570 278 596 294" fill="none" stroke="#26221F" stroke-width="7"/>
      <!-- 亮晶晶的笑眼 -->
      <ellipse cx="460" cy="338" rx="16" ry="20" fill="#26221F" stroke="none"/>
      <circle cx="466" cy="331" r="6" fill="#FFFFFF" stroke="none"/>
      <ellipse cx="570" cy="338" rx="16" ry="20" fill="#26221F" stroke="none"/>
      <circle cx="576" cy="331" r="6" fill="#FFFFFF" stroke="none"/>
      <!-- 粉嫩腮红 -->
      <ellipse cx="424" cy="372" rx="22" ry="12" fill="#FFA8A8" stroke="none" opacity="0.72"/>
      <ellipse cx="606" cy="372" rx="22" ry="12" fill="#FFA8A8" stroke="none" opacity="0.72"/>
      <!-- 小鼻子与开心大笑嘴巴 -->
      <path d="M 510 356 Q 515 364 520 356" fill="none" stroke="#26221F" stroke-width="5"/>
      <path d="M 476 382 Q 515 436 554 382 Z" fill="#FF6B6B"/>
      <path d="M 488 386 L 542 386" stroke="#FFFFFF" stroke-width="7"/>
    </g>

    <!-- 跳绳前半段（甩过脚底前方的动感弧线） -->
    <path d="M 188 612 C 135 905, 290 1110, 515 1110 C 740 1110, 895 905, 838 612"
          fill="none" stroke="#26221F" stroke-width="24" stroke-linecap="round"/>
    <path d="M 188 612 C 135 905, 290 1110, 515 1110 C 740 1110, 895 905, 838 612"
          fill="none" stroke="#FFD43B" stroke-width="12" stroke-linecap="round"/>

    <!-- 周围动感挥绳弧线与闪亮小星星 -->
    <g stroke="#26221F" stroke-width="6" stroke-linecap="round" fill="none">
      <path d="M 105 460 Q 82 520 96 580"/>
      <path d="M 920 455 Q 944 515 930 578"/>
      <path d="M 435 1138 Q 515 1156 595 1138" stroke="#FF922B" stroke-width="7"/>
    </g>
    <g stroke="#26221F" stroke-width="5.5" stroke-linejoin="round">
      <polygon points="165,245 177,271 206,274 184,293 191,321 165,306 139,321 146,293 124,274 153,271" fill="#FFD43B"/>
      <polygon points="875,260 885,282 909,284 891,300 896,323 875,311 854,323 859,300 841,284 865,282" fill="#4DABF7"/>
      <polygon points="895,775 905,796 928,798 910,813 916,836 895,824 874,836 880,813 862,798 885,796" fill="#FF8787"/>
      <polygon points="150,860 159,879 180,881 164,895 169,915 150,904 131,915 136,895 120,881 141,879" fill="#69DB7C"/>
    </g>
  </g>

  <!-- 5. 板块二外框（底部：天蓝 + 活力橙双层运动跑道框 + 浅蓝灰横格线） -->
  <g filter="url(#softShadow)">
    <rect x="135" y="1965" width="2210" height="1225" rx="60" fill="#4DABF7" stroke="#26221F" stroke-width="9"/>
    <rect x="163" y="1993" width="2154" height="1169" rx="46" fill="#FFA94D" stroke="#26221F" stroke-width="6"/>
    <rect x="184" y="2014" width="2112" height="1127" rx="36" fill="#FFFFFF" stroke="#26221F" stroke-width="7"/>
  </g>
  <!-- 板块二标题浅蓝荧光笔底条 -->
  <rect x="820" y="2138" width="840" height="46" rx="23" fill="#D0EBFF"/>
  <!-- 板块二内部横格线（共 3 大条，每条宽敞易读） -->
  <g stroke="#C9D8E6" stroke-width="4" stroke-linecap="round">
    <line x1="255" y1="2405" x2="2220" y2="2405"/>
    <line x1="255" y1="2685" x2="2220" y2="2685"/>
    <line x1="255" y1="2965" x2="2220" y2="2965"/>
  </g>

  <!-- 板块二左上角装饰：一对活力橙蓝运动鞋 -->
  <g transform="translate(155, 1815)" stroke="#26221F" stroke-width="8" stroke-linejoin="round" stroke-linecap="round">
    <!-- 后鞋 -->
    <g transform="translate(22, -16) rotate(-10)">
      <path d="M 28 118 L 62 46 C 84 62, 118 68, 152 60 L 210 92 C 254 102, 276 120, 272 146 L 22 146 C 14 138, 16 126, 28 118 Z" fill="#4DABF7"/>
      <path d="M 18 142 L 274 142 L 270 164 L 22 164 Z" fill="#FFFFFF"/>
      <line x1="128" y1="74" x2="152" y2="86" stroke="#FFFFFF" stroke-width="7"/>
      <line x1="148" y1="88" x2="172" y2="100" stroke="#FFFFFF" stroke-width="7"/>
    </g>
    <!-- 前鞋 -->
    <g transform="translate(88, 42) rotate(6)">
      <path d="M 28 118 L 62 46 C 84 62, 118 68, 152 60 L 210 92 C 254 102, 276 120, 272 146 L 22 146 C 14 138, 16 126, 28 118 Z" fill="#FF922B"/>
      <path d="M 18 142 L 274 142 L 270 164 L 22 164 Z" fill="#FFFFFF"/>
      <path d="M 76 112 Q 134 128 198 106" fill="none" stroke="#339AF0" stroke-width="9"/>
      <line x1="128" y1="74" x2="152" y2="86" stroke="#FFFFFF" stroke-width="7"/>
      <line x1="148" y1="88" x2="172" y2="100" stroke="#FFFFFF" stroke-width="7"/>
    </g>
  </g>

  <!-- 板块二左下角装饰：一卷彩色跳绳 -->
  <g transform="translate(95, 2975)" stroke="#26221F" stroke-width="8" stroke-linejoin="round" stroke-linecap="round">
    <ellipse cx="135" cy="145" rx="92" ry="52" fill="none" stroke="#26221F" stroke-width="24"/>
    <ellipse cx="135" cy="145" rx="92" ry="52" fill="none" stroke="#69DB7C" stroke-width="12"/>
    <ellipse cx="145" cy="128" rx="84" ry="44" fill="none" stroke="#26221F" stroke-width="22"/>
    <ellipse cx="145" cy="128" rx="84" ry="44" fill="none" stroke="#FFD43B" stroke-width="10"/>
    <!-- 两只橙色手柄 -->
    <rect x="28" y="40" width="38" height="106" rx="16" transform="rotate(-18 47 93)" fill="#FF922B"/>
    <rect x="194" y="34" width="38" height="106" rx="16" transform="rotate(20 213 87)" fill="#FF6B6B"/>
  </g>

  <!-- 板块二右下角装饰：天蓝运动水壶 -->
  <g transform="translate(2155, 2915)" stroke="#26221F" stroke-width="8" stroke-linejoin="round" stroke-linecap="round">
    <!-- 壶盖与提环 -->
    <path d="M 122 20 C 160 12, 180 38, 166 74" fill="none" stroke="#26221F" stroke-width="9"/>
    <rect x="64" y="24" width="76" height="36" rx="12" fill="#FF922B"/>
    <rect x="52" y="54" width="100" height="28" rx="10" fill="#FFD43B"/>
    <!-- 壶身 -->
    <rect x="34" y="80" width="136" height="218" rx="34" fill="#74C0FC"/>
    <!-- 壶身防滑色带 -->
    <rect x="34" y="138" width="136" height="96" fill="#4DABF7"/>
    <!-- 小水滴徽章 -->
    <path d="M 102 156 C 102 156, 78 188, 78 202 C 78 216, 89 226, 102 226 C 115 226, 126 216, 126 202 C 126 188, 102 156, 102 156 Z" fill="#FFFFFF"/>
    <!-- 高光 -->
    <line x1="56" y1="102" x2="56" y2="124" stroke="#FFFFFF" stroke-width="7"/>
  </g>

  <!-- 页脚左下小彩星点缀 -->
  <g stroke="#26221F" stroke-width="5.5" stroke-linejoin="round">
    <polygon points="180,3315 190,3338 215,3340 196,3356 202,3380 180,3367 158,3380 164,3356 145,3340 170,3338" fill="#FFD43B"/>
    <polygon points="248,3358 255,3373 272,3375 259,3386 263,3402 248,3393 233,3402 237,3386 224,3375 241,3373" fill="#4DABF7"/>
  </g>
</svg>
'''


def draw_playful_title(canvas: Image.Image, text: str, center_x: int, y_mid: int) -> None:
    """绘制童趣粗黑描边撞色手绘主标题（每字微倾斜 + 交替明快糖果色 + 柔和阴影）。"""
    font = ImageFont.truetype(FONT_HIRA, 186, index=HIRA_W6)
    colors = [
        (255, 209, 59),   # 跳 - 明黄
        (255, 146, 43),   # 出 - 活力橙
        (105, 219, 124),  # 活 - 草绿
        (77, 171, 247),   # 力 - 天蓝
        (255, 146, 43),   # ， - 橙
        (255, 107, 107),  # 绳 - 珊瑚红
        (255, 209, 59),   # 采 - 明黄
        (77, 171, 247),   # 飞 - 天蓝
        (105, 219, 124),  # 扬 - 草绿
        (255, 107, 107),  # ！ - 红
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
        # 柔和暗阴影
        cd.text((tx + 8, ty + 10), ch, font=font, fill=(38, 34, 31, 68), stroke_width=13, stroke_fill=(38, 34, 31, 68))
        # 主字 + 粗黑马克笔描边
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


def compose() -> Path:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. SVG -> 原生 2480x3508 PNG（使用 Chrome headless 完整渲染 W3C SVG 渐变、描边与嵌套变换）
    svg_text = build_illustration_svg()
    chrome_bin = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "sports_base.html"
        png_path = Path(tmpdir) / "sports_base.png"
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

    # 2. 渲染童趣粗描边彩色主标题
    draw_playful_title(canvas, "跳出活力，绳采飞扬！", center_x=W // 2, y_mid=290)

    # 3. 渲染全部原生 300 DPI 中文矢量文字
    draw = ImageDraw.Draw(canvas)
    f_sec = ImageFont.truetype(FONT_HIRA, 84, index=HIRA_W6)
    f_body1 = ImageFont.truetype(FONT_HEITI, 62, index=HEITI_SC)
    f_body2 = ImageFont.truetype(FONT_HEITI, 68, index=HEITI_SC)
    f_sig = ImageFont.truetype(FONT_HEITI, 54, index=HEITI_SC)

    ink = (34, 30, 26)
    ink_bold = (24, 20, 16)
    ink_sig = (68, 62, 56)

    # 板块一：【跳绳的好处】（加粗关键词与板块二视觉统一，在逗号处自然换行不拆词）
    draw_centered_heading(draw, "【跳绳的好处】", cx=698, y=706, font=f_sec)
    f_card1_key = ImageFont.truetype(FONT_HIRA, 60, index=HIRA_W6)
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
    # 3 条完整一行精准贴齐横格线（y = 2405, 2685, 2965）
    tips = [
        ("1. 前脚掌落地：", "膝盖微屈轻跳，不用脚后跟砸地。", 2320),
        ("2. 手腕来摇绳：", "大臂贴紧身体，手腕发力更省力。", 2600),
        ("3. 热身与补水：", "跳前转腕转踝，跳后慢走小口喝水。", 2880),
    ]
    f_tip_key = ImageFont.truetype(FONT_HIRA, 66, index=HIRA_W6)
    for key_txt, val_txt, ty in tips:
        x_start = 264
        draw.text((x_start, ty), key_txt, font=f_tip_key, fill=ink_bold)
        kbb = draw.textbbox((x_start, ty), key_txt, font=f_tip_key)
        draw.text((kbb[2] + 4, ty + 2), val_txt, font=f_body2, fill=ink)

    # 页脚右下角留白手写署名区
    sig_y = 3328
    sig_parts = [
        ("班级：", 220),
        ("学号：", 150),
        ("姓名：", 240),
    ]
    # 计算总宽度并右对齐至 x = 2325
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
    for idx, (lbl, lw, line_w) in enumerate(part_widths):
        draw.text((sx, sig_y), lbl, font=f_sig, fill=ink_sig)
        lx0 = sx + lw + 6
        lx1 = lx0 + line_w
        draw.line((lx0, sig_y + 56, lx1, sig_y + 56), fill=(115, 108, 100), width=4)
        sx = lx1 + gap_between

    master_png = ASSETS_DIR / "jump-rope-v1-a4-300dpi.png"
    canvas.save(master_png, format="PNG", optimize=True)
    print(f"Composed master PNG: {master_png} ({canvas.size[0]}x{canvas.size[1]}px)")
    return master_png


if __name__ == "__main__":
    compose()
