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
│   ├── paper-vintage-tile.png             # 内置无字复古米白纸纹平铺砖（780×138 无损 PNG）
│   └── fonts/                             # 内置开源商用字体（站酷快乐体 + 霞鹜文楷，SIL OFL 1.1）
└── references/
    ├── prompt-templates.md                # 纯白底无字插画与单点局部编辑提示词模板
    ├── layout-and-typography.md           # 2304×1728 版面坐标骨架、字体配方与 Pillow 兼容技巧
    ├── fact-checking-and-qa.md            # 事实边界、多视图三维一致性与三档原地精修手册
    └── faq.md                             # 常见问题（FAQ）与两个实战案例避坑复盘

scripts/                                   # 仓库根目录快捷 CLI 入口（直接委托执行 Skill 内置脚本）
├── compose_poster.py
├── audit_crops.py
└── export_kt.py

examples/                                  # 四个跨题材完整示范案例（见 examples/README.md）
├── README.md
├── hainan-volcanic-house/                 # 示例 1：海南火山石古民居（模式 B：局部精修与超清文字重制）
├── hainan-li-boat-house/                  # 示例 2：海南黎族船型屋（模式 A：图文分离三维对齐 + 模式 C：原地精修）
├── sports/                                # 示例 3：小学四年级黑板报·健康运动跳绳（竖版 A4 300 DPI 跨模型对比与纯白直打）
└── tech-patriotism/                       # 示例 4：小学四年级·科技报国致敬科学家（模板 5 2D印刷格式 · Nano Banana vs 豆包原图实测）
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

## 四、成品展示与关键过程截图

### 1. 最终 KT 板印刷成品（`80 × 60 cm @ 72 DPI RGB JPG`）

| 示例 1 · 海南火山石古民居（`v4-hd` 超清重制） | 示例 2 · 海南黎族船型屋（落地式・柱墙合一） |
| :---: | :---: |
| ![海南火山石古民居 v4-hd 成品](examples/hainan-volcanic-house/output/hainan-huoshanshi-v4-hd-80x60cm-72dpi.jpg) | ![海南黎族船型屋落地式成品](examples/hainan-li-boat-house/output/hainan-chuanxingwu-80x60cm-72dpi.jpg) |
| 模式 B：原生 `2304×1728` 母版 + 移植人字山墙 + 全小字矢量重排 | 模式 A：纯白底无字插画 + 程序矩形平面图 + 全矢量排版 |

| 示例 2 · 海南黎族船型屋（高脚式・中柱落地版） | 示例 2 · 原豆包船屋图（第 3 档原地无痕精修） |
| :---: | :---: |
| ![海南黎族船型屋高脚中柱落地版成品](examples/hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg) | ![原豆包船屋图第3档原地精修](examples/hainan-li-boat-house/output/chuanwu-doubao-fixed-16x9-72dpi.jpg) |
| 模式 A 变体：高脚无窗、居中对开门、中柱穿梁落地对齐底柱 | 模式 C：原图不覆盖，修 8 处错字 + 3 条错引线 + 换 2 张错配小图 |

| 示例 3 · 小学四年级黑板报「健康运动 · 跳绳」（竖版 A4 `300 DPI` 纯白直打） | 参考起点（Gemini 直出 A4 打印实拍） |
| :---: | :---: |
| ![小学四年级跳绳竖版A4成品](examples/sports/output/jump-rope-doubao-v2-print-a4-300dpi.jpg) | ![Gemini 直出 A4 打印参考图](examples/sports/reference-running-a4.jpg) |
| 统一童趣手绘频道：豆包单绳整图 + 无痕删重复行 + `--pure-white` 严格纯白底，家用 A4 打印机零灰底直打 | 同步沉淀了纯本地矢量版与程序硬切反例，验证三大创作频道选型与 `300 DPI` 家用打印链路 |

### 2. 关键质检与避坑实拍对比（配合 [FAQ](.agents/skills/shouchaobao-poster/references/faq.md) 阅读）

**① AI 望文生义 vs 权威实景照对比（为什么必须「先照后画」）**

![AI 望文生义与权威实景照对比](examples/showcase/compare-real-vs-ai.jpg)

**② AI 直出文字翻车实拍（错别字 · 漏项串行 · 微型乱码 · 叠字）**

