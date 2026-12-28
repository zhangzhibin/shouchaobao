# 示范案例与成品图解（Examples）

本目录收录了使用 [shouchaobao-poster](../.agents/skills/shouchaobao-poster/SKILL.md) 工作流完整落地的四个跨题材中文手抄报案例（覆盖 72 DPI 展板与 300 DPI 校园黑板报 A4 打印）。每个案例自包含 `spec.md`、`review.md`、`assets/`、`output/` 及该案例专用的定制脚本 `scripts/`，与核心通用 Skill 完全解耦。

> 想快速看这两个案例里踩过的所有坑与通用答疑，直接看 [常见问题（FAQ）与实战案例避坑复盘](../.agents/skills/shouchaobao-poster/references/faq.md)。

---

## 典型避坑对比一览

**AI 望文生义 vs 权威实景照对比（为什么必须「先照后画」）：**

![AI 望文生义与权威实景照对比](./showcase/compare-real-vs-ai.jpg)

**AI 直出文字翻车实拍（错别字 · 漏项串行 · 微型乱码 · 叠字）：**

![AI 直出文字翻车实拍](./showcase/compare-ai-text-errors.jpg)

---

## 示例 1：海南火山石古民居（`hainan-volcanic-house/`）

- **目录**：[hainan-volcanic-house/](./hainan-volcanic-house/)
- **规范与复盘**：[spec.md](./hainan-volcanic-house/spec.md) ｜ [review.md](./hainan-volcanic-house/review.md) ｜ [prompt-v2.md](./hainan-volcanic-house/prompt-v2.md)
- **示范要点**：
  - 依据《海南日报》罗驿村实景照片纠正 AI 杂乱圆石与阶梯山墙误差；
  - 解决生图输出分辨率减半（`1152 × 864`）导致小字 `垒`、`檐`、`精`、`确`、`紧` 发糊问题：以原生 `2304 × 1728` 母版局部移植整齐「人」字形山墙，并全量用系统矢量字体重排全部小字；
  - 示范「模式 B：已有成图混合精修与文字超清重制」。

| 权威实景参考（罗驿村人字形山墙） | 最终超清印刷成品（`v4-hd` · 80×60cm） |
| :---: | :---: |
| ![罗驿村人字形山墙实景参考](./hainan-volcanic-house/references/luoyi-gable-hainan-daily.jpg) | ![海南火山石古民居 v4-hd 成品](./hainan-volcanic-house/output/hainan-huoshanshi-v4-hd-80x60cm-72dpi.jpg) |

**100% 原像素文字重制对比（旧版 `v4-ai` 放大 2× vs 新版 `v4-hd` 矢量重排）：**

![100% 原像素文字清晰度对比](./showcase/compare-text-clarity.jpg)

- **推荐 KT 板印刷成品（72 DPI RGB JPG）**：
  - 80×60cm（首选，4:3 无留白）：[hainan-huoshanshi-v4-hd-80x60cm-72dpi.jpg](./hainan-volcanic-house/output/hainan-huoshanshi-v4-hd-80x60cm-72dpi.jpg)
  - 90×60cm（纸色左右留白）：[hainan-huoshanshi-v4-hd-90x60cm-72dpi.jpg](./hainan-volcanic-house/output/hainan-huoshanshi-v4-hd-90x60cm-72dpi.jpg)

---

## 示例 2：海南黎族船型屋（`hainan-li-boat-house/`）

- **目录**：[hainan-li-boat-house/](./hainan-li-boat-house/)
- **规范与复盘**：[spec.md](./hainan-li-boat-house/spec.md) ｜ [review.md](./hainan-li-boat-house/review.md)
- **示范要点**：
  - 依据中新网/新华社白查村实景照片纠正“翘脊马鞍顶”与“两头尖船底平面”两大常见建筑事实误区；
  - 完整示范「模式 A：纯白底无字淡彩插画 + 程序精确绘制矩形柱网平面图 + 50px 网格三维一致性对齐（含柱墙合一与落地/高脚分型）」；
  - 同步示范「模式 C：其他 AI 成品（[船屋.jpg](./hainan-li-boat-house/船屋.jpg)）不覆盖原图的第 3 档原地无痕精修（修 8 处错字乱码 + 3 条错引线 + 替换 2 张错配底图）」。

### 1. 图文分离素材链（实景考据 → 纯白底无字插画 → 质检对齐）

| 白查村实景参考照（圆拱低檐无翘脊） | 纯白底无字主图素材（外立面） | 纯白底无字 `2 × 2` 细节小图网格 |
| :---: | :---: | :---: |
| ![白查村船型屋实景照](./hainan-li-boat-house/references/baicha-front-chinanews.jpg) | ![纯白底无字主图素材](./hainan-li-boat-house/assets/art-hero-pair.jpg) | ![2x2 纯白底无字细节网格](./hainan-li-boat-house/assets/art-details-2x2.jpg) |

