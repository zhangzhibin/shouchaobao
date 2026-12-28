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
