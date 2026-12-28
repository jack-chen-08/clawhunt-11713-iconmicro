# 验收 rubric · 图标微交互实验室（37 条 · 满分 100）

> 全部条目都由 `04_rubric/verifier.py` 机器判定，输出 `V01…Q11` 的 PASS / FAIL 行。
> 单条判据只在「干净环境」成立：Chromium 1200×750 打开目标 `index.html`，等 `window.IconLab.ready === true`。
> 判定命令（四态都走同一个入口，只换 `--target`）：
> ```bash
> python3 04_rubric/verifier.py --target <目标目录>   # exit 0 = 全过
> ```
> 分值：视觉 V01–V10 每条 3 分（30）；功能 F01–F16 每条 3 分（48）；定量 Q01–Q11 每条 2 分（22）。

## 一、视觉（Visual）——每条是/否，3 分

| id | 判据（是/否） | 分值 |
|---|---|---|
| V01 | 12 张图标卡齐备，`data-icon-id` 集合与 `scene.json` 完全一致且无重复 | 3 |
| V02 | 每张卡 `role="button"`、`aria-label` 等于真源名称、名牌文字与真源名称一致 | 3 |
| V03 | 每卡 `<svg viewBox="0 0 48 48">`，主路径 `d` 非空且 12 条互不相同 | 3 |
| V04 | 每卡路径数与爆发颗数与真源一致（`ink=2 fill=2`，`.dot` 颗数 = `icons[].burst`） | 3 |
| V05 | 网格 4 列 × 3 行，卡尺寸 258 × 168（去重后列 4、行 3，宽高一致） | 3 |
| V06 | 12 张卡全部落在 1200×750 舞台内，任意两张不重叠 | 3 |
| V07 | 整页无滚动溢出（`scrollWidth ≤ 1200` 且 `scrollHeight ≤ 750`） | 3 |
| V08 | 末帧唯一颜色数 ≥ 40（非平涂、有渐变与抗锯齿层次） | 3 |
| V09 | 暖亮基调：平均亮度 ≥ 205 且平均 R > G > B | 3 |
| V10 | 控制台 0 条 error，页面 0 次非 `file://` 外部请求 | 3 |

## 二、功能（Functional）——每条是/否，3 分

| id | 判据（是/否） | 分值 |
|---|---|---|
| F01 | `window.IconLab` 的 12 个方法齐全：catalog hover leave press toggle sample freeze getState setSpeed setReducedMotion durations reset | 3 |
| F02 | `catalog()` 12 条，`id/name/accent/burst` 与真源逐字段一致 | 3 |
| F03 | `getState()` 含 total/onCount/on/focus/hover/motion/reduced/speed/frozen，初态 total=12、onCount=0、motion=full | 3 |
| F04 | `hover('bell')` 后 180ms：`getState().hover === 'bell'` 且卡片 `data-icon-state === 'hover'` | 3 |
| F05 | `leave('bell')` 后回 `idle`，`hover` 清空 | 3 |
| F06 | `press('bell')` 中段 `state=press` 且涟漪 `r > 0`；640ms 后 `r === 0` 且状态回 `idle` | 3 |
| F07 | `toggle('bell')` 点亮：`aria-pressed=true`、`on=['bell']`、HUD `已点亮 1 / 12`、卡片状态 `on` | 3 |
| F08 | 再 `toggle('bell')` 熄灭：`aria-pressed=false`、`on=[]`、HUD `已点亮 0 / 12` | 3 |
| F09 | 焦点在 0 时按 → ↓ ← ↑，焦点序列为 1 → 5 → 4 → 0（行列走位、不越界） | 3 |
| F10 | Enter 点亮焦点卡、空格点亮另一张焦点卡（键盘可达，`on=['bell','camera']`） | 3 |
| F11 | 键 1/2/3 与三个倍速按钮同源：`speed` 与 `durations()` 按 1/倍速折算，`aria-pressed` 三选一 | 3 |
| F12 | `reset()` 清空点亮/焦点/定格，HUD 归零，倍速回 1× | 3 |
| F13 | `setReducedMotion(true)`：`motion=reduced`，`.dot` 与 `.ripple` 节点数为 0，定格 `burst-n=0` 但 `blend` 照公式 | 3 |
| F14 | `setReducedMotion(false)`：`.dot` 与 `.ripple` 节点按真源恢复（109 / 12） | 3 |
| F15 | `aria-live` 播报：点亮 `已点亮 <名>，共 N 项`、熄灭 `已熄灭 <名>，共 N 项` | 3 |
| F16 | `freeze()` 后的 DOM 读数与 `sample()` 返回值逐字段一致（3 图标 × 3 交互） | 3 |

