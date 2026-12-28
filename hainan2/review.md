# 海南黎族船型屋｜成图质检与版本验收

## 一、原图 `船屋.jpg` 审计记录

- **文件**：[船屋.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/船屋.jpg)（实测为 `2048 × 1152` 16:9，真实编码为 **PNG** 而非 JPG）
- **核查出的主要问题**：
  1. **8 处文字硬伤**：右上角太阳图标下极小乱码糊字、`通阳隔热`（应为遮阳隔热）、`隔阳保雨`（应为防雨）、`穿室风`（应为穿堂风）、`穿楼通风`（应为穿堂通风）、`主屋：排水防雨雨`（多字且与上方重名）、`宽屋楼`（应为宽屋檐）、底排标点不统一。
  2. **2 处核心建筑事实偏差**：
     - 右图画成两头尖的“梭形/船底形”水平截面——与实测不符（黎族船型屋因圆拱屋顶外形似倒扣木船得名，真实室内平面为**狭长矩形**，3 中柱 + 6 侧柱、前后短边开门）。
     - 左图画成两端高翘的马鞍顶高脚屋（更像东南亚干栏建筑），与真实黎族圆拱低檐船型屋不符。
  3. **引线错指与底图错配**：左侧引线指向地面斜坡而非挑檐/通风口；底部 `木柱高架` 与 `竹木门窗` 配图均重复画成了屋顶山花。

---

## 二、新方案 `v1-nano-composed.png` 验收结论（推荐印刷版）

采用**「白查村实景照定型 + Nano Banana 仅绘制纯白底无字淡彩插画 + 原生 `2304 × 1728` 矢量中文字排版」**管线（脚本：[compose_hainan2_poster.py](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/scripts/compose_hainan2_poster.py)）：

- **实景参考归档**：[baicha-aerial-chinanews.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/references/baicha-aerial-chinanews.jpg)、[baicha-front-chinanews.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/references/baicha-front-chinanews.jpg)
- **纯手绘无字素材**：[art-hero-pair.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/art-hero-pair.jpg)（外立面 + 横剖面）、[art-details-2x2.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/art-details-2x2.jpg)（4 个建筑细节特写）
- **超清合成母版**：[v1-nano-composed.png](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/v1-nano-composed.png)（原生 `2304 × 1728`，4:3）

### 逐项核验结果

1. **建筑事实全部纠正**：左图为真实白查村圆拱倒扣船篷外观（低檐近地、无翘脊、草泥墙 + 木门小窗）；右图为清晰横剖面（厚茅草拱顶、藤扎竹木拱架、立柱与低矮泥墙）；第 5 框以程序绘制标准**狭长矩形平面图**（前后短边开门 + 3 中柱 6 侧柱）。
2. **全部中文印刷级锐利、零错字**：所有主副标题、卡片标题与说明、底部 5 条 3+2 胶囊、结语与免责声明均在 `2304 × 1728` 上由系统矢量字体渲染，无任何 AI 乱码或糊字；与《海南火山石古民居》保持同系列画风与复古纸纹。
3. **无裁切串边**：主图与 4 张细节小图均按实测纯白零像素分界列精确裁切，经正片叠底自然融入纸纹。

### KT 板 JPG 导出参数（`sips` 实测）

| 文件 | 物理尺寸 | 分辨率 | 像素尺寸 | 色彩空间 | 大小 | 说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [hainan-chuanxingwu-80x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-80x60cm-72dpi.jpg) | `80 × 60 cm`（推荐） | `72 DPI` | `2268 × 1701 px` | `RGB` | `1448.9 KB` | 原生 `2304 × 1728` 轻微缩小，4:3 无裁切、无白边、真 JPG |
| [hainan-chuanxingwu-90x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-90x60cm-72dpi.jpg) | `90 × 60 cm`（备选） | `72 DPI` | `2551 × 1701 px` | `RGB` | `1461.4 KB` | 左右对称填充纸色 `(242, 237, 231)`，不拉伸画面 |

---

## 三、`v2-aligned.png` 三维空间一致化重制验收（当前最终印刷版）

