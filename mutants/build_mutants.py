#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11713 反例（mutants）生成器：以 03_reference 为底，每个反例只改 app.js 一处。

四个反例，各自只踩一条判据（对应的 id 见 README.md）：
  m1 按下缩放改线性（去掉阻尼弹伸）
  m2 涟漪半径恒 0（不画环）
  m3 减弱动态开关失效（形同空操作）
  m4 方向键导航失效（焦点不移动）

用法：python3 build_mutants.py   # 覆盖式重建同目录四个反例
"""
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REF = os.path.join(PKG, "03_reference")

MUTANTS = {
    "m1_按下缩放改线性": (
        "return 1 - F.spring_amp * Math.exp(-F.spring_decay * u) * Math.sin(2 * Math.PI * F.spring_cycles * u);",
        "return 1 - 0.16 * u;",
    ),
    "m2_涟漪半径恒零": (
        "      p.ripple_r = rippleRadius(u);",
        "      p.ripple_r = 0;",
    ),
    "m3_减弱动态开关失效": (
        "      ST.reduced = !!b;",
        "      ST.reduced = false;",
    ),
    "m4_方向键导航失效": (
        "    if (k === 'ArrowRight') { next = (i % cols === cols - 1) ? i : i + 1; }\n"
        "    else if (k === 'ArrowLeft') { next = (i % cols === 0) ? i : i - 1; }\n"
        "    else if (k === 'ArrowDown') { next = (i + cols < n) ? i + cols : i; }\n"
        "    else if (k === 'ArrowUp') { next = (i - cols >= 0) ? i - cols : i; }",
        "    if (k === 'ArrowRight') { next = i; }\n"
        "    else if (k === 'ArrowLeft') { next = i; }\n"
        "    else if (k === 'ArrowDown') { next = i; }\n"
        "    else if (k === 'ArrowUp') { next = i; }",
    ),
}


def main():
    ref_app = open(os.path.join(REF, "src", "app.js"), encoding="utf-8").read()
    for name, (old, new) in MUTANTS.items():
        if ref_app.count(old) != 1:
            raise SystemExit("反例锚点不唯一: %s -> %d" % (name, ref_app.count(old)))
        dst = os.path.join(HERE, name)
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        shutil.copytree(REF, dst)
        app = ref_app.replace(old, new)
        with open(os.path.join(dst, "src", "app.js"), "w", encoding="utf-8") as f:
            f.write(app)
        with open(os.path.join(dst, "MUTANT.md"), "w", encoding="utf-8") as f:
            f.write("# 反例 %s\n\n只改 `src/app.js` 一处：\n\n```diff\n- %s\n+ %s\n```\n"
                    % (name, old.strip(), new.strip()))
        print("反例 ->", name)
    meta = {k: {"file": "src/app.js", "from": v[0], "to": v[1]} for k, v in MUTANTS.items()}
    with open(os.path.join(HERE, "mutants.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
