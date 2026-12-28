---
name: shouchaobao-poster
description: >-
  Universal two-layer workflow for creating, auditing, repairing, and print-exporting
  Chinese hand-drawn newspapers and educational posters (任意主题手抄报 / 科普展板 / 读书小报 / KT板),
  covering history, science, biology, literature, culture, architecture, safety, and holiday themes.
  Combines a domain-agnostic 6-stage creation methodology with pluggable layout/visual presets
  (including the bundled 2304x1728 museum watercolor 4:3 preset, JSON composer, 100% text audit tool,
  and 72 DPI RGB KT board exporter).
---

# 通用手抄报与科普展板工作流（Shouchaobao Poster）

本 Skill 采用**「通用抽象流程（Layer 1） + 可插拔版式预设（Layer 2）」**双层架构，适用于**任意主题**（科普百科、历史时间轴、生物图鉴、读书小报、节日文化、地理人文、建筑解析、安全教育等）与**任意创作起点**。

- **Layer 1（通用六阶段方法论）**：跨题材、跨媒介不变的核心生产逻辑——先定立意与规格，再做考据与信息分层，再按内容逻辑选构图与视觉系统，然后分层生产与图文分离合成，经过多维度 100% 质检闭环，最后按介质规范交付归档。
- **Layer 2（可插拔预设 Preset）**：将某种具体的画幅、配色、版式骨架与自动化脚本打包为可直接调用的预设；本 Skill 内置开箱即用的 **`museum-watercolor-4x3`** 预设（原生 `2304 × 1728` 复古纸纹 + 钢笔淡彩 + 5 卡片 + 3+2 总结胶囊），也可按需切换为时间轴、双栏对比、中心辐射或手账分栏等任意自定义版式。

---

## 一、Skill 内置资产（零案例依赖，自包含）

```text
shouchaobao-poster/
├── SKILL.md                               # 本主流程（双层架构）
├── scripts/
│   ├── compose_poster.py                  # 内置预设 museum-watercolor-4x3 的 JSON 驱动合成引擎
│   ├── audit_crops.py                     # 通用 100% 原分辨率文字审计拼图 + 主图高度参考网
│   └── export_kt.py                       # 通用印刷级 JPG 导出（任意 cm / DPI / 自动留白适配）
├── templates/
│   └── poster-config.example.json         # 内置预设的 JSON 排版配置模板
├── resources/
│   └── paper-vintage-tile.png             # 通用无字复古米白纸纹平铺砖（780×138 无损 PNG）
└── references/
    ├── layout-and-typography.md           # 构图选型指南 + 内置预设 museum-watercolor-4x3 详细规范
    ├── prompt-templates.md                # 纯白底无字插画与单点局部编辑提示词模板
    └── fact-checking-and-qa.md            # 事实边界、图文/三维一致性与三档原地精修手册
```

---

## 二、动手前先选创作模式

接到任务时，先根据起点判断最省力、最不破坏原作的路径：

| 起点模式 | 适用场景 | 核心做法 |
| --- | --- | --- |
| **模式 A：全新创作 / 彻底重做** | 新主题、或旧稿结构性硬伤过多 | 完整执行 Layer 1 六阶段；图文彻底分离，选用内置预设或定制版式 |
| **模式 B：已有初稿混合精修** | 已有 AI/外部成图，构图好但有错字、糊字或局部画错 | 保留原图高分底版 → 100% 局部审计 → 纸纹清理 + 矢量重排文字 + 局部移植修正插画 |
| **模式 C：他人成图原地修复** | 他人作品、未获重做许可 | 原文件只读不覆盖，提供 **3 档原地精修** 由用户选择：①纯文字校对+转真JPG / ②+修错引线 / ③+替换错配小图 |

---

## 三、Layer 1：任意手抄报通用六阶段流程

