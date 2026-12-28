/* 由 02_inputs/tools/gen_inputs.py 生成，勿手改。真源：02_inputs/scene.json */
window.__SCENE = {
 "task_id": 11713,
 "title": "图标微交互实验室",
 "subtitle": "栖光智居 · 快捷控制图标 12 枚 · 悬停描线 / 按下回弹 / 点亮爆发",
 "stage": {
  "w": 1200,
  "h": 750
 },
 "grid": {
  "cols": 4,
  "rows": 3,
  "card_w": 258,
  "card_h": 168,
  "gap": 14,
  "origin_x": 63,
  "origin_y": 104
 },
 "durations": {
  "press_ms": 520,
  "hover_ms": 360,
  "toggle_ms": 640,
  "burst_ms": 420
 },
 "formulas": {
  "spring_amp": 0.18,
  "spring_decay": 6.0,
  "spring_cycles": 3,
  "ripple_max": 46.0,
  "lift_px": -4.0,
  "pop_amp": 0.1,
  "burst_radius": 34.0,
  "burst_dot": 3.0,
  "burst_angle0": 0.14,
  "burst_inner": 0.55,
  "burst_outer": 0.45,
  "burst_from": 0.2,
  "burst_span": 0.6,
  "speed_levels": [
   0.5,
   1,
   2
  ]
 },
 "palette": {
  "bg": "#fbf1e2",
  "bg_top": "#fdf6ea",
  "bg_bottom": "#f7e9d5",
  "panel": "#fffbf4",
  "ink": "#43301f",
  "ink_soft": "#8a6a52",
  "line": "#e9d8bf",
  "shadow": "#c9a87c",
  "accents": {
   "bell": "#cf5f3a",
   "bulb": "#e8a33a",
   "lock": "#8a6b4a",
   "thermo": "#d8604a",
   "music": "#b06a8e",
   "camera": "#4d7f96",
   "wifi": "#6f9f68",
   "calendar": "#c98b2e",
   "heart": "#d5536a",
   "trash": "#96705a",
   "cloud": "#5f9aa8",
   "timer": "#d98a3f"
  }
 },
 "icons": [
  {
   "id": "bell",
   "name": "提醒铃",
   "accent": "#cf5f3a",
   "burst": 10,
   "seeds": [
    0.0,
    0.17,
    0.34,
    0.51,
    0.68,
    0.85,
    0.01,
    0.18,
    0.35,
    0.52
   ],
   "main": "M24 7c-6.1 0-11 4.9-11 11v7.2L9.4 30.4h29.2L35 25.2V18c0-6.1-4.9-11-11-11z",
   "extra": "M20.6 34.4c.6 2.4 1.8 3.8 3.4 3.8s2.8-1.4 3.4-3.8"
  },
  {
   "id": "bulb",
   "name": "夜灯",
   "accent": "#e8a33a",
   "burst": 8,
   "seeds": [
    0.37,
    0.54,
    0.71,
    0.88,
    0.04,
    0.21,
    0.38,
    0.55
   ],
   "main": "M24 6c-6.7 0-12 5.3-12 12 0 4.4 2.3 8.1 5.8 10.3v4.4h12.4v-4.4C33.7 26.1 36 22.4 36 18c0-6.7-5.3-12-12-12z",
   "extra": "M19.4 37.6h9.2M20.6 41.2h6.8"
  },
  {
   "id": "lock",
   "name": "门锁",
   "accent": "#8a6b4a",
   "burst": 9,
   "seeds": [
    0.74,
    0.91,
    0.07,
    0.24,
    0.41,
    0.58,
    0.75,
    0.92,
    0.08
   ],
   "main": "M14.6 21h18.8a1.6 1.6 0 0 1 1.6 1.6v17.8a1.6 1.6 0 0 1-1.6 1.6H14.6a1.6 1.6 0 0 1-1.6-1.6V22.6a1.6 1.6 0 0 1 1.6-1.6z",
   "extra": "M17.6 21v-5.6c0-3.5 2.9-6.4 6.4-6.4s6.4 2.9 6.4 6.4V21M24 28.6v5.6"
  },
  {
   "id": "thermo",
   "name": "温控",
   "accent": "#d8604a",
   "burst": 12,
   "seeds": [
    0.1,
    0.27,
    0.44,
    0.61,
    0.78,
    0.95,
    0.11,
    0.28,
    0.45,
    0.62,
    0.79,
    0.96
   ],
   "main": "M27 5.4c-2.2 0-4 1.8-4 4v19.4c-2.3 1.4-3.8 3.9-3.8 6.7 0 4.3 3.5 7.8 7.8 7.8s7.8-3.5 7.8-7.8c0-2.8-1.5-5.3-3.8-6.7V9.4c0-2.2-1.8-4-4-4z",
   "extra": "M27 15.6v17.2"
  },
  {
   "id": "music",
   "name": "音乐",
   "accent": "#b06a8e",
   "burst": 8,
   "seeds": [
    0.47,
    0.64,
    0.81,
    0.98,
    0.14,
    0.31,
    0.48,
    0.65
   ],
   "main": "M17.6 31.2c2.9 0 5.2 2.3 5.2 5.2s-2.3 5.2-5.2 5.2-5.2-2.3-5.2-5.2 2.3-5.2 5.2-5.2z",
   "extra": "M22.8 36.4V11.8l13.2-2.9v24.7M36 33.5c2.4 0 4.3 1.9 4.3 4.3s-1.9 4.3-4.3 4.3-4.3-1.9-4.3-4.3 1.9-4.3 4.3-4.3z"
  },
  {
   "id": "camera",
   "name": "摄像",
   "accent": "#4d7f96",
   "burst": 10,
   "seeds": [
    0.84,
    0.0,
    0.17,
    0.34,
    0.51,
    0.68,
    0.85,
    0.01,
    0.18,
    0.35
   ],
   "main": "M8.4 16.6h5.8l3.4-4.8h12.8l3.4 4.8h5.8c1.8 0 3.2 1.4 3.2 3.2v15.4c0 1.8-1.4 3.2-3.2 3.2H8.4c-1.8 0-3.2-1.4-3.2-3.2V19.8c0-1.8 1.4-3.2 3.2-3.2z",
   "extra": "M24 22.4c4.3 0 7.8 3.5 7.8 7.8s-3.5 7.8-7.8 7.8-7.8-3.5-7.8-7.8 3.5-7.8 7.8-7.8z"
  },
  {
   "id": "wifi",
   "name": "网络",
   "accent": "#6f9f68",
   "burst": 6,
   "seeds": [
    0.2,
    0.37,
    0.54,
    0.71,
    0.88,
    0.04
   ],
   "main": "M9.6 21.6c7.9-7.6 20.9-7.6 28.8 0l-3.4 3.6c-6-5.7-15.9-5.7-21.9 0z",
   "extra": "M15.2 27.6c4.9-4.6 12.7-4.6 17.6 0l-3.4 3.6c-2.9-2.7-7.9-2.7-10.8 0zM20.6 33.4c1.9-1.8 4.9-1.8 6.8 0L24 37.6z"
  },
  {
   "id": "calendar",
   "name": "日程",
   "accent": "#c98b2e",
   "burst": 9,
   "seeds": [
    0.57,
    0.74,
    0.91,
    0.07,
    0.24,
    0.41,
    0.58,
    0.75,
    0.92
   ],
   "main": "M11.6 11.6h24.8c1.8 0 3.2 1.4 3.2 3.2v24.4c0 1.8-1.4 3.2-3.2 3.2H11.6c-1.8 0-3.2-1.4-3.2-3.2V14.8c0-1.8 1.4-3.2 3.2-3.2z",
   "extra": "M16 7.6v7M32 7.6v7M8.4 20.4h31.2M18.2 29.2l4 4 7.6-7.8"
  },
  {
   "id": "heart",
   "name": "收藏",
   "accent": "#d5536a",
   "burst": 12,
   "seeds": [
    0.94,
    0.1,
    0.27,
    0.44,
    0.61,
    0.78,
    0.95,
    0.11,
    0.28,
    0.45,
    0.62,
    0.79
   ],
   "main": "M24 40.4c-.6 0-1.2-.2-1.7-.6C15.6 34.4 7 27 7 18.6 7 13.4 11 9.4 16.2 9.4c3.1 0 6 1.5 7.8 3.9 1.8-2.4 4.7-3.9 7.8-3.9C37 9.4 41 13.4 41 18.6c0 8.4-8.6 15.8-15.3 21.2-.5.4-1.1.6-1.7.6z",
   "extra": ""
  },
  {
   "id": "trash",
   "name": "清理",
   "accent": "#96705a",
   "burst": 7,
   "seeds": [
    0.3,
    0.47,
    0.64,
    0.81,
    0.98,
    0.14,
    0.31
   ],
   "main": "M13.6 15.6h20.8l-1.6 23.2c-.1 1.3-1.2 2.3-2.5 2.3H17.7c-1.3 0-2.4-1-2.5-2.3z",
   "extra": "M10 15.6h28M19 15.6v-4.4c0-1.2 1-2.2 2.2-2.2h5.6c1.2 0 2.2 1 2.2 2.2v4.4M20.8 22v13.4M27.2 22v13.4"
  },
  {
   "id": "cloud",
   "name": "云同步",
   "accent": "#5f9aa8",
   "burst": 8,
   "seeds": [
    0.67,
    0.84,
    0.0,
    0.17,
    0.34,
    0.51,
    0.68,
    0.85
   ],
   "main": "M17 34.4c-4.4 0-8-3.6-8-8 0-4 2.9-7.3 6.8-7.9 1.6-4.5 5.9-7.5 10.8-7.5 6.4 0 11.4 4.7 11.8 10.8 2.5 1.1 4.2 3.6 4.2 6.4 0 3.6-3 6.2-6.6 6.2z",
   "extra": "M24 30.6V21.4M20.8 24.6L24 21.4l3.2 3.2"
  },
  {
   "id": "timer",
   "name": "定时",
   "accent": "#d98a3f",
   "burst": 10,
   "seeds": [
    0.03,
    0.2,
    0.37,
    0.54,
    0.71,
    0.88,
    0.04,
    0.21,
    0.38,
    0.55
   ],
   "main": "M24 11.6c7.7 0 14 6.3 14 14s-6.3 14-14 14-14-6.3-14-14 6.3-14 14-14z",
   "extra": "M19 7h10M24 7v4.8M24 18.4v7.2l5.6 3.4"
  }
 ],
 "samples": [
  {
   "icon": "bell",
   "kind": "press",
   "u": 0.0,
   "expect": {
    "glyph_scale": 1.0,
    "ripple_r": 0.0,
    "ripple_op": 1.0
   }
  },
  {
   "icon": "bell",
   "kind": "press",
   "u": 0.125,
   "expect": {
    "glyph_scale": 0.9399,
    "ripple_r": 10.78,
    "ripple_op": 0.875
   }
  },
  {
   "icon": "bell",
   "kind": "press",
   "u": 0.25,
   "expect": {
    "glyph_scale": 1.0402,
    "ripple_r": 20.13,
    "ripple_op": 0.75
   }
  },
  {
   "icon": "bell",
   "kind": "press",
   "u": 0.5,
   "expect": {
    "glyph_scale": 1.0,
    "ripple_r": 34.5,
    "ripple_op": 0.5
   }
  },
  {
   "icon": "bell",
   "kind": "press",
   "u": 0.75,
   "expect": {
    "glyph_scale": 0.998,
    "ripple_r": 43.13,
    "ripple_op": 0.25
   }
  },
  {
   "icon": "bell",
   "kind": "press",
   "u": 1.0,
   "expect": {
    "glyph_scale": 1.0,
    "ripple_r": 46.0,
    "ripple_op": 0.0
   }
  },
  {
   "icon": "bell",
   "kind": "hover",
   "u": 0.0,
   "expect": {
    "draw": 0.0,
    "lift": -0.0
   }
  },
  {
   "icon": "bell",
   "kind": "hover",
   "u": 0.25,
   "expect": {
    "draw": 0.5781,
    "lift": -2.31
   }
  },
  {
   "icon": "bell",
   "kind": "hover",
   "u": 0.5,
   "expect": {
    "draw": 0.875,
    "lift": -3.5
   }
  },
  {
   "icon": "bell",
   "kind": "hover",
   "u": 1.0,
   "expect": {
    "draw": 1.0,
    "lift": -4.0
   }
  },
  {
   "icon": "bell",
   "kind": "toggle",
   "u": 0.0,
   "expect": {
    "blend": 0.0,
    "glyph_scale": 1.0,
    "burst_n": 0
   }
  },
  {
   "icon": "bell",
   "kind": "toggle",
   "u": 0.25,
   "expect": {
    "blend": 0.0625,
    "glyph_scale": 1.0707,
    "burst_n": 1
   }
  },
  {
   "icon": "bell",
   "kind": "toggle",
   "u": 0.5,
   "expect": {
    "blend": 0.5,
    "glyph_scale": 1.1,
    "burst_n": 6
   }
  },
  {
   "icon": "bell",
   "kind": "toggle",
   "u": 0.75,
   "expect": {
    "blend": 0.9375,
    "glyph_scale": 1.0707,
    "burst_n": 10
   }
  },
  {
   "icon": "bell",
   "kind": "toggle",
   "u": 1.0,
   "expect": {
    "blend": 1.0,
    "glyph_scale": 1.0,
    "burst_n": 10
   }
  }
 ],
 "contract": {
  "api": "window.IconLab",
  "methods": [
   "catalog",
   "hover",
   "leave",
   "press",
   "toggle",
   "sample",
   "freeze",
   "getState",
   "setSpeed",
   "setReducedMotion",
   "durations",
   "reset"
  ],
  "testids": [
   "hud-count",
   "hud-focus",
   "hud-live",
   "speed-05",
   "speed-1",
   "speed-2",
   "btn-motion",
   "btn-reset"
  ],
  "data_attrs": [
   "data-icon-state",
   "data-glyph-scale",
   "data-draw",
   "data-blend",
   "data-lift",
   "data-ripple-r",
   "data-ripple-op",
   "data-burst-n"
  ]
 }
};
