# 小学四年级健康运动（跳绳）｜质检与归档记录

## 1. 制作路径说明（验证升级后 Skill 跨题材能力）

- **参考起点**：[reference-running-a4.jpg](./reference-running-a4.jpg)（竖版 A4 手涂色黑板报范例《奔跑吧，少年！》）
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
| [jump-rope-a4-300dpi.jpg](./output/jump-rope-a4-300dpi.jpg) | **v1 · 纯本地矢量版（可用印刷版）** | `21.0 × 29.7 cm`（竖版 A4） | `300 DPI` | `2480 × 3508 px` | 零外部生图依赖，全 SVG + Pillow 300 DPI 直出，1186.1 KB，无抠图瑕疵 |
| [jump-rope-ai-a4-300dpi.jpg](./output/jump-rope-ai-a4-300dpi.jpg) | **v2 · 程序硬切修图反例（保留供警示，不推荐直接印刷）** | `21.0 × 29.7 cm`（竖版 A4） | `300 DPI` | `2480 × 3508 px` | Nano Banana 原图因提示词未锁死单帧物理状态而画出“头顶+脚底两根跳绳”；尝试用多边形程序硬切去掉下半圈后，**200% 放大可见左右橙色手柄与绳子分叉处存在明显蓝色尖刺、断口与残留三角片**，作为程序修图能力边界反例保留（对比截图见 `examples/showcase/pitfall-programmatic-cutout-bug.jpg`） |
| [jump-rope-v1-a4-300dpi.png](./assets/jump-rope-v1-a4-300dpi.png) | v1 无损母版 | — | — | `2480 × 3508 px` | 脚本：[compose_sports_poster.py](./scripts/compose_sports_poster.py) |
| [jump-rope-v2-ai-a4-300dpi.png](./assets/jump-rope-v2-ai-a4-300dpi.png) | v2 反例母版 | — | — | `2480 × 3508 px` | 脚本：[compose_sports_ai_poster.py](./scripts/compose_sports_ai_poster.py) |

### v2-ai 踩坑复盘（核心教训）
1. **跳绳“双绳”根因**：原提示词同时提及头顶与脚底（或“完整弧线”），导致 Nano Banana 与豆包均将两个物理时刻叠画成 360° 闭合圈。儿童手抄报优选**单根头顶高拱弧**（构图饱满且不与脚下彩虹跑道打架），必须在提示词源头严禁第二根绳。
2. **程序修图的能力边界（反例教训）**：程序擦除适合独立文字、空白纸面错引线等有清晰留白边界的元素；**一旦要删的部分与保留主体共线分叉粘连（如两根绳子共一个橙色手柄顶端），硬多边形一刀切必然留下毛刺、断口与碎块**。而且缩略图极易漏看，接缝处必须放大到 `200%–400%` 实查！
