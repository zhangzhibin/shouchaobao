# 手抄报与科普展板制作工具集（shouchaobao）

一套**完全通用、与具体主题解耦**的中文手抄报 / 科普展板 / 读书小报 / KT 板生产 Skill 与命令行工具集。

采用**「通用六阶段抽象流程（Layer 1） + 可插拔版式预设（Layer 2）」**双层架构：
- **Layer 1（跨题材通用方法论｜白话 6 步）**：
  1. **确定主题**：这次手抄报想讲什么？给谁看？最后要印多大？
  2. **找资料、理内容**：查靠谱资料和实景图，分清事实边界，把内容理成“标题 + 主图 + 要点 + 总结”。
  3. **定版面、选画风**：按内容特点选构图（总分、时间轴、对比或手账风），定好配色、画风与留白。
  4. **画图、排版写字**：先单独做好无字插画与配图，再拼到大画布上用清晰矢量字体排字。
  5. **放大查错、改细节**：按 100% 原大小逐字检查错字/糊字与图文一致性，哪有问题改哪。
  6. **导出成品、留档**：按打印或分享规格导出并核验参数，成套保存文案、参考图与源文件。
- **Layer 2（开箱即用内置预设 `museum-watercolor-4x3`）**：让 AI 只画纯白底无字插画，由本地脚本在原生 `2304 × 1728`（4:3）复古纸底上无痕融纸、矢量渲染全部印刷级中文字，并导出经 `sips` 核验的 72 DPI RGB KT 板真 JPG。

```mermaid
flowchart TB
    Start(["先看起点"]) --> ModeA["模式 A：从头新建 / 彻底重做"]
    Start --> ModeB["模式 B：已有初稿，局部精修"]
    Start --> ModeC["模式 C：他人成图，原地微调"]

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

---

## 一、仓库结构

```text
.agents/skills/shouchaobao-poster/         # 独立的通用 Skill（自包含，可整目录复制复用）
├── SKILL.md                               # 完整制作流程（新建 / 已有图精修 / 他人成图三档修复）
├── scripts/
│   ├── compose_poster.py                  # JSON 配置驱动的 2304×1728 融纸与全矢量排版引擎
│   ├── audit_crops.py                     # 100% 原分辨率文字审计拼图 + 主图 50px 高度对齐网格
│   └── export_kt.py                       # 通用 KT 板 JPG 导出脚本（cm / DPI / 自动纸色留白）
├── templates/
│   └── poster-config.example.json         # 新主题排版配置模板
├── resources/
│   └── paper-vintage-tile.png             # 内置无字复古米白纸纹平铺砖（780×138 无损 PNG）
└── references/
    ├── prompt-templates.md                # 纯白底无字插画与单点局部编辑提示词模板
    ├── layout-and-typography.md           # 2304×1728 版面坐标骨架、字体配方与 Pillow 兼容技巧
    ├── fact-checking-and-qa.md            # 事实边界、多视图三维一致性与三档原地精修手册
    └── faq.md                             # 常见问题（FAQ）与两个实战案例避坑复盘

scripts/                                   # 仓库根目录快捷 CLI 入口（直接委托执行 Skill 内置脚本）
├── compose_poster.py
├── audit_crops.py
└── export_kt.py

examples/                                  # 两个完整端到端示范案例（见 examples/README.md）
├── README.md
├── hainan-volcanic-house/                 # 示例 1：海南火山石古民居（含实景考据、局部精修与超清文字重制）
└── hainan-li-boat-house/                  # 示例 2：海南黎族船型屋（含落地式、高脚双版与原豆包图原地精修）
```

---

## 二、快速开始（新建任意主题）

> **环境要求**：Python 3 + Pillow（兼容 Pillow 8.4+）；macOS 内置 `Songti.ttc` / `STHeiti Medium.ttc` / `sips` 开箱即用（Linux 可安装 `NotoSansCJK` 字体）。

### 1. 复制配置模板并准备无字纯白底素材

```bash
mkdir -p my-topic/{references,assets,output}
cp .agents/skills/shouchaobao-poster/templates/poster-config.example.json my-topic/poster.json
```

按 [prompt-templates.md](.agents/skills/shouchaobao-poster/references/prompt-templates.md) 生成纯白底无字插画，并编辑 `my-topic/poster.json` 填入文案与图片路径。

### 2. 合成原生 `2304 × 1728` 超清母版 PNG

```bash
python3 scripts/compose_poster.py my-topic/poster.json
```

### 3. 生成 100% 原分辨率文字与高度对齐质检图

```bash
python3 scripts/audit_crops.py \
  my-topic/assets/poster-v1-final.png \
  /tmp/audit-text.png \
  --hero-grid /tmp/audit-hero-grid.png
```

### 4. 导出 KT 板印刷级 JPG（72 DPI RGB）

```bash
# 首选：80×60cm（对应 60×80cm KT 板横排，4:3 原比例 1:1，2268×1701 px，零裁切零留白）
python3 scripts/export_kt.py \
  my-topic/assets/poster-v1-final.png \
  my-topic/output/my-topic-80x60cm-72dpi.jpg \
  --width-cm 80 --height-cm 60 --dpi 72

# 备选：90×60cm（对应 60×90cm KT 板横排，2551×1701 px，自动取纸色左右对称留白不拉伸）
python3 scripts/export_kt.py \
  my-topic/assets/poster-v1-final.png \
  my-topic/output/my-topic-90x60cm-72dpi.jpg \
  --width-cm 90 --height-cm 60 --dpi 72 --fit contain
```

---

## 三、独立复用 Skill

`.agents/skills/shouchaobao-poster/` **零外部依赖**（纸纹、模板、脚本、规范全部自包含），可直接复制安装到其他仓库或全局 Skills 目录：

```bash
# 安装为 Antigravity 全局 Skill（供所有项目随时触发）
cp -R .agents/skills/shouchaobao-poster ~/.gemini/antigravity/skills/
```

详细工作流与触发条件见 [SKILL.md](.agents/skills/shouchaobao-poster/SKILL.md)。

---

## 四、完整示例（`examples/`）

仓库内置两个完整打磨过的实战示范案例，涵盖**实景考据、三维一致性纠偏、混合精修、100% 文字审计与他人成图原地修复**，详见 [examples/README.md](examples/README.md)：

| 示例目录 | 主题 | 示范模式 | 推荐印刷成品 |
| --- | --- | --- | --- |
| [examples/hainan-volcanic-house/](examples/hainan-volcanic-house/) | 海南火山石古民居 | 模式 B（已有成图局部移植山墙 + 全量小字超清矢量重制） | `output/hainan-huoshanshi-v4-hd-80x60cm-72dpi.jpg` |
| [examples/hainan-li-boat-house/](examples/hainan-li-boat-house/) | 海南黎族船型屋 | 模式 A（从零纯白底手绘 + 程序平面图 + 三维对齐，含落地式与高脚双版）+ 模式 C（原豆包图第 3 档原地精修） | `output/hainan-chuanxingwu-80x60cm-72dpi.jpg`、`output/hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg` |