针对 `v1-nano-composed.png` 中**外观、横剖面与平面图存在柱网/门洞/家具/挑檐冲突**的问题，按传统白查村**「中柱落地（戈额）+ 两侧矮柱（戈定）+ 偏置通道与前后对开门」**重新绘制了右图横剖面（[art-cross-section-v2.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/art-cross-section-v2.jpg)），并同步重绘第 5 框平面图，输出 [v2-aligned.png](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/v2-aligned.png)（原生 `2304 × 1728`，旧 `v1-nano-composed.png` 完整保留）。

### 三图 100% 对应核验

1. **柱网完全一致**：右图横剖面正中立起通高落地中柱（后方纵深可见后续中柱），两侧对称立较矮侧柱；第 5 框平面图对应画出中轴 3 根落地大主柱 + 上下两侧各 3 根侧柱，柱点与床榻/灶台均留清间距不重叠。
2. **门窗与室内分区完全一致**：
   - 左图外观前墙：右侧开门、左侧开小木窗；
   - 右图横剖面（由前向后看）：中柱左侧为矮竹床与后部灶台，中柱右侧为畅通通道直通后墙右侧的敞开后门；
   - 第 5 框平面图（左前右后）：上半部对应剖面左侧（前墙小窗 + 室内床榻与灶台），下半部对应剖面右侧（前门 → 无遮挡通道与通风虚线 → 后门）。
3. **挑檐方向一致**：平面图上下两条长边画出宽厚「长边低檐」投影，左右短边较浅，与圆拱茅草顶实际投影相符。
4. **口径清晰**：第 4 框说明调整为 `高脚式离地防潮防虫。`，明确区分主图落地式与局部高脚式。
5. **KT 板 JPG 已更新覆盖导出**（均经 `sips` 实测校验 `72 DPI / RGB JPEG`）：
   - [hainan-chuanxingwu-80x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-80x60cm-72dpi.jpg)（`2268 × 1701 px`）
   - [hainan-chuanxingwu-90x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-90x60cm-72dpi.jpg)（`2551 × 1701 px`）

---

## 六、高脚式独立版本验收（高脚、不开窗、门居中：`assets/stilt-v1-final.png`）

在不覆盖落地版 `v4-final.png` 的前提下，独立生成高脚干栏式版本（脚本：[compose_hainan2_stilt_poster.py](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/scripts/compose_hainan2_stilt_poster.py)）：
- **外观图**：[stilt-exterior.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/stilt-exterior.jpg)（圆木高脚柱+垫石、架空竹木地板、入户木梯、四周完全无窗草泥墙、正中大门、圆拱厚茅草顶）。
- **横剖面**：[stilt-cross-section.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/stilt-cross-section.jpg)（高脚架空竹木地板、两侧木柱紧贴草泥侧墙零空隙柱墙合一、横梁中央短脊柱承脊、地板中央畅通无柱直通正中后门、左床榻、右灶台置物架、无窗）。
- **矩形平面图**：长边深低檐、四周无窗、左右短边正中开前门（带入户木梯）与后门、居中畅通通风虚线、上下长墙内侧对称双排 6 根侧柱（柱墙合一）、上榻下灶架，与外观、横剖面三维 100% 严格对应。
- **超清母版**：[stilt-v1-final.png](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/stilt-v1-final.png)（原生 `2304 × 1728`）

### 高脚版 KT 板 JPG 导出参数（`sips` 实测）

| 文件 | 物理尺寸 | 分辨率 | 像素尺寸 | 色彩空间 | 大小 | 说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [hainan-chuanxingwu-gaojiao-80x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-gaojiao-80x60cm-72dpi.jpg) | `80 × 60 cm`（推荐） | `72 DPI` | `2268 × 1701 px` | `RGB` | `1533.5 KB` | 4:3 无裁切、全矢量文字超清、真 JPG |
| [hainan-chuanxingwu-gaojiao-90x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-gaojiao-90x60cm-72dpi.jpg) | `90 × 60 cm`（备选） | `72 DPI` | `2551 × 1701 px` | `RGB` | `1546.1 KB` | 左右对称填充纸色 `(242, 237, 231)`，不拉伸画面 |

---

## 七、高脚式「中柱落地」版本验收（`assets/stilt-v2-centerpost-final.png`）