**质检门禁截图（`audit_crops.py`：50px 主图水平高度对齐网 + 底部全文字审校）：**

![50px 高度对齐网与底部文字审校](./showcase/audit-demo.jpg)

### 2. 三套原生 `2304 × 1728` 成品与专业构造对比

| 落地式（白查村型・柱墙合一） | 高脚式・瓜柱畅通版（无窗・门居中） | 高脚式・中柱落地版（无窗・门居中） |
| :---: | :---: | :---: |
| ![落地式成品](./hainan-li-boat-house/output/hainan-chuanxingwu-80x60cm-72dpi.jpg) | ![高脚瓜柱版成品](./hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-80x60cm-72dpi.jpg) | ![高脚中柱落地版成品](./hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg) |

**高脚式「瓜柱悬空 vs 中柱落地」双版对比（横剖面与平面图同步自洽）：**

![高脚式瓜柱畅通版与中柱落地版对比](./showcase/compare-stilt-centerpost.jpg)

### 3. 修改其他 AI 成品示范（豆包原图 vs 第 3 档原地精修）

![豆包原图与第3档原地精修对比](./showcase/compare-doubao-inplace-fix.jpg)

- **推荐 KT 板印刷成品（72 DPI RGB JPG）**：
  - 落地式（白查村型，柱墙合一）：[hainan-chuanxingwu-80x60cm-72dpi.jpg](./hainan-li-boat-house/output/hainan-chuanxingwu-80x60cm-72dpi.jpg) ｜ [90×60cm](./hainan-li-boat-house/output/hainan-chuanxingwu-90x60cm-72dpi.jpg)
  - 高脚式・瓜柱畅通版（无窗、门居中）：[hainan-chuanxingwu-gaojiao-80x60cm-72dpi.jpg](./hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-80x60cm-72dpi.jpg) ｜ [90×60cm](./hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-90x60cm-72dpi.jpg)
  - 高脚式・中柱落地版（无窗、门居中）：[hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg](./hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg) ｜ [90×60cm](./hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-zhongzhu-90x60cm-72dpi.jpg)
  - 原豆包版原地精修：[chuanwu-doubao-fixed-16x9-72dpi.jpg](./hainan-li-boat-house/output/chuanwu-doubao-fixed-16x9-72dpi.jpg) ｜ [90×60cm](./hainan-li-boat-house/output/chuanwu-doubao-fixed-90x60cm-72dpi.jpg) ｜ [80×60cm](./hainan-li-boat-house/output/chuanwu-doubao-fixed-80x60cm-72dpi.jpg)

---

## 示例 3：小学四年级黑板报「健康运动 · 跳绳」（`sports/`）

- **目录**：[sports/](./sports/)
- **规范、脚本与复盘**：[spec.md](./sports/spec.md) ｜ [review.md](./sports/review.md) ｜ [compose_sports_poster.py](./sports/scripts/compose_sports_poster.py)
- **示范要点**：
  - 验证升级后的 Skill 在**非建筑、非博物馆校园作业场景**的完整交互式落地流程（交付形态分流、四年级控字 ~125 字、安全与体测常识核查、底部留白手写署名栏）；
  - 摆脱复古做旧展板风，改用明亮童趣马克笔风格，并示范**零外部 AI 生图依赖的纯本地 Chrome W3C SVG + Pillow 300 DPI 矢量排版管线**；
  - 输出原生 `2480 × 3508 px`（`21.0 × 29.7 cm @ 300 DPI`）竖版 A4 真 RGB JPG，近距离贴黑板报清晰锐利。

| 参考实拍起点（Gemini 直出 A4 打印范例） | 豆包 v2 精修直打版（近看 A4 首选） | Nano Banana 方案 A 一次直出直打版（零返工） |
| :---: | :---: | :---: |
| ![Gemini 直出 A4 打印参考图](./sports/reference-running-a4.jpg) | ![豆包 v2 精修纯白底 A4 成品](./sports/output/jump-rope-doubao-v2-print-a4-300dpi.jpg) | ![Nano Banana 方案 A 一次直出纯白底 A4 成品](./sports/output/jump-rope-nano-banana-print-a4-300dpi.jpg) |

**Nano Banana（原生 `864×1152`）vs 豆包 v2（原生 `1344×1792`）A4 300 DPI 1:1 原像素切片对比：**

![Nano Banana 与豆包 v2 A4 300DPI 100% 清晰度实测对比](./showcase/compare-nb-vs-doubao-100pct.jpg)

