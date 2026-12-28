# 手抄报工具集（shouchaobao）

用于沉淀手抄报主题的选题规范、事实边界、成图版本、质检记录以及生图/排版提示词。

## 目录约定

每个主题独立一个目录：

```text
.agents/skills/shouchaobao-poster/  # 本仓库沉淀的手抄报制作与印前质检 Skill（自动发现生效）

scripts/
├── compose_hainan_v2.py            # 海南火山石古民居 v2 混合精修合成脚本
├── compose_hainan_v4_hd.py         # 海南火山石古民居 v4-hd 超清重制脚本（原生 2304×1728 + 全小字矢量重排）
├── compose_hainan2_poster.py       # 海南黎族船型屋（落地式）超清合成脚本
├── compose_hainan2_stilt_poster.py # 海南黎族船型屋（高脚式・无窗・门居中）超清合成脚本
├── fix_doubao_chuanwu.py           # 原豆包版「船屋.jpg」原地无痕精修脚本（文字+引线+底图2/3框）
├── build_gable_guide.py            # 等大石块「人」字形山墙线稿底图生成脚本
└── export_kt.py                    # 通用 KT 板印刷 JPG 导出脚本（指定 cm / DPI / 留白适配）

<topic>/
├── spec.md        # 版面构图、定稿文案、事实边界与排版降级规则
├── review.md      # 各版本成图质检记录（直接观察到的事实与待改项）
├── prompt-v*.md   # 对应版本的生图或局部修图提示词
├── references/    # 权威实景参考图归档（如罗驿村山墙海南日报原图）
├── assets/        # 无损母版与过程图归档（如 v1-doubao.png、v2-final.png、v4-ai.jpg）
└── output/        # KT 板印刷成品 JPG（如 80x60cm-72dpi.jpg）
```

## 常用命令

```bash
# 导出 80x60cm（对应 60x80cm KT 板横排）、72 DPI RGB JPG
python3 scripts/export_kt.py hainan/assets/v2-final.png hainan/output/hainan-huoshanshi-80x60cm-72dpi.jpg --width-cm 80 --height-cm 60 --dpi 72

# 导出 90x60cm（自动取纸色左右留白、不拉伸画面）、72 DPI RGB JPG
python3 scripts/export_kt.py hainan/assets/v2-final.png hainan/output/hainan-huoshanshi-90x60cm-72dpi.jpg --width-cm 90 --height-cm 60 --dpi 72 --fit contain
```

## 主题索引

| 目录 | 主题 | 当前版本 | 状态 |
| --- | --- | --- | --- |
| [hainan/](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan/) | 海南火山石古民居 | `assets/v4-hd-final.png`（推荐印刷版） | 原生 `2304×1728` 超清母版 + `v4` 整齐「人」字形山墙 + 全量小字高清矢量重排，已彻底修复旧版糊字/畸变字，已导出 80×60cm & 90×60cm JPG |
| [hainan2/](file:///Users/zhangzhibin/Documents/mygit/shouchaobao/hainan2/) | 海南黎族船型屋（三版可选） | 落地版：`v4-final.png` / 高脚瓜柱版：`stilt-v1-final.png` / 高脚中柱落地版：`stilt-v2-centerpost-final.png` | 落地式与高脚式（无窗、门居中，含瓜柱与中柱落地两版）均已三维对齐并导出 80×60cm & 90×60cm（72 DPI RGB JPG） |