![AI 直出文字翻车实拍](examples/showcase/compare-ai-text-errors.jpg)

**③ 为什么不能直接拿 `1152 × 864` 整图放大打印 KT 板？（100% 原像素实裁对比）**

![100% 原像素文字清晰度对比](examples/showcase/compare-text-clarity.jpg)

**④ 阶段 5 质检门禁：`audit_crops.py` 输出 50px 主图高度对齐网 + 底部全文字审校**

![50px 主图水平对齐网与文字审校示例](examples/showcase/audit-demo.jpg)

**⑤ 怎么修改别的 AI 已经输出的成品？（豆包原图 vs 原地第 3 档精修）**

![豆包原图与原地第3档精修对比](examples/showcase/compare-doubao-inplace-fix.jpg)

**⑥ 专业构造有多种说法时怎么决策？（横剖面与平面图同步自洽、双版并存）**

![高脚船屋瓜柱畅通版与中柱落地版对比](examples/showcase/compare-stilt-centerpost.jpg)

**⑦ 程序修图的边界反例：硬多边形强切粘连部件（双绳共手柄）200% 放大必露抠图毛刺**

![程序硬切粘连部件导致抠图毛刺与断口反例](examples/showcase/pitfall-programmatic-cutout-bug.jpg)

**⑧ 同一份定稿提示词跨模型实测：Nano Banana（零返工一次直出 · 原生 `864×1152`）vs 豆包 v2（原生 `1344×1792` · 100% 锐度对比）**

![Nano Banana 与豆包 v2 A4 300DPI 100% 清晰度实测对比](examples/showcase/compare-nb-vs-doubao-100pct.jpg)

**⑨ 模板 5「2D 印刷格式描述」跨模型原图实测（科技报国：Nano Banana 极白/肖像神似/零错字 vs 豆包 3× 像素细腻彩铅/楷体与 1 处「报酬」错字）**

![Nano Banana 与豆包科技报国原图对比](examples/showcase/compare-tech-nb-vs-doubao.jpg)

**⑩ 让 Nano Banana 学习豆包手绘彩铅风与手写字体实测（三图对照：彩铅手绘可迁移、楷体手写字存在模型先验边界）**

![Nano Banana 学习豆包手绘风与手写字体三图对照](examples/showcase/compare-tech-style-transfer-3way.jpg)

---

## 五、完整示例索引（`examples/`）

仓库内置四个覆盖不同题材、画幅与创作方式的实战示范案例，更多过程素材与分步图解详见 [examples/README.md](examples/README.md)：

| 示例目录 | 主题 | 示范模式与规格 | 推荐印刷成品 |
| --- | --- | --- | --- |
| [examples/hainan-volcanic-house/](examples/hainan-volcanic-house/) | 海南火山石古民居 | 模式 B（已有成图局部移植山墙 + 全量小字超清矢量重制 · KT 板 72 DPI） | `output/hainan-huoshanshi-v4-hd-80x60cm-72dpi.jpg` |
| [examples/hainan-li-boat-house/](examples/hainan-li-boat-house/) | 海南黎族船型屋 | 模式 A（纯白底手绘 + 程序平面图 + 三维对齐）+ 模式 C（豆包图第 3 档原地精修 · KT 板 72 DPI） | `output/hainan-chuanxingwu-80x60cm-72dpi.jpg`、`output/hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg` |
| [examples/sports/](examples/sports/) | 小学四年级 · 健康运动（跳绳） | 统一童趣手绘频道 · 纯白底 A4 `300 DPI` 跨模型直出实测（附纯本地 SVG 备用版与硬切反例） | `output/jump-rope-doubao-v2-print-a4-300dpi.jpg`、`output/jump-rope-nano-banana-print-a4-300dpi.jpg` |
| [examples/tech-patriotism/](examples/tech-patriotism/) | 小学四年级 · 科技报国（致敬科学家） | 模板 5「2D 印刷格式」实测 · `2×2` 科学家卡片 + Nano Banana vs 豆包原图对照（竖版 A4 `300 DPI`） | `output/tech-patriotism-a4-300dpi.jpg`（另存档 `assets/doubao-scientists-v1.jpg` 原图对照） |