## 三、定量（Quantitative）——定格复算，每条是/否，2 分

| id | 判据（是/否，容差 ±0.0002；半径/抬升 ±0.02） | 分值 |
|---|---|---|
| Q01 | press 定格 `u=0` → `data-glyph-scale` = `1.0000` | 2 |
| Q02 | press `u=0.25` → `1.0402`（阻尼弹伸超调，`1+0.18·e^-1.5`） | 2 |
| Q03 | press `u=0.5` → `1.0000`（`sin(3π)` 零点） | 2 |
| Q04 | press `u=0.125` → `0.9399`（首个压扁谷，`1-0.18·e^-0.75·sin(0.75π)`） | 2 |
| Q05 | press `u=0.5` → `ripple-r 34.50 / ripple-op 0.5000`；`u=0.3` → `23.46 / 0.7000` | 2 |
| Q06 | hover `u=0.25` → `draw 0.5781`；`u=0.5` → `0.8750 / lift -3.50` | 2 |
| Q07 | toggle `u=0.25/0.5/0.75` → `blend 0.0625 / 0.5000 / 0.9375` | 2 |
| Q08 | toggle 爆发可见颗数 `bell@0.25=1, @0.5=6, @0.75=10`；`thermo@0.5=7` | 2 |
| Q09 | toggle `u=0.75` 时 10 颗粒子 `cx/cy/r/opacity` 与 `icons[].seeds` 公式逐粒一致（±0.02） | 2 |
| Q10 | 同一 `u` 两次定格逐字段字节一致（幂等）；toggle `u=0.25` 的弹跳缩放 = `1.0707` | 2 |
| Q11 | `durations()` 在 1× 得 `520/360/640/420`，在 0.5× 得 `1040/720/1280/840` | 2 |

## 四、四态对照（同一 verifier，换 `--target`）

| 目标 | 期望 | 实测 |
|---|---|---|
| `03_reference`（参考解） | 37/37 | 37 pass / 0 fail |
| `variants/alt1`（独立写法变体） | 37/37 | 37 pass / 0 fail |
| `starter`（初始工程，待补全） | 部分失败 | 16 pass / 21 fail |
| `mutants/m1_按下缩放改线性` | 只踩 Q02–Q04 | 34 / 3 |
| `mutants/m2_涟漪半径恒零` | 只踩 F06、Q05 | 35 / 2 |
| `mutants/m3_减弱动态开关失效` | 只踩 F13 | 36 / 1 |
| `mutants/m4_方向键导航失效` | 只踩 F09 | 36 / 1 |

原始输出见 `evidence/verify_*.txt` 与 `evidence/four_state_matrix.txt`。

## 五、扣分与判定口径

- 一条判据为「否」即扣该条分值；满分 100，≥ 90 为可交付，< 90 退回。
- 判据看 DOM 属性（`data-*`）与公开 API 返回值，不看截图肉眼；截图只用于 V08/V09 的颜色统计与人工复核。
- 数值比对用容差，不比字符串格式之外的写法差异；但小数位数错（4 位变 2 位）按该条判否。
- 任何一条判据在目标树上报异常（抛错、超时、缺元素）一律记为「否」，不重跑、不豁免。
