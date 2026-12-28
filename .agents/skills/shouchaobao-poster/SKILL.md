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

本 Skill 是一套**完全独立、可复用于任意主题**的科普手抄报 / KT 板生产工作流（不依赖任何具体案例目录）。

核心原则：**让 AI 生图模型只画纯白底、零文字、有实景参考的手绘插画；由本地脚本在原生 `2304 × 1728`（4:3）复古纸底上无痕融纸，并矢量渲染全部印刷级中文字。**

---

## 一、Skill 内置资产（开箱即用）

本 Skill 目录自包含完整脚本、模板、纸纹素材与规范文档，可随项目使用，也可整目录复制到全局 skills 目录复用：

```text
shouchaobao-poster/
├── SKILL.md                               # 本主流程文档
├── scripts/
│   ├── compose_poster.py                  # JSON 配置驱动的 2304×1728 融纸与全矢量排版引擎
│   ├── audit_crops.py                     # 100% 原分辨率文字审计拼图 + 主图 50px 高度对齐网格
│   └── export_kt.py                       # KT 板印刷级 JPG 导出工具（cm / DPI / 自动纸色留白）
├── templates/
│   └── poster-config.example.json         # 新主题排版配置模板
├── resources/
│   └── paper-vintage-tile.png             # 通用无字复古米白纸纹平铺砖（780×138 无损 PNG）
└── references/
    ├── prompt-templates.md                # 纯白底无字插画与精准局部编辑提示词模板
    ├── layout-and-typography.md           # 2304×1728 坐标骨架、字体墨色配方与 Pillow 兼容技巧
    └── fact-checking-and-qa.md            # 事实边界、多视图三维一致性与三档原地精修手册
```

---

## 二、先选工作模式

接到任务时，先判断属于哪种场景，不要一上来就盲目重画：

| 场景 | 推荐路线 | 关键原则 |
| --- | --- | --- |
| **A. 新建主题 / 彻底重做** | 实景调研 → 写 `spec.md` → AI 纯白底无字插画 → `compose_poster.py` 原生 `2304×1728` 合成 → `audit_crops.py` 质检 → `export_kt.py` 导出 | 插画与文字彻底分离，杜绝 AI 错字与分辨率减半 |
| **B. 已有成图（如外部生图初稿）但有错字/糊字/漏项** | 先跑 `audit_crops.py` 做 **100% 局部放大审计** → 以高分原图为底，原地纸纹清理 + 矢量重排文字 + 局部移植修正插画 | 保留原生高分线稿与大标题，只修坏掉的局部 |
| **C. 他人成图、未获重做许可** | 提供 **3 档原地精修** 让用户拍板：①纯文字校对+转真JPG / ②+修错引线 / ③+替换错配小图 | 绝不覆盖原文件，最大限度尊重原作者构图与画风 |

---

## 三、标准项目目录约定（新建主题时）

每个新主题建议独立建目录，所有过程资产可追溯、不覆盖历史版本：

```text
<topic>/
├── spec.md          # 构图、逐字定稿文案、事实边界红线、排版降级优先级
├── poster.json      # 由 templates/poster-config.example.json 复制修改的排版配置
├── review.md        # 各版本 100% 放大质检记录、实测印刷参数与复盘
├── references/      # 权威实景参考照（如权威媒体/博物馆/测绘配图）
├── assets/          # 纯白底手绘素材、合成母版 PNG（原生 2304×1728）
└── output/          # 印刷成品 JPG（真 RGB JPEG，72 DPI，80×60cm / 90×60cm）
```

---

## 四、标准六步制作流程（新建 / 重做模式）

### Step 1：实景调研与事实边界定稿
1. 凡涉及真实建筑、生物、科学装置、民俗或器物，**必须先检索并查看权威实景照片/测绘资料**，归档至 `<topic>/references/`，严禁放任 AI 望文生义。
2. 编写 `<topic>/spec.md`，锁定：
   - 逐字定稿文案（主副标题、右图旁注、底部 5 个细节框、底部 5 条 3+2 要点、结语、来源免责声明）；
   - **事实边界（红线）**：仅属局部/特定子类的特征必须加限定词（如 `（仅部分地区）`、`（常见形式之一）`），缺乏实证的机理绝不写死，一律加注 `示意图｜参考……资料，非精确复原。`；
   - **全局版面约束**：默认**不加杂乱箭头、引线、连接线**，靠清晰分区与准确配图自解释。

