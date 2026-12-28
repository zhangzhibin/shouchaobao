# 小学四年级健康运动（跳绳）｜质检与归档记录

## 1. 制作路径说明（验证升级后 Skill 跨题材能力）

- **参考起点**：[reference-running-a4.jpg](./reference-running-a4.jpg)（此前用 Gemini 直出并直接 A4 彩色打印的竖版黑板报实拍范例《奔跑吧，少年！》，纸面无灰底接缝）
- **交互定稿**：[spec.md](./spec.md)（竖版 A4 `21×29.7 cm @ 300 DPI`、全彩电子打印成品、聚焦「跳绳」、童趣马克笔手绘风、清爽 2 板块约 125 字、右下角留白手写署名区）
- **制作方式**：因外部 AI 生图服务临时 `HTTP 503`，直接采用**纯本地高精 SVG（Chrome 完整 W3C SVG 渲染）+ 原生 `2480 × 3508` Pillow 系统矢量中文字排版**（脚本：[compose_sports_poster.py](./scripts/compose_sports_poster.py)）。

## 2. 质检发现与修复记录

1. **渲染器避坑（首轮视觉质检拦截）**：ImageMagick 内置 `MSVG` 不支持 `<linearGradient>` 与嵌套 `<g transform>`，导致背景发黑且图标错位 → 切换为 Chrome headless 完整渲染 W3C SVG，彻底解决。
2. **断行与层级精修（100% 原分辨率文字审计）**：
   - 将板块一第一句的 `锻炼心肺耐 / 力` 调整为在逗号处自然换行（`锻炼心肺耐力，` / `助力骨骼生长。`），避免拆词；
   - 将板块一关键词（`1. 强健体魄：`、`2. 提神护眼：`）统一为 `Hiragino Sans GB W6` 加粗，与板块二视觉层级一致；
   - 调整主标题逗号基线位置，使其自然落于字底。

## 3. 各版本成品参数与验收结论（`sips` 实测）

| 文件 | 版本定位 | 物理尺寸 | 分辨率 | 像素尺寸 | 说明与质检结论 |
| --- | --- | --- | --- | --- | --- |
| [jump-rope-doubao-v2-print-a4-300dpi.jpg](./output/jump-rope-doubao-v2-print-a4-300dpi.jpg) | **豆包 v2 精修直打版（近看 A4 首选）** | `21.0 × 29.7 cm`（竖版 A4） | `300 DPI` | `2480 × 3508 px` | **「统一童趣手绘频道」近看锐度最佳**：基于豆包单绳原图（`1344 × 1792`，放大约 1.7×），通过 [fix_doubao_jump_rope.py](./scripts/fix_doubao_jump_rope.py) 整体上移原笔迹无痕消除重复行「`2. 提神护眼：`」，再经 `export_kt.py --pure-white` 色度保护校准将微灰底 `(246,245,247)` 严格归零至 `(255,255,255)`（四角纯白占比 `100.0%`，浅彩与横格线零冲淡），1748.3 KB |
| [jump-rope-nano-banana-print-a4-300dpi.jpg](./output/jump-rope-nano-banana-print-a4-300dpi.jpg) | **Nano Banana 方案 A 一次直出直打版（零返工 / 远观醒目）** | `21.0 × 29.7 cm`（竖版 A4） | `300 DPI` | `2480 × 3508 px` | **专业 2D 印刷格式描述一次直出**：基于 [nano-banana-jump-rope-full.jpg](./assets/nano-banana-jump-rope-full.jpg)（原生 `864 × 1152`，去掉“手抄报/纸张”词改用 `flat 2D print-ready digital graphic design layout` 描述），全篇零错字、零重复行、单绳一次过关、`耐力` 断行自然、元素完全不触边；经 `export_kt.py --pure-white` 导出后外圈 4% 区域严格 `(255,255,255)` 达 **`100.0%`**，1142.6 KB |
| [jump-rope-a4-300dpi.jpg](./output/jump-rope-a4-300dpi.jpg) | v1 · 纯本地矢量版（零 AI 备用） | `21.0 × 29.7 cm`（竖版 A4） | `300 DPI` | `2480 × 3508 px` | 零外部生图依赖，全 SVG + Pillow 300 DPI 直出，1186.1 KB，无抠图瑕疵 |
| [jump-rope-ai-a4-300dpi.jpg](./output/jump-rope-ai-a4-300dpi.jpg) | **v2 · 程序硬切修图反例（保留供警示，不推荐直接印刷）** | `21.0 × 29.7 cm`（竖版 A4） | `300 DPI` | `2480 × 3508 px` | Nano Banana 原图因提示词未锁死单帧物理状态而画出“头顶+脚底两根跳绳”；尝试用多边形程序硬切去掉下半圈后，**200% 放大可见左右橙色手柄与绳子分叉处存在明显蓝色尖刺、断口与残留三角片**，作为程序修图能力边界反例保留（对比截图见 `examples/showcase/pitfall-programmatic-cutout-bug.jpg`） |
| [jump-rope-v1-a4-300dpi.png](./assets/jump-rope-v1-a4-300dpi.png) | v1 无损母版 | — | — | `2480 × 3508 px` | 脚本：[compose_sports_poster.py](./scripts/compose_sports_poster.py) |
| [jump-rope-v2-ai-a4-300dpi.png](./assets/jump-rope-v2-ai-a4-300dpi.png) | v2 反例母版 | — | — | `2480 × 3508 px` | 脚本：[compose_sports_ai_poster.py](./scripts/compose_sports_ai_poster.py) |
| [nano-banana-jump-rope-full.jpg](./assets/nano-banana-jump-rope-full.jpg) | Nano Banana 方案 A 整版直出原图 | 3:4 竖版 | `300 DPI`（元数据） | `864 × 1152 px` | 改用专业 2D 印刷级电子平面设计稿格式描述（去掉“手抄报/纸张”词）一次直出；全篇零错字、单绳准确、`耐力` 不拆行、外圈 3% 均值 `[254.5, 254.6, 254.4]`（色偏仅 `0.31`，`>=248` 占 `100.0%`），原生像素偏低 |
| [doubao-jump-rope-v1.jpg](./assets/doubao-jump-rope-v1.jpg) | 豆包直出 v1（原图存档） | 3:4 竖版 | `72 DPI` | `1500 × 2000 px` | 整图彩铅画风高度统一；存在 2 处瑕疵：腰后多半根蓝绳（双绳闭合圈）、板块一重复一行 `2. 提神护眼：` |
| [doubao-jump-rope-v2.jpg](./assets/doubao-jump-rope-v2.jpg) | 豆包直出 v2（单绳原图存档） | 3:4 竖版 | `72 DPI` | `1344 × 1792 px` | 跳绳已完美修为单根头顶高拱弧、手柄衔接自然无毛刺（与程序硬切反例形成鲜明对照）；仅板块一留有一行孤立重复的 `2. 提神护眼：` |

