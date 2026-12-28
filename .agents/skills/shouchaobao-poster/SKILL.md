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
│   ├── paper-vintage-tile.png             # 通用无字复古米白纸纹平铺砖（780×138 无损 PNG）
│   └── fonts/                             # 内置开源商用中文字体（SIL OFL 1.1）
│       ├── ZCOOLKuaiLe-Regular.ttf        # 站酷快乐体（圆润童趣标题）
│       └── LXGWWenKaiLite-Medium.ttf      # 霞鹜文楷 Lite Medium（温暖手写楷体正文）
└── references/
    ├── layout-and-typography.md           # 构图选型指南 + 内置预设 museum-watercolor-4x3 详细规范
    ├── prompt-templates.md                # 纯白底无字插画与单点局部编辑提示词模板
    ├── fact-checking-and-qa.md            # 事实边界、图文/三维一致性与三档原地精修手册
    └── faq.md                             # 常见问题（FAQ）与两个实战案例避坑复盘
```

---

## 二、动手前先做两步分流（交付形态 + 起点模式）

### 第一步：先定交付形态（排除非手抄报选项）
若原始需求包含非手抄报选项（例如“手抄报 / 书法作品二选一”），先确认用户选择做手抄报，再锁定交付形态：

| 交付形态 | 适用场景 | 最终产出物 |
| --- | --- | --- |
| **形态 1：电子打印成品** | 展板（KT 板 72 DPI）、贴黑板报打印纸（A4/A3/8开 300 DPI）、电子分享图 | 高分无损母版 PNG + 核验通过的印刷级 JPG |
| **形态 2：手绘辅助包** | 校园手抄报作业（学生自己在 8开/A3/A4 纸上手画手写） | 彩图参考范例 + 可打印黑白描摹线稿/写字格 + 按年级控字的抄写文案与配色建议 |

### 第二步：再选起点模式（电子制作时）

| 起点模式 | 适用场景 | 核心做法 |
| --- | --- | --- |
| **模式 A：全新创作 / 彻底重做** | 新主题、或旧稿结构性硬伤过多 | 完整执行 Layer 1 六阶段；图文彻底分离，选用合适预设或自定义版式 |
| **模式 B：已有初稿混合精修** | 已有 AI/外部成图，构图好但有错字、糊字或局部画错 | 保留原图高分底版 → 100% 局部审计 → 纸纹清理 + 矢量重排文字 + 局部移植修正插画 |
| **模式 C：修改其他 AI 成品（原地精修）** | 已有其他 AI（如豆包、即梦）画好的成图，想保留原构图只修瑕疵 | 原文件只读不覆盖，提供 **3 档原地精修**：①修文字 / ②+修错引线 / ③+替换错配小图 |

---

## 三、Layer 1：任意手抄报通用六阶段流程

> **一句话白话版（1 分钟看懂）**：
> 1. **确定主题**：这次手抄报想讲什么？给谁看？最后要印多大（KT 板、A3 纸还是手机图）？
> 2. **找资料、理内容**：查靠谱资料和实景图，分清哪些是真事、哪些不能瞎编；把内容压缩成“标题 + 主图 + 几个要点 + 总结”。
> 3. **定版面、选画风**：看内容适合怎么排（总分、时间轴、左右对比还是手账风），定好底色、配色和画风，留出呼吸感。
> 4. **画图、排版写字**：先把插画和配图单独做好（不让 AI 硬画小字），再拼到大画布上，用清晰字体把文字整齐排上去。
> 5. **放大查错、改细节**：别只看缩略图！把每个字放大检查有没有错字、糊字，再核对图和字是不是一回事；哪错改哪。
> 6. **导出成品、留档**：按打印店或分享要求导出合格文件（核对尺寸、DPI 和格式），把文案、参考图和源文件归档方便下次复用。

```mermaid
flowchart TB
    Start(["先看起点"]) --> ModeA["模式 A：从头新建 / 彻底重做"]
    Start --> ModeB["模式 B：已有初稿，局部精修"]
    Start --> ModeC["模式 C：修改其他 AI 成品，原地微调"]

    subgraph L1 ["Layer 1 · 通用六阶段（白话主干）"]
        direction LR
        S1["01 确定主题｜讲什么 · 给谁看 · 印多大"]
        S2["02 找资料理内容｜查参考 · 划边界 · 分层级"]
        S3["03 定版面选画风｜选构图 · 定配色 · 留白"]
        S4["04 画图排版写字｜先出无字图 · 再排矢量字"]
        S5["05 放大查错改细节｜核图文一致 · 100%查字"]
        S6["06 导出成品留档｜核对打印参数 · 归档源文件"]
        S1 --> S2 --> S3 --> S4 --> S5
        S5 -- "发现问题：哪错改哪（保留旧版）" --> S4
        S5 -- "全部过关" --> S6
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
    S3 -. "选好模板/画风" .-> L2
    L2 -. "直接驱动出图排版" .-> S4
