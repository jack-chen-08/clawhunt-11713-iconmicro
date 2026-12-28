# 输入素材复现（REPRO）

所有素材都是脚本产物，不含任何第三方图片 / 字体 / 数据。复现步骤（在本目录）：

```bash
cd tools
python3 gen_inputs.py            # 重写 scene.json / palette.json，并把 src/data.js 同步到各棵树
python3 gen_inputs.py --frames   # 另用 03_reference 截 4 张关键帧到 参考图/
python3 gen_frames.py            # 等价于上面 --frames（单独出图用）
```

- `gen_inputs.py` 是**唯一真源**：12 枚图标的 SVG 路径、主色、爆发颗数、种子、时长、公式常量、
  采样定稿表都写在它的 ICONS / FORMULAS / DURATIONS 三张表里；`scene.json`、`palette.json`、
  各树 `src/data.js`、`设计稿_图标微交互.md` 的数值都从它派生。
- 图标路径是本包自绘的几何线稿（48×48 视框，圆头描边），无外部来源。
- `参考图/` 四张 PNG 由 `03_reference` 定格导出：`01_静止_idle` / `02_悬停描线` /
  `03_按下回弹与涟漪` / `04_点亮与爆发`，1280 以下均为 1200×750 原尺寸截图。
- 依赖：Python 3.9+、`playwright`（Chromium）。仅出图需要 playwright；只跑 `gen_inputs.py`
  不需要任何第三方包。
- 生成是幂等的：同一份 `gen_inputs.py` 跑两遍，`scene.json` 字节一致（无随机数，种子是算式）。