在不覆盖瓜柱版 `stilt-v1-final.png` 的前提下，独立生成**高脚 + 无窗 + 门居中 + 室内中柱落地**版本（`python3 scripts/compose_hainan2_stilt_poster.py --variant centerpost`）：
- **横剖面**：[stilt-cross-section-centerpost.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/stilt-cross-section-centerpost.jpg) —— 将屋脊中央主柱（戈额）向下贯穿横梁直抵架空竹木地板，与底层正中那根高脚底柱上下垂直对齐传力；后方正中敞开后门清晰可见，左右侧柱仍与草泥侧墙零空隙紧贴（柱墙合一）。
- **矩形平面图**：同步在室内中轴中段增绘 3 根大中柱（避开前后门洞），其余无窗、居中前后门+木梯、6 根侧柱紧贴长墙与家具布局均完全一致。
- **超清母版**：[stilt-v2-centerpost-final.png](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/stilt-v2-centerpost-final.png)（原生 `2304 × 1728`）

### 高脚中柱落地版 KT 板 JPG 导出参数（`sips` 实测）

| 文件 | 物理尺寸 | 分辨率 | 像素尺寸 | 色彩空间 | 大小 |
| --- | --- | --- | --- | --- | --- |
| [hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg) | `80 × 60 cm`（推荐） | `72 DPI` | `2268 × 1701 px` | `RGB` | `1532.8 KB` |
| [hainan-chuanxingwu-gaojiao-zhongzhu-90x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-gaojiao-zhongzhu-90x60cm-72dpi.jpg) | `90 × 60 cm`（备选） | `72 DPI` | `2551 × 1701 px` | `RGB` | `1545.6 KB` |

---

## 八、原豆包版 `船屋.jpg` 原地精修验收（第 3 档：`assets/chuanwu-doubao-fixed.png`）

在不改动原文件 [船屋.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/船屋.jpg) 的前提下，通过 [fix_doubao_chuanwu.py](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/scripts/fix_doubao_chuanwu.py) 完成了第 3 档原地无痕精修（保留原作者整体构图、左图外观与右图平面风格）：

1. **8 处文字/乱码/标点全部修复**：清除右上太阳下极小乱码；`通阳隔热` → `遮阳隔热`；`隔阳保雨` → `遮阳防雨`；`加强穿室风` → `加强穿堂风`；`穿楼通风` → `穿堂通风`；`主屋：排水防雨雨` → `屋檐：排水防雨`；`宽屋楼` → `宽屋檐`；统一去除底排多余冒号与英文句点。
2. **3 条指错引线全部修正**：`宽挑檐` 改指左侧挑檐、`山墙通风口` 改指右侧山墙通风口、`架空地板` 清除左侧绕到窗台的错线，仅保留中间正确垂直主引线。
3. **底部 2 张错配小图无缝替换**：用同画风插画（[doubao-fix-cards23.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/doubao-fix-cards23.jpg)）替换第 2 框「木柱高架」与第 3 框「竹木门窗」重复画成屋顶山花的配图，保留原棕色圆角边框。
4. **真 72 DPI RGB JPG 导出参数（`sips` 实测）**：

| 文件 | 尺寸规格 | 分辨率 | 像素尺寸 | 格式 | 大小 |
| --- | --- | --- | --- | --- | --- |
| [chuanwu-doubao-fixed-16x9-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/chuanwu-doubao-fixed-16x9-72dpi.jpg) | 原 16:9 满幅 | `72 DPI` | `2048 × 1152 px` | 真 RGB JPEG | `747.7 KB` |
| [chuanwu-doubao-fixed-90x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/chuanwu-doubao-fixed-90x60cm-72dpi.jpg) | `90 × 60 cm`（上下纸色留白） | `72 DPI` | `2551 × 1701 px` | 真 RGB JPEG | `1088.5 KB` |
| [chuanwu-doubao-fixed-80x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/chuanwu-doubao-fixed-80x60cm-72dpi.jpg) | `80 × 60 cm`（上下纸色留白） | `72 DPI` | `2268 × 1701 px` | 真 RGB JPEG | `921.6 KB` |

---

## 四、`v3-final.png` 土墙高度对齐精修验收（最终印刷版）

