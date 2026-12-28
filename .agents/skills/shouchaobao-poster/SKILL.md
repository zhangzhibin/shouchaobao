---
name: shouchaobao-poster
description: >-
  End-to-end workflow for creating, auditing, repairing, and print-exporting
  museum-grade Chinese educational posters / hand-drawn newspapers (手抄报 / 科普展板 / KT板).
  Use when designing a new poster topic, fact-checking architectural or scientific
  illustrations, fixing AI-generated Chinese typos/leader lines/mismatched thumbnails
  in-place, composing pure watercolor illustrations with crisp native 2304x1728 vector
  Chinese typography, or exporting verified 72 DPI RGB JPGs for 60x80cm / 60x90cm KT boards.
---

# 手抄报与科普展板制作工作流（Shouchaobao Poster）

本 Skill 沉淀了一套兼顾**事实严谨性、手绘美学、印刷级中文锐度与 KT 板规范**的手抄报生产流程。核心原则：**让生图模型只画纯白底、零文字、有实景参考的手绘插画；由本地脚本在原生 `2304 × 1728`（4:3）复古纸底上融合插画并渲染全部矢量中文字。**

---

## 一、先选工作模式

接到任务时，先判断属于哪种场景，不要一上来就盲目重画：

| 场景 | 推荐路线 | 关键原则 |
| --- | --- | --- |
| **A. 新建主题 / 彻底重做** | 实景调研 → 写 `spec.md` → AI 纯白底无字插画 → 原生 `2304 × 1728` 融纸与矢量排版 → 导出 KT 板 JPG | 插画与文字彻底分离，杜绝 AI 错字与分辨率减半 |
| **B. 已有成图（如豆包初稿）但有错字/糊字/漏项** | 先做 **100% 局部放大文字审计** → 以高分原图为底，原地纸纹清理 + 矢量重排文字 + 局部移植修正插画 | 保留原生高分线稿与大标题，只修坏掉的局部 |
| **C. 他人成图、未获重做许可** | 提供 **3 档原地精修** 让用户拍板：①纯文字校对+转真JPG / ②+修错引线 / ③+替换错配小图 | 绝不覆盖原文件，最大限度尊重原作者构图与画风 |

---

## 二、标准项目目录约定

每个主题独立建目录，所有过程资产可追溯、不覆盖历史版本：

```text
<topic>/
├── spec.md         # 构图、逐字定稿文案、事实边界红线、排版降级优先级
├── review.md       # 各版本 100% 放大质检记录、实测印刷参数与复盘
├── references/     # 权威实景参考照（如新华社/中新网/地方日报配图）
├── assets/         # 纯白底手绘素材、合成母版 PNG（原生 2304×1728）
└── output/         # 印刷成品 JPG（真 RGB JPEG，72 DPI，80x60cm / 90x60cm）
```

---

## 三、标准六步制作流程（新建 / 重做模式）

### Step 1：实景调研与事实边界定稿
1. 凡涉及真实建筑、民俗、自然或器物，**必须先检索并查看权威实景照片**，归档至 `<topic>/references/`。绝不放任 AI 望文生义（例如把圆拱船型屋画成翘脊马鞍顶、把狭长矩形平面画成尖头独木舟、把整齐斜砌人字山墙画成杂乱圆石）。
2. 编写 `<topic>/spec.md`，锁定：
   - 逐字定稿文案（主副标题、主图旁注、5 个细节框、底部 5 条 3+2 总结、结语、来源免责声明）；
   - **事实边界（红线）**：凡仅属局部现象的必须加限定词（如`（仅部分民居）`、`（高脚式）`），无可靠资料支撑的机理不写死，一律加注 `示意图｜参考……资料，非精确复原。`；
   - **全局版面约束**：默认**不加杂乱箭头、引线、连接线**，靠分区排版与清晰配图自解释。

