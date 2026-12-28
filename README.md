# 11713 · 图标微交互实验室（栖光智居快捷控制图标）· B1 交付包

一句话：**12 枚快捷控制图标的微交互演示页** —— 悬停自描线、按下阻尼回弹带涟漪、点亮填充加一圈爆发小点；
全部度量闭式可算，`window.IconLab.sample/freeze` 定格复算与播放同一套公式；键盘可达、减弱动态可切。

- 类目：B1 Visual Coding · SVG 与动画 · 图标微交互 · 专家
- 形态：单页网页（纯 HTML/CSS/JS，零构建、零外部请求）+ 设计稿 + 37 条机器判据 + 四态对照
- 画布：1200 × 750，米杏暖亮基调，4 列 × 3 行卡片网格

## 目录

```
01_requirement/原始需求.md          委托方 3 轮演进后的定稿需求与交付约束
02_inputs/
  scene.json                        数值真源：12 图标路径/主色/颗数/种子/时长/公式常量/采样表
  palette.json                      调色板（米杏底 + 12 枚主色）
  设计稿_图标微交互.md               DOM 契约、公式表、采样定稿表、键盘与无障碍、调色板
  REPRO.md                          素材复现（gen_inputs.py 幂等，无第三方素材）
  参考图/                           4 张关键帧参考图（静止/悬停/按下/点亮）
  tools/gen_inputs.py               真源生成器（场景/面板/各树 data.js/采样表）
  tools/gen_frames.py               关键帧定格出图
03_reference/                       参考成品（index.html + src/{data.js,app.js,styles.css} + BUILD.md）
starter/                            初始工程：能跑，缺 21 条（STARTER.md 列缺口）
variants/alt1/                      独立写法变体：模板串建格 + Map + POSES 表，37/37 通过
mutants/m1…m4/                      四个反例：每个只改 app.js 一处，各踩 3/2/1/1 条判据
04_rubric/rubric.md                 37 条是/否判据（视觉 30 / 功能 48 / 定量 22 = 100）
04_rubric/verifier.py               验收器：--target 任意目标树，37 条机器断言，exit 0 即达标
05_license/LICENSE + 来源说明.md     MIT（代码）+ CC BY 4.0（文档图）；零第三方素材
evidence/                           七份实跑原始输出 + 四态矩阵 + 5 张截图 + run_evidence.sh
source-manifest.json               全文件清单（字节 + sha256）
verify_sources.py                   清单 ↔ 磁盘 一致性自校验
RUN_LOG.md                          运行台账：实测数字、修掉的问题、复跑命令
```

## 三段命令验完

```bash
python3 verify_sources.py                                   # 清单自校验 → MANIFEST OK
python3 04_rubric/verifier.py --target 03_reference         # 参考解 → 37/37 exit 0
bash evidence/run_evidence.sh                               # 七棵目标树 + 四态矩阵（约 2 分钟）
```

## 四态矩阵（同一 verifier，只换 --target）

| 目标 | pass/fail | 失败判据 |
|---|---|---|
| `03_reference` 参考解 | 37/37 | — |
| `variants/alt1` 变体 | 37/37 | — |
| `starter` 初始工程 | 16/21 | 缺阻尼曲线/涟漪/爆发/描线/键盘/倍速/减弱动态/播报 |
| `m1` 按下缩放改线性 | 34/3 | Q02 Q03 Q04 |
| `m2` 涟漪半径恒零 | 35/2 | F06 Q05 |
| `m3` 减弱动态开关失效 | 36/1 | F13 |
| `m4` 方向键导航失效 | 36/1 | F09 |

## 一句话交代

图标是自绘几何线稿，曲线/种子/配色全部写在 `scene.json` 里可复算，验收器只看 DOM 契约与公开 API，
不看内部实现 —— 所以换一份写法（`variants/alt1`）照样全绿，而四个反例各自只踩它该踩的那几条。
