# 生图提示词模板（纯白底无字插画与精准局部编辑）

> 使用原则：**把 AI 当专业建筑/科普插画师，而不是排版软件。** 生成阶段强制零文字、纯白底、附真实实景照参考；产出的双联主图与 `2×2` 细节网格可直接填入 `templates/poster-config.example.json`（`split_pair` / `grid_2x2_cell`），交给 `scripts/compose_poster.py` 原生高分融纸并矢量排版。

---

## 模板 1：主图双联（外观 + 横剖面，16:9 纯白底无字）

```text
Generate a wide 16:9 horizontal architectural illustration plate on a PURE SOLID WHITE (#FFFFFF) background containing TWO separate, cleanly isolated hand-drawn illustrations placed side by side with generous empty pure white space between them.

CRITICAL PROHIBITIONS:
- ZERO text, ZERO Chinese characters, ZERO letters, ZERO numbers, ZERO labels, ZERO arrows, ZERO leader lines, ZERO dimension lines, ZERO frames, ZERO borders, ZERO background scenery/trees/sky!
- Pure flat white (#FFFFFF) background everywhere outside the two architectural illustrations and their subtle ground shadows.

Style reference ONLY (do NOT copy its building or text): <同系列风格参考图路径> — match its delicate pen-and-ink linework and soft muted earthy watercolor wash.
Architectural shape reference (STRICTLY follow the real structure in these photos): <权威实景参考图路径列表>

1. LEFT HALF — Exterior 3/4 view of <建筑名称>:
   - <逐条列出真实外形特征：屋顶曲线、檐口高度、材质、门窗位置与数量、地基/高脚形态>
   - ABSOLUTE NO: <明确禁止 AI 常见脑补错误，例如 NO upturned saddle ridge / NO windows / NO stepped gable>

2. RIGHT HALF — Clean architectural transverse cross-section cutaway of the EXACT same building:
   - <逐条列出剖面构造：屋顶厚度、骨架排布、柱网落点与柱墙关系、室内功能分区与后门方位、地坪/架空层>
   - Ensure strict 3D proportion match with the left exterior (ridge height, wall height, eave overhang, doorway level).
```

---

## 模板 2：4 张细节小图 `2 × 2` 网格（4:3 纯白底无字）

```text
Generate a 4:3 horizontal sheet on a PURE SOLID WHITE (#FFFFFF) background containing FOUR cleanly isolated, hand-painted architectural detail vignettes arranged neatly in a 2×2 grid with generous pure white empty margin between all 4 quadrants.

CRITICAL PROHIBITIONS:
- ZERO text, ZERO Chinese characters, ZERO letters, ZERO numbers, ZERO borders, ZERO boxes, ZERO frames, ZERO grid lines, ZERO arrows!

Style reference ONLY: <同系列风格参考图路径>
Material reference: <实景材质参考图路径>

1. TOP-LEFT quadrant — <细节 1 名称与特写内容>
2. TOP-RIGHT quadrant — <细节 2 名称与特写内容>
3. BOTTOM-LEFT quadrant — <细节 3 名称与特写内容>
4. BOTTOM-RIGHT quadrant — <细节 4 名称与特写内容>

Keep all 4 vignettes generously sized, well-centered in their own quadrants, completely separated by clean white space, and consistent in line weight and warm watercolor palette.
```

---

## 模板 3：单点精准局部编辑（如调墙高、柱墙合一、中柱落地）

当已有一张满意的纯白底单图、仅需修正 **1 个构造点** 时，用单目标约束避免破坏其他已验收元素：

```text
Edit <现有单图路径> (keeping its 4:3 pure solid white #FFFFFF background, delicate pen-and-ink watercolor style, and EVERY other architectural detail completely identical) to make ONE single structural change:

THE ONLY EDIT — <用 2-3 句精确说明唯一需要改动的结构点及空间位置关系>

Keep EVERYTHING ELSE in the source image 100% preserved untouched:
- <逐项列出必须保留的屋顶、立柱、室内家具、门洞、底座等要素>
- Pure flat white (#FFFFFF) background, subtle warm ground shadow, ZERO text, ZERO arrows, ZERO borders.
```

