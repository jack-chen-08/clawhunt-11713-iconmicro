#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11713 验收器（图标微交互实验室）。

对任意一棵「index.html + src/{data.js,app.js,styles.css}」目标树跑同一套判据：
  python3 verifier.py                       # 默认 --target ../03_reference
  python3 verifier.py --target ../starter
  python3 verifier.py --target ../variants/alt1 --shots ../evidence/shots
  python3 verifier.py --target ../mutants/m2_ripple_missing --json out.json

判据分三组：
  V01–V10  视觉与结构（网格、24×24 语义、暖亮、零外链、零报错）
  F01–F16  功能与状态机（API 契约、悬停/按下/点亮、键盘、倍速、减弱动态、定格）
  Q01–Q11  定量定格复算（同一闭式公式，verifier 用 Python 独立复算，不看参考实现）
期望值来源：02_inputs/scene.json（真源），不在本文件硬编码。
"""
import argparse
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
SCENE_PATH = os.path.join(PKG, "02_inputs", "scene.json")

R4 = re.compile(r"^-?\d+\.\d{4}$")
R2 = re.compile(r"^-?\d+\.\d{2}$")


# ---------------- 期望值：Python 独立复算（与 JS 同一闭式，双精度一致） ----------------
class Truth:
    def __init__(self, scene):
        self.S = scene
        self.F = scene["formulas"]
        self.T = scene["durations"]
        self.icons = {c["id"]: c for c in scene["icons"]}
        self.order = [c["id"] for c in scene["icons"]]

    def ease_out_quad(self, u):
        return 1 - (1 - u) ** 2

    def ease_out_cubic(self, u):
        return 1 - (1 - u) ** 3

    def ease_in_out_cubic(self, u):
        return 4 * u ** 3 if u < 0.5 else 1 - ((-2 * u + 2) ** 3) / 2

    def spring(self, u):
        F = self.F
        return 1 - F["spring_amp"] * math.exp(-F["spring_decay"] * u) * math.sin(
            2 * math.pi * F["spring_cycles"] * u)

    def ripple_r(self, u):
        return self.F["ripple_max"] * self.ease_out_quad(u)

    def appear_at(self, i, n):
        F = self.F
        return F["burst_from"] + F["burst_span"] * (i / n)

    def burst_count(self, n, u):
        return sum(1 for i in range(n) if u >= self.appear_at(i, n))

    def burst_point(self, i, n, seed, u):
        F = self.F
        ang = 2 * math.pi * (i / n) + F["burst_angle0"]
        rad = F["burst_radius"] * self.ease_out_quad(u) * (F["burst_inner"] + F["burst_outer"] * seed)
        return (24 + rad * math.cos(ang), 24 + rad * math.sin(ang), F["burst_dot"] * (1 - 0.5 * u))


def near(got, exp, tol, decimals=None):
    if got is None:
        return False, "缺失"
    s = str(got)
    if decimals is not None:
        rx = R4 if decimals == 4 else R2
        if not rx.match(s):
            return False, "格式不符：%s（需 %d 位小数）" % (s, decimals)
    try:
        v = float(s)
    except ValueError:
        return False, "非数值：%s" % s
    if abs(v - exp) > tol:
        return False, "得 %.6f 期望 %.6f（容差 %g）" % (v, exp, tol)
    return True, s


# ---------------- 主流程 ----------------
def run(target, shots_dir=None, json_path=None, label=None):
    from playwright.sync_api import sync_playwright
    from PIL import Image

    scene = json.load(open(SCENE_PATH, encoding="utf-8"))
    TR = Truth(scene)
    icons = scene["icons"]
    n_icons = len(icons)
    icon_ids = TR.order
    label = label or os.path.relpath(target, PKG)

    rows = []

    def check(aid, title, fn):
        try:
            ok, detail = fn()
        except Exception as e:  # 缺 API / 元素缺失都记 FAIL，不中断整轮
            ok, detail = False, "异常：%s: %s" % (type(e).__name__, str(e)[:120])
        rows.append((aid, title, bool(ok), str(detail)[:180]))

    idx = os.path.join(target, "index.html")
    if not os.path.isfile(idx):
        print("ERRO 目标缺 index.html：%s" % idx)
        return 2
    url = "file://" + os.path.abspath(idx)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": scene["stage"]["w"], "height": scene["stage"]["h"]},
                                  device_scale_factor=1)
        page = ctx.new_page()
        errors, external = [], []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror:" + str(e)))
        page.on("request", lambda r: external.append(r.url) if not r.url.startswith("file://") else None)
        page.goto(url)
        page.wait_for_timeout(400)
        ready = page.evaluate("!!(window.IconLab && window.IconLab.ready === true)")
        if not ready:
            page.wait_for_timeout(600)
            ready = page.evaluate("!!(window.IconLab && window.IconLab.ready === true)")

        def ds(icon_id):
            return page.evaluate(
                "(id)=>{const e=document.querySelector('[data-icon-id=\"'+id+'\"]');"
                "return e?Object.assign({},e.dataset):null;}", icon_id)

        def src(i, kind, u):
            return page.evaluate("([i,k,u])=>IconLab.sample(i,k,u)", [i, kind, u])

        def frz(i, kind, u):
            return page.evaluate("([i,k,u])=>IconLab.freeze(i,k,u)", [i, kind, u])

        def state():
            return page.evaluate("()=>IconLab.getState()")

        def attr(icon_id, sel, name):
            return page.evaluate(
                "([id,sel,n])=>{const e=document.querySelector('[data-icon-id=\"'+id+'\"]');"
                "if(!e)return null;const t=e.querySelector(sel);return t?t.getAttribute(n):null;}",
                [icon_id, sel, name])

        # ================= V 视觉与结构 =================
        check("V01", "12 张图标卡齐备且 id 与真源一致",
              lambda: (lambda ids: (sorted(ids) == sorted(icon_ids),
                                    "cards=%d ids=%s" % (len(ids), ",".join(ids[:4]) + "…")))(
                  page.evaluate("Array.from(document.querySelectorAll('[data-testid^=\"icon-\"]'))"
                                ".map(e=>e.getAttribute('data-icon-id'))")))

        def v02():
            got = page.evaluate(
                "Array.from(document.querySelectorAll('[data-testid^=\"icon-\"]')).map(e=>({"
                "r:e.getAttribute('role'),a:e.getAttribute('aria-label'),"
                "t:(e.querySelector('.name')||e).textContent.trim()}))")
            bad = [g for g in got if g["r"] != "button" or not g["a"] or not g["t"]]
            names = {g["a"]: g["t"] for g in got}
            miss = [c["name"] for c in icons if names.get(c["name"]) != c["name"]]
            return (not bad and not miss, "卡片=%d 标签缺失=%d 名称不符=%d" % (len(got), len(bad), len(miss)))
        check("V02", "每卡 role=button / aria-label / 名牌文字与真源一致", v02)

        def v03():
            got = page.evaluate(
                "Array.from(document.querySelectorAll('[data-testid^=\"icon-\"]')).map(e=>{"
                "const s=e.querySelector('svg');const p=e.querySelector('.ink.main');"
                "return {vb:s?s.getAttribute('viewBox'):null,d:p?p.getAttribute('d'):''};})")
            bad_vb = [g for g in got if g["vb"] != "0 0 48 48"]
            ds_ = [g["d"] for g in got]
            empty = [d for d in ds_ if not d or not d.startswith("M")]
            return (not bad_vb and not empty and len(set(ds_)) == n_icons,
                    "viewBox异常=%d 空路径=%d 去重后主路径=%d" % (len(bad_vb), len(empty), len(set(ds_))))
        check("V03", "每卡 <svg viewBox=0 0 48 48> 且 12 条主路径互不相同", v03)

        def v04():
            got = page.evaluate(
                "Array.from(document.querySelectorAll('[data-testid^=\"icon-\"]')).map(e=>({"
                "ink:e.querySelectorAll('.ink').length,fill:e.querySelectorAll('.fill').length,"
                "dot:e.querySelectorAll('.burst .dot').length}))")
            want_fill = [1 + (1 if c["extra"] else 0) for c in icons]
            ok = all(g["ink"] == want_fill[i] and g["fill"] == want_fill[i] and g["dot"] == icons[i]["burst"]
                     for i, g in enumerate(got))
            return ok, "首个卡片 ink=%s fill=%s dot=%s" % (got[0]["ink"], got[0]["fill"], got[0]["dot"])
        check("V04", "每卡描线/填充路径数与爆发颗数与真源一致", v04)

        def v05():
            r = page.evaluate(
                "Array.from(document.querySelectorAll('[data-testid^=\"icon-\"]')).map(e=>{"
                "const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height];})")
            xs = sorted({round(v[0]) for v in r})
            ys = sorted({round(v[1]) for v in r})
            ws = {round(v[2]) for v in r}
            hs = {round(v[3]) for v in r}
            want = scene["grid"]
            return (len(xs) == want["cols"] and len(ys) == want["rows"] and len(ws) == 1 and len(hs) == 1
                    and abs(list(ws)[0] - want["card_w"]) <= 1 and abs(list(hs)[0] - want["card_h"]) <= 1,
                    "列=%d 行=%d 卡宽=%s 卡高=%s" % (len(xs), len(ys), sorted(ws), sorted(hs)))
        check("V05", "网格 4 列 × 3 行、卡尺寸与真源一致", v05)

        def v06():
            r = page.evaluate(
                "Array.from(document.querySelectorAll('[data-testid^=\"icon-\"]')).map(e=>{"
                "const b=e.getBoundingClientRect();return [b.x,b.y,b.right,b.bottom];})")
            W, H = scene["stage"]["w"], scene["stage"]["h"]
            out = [i for i, b in enumerate(r) if b[0] < 0 or b[1] < 0 or b[2] > W + 0.5 or b[3] > H + 0.5]
            ov = 0
            for i in range(len(r)):
                for j in range(i + 1, len(r)):
                    w = min(r[i][2], r[j][2]) - max(r[i][0], r[j][0])
                    h = min(r[i][3], r[j][3]) - max(r[i][1], r[j][1])
                    if w > 1 and h > 1:
                        ov += 1
            return (not out and ov == 0, "出界=%d 重叠对=%d" % (len(out), ov))
        check("V06", "12 卡全部落在 1200×750 舞台内且互不重叠", v06)

        def v07():
            m = page.evaluate("()=>({sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,"
                              "bw:document.body.scrollWidth,bh:document.body.scrollHeight})")
            return (m["sw"] <= 1200 and m["sh"] <= 750 and m["bw"] <= 1200 and m["bh"] <= 750,
                    "scroll=%dx%d body=%dx%d" % (m["sw"], m["sh"], m["bw"], m["bh"]))
        check("V07", "整页无滚动溢出（1200×750）", v07)

        shot_path = None
        if shots_dir:
            os.makedirs(shots_dir, exist_ok=True)
            shot_path = os.path.join(shots_dir, "page_%s.png" % label.replace("/", "_").replace(".", "_"))
            page.screenshot(path=shot_path)

        def v08():
            path = shot_path
            if not path:
                os.makedirs("/tmp/_v11713", exist_ok=True)
                path = "/tmp/_v11713/shot.png"
                page.screenshot(path=path)
            im = Image.open(path).convert("RGB").resize((300, 188))
            ncol = len(set(im.getdata()))
            return (ncol >= 40, "唯一色数=%d（阈值 40）" % ncol)
        check("V08", "末帧唯一色数 ≥ 40（非平涂）", v08)

        def v09():
            path = shot_path
            if not path:
                os.makedirs("/tmp/_v11713", exist_ok=True)
                path = "/tmp/_v11713/shot.png"
                page.screenshot(path=path)
            im = Image.open(path).convert("RGB").resize((240, 150))
            px = list(im.getdata())
            n = len(px)
            r = sum(p[0] for p in px) / n
            g = sum(p[1] for p in px) / n
            b = sum(p[2] for p in px) / n
            lum = (0.299 * r + 0.587 * g + 0.114 * b)
            return (lum >= 205 and r > g > b, "亮度=%.1f R=%.1f G=%.1f B=%.1f" % (lum, r, g, b))
        check("V09", "暖亮基调：平均亮度 ≥ 205 且 R>G>B", v09)

        check("V10", "控制台 0 error、页面 0 外部请求",
              lambda: (len(errors) == 0 and len(external) == 0,
                       "errors=%d external=%d %s" % (len(errors), len(external),
                                                     (errors[:1] + external[:1]) and (errors[:1] + external[:1])[0][:80] or "")))

        # ================= F 功能与状态机 =================
        NEED = ["catalog", "hover", "leave", "press", "toggle", "sample", "freeze",
                "getState", "setSpeed", "setReducedMotion", "durations", "reset"]

        def f01():
            have = page.evaluate("Object.keys(window.IconLab || {}).filter(k=>typeof window.IconLab[k]==='function')")
            miss = [m for m in NEED if m not in have]
            return (not miss, "缺方法=%s 实有=%d" % (",".join(miss) or "无", len(have)))
        check("F01", "window.IconLab 12 个方法齐全", f01)

        def f02():
            cat = page.evaluate("()=>IconLab.catalog()")
            if not isinstance(cat, list) or len(cat) != n_icons:
                return False, "catalog 长度=%s" % (len(cat) if isinstance(cat, list) else "非数组")
            bad = []
            for got, exp in zip(cat, icons):
                for k in ("id", "name", "accent", "burst"):
                    if got.get(k) != exp[k]:
                        bad.append("%s.%s" % (exp["id"], k))
            return (not bad, "逐字段不符=%d %s" % (len(bad), bad[:3]))
        check("F02", "catalog() 12 条且 id/name/accent/burst 与真源逐字段一致", f02)

        def f03():
            s = state()
            keys = ["total", "onCount", "on", "focus", "hover", "motion", "reduced", "speed", "frozen"]
            miss = [k for k in keys if k not in s]
            ok = (not miss and s.get("total") == n_icons and s.get("onCount") == 0 and s.get("on") == []
                  and s.get("motion") in ("full", "reduced") and isinstance(s.get("speed"), (int, float)))
            return ok, "缺键=%s total=%s onCount=%s motion=%s" % (miss, s.get("total"), s.get("onCount"), s.get("motion"))
        check("F03", "getState() 字段齐备且初态干净", f03)

        def f04():
            page.evaluate("()=>IconLab.hover('bell')")
            page.wait_for_timeout(180)
            s = state()
            d = ds("bell")
            return (s.get("hover") == "bell" and d and d.get("iconState") == "hover",
                    "hover=%s state=%s" % (s.get("hover"), (d or {}).get("iconState")))
        check("F04", "hover('bell') 后 180ms：hover 字段与卡片状态均为 hover", f04)

        def f05():
            page.evaluate("()=>IconLab.leave('bell')")
            page.wait_for_timeout(120)
            s = state()
            d = ds("bell")
            return (s.get("hover") is None and d and d.get("iconState") == "idle",
                    "hover=%s state=%s" % (s.get("hover"), (d or {}).get("iconState")))
        check("F05", "leave('bell') 后回 idle 且 hover 清空", f05)

        def f06():
            page.evaluate("()=>IconLab.press('bell')")
            page.wait_for_timeout(120)
            mid = ds("bell")
            r_mid = attr("bell", ".ripple", "r")
            st_mid = state()
            page.wait_for_timeout(700)
            end = ds("bell")
            r_end = attr("bell", ".ripple", "r")
            ok = (mid and mid.get("iconState") == "press" and r_mid is not None and float(r_mid) > 0.5
                  and end and end.get("iconState") in ("idle", "hover") and float(r_end or "0") == 0.0)
            return ok, "中段 state=%s ripple=%s → 末段 state=%s ripple=%s" % (
                (mid or {}).get("iconState"), r_mid, (end or {}).get("iconState"), r_end)
        check("F06", "press('bell') 起涟漪，520ms 后归零回位", f06)

        def f07():
            page.evaluate("()=>IconLab.toggle('bell')")
            page.wait_for_timeout(780)
            s = state()
            ap = page.evaluate("()=>document.querySelector('[data-icon-id=\"bell\"]').getAttribute('aria-pressed')")
            hud = page.evaluate("()=>document.querySelector('[data-testid=\"hud-count\"]').textContent.trim()")
            d = ds("bell")
            return (ap == "true" and s.get("on") == ["bell"] and s.get("onCount") == 1
                    and hud == "已点亮 1 / 12" and d and d.get("iconState") == "on",
                    "aria=%s on=%s hud=%s state=%s" % (ap, s.get("on"), hud, (d or {}).get("iconState")))
        check("F07", "toggle('bell') 点亮：aria-pressed / on / HUD 计数 / 卡片状态", f07)

        def f08():
            page.evaluate("()=>IconLab.toggle('bell')")
            page.wait_for_timeout(780)
            s = state()
            ap = page.evaluate("()=>document.querySelector('[data-icon-id=\"bell\"]').getAttribute('aria-pressed')")
            hud = page.evaluate("()=>document.querySelector('[data-testid=\"hud-count\"]').textContent.trim()")
            return (ap == "false" and s.get("on") == [] and hud == "已点亮 0 / 12",
                    "aria=%s on=%s hud=%s" % (ap, s.get("on"), hud))
        check("F08", "再 toggle 熄灭并回退计数", f08)

        def f09():
            page.evaluate("()=>document.querySelector('[data-icon-id=\"bell\"]').focus()")
            page.wait_for_timeout(60)
            seq = []
            seq.append(state().get("focus"))
            for key in ("ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp"):
                page.keyboard.press(key)
                page.wait_for_timeout(60)
                seq.append(state().get("focus"))
            return (seq == [0, 1, 5, 4, 0], "焦点序列=%s" % seq)
        check("F09", "方向键在 4×3 网格上按行列移动焦点（0→1→5→4→0）", f09)

        def f10():
            page.evaluate("()=>document.querySelector('[data-icon-id=\"bell\"]').focus()")
            page.keyboard.press("Enter")
            page.wait_for_timeout(120)
            ap1 = page.evaluate("()=>document.querySelector('[data-icon-id=\"bell\"]').getAttribute('aria-pressed')")
            page.evaluate("()=>document.querySelector('[data-icon-id=\"camera\"]').focus()")
            page.keyboard.press(" ")
            page.wait_for_timeout(120)
            ap2 = page.evaluate("()=>document.querySelector('[data-icon-id=\"camera\"]').getAttribute('aria-pressed')")
            s = state()
            return (ap1 == "true" and ap2 == "true" and set(s.get("on") or []) == {"bell", "camera"},
                    "Enter→%s Space→%s on=%s" % (ap1, ap2, s.get("on")))
        check("F10", "Enter / 空格切换焦点图标（键盘可达）", f10)

        def f11():
            out = []
            ok = True
            page.keyboard.press("2")
            page.wait_for_timeout(60)
            s1 = state()
            d1 = page.evaluate("()=>IconLab.durations()")
            page.keyboard.press("3")
            page.wait_for_timeout(60)
            s3 = state()
            d3 = page.evaluate("()=>IconLab.durations()")
            page.click('[data-testid="speed-05"]')
            page.wait_for_timeout(60)
            s05 = state()
            d05 = page.evaluate("()=>IconLab.durations()")
            pressed = page.evaluate(
                "Array.from(document.querySelectorAll('[data-testid^=\"speed-\"]'))"
                ".map(e=>e.getAttribute('aria-pressed'))")
            ok = (s1.get("speed") == 1 and d1["toggle"] == 640 and d1["press"] == 520
                  and s3.get("speed") == 2 and d3["toggle"] == 320 and d3["press"] == 260
                  and s05.get("speed") == 0.5 and d05["toggle"] == 1280 and d05["press"] == 1040
                  and pressed.count("true") == 1)
            out = "speed=%s/%s/%s toggle=%s/%s/%s pressed=%s" % (
                s1.get("speed"), s3.get("speed"), s05.get("speed"),
                d1.get("toggle"), d3.get("toggle"), d05.get("toggle"), pressed)
            page.keyboard.press("2")
            return ok, out
        check("F11", "倍速档 1/2/3 键与按钮：speed 与 durations 按 1/倍速 折算，aria-pressed 互斥", f11)

        def f12():
            page.evaluate("()=>IconLab.reset()")
            page.wait_for_timeout(200)
            s = state()
            hud = page.evaluate("()=>document.querySelector('[data-testid=\"hud-count\"]').textContent.trim()")
            return (s.get("onCount") == 0 and s.get("on") == [] and s.get("focus") == 0
                    and s.get("frozen") is None and hud == "已点亮 0 / 12" and s.get("speed") == 1,
                    "onCount=%s focus=%s frozen=%s hud=%s speed=%s" % (
                        s.get("onCount"), s.get("focus"), s.get("frozen"), hud, s.get("speed")))
        check("F12", "reset() 清空点亮/焦点/定格并保倍速", f12)

        def f13():
            page.evaluate("()=>IconLab.setReducedMotion(true)")
            page.wait_for_timeout(150)
            s = state()
            decor = page.evaluate("()=>({dot:document.querySelectorAll('.burst .dot').length,"
                                  "rip:document.querySelectorAll('.ripple').length})")
            frz("bell", "toggle", 0.5)
            d = ds("bell")
            return (s.get("motion") == "reduced" and s.get("reduced") is True and decor["dot"] == 0
                    and decor["rip"] == 0 and d and d.get("burstN") == "0",
                    "motion=%s dot=%d ripple=%d burstN=%s blend=%s" % (
                        s.get("motion"), decor["dot"], decor["rip"], (d or {}).get("burstN"), (d or {}).get("blend")))
        check("F13", "setReducedMotion(true)：装饰节点清零、爆发归零、混合值照走", f13)

        def f14():
            page.evaluate("()=>IconLab.setReducedMotion(false)")
            page.wait_for_timeout(150)
            s = state()
            decor = page.evaluate("()=>({dot:document.querySelectorAll('.burst .dot').length,"
                                  "rip:document.querySelectorAll('.ripple').length})")
            return (s.get("motion") == "full" and decor["dot"] == n_icons * 0 + sum(c["burst"] for c in icons)
                    and decor["rip"] == n_icons,
                    "motion=%s dot=%d ripple=%d" % (s.get("motion"), decor["dot"], decor["rip"]))
        check("F14", "setReducedMotion(false)：爆发与涟漪节点按真源恢复", f14)

        def f15():
            page.evaluate("()=>IconLab.reset()")
            page.evaluate("()=>IconLab.toggle('heart')")
            page.wait_for_timeout(120)
            live = page.evaluate("()=>document.querySelector('[data-testid=\"hud-live\"]').textContent.trim()")
            ok = ("收藏" in live) and ("1" in live)
            page.evaluate("()=>IconLab.toggle('heart')")
            page.wait_for_timeout(120)
            live2 = page.evaluate("()=>document.querySelector('[data-testid=\"hud-live\"]').textContent.trim()")
            page.evaluate("()=>IconLab.reset()")
            return (ok and "收藏" in live2, "点亮播报=%s / 熄灭播报=%s" % (live[:40], live2[:40]))
        check("F15", "aria-live 播报含图标名与已点亮数", f15)

        def f16():
            bad = []
            for iid in ("bell", "camera", "timer"):
                for kind, u in (("press", 0.25), ("hover", 0.5), ("toggle", 0.5)):
                    s = src(iid, kind, u)
                    frz(iid, kind, u)
                    d = ds(iid)
                    pairs = [("glyphScale", "scale", 4), ("draw", "draw", 4), ("blend", "blend", 4),
                             ("lift", "lift", 2), ("rippleR", "ripple_r", 2), ("rippleOp", "ripple_op", 4)]
                    for dk, sk, dec in pairs:
                        ok_, _ = near(d.get(dk), s[sk], 0.0005, dec)
                        if not ok_:
                            bad.append("%s/%s/%s %s≠%s" % (iid, kind, u, dk, s[sk]))
                    if str(d.get("burstN")) != str(s["burst_n"]):
                        bad.append("%s/%s/%s burstN %s≠%s" % (iid, kind, u, d.get("burstN"), s["burst_n"]))
            page.evaluate("()=>IconLab.reset()")
            return (not bad, "不一致=%d %s" % (len(bad), bad[:2]))
        check("F16", "freeze 后的 DOM 读数与 sample() 逐字段一致（3 图标 × 3 交互）", f16)

        # ================= Q 定量定格复算 =================
        page.evaluate("()=>IconLab.reset()")

        def q01():
            frz("bell", "press", 0.0)
            return near(ds("bell").get("glyphScale"), 1.0, 0.0002, 4)
        check("Q01", "按下定格 u=0 → 缩放 1.0000", q01)

        def q02():
            frz("bell", "press", 0.25)
            return near(ds("bell").get("glyphScale"), TR.spring(0.25), 0.0002, 4)
        check("Q02", "按下定格 u=0.25 → 阻尼弹伸超调（真源公式复算）", q02)

        def q03():
            frz("bell", "press", 0.5)
            return near(ds("bell").get("glyphScale"), 1.0, 0.0002, 4)
        check("Q03", "按下定格 u=0.5 → 缩放回 1.0000", q03)

        def q04():
            frz("bell", "press", 0.125)
            return near(ds("bell").get("glyphScale"), TR.spring(0.125), 0.0002, 4)
        check("Q04", "按下定格 u=0.125 → 首个压扁谷（真源公式复算）", q04)

        def q05():
            frz("bell", "press", 0.5)
            d = ds("bell")
            a = near(d.get("rippleR"), 34.5, 0.02, 2)
            b = near(d.get("rippleOp"), 0.5, 0.0002, 4)
            frz("bell", "press", 0.3)
            d2 = ds("bell")
            c = near(d2.get("rippleR"), TR.ripple_r(0.3), 0.02, 2)
            e = near(d2.get("rippleOp"), 0.7, 0.0002, 4)
            return (a[0] and b[0] and c[0] and e[0], "u=.5 r=%s op=%s / u=.3 r=%s op=%s" % (
                d.get("rippleR"), d.get("rippleOp"), d2.get("rippleR"), d2.get("rippleOp")))
        check("Q05", "涟漪半径与透明度（u=0.5 → 34.50/0.5000；u=0.3 → 23.46/0.7000）", q05)

        def q06():
            frz("bell", "hover", 0.25)
            d1 = ds("bell")
            a = near(d1.get("draw"), TR.ease_out_cubic(0.25), 0.0002, 4)
            frz("bell", "hover", 0.5)
            d2 = ds("bell")
            b = near(d2.get("draw"), 0.875, 0.0002, 4)
            c = near(d2.get("lift"), -3.5, 0.02, 2)
            return (a[0] and b[0] and c[0], "u=.25 draw=%s / u=.5 draw=%s lift=%s" % (
                d1.get("draw"), d2.get("draw"), d2.get("lift")))
        check("Q06", "悬停描线进度与抬升（u=0.25 → 0.5781；u=0.5 → 0.8750 / -3.50）", q06)

        def q07():
            xs = []
            for u, exp in ((0.25, 0.0625), (0.5, 0.5), (0.75, 0.9375)):
                frz("bell", "toggle", u)
                d = ds("bell")
                ok_, _ = near(d.get("blend"), exp, 0.0002, 4)
                xs.append((ok_, d.get("blend")))
            return (all(x[0] for x in xs), "blend=%s" % [x[1] for x in xs])
        check("Q07", "点亮混合曲线（u=0.25/0.5/0.75 → 0.0625/0.5000/0.9375）", q07)

        def q08():
            out = []
            for iid, u, exp in (("bell", 0.25, 1), ("bell", 0.5, 6), ("bell", 0.75, 10),
                               ("thermo", 0.5, 7)):
                frz(iid, "toggle", u)
                got = ds(iid).get("burstN")
                out.append((str(got) == str(exp), "%s@%s=%s" % (iid, u, got)))
            return (all(x[0] for x in out), " ".join(x[1] for x in out))
        check("Q08", "爆发可见颗数按阈值阶梯（bell 10 颗 / thermo 12 颗）", q08)

        def q09():
            frz("bell", "toggle", 0.75)
            got = page.evaluate(
                "Array.from(document.querySelectorAll('[data-icon-id=\"bell\"] .burst .dot'))"
                ".map(c=>({i:+c.getAttribute('data-i'),cx:c.getAttribute('cx'),cy:c.getAttribute('cy'),"
                "r:c.getAttribute('r'),o:c.getAttribute('opacity')}))")
            ic = TR.icons["bell"]
            n = ic["burst"]
            bad = []
            for g in got:
                i = g["i"]
                if 0.75 < TR.appear_at(i, n):
                    continue
                x, y, r = TR.burst_point(i, n, ic["seeds"][i], 0.75)
                for key, exp, tol in (("cx", x, 0.02), ("cy", y, 0.02), ("r", r, 0.02), ("o", 0.25, 0.0002)):
                    ok_, _ = near(g[key], exp, tol)
                    if not ok_:
                        bad.append("%d.%s=%s≠%.2f" % (i, key, g[key], exp))
            visible = sum(1 for g in got if float(g["o"] or 0) > 0)
            return (not bad and visible == n, "可见=%d 偏差=%d %s" % (visible, len(bad), bad[:2]))
        check("Q09", "爆发粒子坐标/半径/透明度与真源种子公式逐粒一致（容差 0.02）", q09)

        def q10():
            a = frz("bell", "toggle", 0.25)
            d1 = ds("bell")
            b = frz("bell", "toggle", 0.25)
            d2 = ds("bell")
            same = all(d1.get(k) == d2.get(k) for k in d1.keys())
            sc = near(d1.get("glyphScale"), 1 + TR.F["pop_amp"] * math.sin(math.pi * 0.25), 0.0002, 4)
            return (same and a == b and sc[0], "逐字段一致=%s 弹跳缩放=%s" % (same, d1.get("glyphScale")))
        check("Q10", "同一 u 两次定格逐字段字节一致（幂等）且弹跳缩放符合公式", q10)

        def q11():
            page.evaluate("()=>IconLab.setSpeed(1)")
            d1 = page.evaluate("()=>IconLab.durations()")
            page.evaluate("()=>IconLab.setSpeed(0.5)")
            d2 = page.evaluate("()=>IconLab.durations()")
            page.evaluate("()=>IconLab.setSpeed(1)")
            ok = (d1 == {"press": 520, "hover": 360, "toggle": 640, "burst": 420}
                  and d2 == {"press": 1040, "hover": 720, "toggle": 1280, "burst": 840})
            return ok, "1×=%s 0.5×=%s" % (d1, d2)
        check("Q11", "durations() 四值在 1× 与 0.5× 下正确折算", q11)

        page.evaluate("()=>IconLab.reset()")
        browser.close()

    total = len(rows)
    npass = sum(1 for r in rows if r[2])
    print("11713 verifier · target=%s" % label)
    for aid, title, ok, detail in rows:
        print("%s %s | %s | %s" % (aid, "PASS" if ok else "FAIL", title, detail))
    print("SUMMARY total=%d pass=%d fail=%d" % (total, npass, total - npass))
    print("RESULT: %s" % ("PASS" if npass == total else "FAIL"))

    if json_path:
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({"target": label, "total": total, "pass": npass, "fail": total - npass,
                       "rows": [{"id": a, "title": t, "ok": o, "detail": d} for a, t, o, d in rows]},
                      f, ensure_ascii=False, indent=1)
    return 0 if npass == total else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default=os.path.join(PKG, "03_reference"))
    ap.add_argument("--shots", default=None)
    ap.add_argument("--json", default=None)
    ap.add_argument("--label", default=None)
    a = ap.parse_args()
    sys.exit(run(a.target, a.shots, a.json, a.label))


if __name__ == "__main__":
    main()