### 4. Nano Banana vs 豆包 v2（A4 300 DPI 1:1 原像素切片实测）

![Nano Banana 与豆包 v2 A4 300DPI 100% 清晰度实测对比](../showcase/compare-nb-vs-doubao-100pct.jpg)

- **一次成图省心度**：Nano Banana 方案 A 胜出——改用专业 2D 印刷级电子设计稿格式描述后，一次直出即达成零错字、零重复行、`耐力` 自然换行、单绳物理正确、无触边且外圈色偏仅 `0.31`（可直接打印无灰框），无需二次返工。
- **A4 近看锐度与手写质感**：豆包 v2 修复版胜出——原生分辨率高出约 `2.4×` 像素（`1344×1792` vs `864×1152`），放大到 A4 300 DPI 后人物描边与楷体手写字笔画更锐利。
- **使用建议**：贴教室黑板报 1–2 米远观两者均可（Nano Banana 方案 A 粗字更醒目且零返工）；若作为近距离阅览或上交纸质 A4 作业，优先选豆包 v2 精修直打版。

### v2-ai 踩坑复盘（核心教训）
1. **跳绳“双绳”根因**：原提示词同时提及头顶与脚底（或“完整弧线”），导致 Nano Banana 与豆包均将两个物理时刻叠画成 360° 闭合圈。儿童手抄报优选**单根头顶高拱弧**（构图饱满且不与脚下彩虹跑道打架），必须在提示词源头严禁第二根绳。
2. **程序修图的能力边界（反例教训）**：程序擦除适合独立文字、空白纸面错引线等有清晰留白边界的元素；**一旦要删的部分与保留主体共线分叉粘连（如两根绳子共一个橙色手柄顶端），硬多边形一刀切必然留下毛刺、断口与碎块**。而且缩略图极易漏看，接缝处必须放大到 `200%–400%` 实查！
3. **视觉成熟度对齐教训（实测延伸结论）**：即使给代码框架加上 Rough 波浪抖动、SVG 彩铅毛边滤镜与开源手写/童趣字体，若把“精致 AI 插画 + 绝对端正的系统矢量字 + 刻意幼稚歪扭的代码框”混拼在一起，仍会因工艺成熟度撕裂而像“大人用电脑帮孩子拼作业”。童趣手绘电子稿更宜由同一生图模型直出统一画风整图，代码仅做最小侵入修错字；纯代码+无字插画最适合专业科普展板频道。
