# RUN_LOG · 11713 图标微交互实验室

## 1. 环境与实跑事实

- 主机：WSL Ubuntu，Python 3.11，Playwright（Chromium 无头），Pillow。
- 页面：`file://` 直接开，无服务、无构建、无外部请求。
- 采集时间（UTC）：`2026-12-28T13:52:48Z`（`evidence/run_evidence.sh` 首行时间戳）。

## 2. 实测表（同一 verifier，只换 --target）

| 命令 | exit | 结果 |
|---|---|---|
| `python3 04_rubric/verifier.py --target 03_reference` | 0 | `SUMMARY total=37 pass=37 fail=0` |
| `python3 04_rubric/verifier.py --target variants/alt1` | 0 | `SUMMARY total=37 pass=37 fail=0` |
| `python3 04_rubric/verifier.py --target starter` | 1 | `SUMMARY total=37 pass=16 fail=21` |
| `python3 04_rubric/verifier.py --target mutants/m1_按下缩放改线性` | 1 | `total=37 pass=34 fail=3`（Q02 Q03 Q04） |
| `python3 04_rubric/verifier.py --target mutants/m2_涟漪半径恒零` | 1 | `total=37 pass=35 fail=2`（F06 Q05） |
| `python3 04_rubric/verifier.py --target mutants/m3_减弱动态开关失效` | 1 | `total=37 pass=36 fail=1`（F13） |
| `python3 04_rubric/verifier.py --target mutants/m4_方向键导航失效` | 1 | `total=37 pass=36 fail=1`（F09） |
| `python3 verify_sources.py` | 0 | `MANIFEST OK`（见 `evidence/verify_sources.txt`） |

参考解关键读数：卡 12 张 / 列 4 行 3 / 卡 258×168 / 出界 0 / 重叠 0 /
滚动 1200×750 / 唯一色 2652 / 亮度 236.2 · R243.2 G235.1 B223.6 / console error 0 / 外部请求 0 /
`.dot` 合计 109、`.ripple` 12 / `durations()` 1× = 520·360·640·420。

## 3. 本轮修掉的 5 个问题（都留了判据或脚本）

1. **倍速键位错位**：`1/2/3` 被写成 `[0.5,1,2][n-1]`，F11 里按 `1` 期望 1× → 断言序列重排成
   `1→0.5× / 2→1× / 3→2×`，与三个按钮同源，`aria-pressed` 三选一。
2. **`reset()` 不回倍速**：F12 里 `speed==1` 当时只是"恰好为真"，属假通过 →
   参考解 `reset()` 补 `ST.speed = 1`，判据才真的咬。
3. **变体 alt1 缺两件**：初稿没建 `.dot` 节点（V04 首卡 dot=0）、toggle 姿态漏了弹跳缩放（Q10=1.0000）
   → 补 `deco()` 与 `p = 1 + pop_amp·sin(πu)`。
4. **reduced 初始化路径漏剥装饰**：初始即 reduced（`prefers-reduced-motion`）时 `.ripple` 还留在页上 →
   参考解与变体都补 `stripDecor / undeco`。
5. **0.5 分位舍入打架**：`46·(1−(1−0.25)²)=20.125`，Python `round` 给 20.12、JS `toFixed` 给 20.13 →
   `gen_inputs` 的 `jf()` 改 `Decimal(...).quantize(ROUND_HALF_UP)`，与浏览器对齐；
   并用一次性脚本比过 15 条采样全一致。

## 4. 复跑

```bash
cd pkg
python3 02_inputs/tools/gen_inputs.py     # 幂等：scene.json / palette.json / 各树 data.js
python3 02_inputs/tools/gen_frames.py     # 4 张关键帧
python3 mutants/build_mutants.py          # 从 03_reference 重造四棵反例
bash evidence/run_evidence.sh             # 七棵树 + 四态矩阵 + 截图
python3 verify_sources.py --build && python3 verify_sources.py   # 清单重建与自校验
```

## 5. 未做 / 边界

- 未做暗色主题、未做移动端断点（需求明确只交付 1200×750 桌面演示页）。
- 未接真实家居设备或后端（本单是视觉编程题包，无账号/外部服务依赖）。
- 截图上的颜色统计依赖 Pillow 量化口径，两条颜色判据阈值（≥40 色、亮度 ≥205）为此页调定，换页需重标。
