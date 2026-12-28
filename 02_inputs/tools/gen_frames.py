#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11713 参考图生成器：把 03_reference 的四种关键定格导成 4 张 1200×750 参考图。

用法：python3 gen_frames.py [目标目录(默认 ../../03_reference)] [输出目录(默认 ..)]
四张：01_静止_idle / 02_悬停描线 / 03_按下回弹与涟漪 / 04_点亮与爆发
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
REF = os.path.abspath(os.path.join(PKG, "03_reference"))
OUT = os.path.abspath(os.path.join(PKG, "02_inputs"))

from playwright.sync_api import sync_playwright  # noqa: E402


def main():
    target = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else REF
    out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else OUT
    os.makedirs(out, exist_ok=True)
    url = "file://" + os.path.join(target, "index.html")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_context(viewport={"width": 1200, "height": 750}, device_scale_factor=1).new_page()
        pg.goto(url)
        pg.wait_for_timeout(500)
        pg.wait_for_function("!!(window.IconLab && window.IconLab.ready === true)")
        pg.evaluate("()=>IconLab.reset()")
        pg.wait_for_timeout(200)

        pg.screenshot(path=os.path.join(out, "参考图", "01_静止_idle.png"))

        # 悬停描线：提醒铃 + 云同步，画到七成
        pg.evaluate("()=>{IconLab.freeze('bell','hover',0.35);IconLab.freeze('cloud','hover',0.62);}")
        pg.wait_for_timeout(260)
        pg.screenshot(path=os.path.join(out, "参考图", "02_悬停描线.png"))

        # 按下：门锁压扁起涟漪、温控涟漪外扩
        pg.evaluate("()=>{IconLab.reset();IconLab.freeze('lock','press',0.1);"
                    "IconLab.freeze('thermo','press',0.35);}")
        pg.wait_for_timeout(260)
        pg.screenshot(path=os.path.join(out, "参考图", "03_按下回弹与涟漪.png"))

        # 点亮：提醒铃（爆发中段）+ 收藏（已点亮），HUD 计 2 / 12
        pg.evaluate("()=>{IconLab.reset();}")
        pg.evaluate("()=>{IconLab.toggle('bell');IconLab.toggle('heart');}")
        pg.wait_for_timeout(800)
        pg.evaluate("()=>{IconLab.freeze('bell','toggle',0.78);}")
        pg.wait_for_timeout(260)
        pg.screenshot(path=os.path.join(out, "参考图", "04_点亮与爆发.png"))
        b.close()
    for f in sorted(os.listdir(os.path.join(out, "参考图"))):
        print("参考图", f, os.path.getsize(os.path.join(out, "参考图", f)))


if __name__ == "__main__":
    main()