---

## 模板 4：本地合成配图替换（修复其他 AI 成品里的错配小框）

```text
Generate a wide 16:9 horizontal sheet containing TWO cleanly separated rectangular architectural detail illustrations placed side by side on a pure white (#FFFFFF) background (with a wide vertical white gap in the middle).

Style & color match reference: <原作者成图路径> — match the EXACT pen-and-ink linework, warm palette, and backdrop tone of the bottom thumbnail cards in that image.
CRITICAL PROHIBITIONS: ZERO text, ZERO borders, ZERO frames. Fill each half cleanly to match the target card aspect ratio (~1.63:1).

1. LEFT HALF — <替换卡片 A 的准确画面>
2. RIGHT HALF — <替换卡片 B 的准确画面>
```

---

## 模板 5：统一童趣手绘整图直出（专业 2D 印刷格式「三层描述法」，适配 A4 纯白直打）

适用于**校园活力 / 儿童科普频道**（希望整图画风与手写字完全统一，且避免 AI 画成“带桌面、暗角或泛黄纸纹的手抄报照片”）。核心技巧是**删掉「手抄报 / 纸张 / 素描纸 / 扫描件」等物理媒介词**，把「数字画布载体」和「内部手绘笔触」拆开定义：

```text
Generate a vertical 3:4 image formatted as a **flat 2D print-ready digital graphic design layout** (or: **print-ready children's educational magazine editorial page / printable digital worksheet**, exported directly as a clean RGB print PDF — NOT a photograph or scan of physical paper).

LAYER 1 — CANVAS & MEDIUM EXCLUSION (CRITICAL):
- Background: 100% uniform, flat, solid pure digital white (#FFFFFF / RGB 255,255,255) from edge to edge.
- STRICTLY ZERO paper grain, ZERO fiber texture, ZERO warm/cream tint, ZERO vignette, ZERO ambient lighting, ZERO desk/tabletop, ZERO mockup, ZERO cast shadows, ZERO outer page border.

LAYER 2 — ARTWORK STROKE STYLE (LIMITED TO DRAWN ELEMENTS ONLY):
- Borders: loose, multi-pass hand-sketched colored-pencil borders (3-4 slightly overlapping imperfect strokes with varied hand pressure — NOT clean parallel vector double lines).
- Characters & props: delicate fine graphite-pencil outlines (NOT thick uniform comic ink) shaded with visible directional diagonal colored-pencil hatching strictly inside the drawn shapes.
- Title letters: hand-colored with visible diagonal crayon/colored-pencil strokes and subtle white dry-brush texture (NOT flat solid digital fills).
- Keep all negative-space background and text-card interiors completely crisp, untextured pure #FFFFFF white.

LAYER 3 — LAYOUT & EXACT VERBATIM CHINESE COPY:
1. Top centered playful bubble title: 「<主标题>」
2. Content cards with organic hand-drawn colored double-line frames (pure #FFFFFF interior) and thin light-grey ruled lines, containing exact verbatim Chinese text (wrap cleanly at punctuation, ZERO typos, ZERO duplicated lines):
   - <逐行粘贴定稿中文文案>
3. Hero spot illustration (isolated cleanly inside the page, never bleeding off the canvas edges):
   - <主体人物/动作描述；对易画错的物理瞬态如跳绳，明确锁定唯一状态并严禁画第二根绳/闭合环>
4. Bottom-right blank student metadata line (if needed for school homework):
   班级：________   学号：______   姓名：________
```

> 导出提示：Gemini / Nano Banana 按此模板实测外圈均值可达 `RGB [254.5~254.7]`、色偏 `≤ 0.31`，家用打印机可直接打印无灰框；若使用豆包等偏向保留素描纸肌理的模型，导出 A4 时配合 `scripts/export_kt.py --dpi 300 --width-cm 21 --height-cm 29.7 --fit contain --pure-white` 即可跨模型 100% 锁死 `(255,255,255)`。
