# 初始工程（starter）说明

这是给做题人/候选人的**起点树**：能跑、能看，但只做了三成，剩下按 `04_rubric/rubric.md` 补。

## 已经有的

- 12 枚图标按 `src/data.js`（= `02_inputs/scene.json`）入格，4 列 × 3 行卡片，名牌齐全。
- 卡片无障碍属性（`role="button"`、`aria-label`、`aria-pressed`）、点击点亮 / 熄灭与 HUD `已点亮 N / 12`。
- 极简 `window.IconLab`：`catalog / getState / toggle / press / reset / sample / freeze`。
- `sample/freeze` 已经跑通"数值 → `data-*`"这条路，但公式是线性的。

## 还缺（对照 rubric 逐条）

| 缺口 | 对应判据 |
|---|---|
| 按下缩放是线性 `1-0.16u`，不是阻尼弹伸 | Q02 Q03 Q04 Q10 |
| 没有涟漪环节点与半径/透明度读数 | F06 Q05 |
| 没有爆发小点（`.dot` 数为 0，`burst-n` 恒 0） | V04 Q08 Q09 |
| 悬停没有重描（draw 恒 1）、没有抬升 | Q06 |
| 点亮混合是线性，不是 easeInOutCubic | Q07 |
| 没有方向键导航、Enter/空格不切焦点卡 | F09 F10 |
| 没有倍速档与 `durations()` | F01 F11 Q11 |
| 没有 `hover / leave`、没有 `setSpeed / setReducedMotion` | F01 F04 F13 F14 |
| 没有 `aria-live` 播报 | F15 |

## 现状读数

```bash
python3 04_rubric/verifier.py --target starter
# SUMMARY total=37 pass=16 fail=21
```