```mermaid
flowchart TB
    Start(["选择起点模式"]) --> ModeA["模式 A：全新创作 / 彻底重做"]
    Start --> ModeB["模式 B：已有初稿混合精修"]
    Start --> ModeC["模式 C：他人成图三档原地修复"]

    subgraph L1 ["Layer 1 · 通用抽象六阶段（跨题材通用主干）"]
        direction LR
        S1["01 定位与规格｜核心立意 · 受众 · 锁死画幅"]
        S2["02 考据与信息架构｜权威参考 · 事实边界 · L1-L4分层"]
        S3["03 构图与视觉系统｜逻辑选骨架 · 纸纹配色字体"]
        S4["04 分层生产与合成｜纯白底无字图 + 原生高分矢量字"]
        S5["05 多维度质检闭环｜图文一致性 · 100%原像素审计"]
        S6["06 介质交付与归档｜格式/DPI/留白核验 · 成套归档"]
        S1 --> S2 --> S3 --> S4 --> S5
        S5 -- "不通过：单点修订（保留旧版）" --> S4
        S5 -- "验收通过" --> S6
    end

    subgraph L2 ["Layer 2 · 可插拔版式预设（Presets）"]
        direction LR
        P1["内置：museum-watercolor-4x3（2304×1728 复古淡彩）"]
        P2["时间轴 / 路径型"]
        P3["双栏 / 矩阵对比型"]
        P4["中心辐射 / 手账分栏型"]
    end

    ModeA --> S1
    ModeB --> S5
    ModeC --> S5
    S3 -. "选用 / 切换预设" .-> L2
    L2 -. "驱动排版与脚本" .-> S4
```

### 阶段 1：选题立意与载体定位（Define）
1. **收束核心立意**：把宽泛题材提炼为一句主旨（决定“重点讲什么、主动舍弃什么”）。
2. **明确受众与阅读距离**：决定文字密度、字号下限与语言风格（如小学生阅读 / 科普展板远观 / 读书分享）。
3. **锁死载体与画幅比例**：开工前确定目标物理尺寸或屏幕比例（如 4开/8开纸、60×80cm / 60×90cm KT 板、A3 打印、竖版海报），绝不画完再强行拉伸。

### 阶段 2：内容考据与信息架构（Research & Structure）
1. **划定事实边界**：区分「确凿事实」「仅在局部/特定条件下成立的特征」与「缺乏实证的推测」；涉及真实事物、历史人物、自然生物或科学装置时，**先查权威图文/实景参考并归档至 `references/`**。
2. **建立四级信息层级**（写入 `<topic>/spec.md`）：
   - `L1 标题层`：主标题 + 点题副标题（3 秒看懂主题与视角）；
   - `L2 主视觉层`：最核心的视觉主体、场景或主图解；
   - `L3 拆解模块层`：3–6 个并列或递进的知识单元；
   - `L4 总结与元信息层`：核心规律归纳、一句凝练结语与参考来源声明。
3. **预设删减优先级**：提前约定版面放不下时“先合并/删哪项、必须保留哪项”，避免后期硬塞。

### 阶段 3：构图骨架与视觉语言设计（Layout & Art Direction）
1. **按内容逻辑选构图骨架**（详见 [references/layout-and-typography.md](./references/layout-and-typography.md)）：
   - **总分拆解型**（主视觉 + 细节卡片 + 底部归纳）：建筑、生物、器物、科学原理、节气/百科科普（可直接套用内置预设 `museum-watercolor-4x3`）；
   - **时间轴 / 路径型**：历史沿革、人物生平、工艺流程、植物生长周期；
   - **双栏 / 矩阵对比型**：古今对比、分类辨析、正反观点、地域差异；
   - **中心辐射 / 手账分栏型**：读书小报、节日文化、游记、安全教育。
2. **统一视觉系统**：锁定底纸质感、主辅配色（通常 ≤ 3–4 个色系）、插画画风、标题/正文字体层级，并刻意保留留白。
3. **克制装饰原则**：默认**不加杂乱箭头、引线、无关贴纸与花哨重框**，靠分区排版与清晰配图自解释。

