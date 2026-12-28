# 参考成品 · 构建与运行说明

## 运行

```bash
# 零依赖、零构建：直接开
xdg-open index.html          # 或浏览器里拖进去
# 无头核对
python3 ../04_rubric/verifier.py --target .
```

无 npm、无打包器、无网络请求。`index.html` 只引三个本地文件：`src/styles.css`、
`src/data.js`、`src/app.js`。

## 文件

| 文件 | 作用 |
|---|---|
| `index.html` | 舞台骨架：页头、`#grid`、底栏 HUD（`hud-count` / `hud-focus` / 倍速与减弱动态按钮 / `aria-live`） |
| `src/styles.css` | 暖亮米杏基调、4 列 × 3 行网格、卡片/线稿/填充/涟漪/小点样式、焦点可见描边 |
| `src/data.js` | 由 `../../02_inputs/tools/gen_inputs.py` 生成，`window.__SCENE` 真源；**不要手改** |
| `src/app.js` | 参考实现：建卡、公式、动效队列、定位格复算、键盘与无障碍、HUD |

## 结构要点

1. **真源只读**：`app.js` 所有常量取自 `window.__SCENE`（等于 `02_inputs/scene.json`），
   没有第二份硬编码数字。
2. **姿态计算与渲染分离**：`computePose(entry, kind, u)` 出数值，`paint()` 写 DOM 与 `data-*`；
   实时动画与 `freeze()` 走同一条路，所以定格的数字和播放时的数字永远一致。
3. **定格入口**：`IconLab.freeze(id, kind, u)`（写 DOM）与 `IconLab.sample(id, kind, u)`（只返值）。
4. **实时动效**：单条 `requestAnimationFrame` 循环，`entry.anim = {kind, t0, from, to, dur}`；
   倍速只改 `dur`（`基础时长 / speed`）。
5. **减弱动态**：`setReducedMotion(true)` 移除 `.ripple` 节点与 `.burst` 子节点，动画直接落到终态；
   初值跟 `prefers-reduced-motion` 一致。
6. **键盘**：`document` 级 `keydown`；方向键按 4 列走位，Enter/空格切焦点卡，1/2/3 切倍速，
   `m` 切减弱动态，`r` 重置；roving tabindex 只让焦点卡 `tabindex=0`。

## 已知取舍

- 线稿重描（hover）从 `draw=0` 起笔，所以悬停瞬间线是"从头画出来"的，而不是淡入。
- press 与 hover 共用一条姿态通道：按下时描线锁定在 1（画完），松开回落到 hover 终态。
- 强调色全部来自 `scene.json`，未做暗色主题（需求明确要暖亮）。