针对 `v2-aligned.png` 剖面图左右草泥侧墙偏矮（仅及膝高、与圆拱屋架间留有空隙）的问题，重修剖面图为 [art-cross-section-v3.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/art-cross-section-v3.jpg)：
- 左右草泥侧墙抬高至门楣高度、严密贴合圆拱竹木屋架内侧，消除不合理空隙；
- 外挑厚茅草低檐依然垂罩在草泥墙外侧，露出墙脚的高度与左侧外观图保持一致；
- 输出最终超清母版 [v3-final.png](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/v3-final.png)（原生 `2304 × 1728`）并刷新 `hainan-chuanxingwu-80x60cm-72dpi.jpg` 与 `90x60cm-72dpi.jpg`。

---

## 五、`v4-final.png` 柱墙合一最终定稿验收（当前推荐印刷版）

修正 `v3-final.png` 中侧柱（戈定）与左右草泥侧墙分离空隙的问题，采用 [art-cross-section-v4.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/art-cross-section-v4.jpg) 并同步更新第 5 框平面图，输出最终母版 [v4-final.png](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/v4-final.png)（原生 `2304 × 1728`，`v3-final.png` 完整保留为备份）：
- **柱墙紧靠合一**：左右草泥侧墙内收并紧贴在两侧木柱（戈定）外侧一线，消除室内不合理空隙；床榻干净落在左侧柱与中柱之间；
- **长边深低檐更清晰**：草泥侧墙外侧可见宽阔的弧形茅草深檐空间，与第 5 框平面图「长边低檐」外挑比例完全一致；
- **平面图同步**：第 5 框上下 6 根侧柱点位同步紧贴草泥长墙内侧一线；
- **KT 板双规格 JPG 已更新导出并经 `sips` 校验通过**（`72 DPI / RGB JPEG`）：
  - [hainan-chuanxingwu-80x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-80x60cm-72dpi.jpg)（`2268 × 1701 px`）
  - [hainan-chuanxingwu-90x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-90x60cm-72dpi.jpg)（`2551 × 1701 px`）

---

## 六、高脚式独立版本验收（高脚、不开窗、门居中：`assets/stilt-v1-final.png`）

在不覆盖落地版 `v4-final.png` 的前提下，独立生成高脚干栏式版本（脚本：[compose_hainan2_stilt_poster.py](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/scripts/compose_hainan2_stilt_poster.py)）：
- **外观图**：[stilt-exterior.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/stilt-exterior.jpg)（圆木高脚柱+垫石、架空竹木地板、入户木梯、四周完全无窗草泥墙、正中大门、圆拱厚茅草顶）。
- **横剖面**：[stilt-cross-section.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/stilt-cross-section.jpg)（高脚架空竹木地板、两侧木柱紧贴草泥侧墙零空隙柱墙合一、横梁中央短脊柱承脊、地板中央畅通无柱直通正中后门、左床榻、右灶台置物架、无窗）。
- **矩形平面图**：长边深低檐、四周无窗、左右短边正中开前门（带入户木梯）与后门、居中畅通通风虚线、上下长墙内侧对称双排 6 根侧柱（柱墙合一）、上榻下灶架，与外观、横剖面三维 100% 严格对应。
- **超清母版**：[stilt-v1-final.png](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/stilt-v1-final.png)（原生 `2304 × 1728`）

### 高脚版 KT 板 JPG 导出参数（`sips` 实测）

| 文件 | 物理尺寸 | 分辨率 | 像素尺寸 | 色彩空间 | 大小 | 说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [hainan-chuanxingwu-gaojiao-80x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-gaojiao-80x60cm-72dpi.jpg) | `80 × 60 cm`（推荐） | `72 DPI` | `2268 × 1701 px` | `RGB` | `1533.5 KB` | 4:3 无裁切、全矢量文字超清、真 JPG |
| [hainan-chuanxingwu-gaojiao-90x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-gaojiao-90x60cm-72dpi.jpg) | `90 × 60 cm`（备选） | `72 DPI` | `2551 × 1701 px` | `RGB` | `1546.1 KB` | 左右对称填充纸色 `(242, 237, 231)`，不拉伸画面 |

---

## 七、高脚式「中柱落地」版本验收（`assets/stilt-v2-centerpost-final.png`）