- **推荐 A4 打印成品（300 DPI RGB JPG）**：
  - **推荐近看 A4 直打版**（豆包单绳统一画风 + 无痕删重复行 + `--pure-white` 严格 `(255,255,255)` 纯白底，近看笔画更锐利）：[jump-rope-doubao-v2-print-a4-300dpi.jpg](./sports/output/jump-rope-doubao-v2-print-a4-300dpi.jpg)
  - **推荐零返工黑板报直打版**（Nano Banana 一次直出零错字单绳 + `--pure-white` 纯白底，粗圆字远看醒目）：[jump-rope-nano-banana-print-a4-300dpi.jpg](./sports/output/jump-rope-nano-banana-print-a4-300dpi.jpg)
  - 竖版 A4 纯本地矢量版（零 AI 备用，`2480 × 3508 px`）：[jump-rope-a4-300dpi.jpg](./sports/output/jump-rope-a4-300dpi.jpg)
  - 竖版 A4 AI 硬切修图反例（保留供警示，手柄与绳子连接处存在抠图毛刺）：[jump-rope-ai-a4-300dpi.jpg](./sports/output/jump-rope-ai-a4-300dpi.jpg)

**程序修图边界反例（200% 放大实拍：硬多边形强切粘连部件导致手柄连接处出现蓝色尖刺与断口）：**

![程序硬切粘连部件导致抠图毛刺与断口反例](./showcase/pitfall-programmatic-cutout-bug.jpg)

---

## 示例 4：小学四年级「科技报国 · 致敬科学家」（`tech-patriotism/`）

- **目录**：[tech-patriotism/](./tech-patriotism/)
- **规范、提示词与复盘**：[spec.md](./tech-patriotism/spec.md) ｜ [prompts-doubao.md](./tech-patriotism/prompts-doubao.md) ｜ [review.md](./tech-patriotism/review.md)
- **示范要点**：
  - 全流程实测 Skill 新增的**模板 5「2D 印刷级电子平面设计稿三层描述法」**（`2×2` 科学家榜样卡片：钱学森、袁隆平、屠呦呦、南仁东 + 底部少年立志宣言，纯展示无署名栏，约 130 字）；
  - 保留 **Nano Banana 原图（`864×1152`）** 与 **豆包原图（`1500×2000`）** 未改图原貌做跨模型对照：直观呈现「原生清晰度/彩铅质感」与「纯白直出/零错字（抓出豆包底行 `报酬祖国` 错字）」的真实权衡。

**同用模板 5 跨模型原图实测对比（Nano Banana vs 豆包，含 100% 人物细节与错字审校）：**

![Nano Banana 与豆包科技报国原图对比](./showcase/compare-tech-nb-vs-doubao.jpg)

**进阶实验：让 Nano Banana 学习豆包手绘彩铅风与手写字体（三图对照实录：NB 纯提示词 vs NB 跨题材风格参考 vs 豆包原图）：**

![Nano Banana 学习豆包手绘风与手写字体三图对照](./showcase/compare-tech-style-transfer-3way.jpg)

**豆包防撞脸提示词重绘实测（豆包 v1 模板撞脸 vs 豆包 v2 差异化面部词修正 vs NB 路线 A 对照）：**

![四位科学家肖像三方对照：豆包 v1 vs 豆包 v2 vs NB](./showcase/compare-tech-portraits-fix.jpg)

- **文件索引**：
  - 竖版 A4 纯白底 300 DPI 直打成品（Nano Banana 零错字版，`2480 × 3508 px`，外圈 4% 严格纯白 `100.0%`）：[tech-patriotism-a4-300dpi.jpg](./tech-patriotism/output/tech-patriotism-a4-300dpi.jpg)
  - Nano Banana 模板 5 原图（`864 × 1152`，外圈均值 `254.7`、0 错字）：[nano-banana-scientists-full.jpg](./tech-patriotism/assets/nano-banana-scientists-full.jpg)
  - Nano Banana 风格迁移实验路线 A 原图（纯提示词 4 条笔触约束，零参考图）：[nb-style-exp-a-pure-prompt.jpg](./tech-patriotism/assets/nb-style-exp-a-pure-prompt.jpg)
  - Nano Banana 风格迁移实验路线 B 原图（跨题材喂豆包《跳绳》图作风格参考）：[nb-style-exp-b-style-ref.jpg](./tech-patriotism/assets/nb-style-exp-b-style-ref.jpg)
  - 豆包 模板 5 v1 原图（`1500 × 2000`，高分细腻彩铅 + 真楷体手写字，但三位男科学家面部偏通用模板撞脸；外圈均值 `245.8`，底行含 1 处错字 `报酬祖国`）：[doubao-scientists-v1.jpg](./tech-patriotism/assets/doubao-scientists-v1.jpg)
  - 豆包 模板 5 v2 防撞脸重绘原图（`1500 × 2000`，补充差异化面部描述后袁隆平/南仁东辨识度大增、全篇 0 错字；外圈中位 `249`）：[doubao-scientists-v2.jpg](./tech-patriotism/assets/doubao-scientists-v2.jpg)
