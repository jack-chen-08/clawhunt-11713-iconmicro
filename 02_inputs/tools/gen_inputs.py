#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11713 输入素材真源生成器（图标微交互实验室 · 栖光智居快捷控制图标）。

用法：
  python3 gen_inputs.py              # 写 scene.json / palette.json / 各树 src/data.js
  python3 gen_inputs.py --frames     # 另外用参考成品截 4 张关键帧到 02_inputs/参考图/

本文件是全部真源的唯一出口：图标路径、accent、爆发颗数、种子、时长、公式常量、
采样定稿表都在这里定义；scene.json、data.js、设计稿、rubric、verifier 都从它派生。
公式（JS 与 Python 逐位同源，只用到 exp/sin/cos/pow，双精度一致）：
  press  : scale(u) = 1 - spring_amp * exp(-spring_decay*u) * sin(2*pi*spring_cycles*u)
           ripple_r(u) = ripple_max * (1 - (1-u)^2)      ripple_op(u) = 1 - u
  hover  : draw(u) = 1 - (1-u)^3                        lift(u) = lift_px * draw(u)
  toggle : blend(u) = u<0.5 ? 4u^3 : 1 - (-2u+2)^3/2    scale(u) = 1 + pop_amp*sin(pi*u)
           burst 可见颗数 = #{ i : u >= burst_from + burst_span*(i/n) }
           burst 第 i 颗 : ang = 2*pi*i/n + burst_angle0
                           rad = burst_radius * (1-(1-u)^2) * (burst_inner + burst_outer*seed_i)
                           cx = 24 + rad*cos(ang), cy = 24 + rad*sin(ang)
                           r  = burst_dot * (1 - 0.5*u),  opacity = 1 - u
