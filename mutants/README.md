# 反例（mutants）说明

每个反例都是 `03_reference` 的整棵拷贝，**只改 `src/app.js` 一处**（`build_mutants.py` 的 PATCHES 表），
用来证明 rubric 的每类判据真的会咬人、不是走过场。

| 目录 | 改了什么 | 应踩判据 | 实测 |
|---|---|---|---|
| `m1_按下缩放改线性` | `springScale(u)` 换成 `1 - 0.16u` | Q02 Q04（附带 Q03/Q10 面） | 34 pass / 3 fail |
| `m2_涟漪半径恒零` | press 姿态里 `ripple_r = 0` | F06 Q05 | 35 pass / 2 fail |
| `m3_减弱动态开关失效` | `setReducedMotion` 里 `ST.reduced = !!b` → `= false` | F13 | 36 pass / 1 fail |
| `m4_方向键导航失效` | `ArrowRight` 分支持续 `next = i` | F09 | 36 pass / 1 fail |

## 复现

```bash
python3 mutants/build_mutants.py          # 从 03_reference 重造四棵反例树
python3 04_rubric/verifier.py --target mutants/m1_按下缩放改线性
```

注意：`build_mutants.py` 每次都会覆盖 `mutants/m*/`，改 `03_reference` 后记得重造。