```

### 阶段 1：确定主题与尺寸（定位与规格）
1. **收束核心立意**：把宽泛题材提炼为一句主旨（决定“重点讲什么、主动舍弃什么”）。
2. **明确受众、阅读距离与作业要素**：决定文字密度、字号下限与语气；校园作业须额外确认**年级/年龄段、手抄总字数上限**（如小学低中年级单版约 100–200 字，短句易抄完）以及是否需要预留**班级 / 学号 / 姓名署名栏**。
3. **锁死载体、画幅与分辨率**：开工前确定目标物理尺寸与方向（如远观 KT 板 `60×80cm @ 72 DPI`，近看黑板报/纸质交稿 A4/A3/8开 `@ 300 DPI`，或纯手绘素描纸比例），绝不画完再强行拉伸。

### 阶段 2：找资料、理内容（考据与信息架构）
1. **按题材分级把控事实边界**（详见 [references/fact-checking-and-qa.md](./references/fact-checking-and-qa.md)）：
   - **写实考据类**（建筑、历史文物、自然生物、科学装置）：**必须先查权威实景/测绘照并归档至 `references/`**，区分「确凿事实 / 局部特征 / 待证推论」，局部特征加限定词，角落保留 `示意图｜参考……资料，非精确复原。`；
   - **校园科普/倡导类**（健康运动、安全教育、环保、节日、读书小报）：重点核对**常识准确与儿童安全边界**（符合目标年龄段规范、不写成人化建议、不夸大功效），无需强加“非精确复原”。
2. **建立四级信息层级**（写入 `<topic>/spec.md`）：
   - `L1 标题层`：主标题 + 点题副标题（3 秒看懂主题与视角）；
   - `L2 主视觉层`：最核心的视觉主体、场景或主图解；
   - `L3 拆解模块层`：3–6 个并列或递进的知识单元；
   - `L4 总结与元信息层`：核心规律/口号、结语，以及参考来源声明或校园署名栏（班级/学号/姓名）。
3. **预设删减优先级**：提前约定版面放不下时“先合并/删哪项、必须保留哪项”，避免后期硬塞。

### 阶段 3：定版面、选画风（构图与视觉系统）
1. **按内容逻辑选构图骨架**（详见 [references/layout-and-typography.md](./references/layout-and-typography.md)）：
   - **总分拆解型**（主视觉 + 细节卡片 + 底部归纳）：建筑、生物、器物、科学原理、节气/百科科普（博物科普风可直接套用内置预设 `museum-watercolor-4x3`）；
   - **时间轴 / 路径型**：历史沿革、人物生平、工艺流程、植物生长周期；
   - **双栏 / 矩阵对比型**：古今对比、分类辨析、正反观点、地域差异；
   - **中心辐射 / 手账分栏型**：读书小报、健康运动、节日文化、游记、安全教育。
2. **视觉成熟度对齐铁律（三大创作频道选型）**：
   一张手抄报协调与否，关键在于**插画、边框、底纹与字体是否处于同一个“工艺成熟度”频道**，切忌混拼（例如用“刻意歪扭幼稚的代码徒手框”去配“精致二次元 AI 角色 + 一丝不苟的系统印刷字”，会显得像大人帮孩子用电脑拼凑）：
   - **专业科普展板频道**（博物、建筑、自然图鉴）：精细插画 + 克制细框 + 端正矢量字 → 最适合 **「AI 纯白底无字插画 + 本地代码排版」**（内置 `museum-watercolor-4x3` 预设即为此频道）；
   - **统一童趣手绘电子稿频道**（校园活力宣传、儿童主题直打）：优先让 **同一生图模型一次生成统一画风与笔触的整图**，本地代码**只做最小侵入原地修错字/删重复行**，不要用代码去硬拼不同成熟度的边框；
   - **真·学生手工参与频道**（小学手抄报作业）：不要在电脑里假装“小孩画歪”，直接输出**干净统一的黑白线稿（+ 留白横格）**，把涂色与手写交还给孩子自己完成。
   - **字体与配色**：内置 `museum-watercolor-4x3` 仅适合博物科普展板；校园活力主题可使用 Skill 内置开源字体 `ZCOOLKuaiLe-Regular.ttf`（站酷快乐体）与 `LXGWWenKaiLite-Medium.ttf`（霞鹜文楷）及明快配色。
3. **克制装饰原则**：默认**不加杂乱箭头、引线、无关贴纸与花哨重框**，靠分区排版与清晰配图自解释。

### 阶段 4：画图、排版写字（分层生产与图文合成）
核心铁律：**视觉素材与文字排版彻底分离**（AI 只画纯白底/透明底无字插画，复杂几何/数据图表由程序或矢量工具精确绘制，文字一律在原生高分辨率画布上由系统矢量字体渲染）。
1. **电子打印成品路径**：
   - 按构图模块分别产出主图、细节小图网格（如 `2×2`）或自定义示意图，提示词模板见 [references/prompt-templates.md](./references/prompt-templates.md)。
   - 使用内置预设 `museum-watercolor-4x3` 时，直接填写 `<topic>/poster.json` 并运行 `compose_poster.py`；使用其他构图骨架（如时间轴、校园手账）时，复用相同的「底纸 + 纯白底正片叠底融纸 + 系统高清矢量字体」底层原则合成。
2. **手绘辅助包路径（校园手画交稿）**：
   - 生成一份简洁明快的**彩图范例** + 一份**黑白轮廓线稿图**（留出清晰的空白写字框与署名栏），再配套输出按板块整理好、控制好字数的**手抄文案清单**与 **3–4 色配色建议**，让孩子轻松描摹抄写。

### 阶段 5：放大查错、改细节（多维度质检与迭代）
**绝不凭整图缩略图下结论！** 详细检查表见 [references/fact-checking-and-qa.md](./references/fact-checking-and-qa.md)：
1. **图文与逻辑一致性校验**：文字表述与配图细节是否 100% 吻合？多模块/多视图之间是否存在比例或逻辑冲突？有无绝对化或失实措辞？
2. **100% 实际阅读比例审计**：运行 `audit_crops.py`（或按阅读比例局部裁切）逐字排查错别字、糊字、缺字（如宋体 `U+30FB` 方块）、碰框、对齐偏差与标点不统一。
3. **单点精准修订**：每次只锁定一个具体问题修正，历史版本只增不覆。

### 阶段 6：导出成品、留档（介质适配与归档）
1. **按目标介质导出并核验参数**：
   - **远观展板（KT 板）**：用 `export_kt.py` 导出 **`72 DPI` RGB JPG**（`quality=95, subsampling=0`）；
   - **近看纸张（A4 / A3 / 8开贴黑板报）**：在对应原生高分画布下导出 **`300 DPI`**（`export_kt.py` 同样支持 `--dpi 300 --width-cm 29.7 --height-cm 21` 等参数）；
   - 导出后用 `sips` 校验真实格式、DPI、像素与 RGB 色彩空间，并对成品做一次高分辨率文字抽检。
   - **手绘辅助包**：归档彩图范例、黑白线稿图与手抄文案清单，无需强走 KT 板导出。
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

> 若仓库根目录存在 `scripts/` 快捷入口，上述命令也可直接简写为 `python3 scripts/compose_poster.py ...`。导出近距离阅读的 A4 / A3 家用白纸打印稿时，可传入 `--dpi 300 --width-cm 21 --height-cm 29.7 --fit contain --pure-white`（`--pure-white` 采用色度保护型纸面纯白校准，将灰/米白底纸严格归零至 `(255,255,255)`，省墨且与打印机物理白边无缝衔接，同时完整保留浅蓝/嫩黄/肤色等浅彩色）。若当前主题更适合校园活力风、时间轴、双栏对比或手绘线稿，按 Layer 1 阶段 3–4 自由规划构图，仍可按需复用 `audit_crops.py` 与 `export_kt.py`。