在不覆盖瓜柱版 `stilt-v1-final.png` 的前提下，独立生成**高脚 + 无窗 + 门居中 + 室内中柱落地**版本（`python3 scripts/compose_hainan2_stilt_poster.py --variant centerpost`）：
- **横剖面**：[stilt-cross-section-centerpost.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/stilt-cross-section-centerpost.jpg) —— 将屋脊中央主柱（戈额）向下贯穿横梁直抵架空竹木地板，与底层正中那根高脚底柱上下垂直对齐传力；后方正中敞开后门清晰可见，左右侧柱仍与草泥侧墙零空隙紧贴（柱墙合一）。
- **矩形平面图**：同步在室内中轴中段增绘 3 根大中柱（避开前后门洞），其余无窗、居中前后门+木梯、6 根侧柱紧贴长墙与家具布局均完全一致。
- **超清母版**：[stilt-v2-centerpost-final.png](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/stilt-v2-centerpost-final.png)（原生 `2304 × 1728`）

### 高脚中柱落地版 KT 板 JPG 导出参数（`sips` 实测）

| 文件 | 物理尺寸 | 分辨率 | 像素尺寸 | 色彩空间 | 大小 |
| --- | --- | --- | --- | --- | --- |
| [hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-gaojiao-zhongzhu-80x60cm-72dpi.jpg) | `80 × 60 cm`（推荐） | `72 DPI` | `2268 × 1701 px` | `RGB` | `1532.8 KB` |
| [hainan-chuanxingwu-gaojiao-zhongzhu-90x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/hainan-chuanxingwu-gaojiao-zhongzhu-90x60cm-72dpi.jpg) | `90 × 60 cm`（备选） | `72 DPI` | `2551 × 1701 px` | `RGB` | `1545.6 KB` |

---

## 八、原豆包版 `船屋.jpg` 原地精修验收（第 3 档：`assets/chuanwu-doubao-fixed.png`）

在不改动原文件 [船屋.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/船屋.jpg) 的前提下，通过 [fix_doubao_chuanwu.py](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/scripts/fix_doubao_chuanwu.py) 完成了第 3 档原地无痕精修（保留原作者整体构图、左图外观与右图平面风格）：

1. **8 处文字/乱码/标点全部修复**：清除右上太阳下极小乱码；`通阳隔热` → `遮阳隔热`；`隔阳保雨` → `遮阳防雨`；`加强穿室风` → `加强穿堂风`；`穿楼通风` → `穿堂通风`；`主屋：排水防雨雨` → `屋檐：排水防雨`；`宽屋楼` → `宽屋檐`；统一去除底排多余冒号与英文句点。
2. **3 条指错引线全部修正**：`宽挑檐` 改指左侧挑檐、`山墙通风口` 改指右侧山墙通风口、`架空地板` 清除左侧绕到窗台的错线，仅保留中间正确垂直主引线。
3. **底部 2 张错配小图无缝替换**：用同画风插画（[doubao-fix-cards23.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/assets/doubao-fix-cards23.jpg)）替换第 2 框「木柱高架」与第 3 框「竹木门窗」重复画成屋顶山花的配图，保留原棕色圆角边框。
4. **真 72 DPI RGB JPG 导出参数（`sips` 实测）**：

| 文件 | 尺寸规格 | 分辨率 | 像素尺寸 | 格式 | 大小 |
| --- | --- | --- | --- | --- | --- |
| [chuanwu-doubao-fixed-16x9-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/chuanwu-doubao-fixed-16x9-72dpi.jpg) | 原 16:9 满幅 | `72 DPI` | `2048 × 1152 px` | 真 RGB JPEG | `747.7 KB` |
| [chuanwu-doubao-fixed-90x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/chuanwu-doubao-fixed-90x60cm-72dpi.jpg) | `90 × 60 cm`（上下纸色留白） | `72 DPI` | `2551 × 1701 px` | 真 RGB JPEG | `1088.5 KB` |
| [chuanwu-doubao-fixed-80x60cm-72dpi.jpg](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/output/chuanwu-doubao-fixed-80x60cm-72dpi.jpg) | `80 × 60 cm`（上下纸色留白） | `72 DPI` | `2268 × 1701 px` | 真 RGB JPEG | `921.6 KB` |