### 阶段 4：分层生产与图文分离合成（Produce）
核心铁律：**视觉素材与文字排版彻底分离**（AI 只画纯白底/透明底无字插画，复杂几何/数据图表由程序或矢量工具精确绘制，文字一律在原生高分辨率画布上由系统矢量字体渲染）。
1. **分块生产插画素材**：按构图模块分别产出主图、细节小图网格（如 `2×2`）或自定义示意图，提示词模板见 [references/prompt-templates.md](./references/prompt-templates.md)。若生图服务报 `HTTP 503` 等容量错误，停止死循环重试并如实汇报。
2. **原生高分合成与排版**：
   - 使用内置预设 `museum-watercolor-4x3` 时，直接填写 `<topic>/poster.json` 并运行 `compose_poster.py`；
   - 使用其他构图骨架（如时间轴、竖版手账）时，复用相同的「复古/纯色底纸 + 纯白底正片叠底融纸 + 系统高清矢量字体渲染」底层原则编写对应布局脚本或使用专业排版工具。

### 阶段 5：多维度质检与单点迭代闭环（Audit & Iterate）
**绝不凭整图缩略图下结论！** 详细检查表见 [references/fact-checking-and-qa.md](./references/fact-checking-and-qa.md)：
1. **图文与逻辑一致性校验**：文字表述与配图细节是否 100% 吻合？多模块/多视图之间是否存在比例或逻辑冲突？有无绝对化或失实措辞？
2. **100% 实际阅读比例审计**：运行 `audit_crops.py`（或按阅读比例局部裁切）逐字排查错别字、糊字、缺字（如宋体 `U+30FB` 方块）、碰框、对齐偏差与标点不统一。
3. **单点精准修订**：每次只锁定一个具体问题修正，历史版本只增不覆。

### 阶段 6：介质适配与可复现归档（Deliver & Archive）
1. **按目标介质导出并核验参数**：使用 `export_kt.py` 导出印刷级 JPG（`quality=95, subsampling=0`）并用 `sips` 校验真实格式（杜绝假 `.jpg` 真 PNG）、DPI、像素与 RGB 色彩空间；再对成品做一次高分辨率文字抽检。
2. **标准项目归档结构**：
   ```text
   <topic>/
   ├── spec.md          # 立意、定稿文案、事实边界与删减优先级
   ├── poster.json      # 排版配置（使用内置预设时）
   ├── review.md        # 各版本 100% 质检记录与实测导出参数
   ├── references/      # 权威实景/资料参考图
   ├── assets/          # 纯白底素材与无损合成母版 PNG
   └── output/          # 最终印刷/发布成品 JPG
   ```

---

## 四、Layer 2：开箱即用的内置预设（`museum-watercolor-4x3`）

当你的主题适合**「总分拆解型 + 横版 4:3 复古钢笔淡彩科普展板」**时，可直接零代码走完第 4–6 步：

```bash
# 1. 复制配置模板并填入定稿文案与纯白底插画路径
cp .agents/skills/shouchaobao-poster/templates/poster-config.example.json <topic>/poster.json

# 2. 原生 2304×1728 无痕融纸合成与全矢量中文字排版（内置纸纹，零外部案例依赖）
python3 .agents/skills/shouchaobao-poster/scripts/compose_poster.py <topic>/poster.json

# 3. 100% 原分辨率文字审计拼图 + 可选 50px 主图高度参考网
python3 .agents/skills/shouchaobao-poster/scripts/audit_crops.py \
  <topic>/assets/poster-v1-final.png \
  /tmp/audit-text.png \
  --hero-grid /tmp/audit-hero-grid.png

# 4. 导出 KT 板印刷级 JPG（80×60cm 4:3 原比例首选；90×60cm 自动纸色留白备选）
python3 .agents/skills/shouchaobao-poster/scripts/export_kt.py \
  <topic>/assets/poster-v1-final.png \
  <topic>/output/<topic>-80x60cm-72dpi.jpg \
  --width-cm 80 --height-cm 60 --dpi 72

python3 .agents/skills/shouchaobao-poster/scripts/export_kt.py \
  <topic>/assets/poster-v1-final.png \
  <topic>/output/<topic>-90x60cm-72dpi.jpg \
  --width-cm 90 --height-cm 60 --dpi 72 --fit contain
```

> 若仓库根目录存在 `scripts/` 快捷入口，上述命令也可直接简写为 `python3 scripts/compose_poster.py ...`。若当前主题更适合时间轴、双栏对比、竖版手账等其他版式，按 Layer 1 阶段 3–4 自由规划构图，仍可继续复用 `resources/paper-vintage-tile.png`、`audit_crops.py` 与 `export_kt.py`。
