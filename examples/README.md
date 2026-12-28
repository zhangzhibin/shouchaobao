# 示范案例（Examples）

本目录收录了使用 [shouchaobao-poster](../.agents/skills/shouchaobao-poster/SKILL.md) 工作流完整落地的两个中文科普手抄报案例。每个案例自包含 `spec.md`、`review.md`、`references/`、`assets/`、`output/` 及该案例专用的历史定制脚本 `scripts/`，与核心通用 Skill 完全解耦。

> 想快速看这两个案例里踩过的所有坑与通用答疑，直接看 [常见问题（FAQ）与实战案例避坑复盘](../.agents/skills/shouchaobao-poster/references/faq.md)。

---

## 示例 1：海南火山石古民居（`hainan-volcanic-house/`）

- **目录**：[hainan-volcanic-house/](./hainan-volcanic-house/)
- **规范与复盘**：[spec.md](./hainan-volcanic-house/spec.md) ｜ [review.md](./hainan-volcanic-house/review.md) ｜ [prompt-v2.md](./hainan-volcanic-house/prompt-v2.md)
- **示范要点**：
  - 依据《海南日报》罗驿村实景照片（[luoyi-gable-hainan-daily.jpg](./hainan-volcanic-house/references/luoyi-gable-hainan-daily.jpg)）纠正 AI 杂乱圆石与阶梯山墙误差；
  - 解决生图输出分辨率减半（`1152 × 864`）导致小字 `垒`、`檐`、`精`、`确`、`紧` 发糊问题：以原生 `2304 × 1728` 母版局部移植整齐「人」字形山墙，并全量用系统矢量字体重排全部小字；
  - 示范「模式 B：已有成图混合精修与文字超清重制」。
- **推荐 KT 板印刷成品（72 DPI RGB JPG）**：
  - 80×60cm（首选，4:3 无留白）：[hainan-huoshanshi-v4-hd-80x60cm-72dpi.jpg](./hainan-volcanic-house/output/hainan-huoshanshi-v4-hd-80x60cm-72dpi.jpg)
  - 90×60cm（纸色左右留白）：[hainan-huoshanshi-v4-hd-90x60cm-72dpi.jpg](./hainan-volcanic-house/output/hainan-huoshanshi-v4-hd-90x60cm-72dpi.jpg)

---

## 示例 2：海南黎族船型屋（`hainan-li-boat-house/`）

- **目录**：[hainan-li-boat-house/](./hainan-li-boat-house/)
- **规范与复盘**：[spec.md](./hainan-li-boat-house/spec.md) ｜ [review.md](./hainan-li-boat-house/review.md)
- **示范要点**：
  - 依据中新网/新华社白查村实景照片（`references/`）纠正“翘脊马鞍顶”与“两头尖船底平面”两大常见建筑事实误区；
  - 完整示范「模式 A：纯白底无字淡彩插画 + 程序精确绘制矩形柱网平面图 + 50px 网格三维一致性对齐（外观/横剖面/平面 100% 对应，含柱墙合一与落地/高脚分型）」；
  - 同步示范「模式 C：他人/豆包成图（[船屋.jpg](./hainan-li-boat-house/船屋.jpg)）不覆盖原图的第 3 档原地无痕精修（修 8 处错字乱码 + 3 条错引线 + 替换 2 张错配底图 + 假 JPG 转真 JPG）」。
- **推荐 KT 板印刷成品（72 DPI RGB JPG）**：
  - 落地式（白查村型，柱墙合一）：[hainan-chuanxingwu-80x60cm-72dpi.jpg](./hainan-li-boat-house/output/hainan-chuanxingwu-80x60cm-72dpi.jpg) ｜ [90×60cm](./hainan-li-boat-house/output/hainan-chuanxingwu-90x60cm-72dpi.jpg)
  - 高脚式・瓜柱畅通版（无窗、门居中）：[hainan-chuanxingwu-gaojiao-80x60cm-72dpi.jpg](./hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-80x60cm-72dpi.jpg) ｜ [90×60cm](./hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-90x60cm-72dpi.jpg)
  - 高脚式・中柱落地版（无窗、门居中）：[hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg](./hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg) ｜ [90×60cm](./hainan-li-boat-house/output/hainan-chuanxingwu-gaojiao-zhongzhu-90x60cm-72dpi.jpg)
  - 原豆包版原地精修：[chuanwu-doubao-fixed-16x9-72dpi.jpg](./hainan-li-boat-house/output/chuanwu-doubao-fixed-16x9-72dpi.jpg) ｜ [90×60cm](./hainan-li-boat-house/output/chuanwu-doubao-fixed-90x60cm-72dpi.jpg) ｜ [80×60cm](./hainan-li-boat-house/output/chuanwu-doubao-fixed-80x60cm-72dpi.jpg)