### Step 2：生成纯白底、零文字的手绘插画素材
- **严禁让 AI 在同一张图里画小号中文字**。把画面拆成 1–2 次无字纯白底（`#FFFFFF`）钢笔淡彩插画生成：
  - **上排双主图**：16:9 纯白底双联图（外观 + 剖面/侧面，配置文件中用 `"split_pair": "left" / "right"` 自动裁切），或两张独立 4:3 单图；
  - **中排细节小图**：用 `4:3` 的 `2 × 2` 网格一次生成 4 张独立无边框小图（配置文件中用 `"grid_2x2_cell": 0..3` 自动扫描纯白分界列裁切），单张约 `576 × 432 px`，缩进 `2304 × 1728` 卡片时是**缩图而非放大**；
  - **平面图 / 结构几何图**：优先用 Python Pillow 直接绘制高精矢量示意图（另存为纯白底 PNG 填入第 5 张卡片），保证几何关系与主图三维零冲突。
- 提示词模板见 [references/prompt-templates.md](./references/prompt-templates.md)。
- 若生图服务返回 `HTTP 503` 等容量错误，**停止死循环重试**，如实汇报状态或切换本地修图方案。

### Step 3：多视图三维一致性与美学验收
拿到插画后，必须用 `read_file(..., ImageOptions={"MediaResolution": "high"})` 逐图核查：
- 检查是否出现实景形制错误、意外乱码字、背景杂物或水印；
- 对同时包含外观、剖面、平面与细节特写的主题，逐项对照 [references/fact-checking-and-qa.md](./references/fact-checking-and-qa.md) 中的三维一致性检查表。

### Step 4：原生 `2304 × 1728` 融纸合成与全矢量排版
1. 复制 [templates/poster-config.example.json](./templates/poster-config.example.json) 为 `<topic>/poster.json`，填入定稿文案与纯白底插画路径（默认自动使用 Skill 内置的 `resources/paper-vintage-tile.png` 复古纸纹，无需依赖任何其他案例文件）。
2. 运行通用合成引擎 [scripts/compose_poster.py](./scripts/compose_poster.py)：

```bash
python3 .agents/skills/shouchaobao-poster/scripts/compose_poster.py <topic>/poster.json
# 若仓库根目录存在 scripts/ 入口，也可直接运行：
# python3 scripts/compose_poster.py <topic>/poster.json
```

引擎自动完成：纯白分界列扫描裁切（零串边）→ 近白拉白 + `ImageChops.multiply` 无痕融纸 → 复古细外框 → 5 张等宽细节卡片 → 3+2 半透明胶囊 → 全量系统矢量中文字渲染。版面参数与字体配方见 [references/layout-and-typography.md](./references/layout-and-typography.md)。

### Step 5：100% 局部放大质检（必做门禁）
**绝不凭整图缩略图下结论！** 运行 [scripts/audit_crops.py](./scripts/audit_crops.py) 生成 1:1 原分辨率检查图（临时质检图可输出至会话 scratch 目录，避免污染仓库）：

```bash
python3 .agents/skills/shouchaobao-poster/scripts/audit_crops.py \
  <topic>/assets/poster-v1-final.png \
  /tmp/audit-text.png \
  --hero-grid /tmp/audit-hero-grid.png
```

使用 `read_file(..., ImageOptions={"MediaResolution": "high"})` 逐项核对：
- 全部文字 100% 锐利无错字、无碰框、无标点不统一；
- 上排双主图通过 `50 px` 红色水平网格确认地平基线、屋脊/主体高度、墙高与檐高比例一致；
- 发现任何微小瑕疵先修正配置或插画后重跑，复检通过再进入导出。

### Step 6：KT 板印刷 JPG 导出与 `sips` 元数据核验
运行 [scripts/export_kt.py](./scripts/export_kt.py)：

```bash
# 首选推荐：80×60cm（对应 60×80cm KT 板横排，4:3 原比例 1:1，2268×1701 px，零裁切零留白）
python3 .agents/skills/shouchaobao-poster/scripts/export_kt.py \
  <topic>/assets/poster-v1-final.png \
  <topic>/output/<topic>-80x60cm-72dpi.jpg \
  --width-cm 80 --height-cm 60 --dpi 72

# 备选兼容：90×60cm（对应 60×90cm KT 板横排，2551×1701 px，自动取四角纸色左右对称留白不拉伸）
python3 .agents/skills/shouchaobao-poster/scripts/export_kt.py \
  <topic>/assets/poster-v1-final.png \
  <topic>/output/<topic>-90x60cm-72dpi.jpg \
  --width-cm 90 --height-cm 60 --dpi 72 --fit contain
```

导出后**必须**执行双重校验：
1. `sips -g format -g pixelWidth -g pixelHeight -g dpiWidth -g dpiHeight -g space <output.jpg>` —— 确认 `format: jpeg`（杜绝假 `.jpg` 真 PNG）、`dpiWidth/dpiHeight: 72.000`、`space: RGB`、像素与目标物理尺寸精确一致；
2. 对导出的 `80×60cm` JPG 再做一次 `read_file(high)` 抽检，确认中文字边缘锐利无压缩伪影，并记录到 `<topic>/review.md`。