### Step 2：生成纯白底、零文字的手绘插画素材
- **严禁让 AI 在同一张图里画小号中文字**。把画面拆成 1–2 次无字纯白底（`#FFFFFF`）淡彩钢笔插画生成，大幅提高单图有效像素与成功率：
  - **主图**：外立面 + 剖面/侧面（16:9 双联或两张 4:3 单图），传权威实景照作形制参考，传同系列旧海报作画风参考；
  - **细节小图**：用 `4:3` 的 `2 × 2` 网格一次生成 4 张独立无边框小图（每张原生约 `576 × 432 px`，缩进 `2304 × 1728` 海报卡片时是**缩图而非放大**，极其锐利）；
  - **平面图 / 几何示意图**：优先用 Python Pillow 直接在 `2304 × 1728` 上精确绘制，确保柱网、门窗与主图三维零冲突。
- 提示词模板见 [references/prompt-templates.md](./references/prompt-templates.md)。
- 若生图服务返回 `HTTP 503` 等容量错误，**停止死循环重试**，如实汇报状态或切换本地修图方案。

### Step 3：多视图三维一致性与美学验收
拿到插画后，必须以 `read_file(..., ImageOptions={"MediaResolution": "high"})` 逐图核查：
- 检查是否出现实景形制错误、多出来的乱码字、背景杂物或水印；
- **多视图对照**（外观 / 剖面 / 平面 / 细节框）：核对柱子落点、柱墙关系、墙高与檐高、门窗方位、挑檐方向是否三维一致；必要时画 50px 水平参考线拼图实测高度对齐。详细检查表见 [references/fact-checking-and-qa.md](./references/fact-checking-and-qa.md)。

### Step 4：原生 `2304 × 1728` 融纸合成与全矢量排版
在原生 `2304 × 1728`（4:3）复古米白纸纹底图上通过 Python + Pillow 合成无损母版 PNG：
- **裁切零串边**：自动扫描纯白零非白像素列做分割，不盲按 `w // 2` 切分；
- **无痕水彩融纸**：将纯白底素材近白像素平滑拉白（LUT `228..246 → 255`），用 `ImageChops.multiply` 正片叠底融入复古纸纹，零白框贴纸感；
- **全矢量中文字**：大标题与卡片标题用 `Songti SC Black/Bold`，正文、说明与 3+2 底部胶囊统一用 `STHeiti Medium`（或匹配原图的 `Hiragino Sans GB W6`）；
- 版面像素规范与 Pillow 8.4 兼容性细节见 [references/layout-and-typography.md](./references/layout-and-typography.md)。

### Step 5：100% 局部放大质检（必做门禁）
**绝不凭整图缩略图下结论！**
1. 导出 100% 原分辨率局部拼图（覆盖全部小字区域、平面图卡片及每处修补边界）；
2. 用 `read_file(high)` 逐字核对：无错字、无畸变字（重点盯防 `垒`、`檐`、`精`、`紧` 等复杂字）、无碰框、无纸纹采样串入旧字或屋角、无残留旧引线；
3. 发现任何微小瑕疵先修脚本重跑，复检通过后再导出成品。

### Step 6：KT 板印刷 JPG 导出与 `sips` 元数据核验
运行内置导出脚本 [scripts/export_kt.py](./scripts/export_kt.py)（同时兼容项目根目录 `scripts/export_kt.py`）：

```bash
# 首选推荐：80x60cm（对应 60x80cm KT 板横排，4:3 原比例 1:1，2268×1701 px，零裁切零留白）
python3 scripts/export_kt.py <topic>/assets/<master>.png <topic>/output/<name>-80x60cm-72dpi.jpg --width-cm 80 --height-cm 60 --dpi 72

# 备选兼容：90x60cm（对应 60x90cm KT 板横排，2551×1701 px，自动取四角纸色左右对称留白不拉伸）
python3 scripts/export_kt.py <topic>/assets/<master>.png <topic>/output/<name>-90x60cm-72dpi.jpg --width-cm 90 --height-cm 60 --dpi 72 --fit contain
```

导出后**必须**执行双重校验：
1. `sips -g format -g pixelWidth -g pixelHeight -g dpiWidth -g dpiHeight -g space <output.jpg>` —— 确认 `format: jpeg`（杜绝假 `.jpg` 真 PNG）、`dpiWidth/dpiHeight: 72.000`、`space: RGB`、像素与目标物理尺寸精确一致；
2. 对导出的 `80×60cm` JPG 再做一次 `read_file(high)` 抽检，确认中文字边缘锐利无压缩伪影，并更新 `<topic>/review.md` 与根 `README.md`。
