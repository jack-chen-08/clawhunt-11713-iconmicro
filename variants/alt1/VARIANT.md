# 变体实现 alt1 说明

同一个契约（`scene.json` 真源 + `data-*` 读数 + `window.IconLab` API + 键盘/无障碍）的**第二份独立写法**，
用来证明 rubric 判的是契约不是某一个实现的内部结构。

## 与 03_reference 的写法差异

| 维度 | 03_reference | variants/alt1 |
|---|---|---|
| 建 DOM | `createElement` 逐张卡片拼 | 一段模板字符串 `innerHTML` 一次成格 |
| 状态 | `entries[]` 数组 + `ST` 对象 | `Map`（`byId`）+ `ST` |
| 姿态 | `computePose()` 里 if 分支 | `POSES` 字典（`idle/hover/press/toggle/untoggle/on`） |
| 动画 | `entry.anim` 单字段 | `tasks` 数组队列，单循环扫 |
| 公式写法 | 逐条函数 | `EASE` 表 + 内联闭式 |
| 事件 | 每卡 `addEventListener` | 容器级事件委托（`click` / `focusin`） |

## 判定

```bash
python3 04_rubric/verifier.py --target variants/alt1
# SUMMARY total=37 pass=37 fail=0
```

它同样跑得过 37 条，说明 rubric 没有绑死参考实现的名字、顺序或函数名。
