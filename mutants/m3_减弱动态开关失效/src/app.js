/* 11713 参考实现 · 图标微交互实验室（栖光智居 · 快捷控制图标）
 * 全部度量都可定格复算：window.IconLab.sample(id, kind, u) 与 freeze(id, kind, u)
 * 用的是同一套闭式公式（真源：02_inputs/scene.json › formulas）。
 */
(function () {
  'use strict';

  var S = window.__SCENE;
  var F = S.formulas, T = S.durations, ICONS = S.icons, G = S.grid;
  var SVGNS = 'http://www.w3.org/2000/svg';

  function clamp(x, a, b) { return x < a ? a : (x > b ? b : x); }
  function r4(x) { return Number(x.toFixed(4)); }
  function r2(x) { return Number(x.toFixed(2)); }
  function f4(x) { return r4(x).toFixed(4); }
  function f2(x) { return r2(x).toFixed(2); }

  /* ---------- 公式（唯一真源：scene.json › formulas） ---------- */
  function easeOutQuad(u) { return 1 - (1 - u) * (1 - u); }
  function easeOutCubic(u) { return 1 - Math.pow(1 - u, 3); }
  function easeInOutCubic(u) {
    return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
  }
  function springScale(u) {
    return 1 - F.spring_amp * Math.exp(-F.spring_decay * u) * Math.sin(2 * Math.PI * F.spring_cycles * u);
  }
  function rippleRadius(u) { return F.ripple_max * easeOutQuad(u); }
  function drawProgress(u) { return easeOutCubic(u); }
  function blendProgress(u) { return easeInOutCubic(u); }
  function appearAt(i, n) { return F.burst_from + F.burst_span * (i / n); }
  function burstCount(n, u) {
    var c = 0;
    for (var i = 0; i < n; i++) { if (u >= appearAt(i, n)) { c++; } }
    return c;
  }
  function burstPoint(i, n, seed, u) {
    var ang = 2 * Math.PI * (i / n) + F.burst_angle0;
    var rad = F.burst_radius * easeOutQuad(u) * (F.burst_inner + F.burst_outer * seed);
    return {
      x: 24 + rad * Math.cos(ang),
      y: 24 + rad * Math.sin(ang),
      r: F.burst_dot * (1 - 0.5 * u)
    };
  }

  /* ---------- 状态 ---------- */
  var entries = [];
  var ST = { focus: 0, hover: null, reduced: false, speed: 1, frozen: null };
  var raf = null;

  var gridEl = document.getElementById('grid');
  var hudCount = document.querySelector('[data-testid="hud-count"]');
  var hudFocus = document.querySelector('[data-testid="hud-focus"]');
  var hudLive = document.querySelector('[data-testid="hud-live"]');

  /* ---------- 建卡 ---------- */
  function build() {
    ICONS.forEach(function (ic, idx) {
      var card = document.createElement('article');
      card.className = 'card';
      card.setAttribute('data-testid', 'icon-' + ic.id);
      card.setAttribute('data-icon-id', ic.id);
      card.setAttribute('data-icon-state', 'idle');
      card.setAttribute('role', 'button');
      card.setAttribute('tabindex', idx === 0 ? '0' : '-1');
      card.setAttribute('aria-pressed', 'false');
      card.setAttribute('aria-label', ic.name);
      card.style.setProperty('--accent', ic.accent);
      card.innerHTML =
        '<svg class="glyph" viewBox="0 0 48 48" aria-hidden="true" focusable="false">' +
          '<circle class="halo" cx="24" cy="24" r="21"></circle>' +
          '<g class="body">' +
            '<path class="ink main" d="' + ic.main + '"></path>' +
            '<path class="fill main" d="' + ic.main + '"></path>' +
            (ic.extra
              ? '<path class="ink extra" d="' + ic.extra + '"></path>' +
                '<path class="fill extra" d="' + ic.extra + '"></path>'
              : '') +
          '</g>' +
          '<circle class="ripple" cx="24" cy="24" r="0"></circle>' +
          '<g class="burst"></g>' +
        '</svg>' +
        '<span class="name">' + ic.name + '</span>';
      gridEl.appendChild(card);

      var entry = {
        idx: idx, id: ic.id, name: ic.name, accent: ic.accent,
        burst: ic.burst, seeds: ic.seeds,
        card: card, on: false, blend: 0, anim: null,
        body: card.querySelector('.body'),
        svg: card.querySelector('.glyph'),
        ripple: card.querySelector('.ripple'),
        burstG: card.querySelector('.burst'),
        inkPaths: Array.prototype.slice.call(card.querySelectorAll('.ink')),
        fillPaths: Array.prototype.slice.call(card.querySelectorAll('.fill'))
      };
      entry.inkPaths.forEach(function (p) {
        var L = p.getTotalLength();
        p.setAttribute('data-len', String(L));
        p.style.strokeDasharray = String(L);
        p.style.strokeDashoffset = '0';
      });
      entries.push(entry);

      card.addEventListener('mouseenter', function () { api.hover(ic.id); });
      card.addEventListener('mouseleave', function () { api.leave(ic.id); });
      card.addEventListener('mousedown', function () { api.press(ic.id); });
      card.addEventListener('click', function () { api.toggle(ic.id); });
      card.addEventListener('focus', function () { setFocus(idx, false); });
    });
    if (!ST.reduced) { entries.forEach(buildDecor); } else { entries.forEach(stripDecor); }
    entries.forEach(function (e) { paint(e, 'idle', computePose(e, 'idle', 1), 1); });
    setFocus(0, true);
    updateHud();
  }

  function buildDecor(e) {
    if (!e.ripple) {
      var r = document.createElementNS(SVGNS, 'circle');
      r.setAttribute('class', 'ripple');
      r.setAttribute('cx', '24');
      r.setAttribute('cy', '24');
      r.setAttribute('r', '0');
      e.svg.appendChild(r);
      e.ripple = r;
    }
    e.burstG.innerHTML = '';
    for (var i = 0; i < e.burst; i++) {
      var c = document.createElementNS(SVGNS, 'circle');
      c.setAttribute('class', 'dot');
      c.setAttribute('data-i', String(i));
      c.setAttribute('cx', '24');
      c.setAttribute('cy', '24');
      c.setAttribute('r', '0');
      c.setAttribute('opacity', '0');
      e.burstG.appendChild(c);
    }
  }

  function stripDecor(e) {
    if (e.ripple) { e.ripple.parentNode.removeChild(e.ripple); e.ripple = null; }
    e.burstG.innerHTML = '';
  }

  /* ---------- 姿态（纯函数） ---------- */
  function computePose(e, kind, u) {
    var p = {
      scale: 1, draw: 1, lift: 0, blend: e.on ? 1 : 0,
      ripple_r: 0, ripple_op: 0, burst_n: 0
    };
    if (kind === 'hover') {
      p.draw = drawProgress(u);
      p.lift = F.lift_px * p.draw;
    } else if (kind === 'press') {
      p.scale = springScale(u);
      p.ripple_r = rippleRadius(u);
      p.ripple_op = 1 - u;
    } else if (kind === 'toggle') {
      p.blend = blendProgress(u);
      p.scale = 1 + F.pop_amp * Math.sin(Math.PI * u);
      p.burst_n = burstCount(e.burst, u);
    } else if (kind === 'untoggle') {
      p.blend = blendProgress(u);
    }
    if (ST.reduced) { p.ripple_r = 0; p.ripple_op = 0; p.burst_n = 0; }
    return p;
  }

  function paint(e, kind, pose, u) {
    var d = e.card.dataset;
    d.iconState = kind;
    d.glyphScale = f4(pose.scale);
    d.draw = f4(pose.draw);
    d.blend = f4(pose.blend);
    d.lift = f2(pose.lift);
    d.rippleR = f2(pose.ripple_r);
    d.rippleOp = f4(pose.ripple_op);
    d.burstN = String(pose.burst_n);
    e.blend = pose.blend;

    e.body.setAttribute('transform',
      'translate(24 24) scale(' + pose.scale + ') translate(-24 -24)');
    e.svg.style.transform = 'translateY(' + pose.lift + 'px)';

    var off = 1 - pose.draw;
    e.inkPaths.forEach(function (p) {
      p.style.strokeDashoffset = String(Number(p.getAttribute('data-len')) * off);
    });
    e.fillPaths.forEach(function (p) { p.style.opacity = String(pose.blend); });

    if (e.ripple) {
      e.ripple.setAttribute('r', String(pose.ripple_r));
      e.ripple.style.opacity = String(pose.ripple_op);
    }
    if (e.burstG) {
      var kids = e.burstG.children;
      for (var i = 0; i < kids.length; i++) {
        var vis = (kind === 'toggle') && (u >= appearAt(i, e.burst));
        if (vis) {
          var pt = burstPoint(i, e.burst, e.seeds[i], u);
          kids[i].setAttribute('cx', f2(pt.x));
          kids[i].setAttribute('cy', f2(pt.y));
          kids[i].setAttribute('r', f2(pt.r));
          kids[i].setAttribute('opacity', f4(1 - u));
        } else {
          kids[i].setAttribute('r', '0');
          kids[i].setAttribute('opacity', '0');
        }
      }
    }
  }

  function settle(e) {
    e.anim = null;
    var kind = e.on ? 'on' : (ST.hover === e.id ? 'hover' : 'idle');
    var u = kind === 'hover' ? 1 : 1;
    paint(e, kind, computePose(e, kind, u), u);
  }

  /* ---------- 动画（rAF，倍速折算） ---------- */
  function startAnim(e, kind, from, to, dur, done) {
    if (ST.reduced) { var u = to; var pp = computePose(e, kind, u); paint(e, kind, pp, u); if (done) { done(); } return; }
    e.anim = { kind: kind, t0: (window.performance || Date).now(), from: from, to: to, dur: Math.max(1, dur), done: done };
    if (!raf) { raf = requestAnimationFrame(step); }
  }

  function step(now) {
    var pending = 0;
    entries.forEach(function (e) {
      var a = e.anim;
      if (!a) { return; }
      var k = clamp((now - a.t0) / a.dur, 0, 1);
      var u = a.from + (a.to - a.from) * k;
      paint(e, a.kind, computePose(e, a.kind, u), u);
      if (k >= 1) {
        var fn = a.done;
        e.anim = null;
        if (fn) { fn(); }
      } else { pending++; }
    });
    raf = pending ? requestAnimationFrame(step) : null;
  }

  function dur(ms) { return ms / ST.speed; }

  function find(id) {
    for (var i = 0; i < entries.length; i++) { if (entries[i].id === id) { return entries[i]; } }
    return null;
  }

  /* ---------- HUD / 焦点 ---------- */
  function onIds() {
    return entries.filter(function (e) { return e.on; }).map(function (e) { return e.id; });
  }

  function updateHud() {
    var list = onIds();
    hudCount.textContent = '已点亮 ' + list.length + ' / ' + entries.length;
    hudFocus.textContent = '聚焦：' + (entries[ST.focus] ? entries[ST.focus].name : '—');
    document.querySelector('[data-testid="speed-05"]').setAttribute('aria-pressed', String(ST.speed === 0.5));
    document.querySelector('[data-testid="speed-1"]').setAttribute('aria-pressed', String(ST.speed === 1));
    document.querySelector('[data-testid="speed-2"]').setAttribute('aria-pressed', String(ST.speed === 2));
    document.querySelector('[data-testid="btn-motion"]').setAttribute('aria-pressed', String(ST.reduced));
  }

  function announce(text) { if (hudLive) { hudLive.textContent = text; } }

  function setFocus(idx, moveDomFocus) {
    var i = clamp(idx, 0, entries.length - 1);
    entries.forEach(function (e, k) { e.card.setAttribute('tabindex', k === i ? '0' : '-1'); });
    ST.focus = i;
    if (moveDomFocus) { entries[i].card.focus(); }
    updateHud();
  }

  /* ---------- 公开 API ---------- */
  var api = {
    ready: false,
    version: '1.0',

    catalog: function () {
      return ICONS.map(function (c) {
        return { id: c.id, name: c.name, accent: c.accent, burst: c.burst };
      });
    },

    hover: function (id) {
      var e = find(id);
      if (!e) { return null; }
      ST.hover = id;
      e.card.dataset.iconState = 'hover';
      startAnim(e, 'hover', 0, 1, dur(T.hover_ms), function () { settle(e); });
      return true;
    },

    leave: function (id) {
      var e = find(id);
      if (!e) { return null; }
      if (ST.hover === id) { ST.hover = null; }
      e.anim = null;
      settle(e);
      return true;
    },

    press: function (id) {
      var e = find(id);
      if (!e) { return null; }
      e.card.dataset.iconState = 'press';
      startAnim(e, 'press', 0, 1, dur(T.press_ms), function () { settle(e); });
      return true;
    },

    toggle: function (id) {
      var e = find(id);
      if (!e) { return null; }
      e.on = !e.on;
      e.card.setAttribute('aria-pressed', String(e.on));
      ST.frozen = null;
      announce((e.on ? '已点亮 ' : '已熄灭 ') + e.name + '，共 ' + onIds().length + ' 项');
      updateHud();
      var from = e.blend;
      var to = e.on ? 1 : 0;
      var kind = e.on ? 'toggle' : 'untoggle';
      startAnim(e, kind, from, to, dur(T.toggle_ms), function () { settle(e); });
      return e.on;
    },

    sample: function (id, kind, u) {
      var e = find(id);
      if (!e) { return null; }
      var uu = clamp(Number(u), 0, 1);
      var p = computePose(e, kind, uu);
      return {
        id: id, kind: kind, u: uu,
        scale: r4(p.scale), draw: r4(p.draw), lift: r2(p.lift),
        blend: r4(p.blend), ripple_r: r2(p.ripple_r), ripple_op: r4(p.ripple_op),
        burst_n: p.burst_n
      };
    },

    freeze: function (id, kind, u) {
      var e = find(id);
      if (!e) { return null; }
      var uu = clamp(Number(u), 0, 1);
      e.anim = null;
      var p = computePose(e, kind, uu);
      paint(e, kind, p, uu);
      ST.frozen = { id: id, kind: kind, u: uu };
      return {
        id: id, kind: kind, u: uu,
        scale: r4(p.scale), draw: r4(p.draw), lift: r2(p.lift),
        blend: r4(p.blend), ripple_r: r2(p.ripple_r), ripple_op: r4(p.ripple_op),
        burst_n: p.burst_n
      };
    },

    getState: function () {
      return {
        total: entries.length,
        onCount: onIds().length,
        on: onIds(),
        focus: ST.focus,
        hover: ST.hover,
        motion: ST.reduced ? 'reduced' : 'full',
        reduced: ST.reduced,
        speed: ST.speed,
        frozen: ST.frozen,
        active: ST.hover
      };
    },

    setSpeed: function (x) {
      var v = Number(x);
      if (F.speed_levels.indexOf(v) === -1) { return false; }
      ST.speed = v;
      updateHud();
      return true;
    },

    setReducedMotion: function (b) {
      ST.reduced = false;
      entries.forEach(function (e) {
        e.anim = null;
        if (ST.reduced) { stripDecor(e); paint(e, e.on ? 'on' : 'idle', computePose(e, 'idle', 1), 1); }
        else { buildDecor(e); paint(e, e.on ? 'on' : 'idle', computePose(e, 'idle', 1), 1); }
      });
      updateHud();
      return ST.reduced;
    },

    durations: function () {
      return {
        press: r2(T.press_ms / ST.speed),
        hover: r2(T.hover_ms / ST.speed),
        toggle: r2(T.toggle_ms / ST.speed),
        burst: r2(T.burst_ms / ST.speed)
      };
    },

    reset: function () {
      ST.hover = null;
      ST.frozen = null;
      ST.speed = 1;
      entries.forEach(function (e) {
        e.anim = null;
        e.on = false;
        e.card.setAttribute('aria-pressed', 'false');
        paint(e, 'idle', computePose(e, 'idle', 1), 1);
      });
      announce('');
      setFocus(0, false);
      updateHud();
      return true;
    }
  };
  window.IconLab = api;

  /* ---------- 键盘 ---------- */
  document.addEventListener('keydown', function (ev) {
    var k = ev.key;
    if (k === '1' || k === '2' || k === '3') {
      api.setSpeed([0.5, 1, 2][Number(k) - 1]);
      ev.preventDefault();
      return;
    }
    if (k === 'r' || k === 'R') { api.reset(); ev.preventDefault(); return; }
    if (k === 'm' || k === 'M') { api.setReducedMotion(!ST.reduced); ev.preventDefault(); return; }
    var n = entries.length, cols = G.cols, i = ST.focus, next = i;
    if (k === 'ArrowRight') { next = (i % cols === cols - 1) ? i : i + 1; }
    else if (k === 'ArrowLeft') { next = (i % cols === 0) ? i : i - 1; }
    else if (k === 'ArrowDown') { next = (i + cols < n) ? i + cols : i; }
    else if (k === 'ArrowUp') { next = (i - cols >= 0) ? i - cols : i; }
    else if (k === 'Enter' || k === ' ' || k === 'Spacebar') {
      api.toggle(entries[i].id);
      ev.preventDefault();
      return;
    } else { return; }
    ev.preventDefault();
    var prev = entries[i];
    if (next !== i) { prev.card.setAttribute('tabindex', '-1'); }
    setFocus(next, true);
  });

  /* ---------- HUD 按钮 ---------- */
  document.querySelector('[data-testid="speed-05"]').addEventListener('click', function () { api.setSpeed(0.5); });
  document.querySelector('[data-testid="speed-1"]').addEventListener('click', function () { api.setSpeed(1); });
  document.querySelector('[data-testid="speed-2"]').addEventListener('click', function () { api.setSpeed(2); });
  document.querySelector('[data-testid="btn-motion"]').addEventListener('click', function () {
    api.setReducedMotion(!ST.reduced);
  });
  document.querySelector('[data-testid="btn-reset"]').addEventListener('click', function () { api.reset(); });

  /* ---------- 启动 ---------- */
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  if (mq && mq.matches) { ST.reduced = true; }
  build();
  window.IconLab.ready = true;
})();