"""
import json, math, os, sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
INPUTS = os.path.join(PKG, "02_inputs")

TITLE = "图标微交互实验室"
SUBTITLE = "栖光智居 · 快捷控制图标 12 枚 · 悬停描线 / 按下回弹 / 点亮爆发"
TASK_ID = 11713

PALETTE = {
    "bg": "#fbf1e2", "bg_top": "#fdf6ea", "bg_bottom": "#f7e9d5",
    "panel": "#fffbf4", "ink": "#43301f", "ink_soft": "#8a6a52",
    "line": "#e9d8bf", "shadow": "#c9a87c",
    "accents": {
        "bell": "#cf5f3a", "bulb": "#e8a33a", "lock": "#8a6b4a", "thermo": "#d8604a",
        "music": "#b06a8e", "camera": "#4d7f96", "wifi": "#6f9f68", "calendar": "#c98b2e",
        "heart": "#d5536a", "trash": "#96705a", "cloud": "#5f9aa8", "timer": "#d98a3f",
    },
}

# 12 枚图标：main 为可填充主体（点亮时填 accent），extra 为笔画细节（只描线）
ICONS = [
    {"id": "bell", "name": "提醒铃", "burst": 10,
     "main": "M24 7c-6.1 0-11 4.9-11 11v7.2L9.4 30.4h29.2L35 25.2V18c0-6.1-4.9-11-11-11z",
     "extra": "M20.6 34.4c.6 2.4 1.8 3.8 3.4 3.8s2.8-1.4 3.4-3.8"},
    {"id": "bulb", "name": "夜灯", "burst": 8,
     "main": "M24 6c-6.7 0-12 5.3-12 12 0 4.4 2.3 8.1 5.8 10.3v4.4h12.4v-4.4C33.7 26.1 36 22.4 36 18c0-6.7-5.3-12-12-12z",
     "extra": "M19.4 37.6h9.2M20.6 41.2h6.8"},
    {"id": "lock", "name": "门锁", "burst": 9,
     "main": "M14.6 21h18.8a1.6 1.6 0 0 1 1.6 1.6v17.8a1.6 1.6 0 0 1-1.6 1.6H14.6a1.6 1.6 0 0 1-1.6-1.6V22.6a1.6 1.6 0 0 1 1.6-1.6z",
     "extra": "M17.6 21v-5.6c0-3.5 2.9-6.4 6.4-6.4s6.4 2.9 6.4 6.4V21M24 28.6v5.6"},
    {"id": "thermo", "name": "温控", "burst": 12,
     "main": "M27 5.4c-2.2 0-4 1.8-4 4v19.4c-2.3 1.4-3.8 3.9-3.8 6.7 0 4.3 3.5 7.8 7.8 7.8s7.8-3.5 7.8-7.8c0-2.8-1.5-5.3-3.8-6.7V9.4c0-2.2-1.8-4-4-4z",
     "extra": "M27 15.6v17.2"},
    {"id": "music", "name": "音乐", "burst": 8,
     "main": "M17.6 31.2c2.9 0 5.2 2.3 5.2 5.2s-2.3 5.2-5.2 5.2-5.2-2.3-5.2-5.2 2.3-5.2 5.2-5.2z",
     "extra": "M22.8 36.4V11.8l13.2-2.9v24.7M36 33.5c2.4 0 4.3 1.9 4.3 4.3s-1.9 4.3-4.3 4.3-4.3-1.9-4.3-4.3 1.9-4.3 4.3-4.3z"},
    {"id": "camera", "name": "摄像", "burst": 10,
     "main": "M8.4 16.6h5.8l3.4-4.8h12.8l3.4 4.8h5.8c1.8 0 3.2 1.4 3.2 3.2v15.4c0 1.8-1.4 3.2-3.2 3.2H8.4c-1.8 0-3.2-1.4-3.2-3.2V19.8c0-1.8 1.4-3.2 3.2-3.2z",
     "extra": "M24 22.4c4.3 0 7.8 3.5 7.8 7.8s-3.5 7.8-7.8 7.8-7.8-3.5-7.8-7.8 3.5-7.8 7.8-7.8z"},
    {"id": "wifi", "name": "网络", "burst": 6,
     "main": "M9.6 21.6c7.9-7.6 20.9-7.6 28.8 0l-3.4 3.6c-6-5.7-15.9-5.7-21.9 0z",
     "extra": "M15.2 27.6c4.9-4.6 12.7-4.6 17.6 0l-3.4 3.6c-2.9-2.7-7.9-2.7-10.8 0zM20.6 33.4c1.9-1.8 4.9-1.8 6.8 0L24 37.6z"},
    {"id": "calendar", "name": "日程", "burst": 9,
     "main": "M11.6 11.6h24.8c1.8 0 3.2 1.4 3.2 3.2v24.4c0 1.8-1.4 3.2-3.2 3.2H11.6c-1.8 0-3.2-1.4-3.2-3.2V14.8c0-1.8 1.4-3.2 3.2-3.2z",
     "extra": "M16 7.6v7M32 7.6v7M8.4 20.4h31.2M18.2 29.2l4 4 7.6-7.8"},
    {"id": "heart", "name": "收藏", "burst": 12,
     "main": "M24 40.4c-.6 0-1.2-.2-1.7-.6C15.6 34.4 7 27 7 18.6 7 13.4 11 9.4 16.2 9.4c3.1 0 6 1.5 7.8 3.9 1.8-2.4 4.7-3.9 7.8-3.9C37 9.4 41 13.4 41 18.6c0 8.4-8.6 15.8-15.3 21.2-.5.4-1.1.6-1.7.6z",
     "extra": ""},
    {"id": "trash", "name": "清理", "burst": 7,
     "main": "M13.6 15.6h20.8l-1.6 23.2c-.1 1.3-1.2 2.3-2.5 2.3H17.7c-1.3 0-2.4-1-2.5-2.3z",
     "extra": "M10 15.6h28M19 15.6v-4.4c0-1.2 1-2.2 2.2-2.2h5.6c1.2 0 2.2 1 2.2 2.2v4.4M20.8 22v13.4M27.2 22v13.4"},
    {"id": "cloud", "name": "云同步", "burst": 8,
     "main": "M17 34.4c-4.4 0-8-3.6-8-8 0-4 2.9-7.3 6.8-7.9 1.6-4.5 5.9-7.5 10.8-7.5 6.4 0 11.4 4.7 11.8 10.8 2.5 1.1 4.2 3.6 4.2 6.4 0 3.6-3 6.2-6.6 6.2z",
     "extra": "M24 30.6V21.4M20.8 24.6L24 21.4l3.2 3.2"},
    {"id": "timer", "name": "定时", "burst": 10,
     "main": "M24 11.6c7.7 0 14 6.3 14 14s-6.3 14-14 14-14-6.3-14-14 6.3-14 14-14z",
     "extra": "M19 7h10M24 7v4.8M24 18.4v7.2l5.6 3.4"},
]

DURATIONS = {"press_ms": 520, "hover_ms": 360, "toggle_ms": 640, "burst_ms": 420}

FORMULAS = {
    "spring_amp": 0.18, "spring_decay": 6.0, "spring_cycles": 3,
    "ripple_max": 46.0, "lift_px": -4.0, "pop_amp": 0.10,
    "burst_radius": 34.0, "burst_dot": 3.0, "burst_angle0": 0.14,
    "burst_inner": 0.55, "burst_outer": 0.45,
    "burst_from": 0.2, "burst_span": 0.6,
    "speed_levels": [0.5, 1, 2],
}

GRID = {"cols": 4, "rows": 3, "card_w": 258, "card_h": 168, "gap": 14,
        "origin_x": 63, "origin_y": 104, "stage_w": 1200, "stage_h": 750}

F = FORMULAS


def ease_out_quad(u): return 1 - (1 - u) ** 2
def ease_out_cubic(u): return 1 - (1 - u) ** 3
def ease_in_out_cubic(u): return 4 * u ** 3 if u < 0.5 else 1 - ((-2 * u + 2) ** 3) / 2
def spring_scale(u): return 1 - F["spring_amp"] * math.exp(-F["spring_decay"] * u) * math.sin(2 * math.pi * F["spring_cycles"] * u)
def ripple_r(u): return F["ripple_max"] * ease_out_quad(u)
def appear_at(i, n): return F["burst_from"] + F["burst_span"] * (i / n)
def burst_count(n, u): return sum(1 for i in range(n) if u >= appear_at(i, n))


def seeds_for(idx, n):
    """种子：((图标序号*37 + i*17) mod 101)/100，写死进 scene.json，供 verifier 独立复核。"""
    return [((idx * 37 + i * 17) % 101) / 100.0 for i in range(n)]


def jf(x, nd):
    """与浏览器 Number.toFixed 对齐（二进制精确值上的四舍五入，避免 .xxx5 与 Python round 打架）。"""
    q = Decimal(1).scaleb(-nd)
    return float(Decimal(x).quantize(q, rounding=ROUND_HALF_UP))


def expect(kind, u, n):
    e = {}
    if kind == "press":
        e["glyph_scale"] = jf(spring_scale(u), 4)
        e["ripple_r"] = jf(ripple_r(u), 2)
        e["ripple_op"] = jf(1 - u, 4)
    elif kind == "hover":
        e["draw"] = jf(ease_out_cubic(u), 4)
        e["lift"] = jf(F["lift_px"] * ease_out_cubic(u), 2)
    elif kind == "toggle":
        e["blend"] = jf(ease_in_out_cubic(u), 4)
        e["glyph_scale"] = jf(1 + F["pop_amp"] * math.sin(math.pi * u), 4)
        e["burst_n"] = burst_count(n, u)
    return e


def build_scene():
    icons = []
    for idx, ic in enumerate(ICONS):
        icons.append({
            "id": ic["id"], "name": ic["name"], "accent": PALETTE["accents"][ic["id"]],
            "burst": ic["burst"], "seeds": seeds_for(idx, ic["burst"]),
            "main": ic["main"], "extra": ic["extra"],
        })
    n0 = ICONS[0]["burst"]
    samples = []
    for kind, us in (("press", [0.0, 0.125, 0.25, 0.5, 0.75, 1.0]),
                     ("hover", [0.0, 0.25, 0.5, 1.0]),
                     ("toggle", [0.0, 0.25, 0.5, 0.75, 1.0])):
        for u in us:
            samples.append({"icon": "bell", "kind": kind, "u": u, "expect": expect(kind, u, n0)})
    return {
        "task_id": TASK_ID, "title": TITLE, "subtitle": SUBTITLE,
        "stage": {"w": GRID["stage_w"], "h": GRID["stage_h"]},
        "grid": {k: GRID[k] for k in ("cols", "rows", "card_w", "card_h", "gap", "origin_x", "origin_y")},
        "durations": DURATIONS, "formulas": FORMULAS, "palette": PALETTE,
        "icons": icons, "samples": samples,
        "contract": {
            "api": "window.IconLab",
            "methods": ["catalog", "hover", "leave", "press", "toggle", "sample", "freeze",
                        "getState", "setSpeed", "setReducedMotion", "durations", "reset"],
            "testids": ["hud-count", "hud-focus", "hud-live", "speed-05", "speed-1",
                        "speed-2", "btn-motion", "btn-reset"],
            "data_attrs": ["data-icon-state", "data-glyph-scale", "data-draw", "data-blend",
                           "data-lift", "data-ripple-r", "data-ripple-op", "data-burst-n"],
        },
    }


DATA_JS = """/* 由 02_inputs/tools/gen_inputs.py 生成，勿手改。真源：02_inputs/scene.json */
window.__SCENE = %s;
"""


def write_data_js(scene):
    body = json.dumps(scene, ensure_ascii=False, indent=1)
    js = DATA_JS % body
    targets = []
    for root, dirs, files in os.walk(PKG):
        if "index.html" in files and os.path.basename(root) != "02_inputs":
            src = os.path.join(root, "src")
            if os.path.isdir(src):
                targets.append(os.path.join(src, "data.js"))
    for t in sorted(targets):
        with open(t, "w", encoding="utf-8") as f:
            f.write(js)
    return sorted(t.replace(PKG + "/", "") for t in targets)


def main():
    scene = build_scene()
    with open(os.path.join(INPUTS, "scene.json"), "w", encoding="utf-8") as f:
        json.dump(scene, f, ensure_ascii=False, indent=1)
    with open(os.path.join(INPUTS, "palette.json"), "w", encoding="utf-8") as f:
        json.dump(PALETTE, f, ensure_ascii=False, indent=1)
    written = write_data_js(scene)
    print("scene.json icons=%d samples=%d" % (len(scene["icons"]), len(scene["samples"])))
    print("data.js -> " + ", ".join(written))
    if "--frames" in sys.argv:
        shot_frames(scene)


def shot_frames(scene):
    from playwright.sync_api import sync_playwright
    outdir = os.path.join(INPUTS, "参考图")
    os.makedirs(outdir, exist_ok=True)
    ref = "file://" + os.path.join(PKG, "03_reference", "index.html")
    frames = [
        ("01_idle.png", "idle", None, None, 1),
        ("02_hover.png", "hover", "bell", 0.5, 1),
        ("03_press.png", "press", "bell", 0.25, 1),
        ("04_lit.png", "toggle", "bell", 0.75, 1),
    ]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 750}, device_scale_factor=1)
        pg.goto(ref)
        pg.wait_for_function("window.IconLab && window.IconLab.ready === true")
        for name, kind, ic, u, _ in frames:
            pg.evaluate("IconLab.reset()")
            if kind == "hover":
                pg.evaluate("([i,u]) => IconLab.freeze(i,'hover',u)", [ic, u])
            elif kind == "press":
                pg.evaluate("([i,u]) => IconLab.freeze(i,'press',u)", [ic, u])
            elif kind == "toggle":
                pg.evaluate("([i,u]) => { IconLab.toggle(i); IconLab.freeze(i,'toggle',u); }", [ic, u])
            pg.wait_for_timeout(120)
            pg.screenshot(path=os.path.join(outdir, name))
            print("frame", name, os.path.getsize(os.path.join(outdir, name)))
        b.close()


if __name__ == "__main__":
    main()
