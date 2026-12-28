/* 11713 变体实现 alt1 · 图标微交互实验室（独立写法，只共用 scene.json 真源与 DOM 契约）
 * 与 03_reference 的差别：一张模板字符串建格、状态放 Map、姿态写成 POSES 表、
 * 动画用 tasks 队列单循环，不使用 reference 的 entries 数组与 computePose 结构。
 */
(function () {
  'use strict';

  const SC = window.__SCENE;
  const F = SC.formulas, T = SC.durations, ICONS = SC.icons, COLS = SC.grid.cols;

  const q4 = (v) => Number(v.toFixed(4)).toFixed(4);
  const q2 = (v) => Number(v.toFixed(2)).toFixed(2);

  const EASE = {
    outQuad: (u) => 1 - Math.pow(1 - u, 2),
    outCubic: (u) => 1 - Math.pow(1 - u, 3),
    inOutCubic: (u) => (u < 0.5 ? 4 * Math.pow(u, 3) : 1 - Math.pow(2 - 2 * u, 3) / 2)
  };

  const dotTotal = (n, u) => {
    let k = 0;
    while (k < n && u >= F.burst_from + F.burst_span * (k / n)) k += 1;
    return k;
  };

  const dotXY = (i, n, seed, u) => {
    const ang = ((i / n) * 360 + (F.burst_angle0 * 180) / Math.PI) % 360;
    const rad = F.burst_radius * EASE.outQuad(u) * (F.burst_inner + F.burst_outer * seed);
    const a = (ang * Math.PI) / 180;
    return { x: 24 + rad * Math.cos(a), y: 24 + rad * Math.sin(a), r: F.burst_dot * (1 - 0.5 * u) };
  };

  const base = (e) => ({ scale: 1, draw: 1, lift: 0, blend: e.on ? 1 : 0, ripple_r: 0, ripple_op: 0, burst_n: 0 });

  const POSES = {
    idle: (e) => base(e),
    on: (e) => base(e),
    hover: (e, u) => {
      const d = EASE.outCubic(u);
      const p = base(e);
      p.draw = d;
      p.lift = F.lift_px * d;
      return p;
    },
    press: (e, u) => {
      const p = base(e);
      p.scale = 1 - F.spring_amp * Math.exp(-F.spring_decay * u) * Math.sin(2 * Math.PI * F.spring_cycles * u);
      p.ripple_r = F.ripple_max * EASE.outQuad(u);
      p.ripple_op = 1 - u;
      return p;
    },
    toggle: (e, u) => {
      const p = base(e);
      p.blend = EASE.inOutCubic(u);
      p.scale = 1 + F.pop_amp * Math.sin(Math.PI * u);
      p.burst_n = dotTotal(e.burst, u);
      return p;
    },
    untoggle: (e, u) => {
      const p = base(e);
      p.blend = EASE.inOutCubic(u);
      return p;
    }
  };

  const ST = { focus: 0, hover: null, reduced: false, speed: 1, frozen: null };
  const M = new Map();      /* id -> 记录 */
  const tasks = [];         /* {id, kind, from, to, t0, dur, end} */
  let rafId = 0;

  /* ---------------- 建格：一张模板字符串 ---------------- */
  function markup() {
    return ICONS.map((ic, i) => [
      '<article class="card" data-testid="icon-', ic.id, '" data-icon-id="', ic.id,
      '" data-icon-state="idle" role="button" tabindex="', i === 0 ? '0' : '-1',
      '" aria-pressed="false" aria-label="', ic.name, '" style="--accent:', ic.accent, '">',
      '<svg class="glyph" viewBox="0 0 48 48" aria-hidden="true">',
      '<circle class="halo" cx="24" cy="24" r="21"></circle>',
      '<g class="body">',
      '<path class="ink main" d="', ic.main, '"></path>',
      '<path class="fill main" d="', ic.main, '"></path>',
      ic.extra ? '<path class="ink extra" d="' + ic.extra + '"></path>' : '',
      ic.extra ? '<path class="fill extra" d="' + ic.extra + '"></path>' : '',
      '</g><circle class="ripple" cx="24" cy="24" r="0"></circle><g class="burst"></g>',
      '</svg><span class="name">', ic.name, '</span></article>'
    ].join('')).join('');
  }

  function deco(e) {
    if (ST.reduced) return;
    if (!e.ripple) {
      const c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      c.setAttribute('class', 'ripple');
      c.setAttribute('cx', '24'); c.setAttribute('cy', '24'); c.setAttribute('r', '0');
      e.card.querySelector('svg').appendChild(c);
      e.ripple = c;
    }
    if (!e.burstG.childNodes.length) {
      for (let i = 0; i < e.burst; i += 1) {
        const d = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        d.setAttribute('class', 'dot');
        d.setAttribute('data-i', String(i));
        d.setAttribute('cx', '24'); d.setAttribute('cy', '24');
        d.setAttribute('r', '0'); d.setAttribute('opacity', '0');
        e.burstG.appendChild(d);
      }
    }
  }

  function undeco(e) {
    if (e.ripple && e.ripple.parentNode) e.ripple.parentNode.removeChild(e.ripple);
    e.ripple = null;
    if (e.burstG) e.burstG.innerHTML = '';
  }

  function paint(e, kind, u) {
    const p = (POSES[kind] || POSES.idle)(e, u);
    if (ST.reduced) { p.ripple_r = 0; p.ripple_op = 0; p.burst_n = 0; }
    const d = e.card.dataset;
    d.iconState = kind;
    d.glyphScale = q4(p.scale);
    d.draw = q4(p.draw);
    d.blend = q4(p.blend);
    d.lift = q2(p.lift);
    d.rippleR = q2(p.ripple_r);
    d.rippleOp = q4(p.ripple_op);
    d.burstN = String(p.burst_n);
    e.blend = p.blend;
    e.body.setAttribute('transform', 'translate(24 24) scale(' + p.scale + ') translate(-24 -24)');
    e.glyph.style.transform = 'translateY(' + p.lift + 'px)';
    const off = 1 - p.draw;
    e.inks.forEach((x) => { x.style.strokeDashoffset = String(Number(x.dataset.len) * off); });
    e.fills.forEach((x) => { x.style.opacity = String(p.blend); });
    if (e.ripple) {
      e.ripple.setAttribute('r', String(p.ripple_r));
      e.ripple.style.opacity = String(p.ripple_op);
    }
    if (e.burstG) {
      const kids = e.burstG.children;
      for (let i = 0; i < kids.length; i += 1) {
        const vis = kind === 'toggle' && u >= F.burst_from + F.burst_span * (i / e.burst);
        if (vis) {
          const pt = dotXY(i, e.burst, e.seeds[i], u);
          kids[i].setAttribute('cx', pt.x.toFixed(2));
          kids[i].setAttribute('cy', pt.y.toFixed(2));
          kids[i].setAttribute('r', pt.r.toFixed(2));
          kids[i].setAttribute('opacity', q4(1 - u));
        } else {
          kids[i].setAttribute('r', '0');
          kids[i].setAttribute('opacity', '0');
        }
      }
    }
    /* 落下时统一按 ST.reduced 修正 ripple 位置（未建节点时无需处理） */
    return p;
  }

  function settle(e) {
    const kind = e.on ? 'on' : (ST.hover === e.id ? 'hover' : 'idle');
    paint(e, kind, 1);
  }

  function killTask(id) {
    for (let i = tasks.length - 1; i >= 0; i -= 1) { if (tasks[i].id === id) tasks.splice(i, 1); }
  }

  function loop(now) {
    let live = 0;
    for (let i = 0; i < tasks.length; i += 1) {
      const t = tasks[i];
      const e = M.get(t.id);
      const k = Math.min(1, Math.max(0, (now - t.t0) / t.dur));
      paint(e, t.kind, t.from + (t.to - t.from) * k);
      if (k >= 1) {
        tasks.splice(i, 1);
        i -= 1;
        settle(e);
      } else {
        live += 1;
      }
    }
    rafId = live ? requestAnimationFrame(loop) : 0;
  }

  function play(id, kind, from, to, dur) {
    const e = M.get(id);
    killTask(id);
    if (ST.reduced) { paint(e, kind, to); settle(e); return; }
    tasks.push({ id, kind, from, to, dur, t0: performance.now() });
    if (!rafId) rafId = requestAnimationFrame(loop);
  }

  function hud() {
    const on = ICONS.filter((c) => M.get(c.id).on);
    document.querySelector('[data-testid="hud-count"]').textContent =
      '已点亮 ' + on.length + ' / ' + ICONS.length;
    document.querySelector('[data-testid="hud-focus"]').textContent =
      '聚焦：' + (ICONS[ST.focus] ? ICONS[ST.focus].name : '—');
    [['speed-05', 0.5], ['speed-1', 1], ['speed-2', 2]].forEach((pair) => {
      document.querySelector('[data-testid="' + pair[0] + '"]')
        .setAttribute('aria-pressed', String(ST.speed === pair[1]));
    });
    document.querySelector('[data-testid="btn-motion"]').setAttribute('aria-pressed', String(ST.reduced));
  }

  function say(text) {
    document.querySelector('[data-testid="hud-live"]').textContent = text;
  }

  function focusAt(i, takeFocus) {
    ST.focus = Math.max(0, Math.min(ICONS.length - 1, i));
    M.forEach((e, id) => {
      e.card.setAttribute('tabindex', ICONS[ST.focus].id === id ? '0' : '-1');
    });
    if (takeFocus) M.get(ICONS[ST.focus].id).card.focus();
    hud();
  }

  const api = {
    ready: false,
    catalog: () => ICONS.map((c) => ({ id: c.id, name: c.name, accent: c.accent, burst: c.burst })),
    hover(id) {
      if (!M.has(id)) return null;
      ST.hover = id;
      play(id, 'hover', 0, 1, T.hover_ms / ST.speed);
      hud();
      return true;
    },
    leave(id) {
      if (!M.has(id)) return null;
      if (ST.hover === id) ST.hover = null;
      killTask(id);
      settle(M.get(id));
      hud();
      return true;
    },
    press(id) {
      if (!M.has(id)) return null;
      play(id, 'press', 0, 1, T.press_ms / ST.speed);
      return true;
    },
    toggle(id) {
      const e = M.get(id);
      if (!e) return null;
      e.on = !e.on;
      e.card.setAttribute('aria-pressed', String(e.on));
      ST.frozen = null;
      play(id, e.on ? 'toggle' : 'untoggle', e.blend, e.on ? 1 : 0, T.toggle_ms / ST.speed);
      const n = ICONS.filter((c) => M.get(c.id).on).length;
      say((e.on ? '已点亮 ' : '已熄灭 ') + e.name + '，共 ' + n + ' 项');
      hud();
      return e.on;
    },
    sample(id, kind, u) {
      const e = M.get(id);
      if (!e) return null;
      const p = (POSES[kind] || POSES.idle)(e, u);
      if (ST.reduced) { p.ripple_r = 0; p.ripple_op = 0; p.burst_n = 0; }
      return {
        scale: Number(p.scale.toFixed(4)), draw: Number(p.draw.toFixed(4)),
        lift: Number(p.lift.toFixed(2)), blend: Number(p.blend.toFixed(4)),
        ripple_r: Number(p.ripple_r.toFixed(2)), ripple_op: Number(p.ripple_op.toFixed(4)),
        burst_n: p.burst_n
      };
    },
    freeze(id, kind, u) {
      if (!M.has(id)) return null;
      killTask(id);
      const p = paint(M.get(id), kind, u);
      ST.frozen = { id, kind, u };
      return {
        scale: Number(p.scale.toFixed(4)), draw: Number(p.draw.toFixed(4)),
        lift: Number(p.lift.toFixed(2)), blend: Number(p.blend.toFixed(4)),
        ripple_r: Number(p.ripple_r.toFixed(2)), ripple_op: Number(p.ripple_op.toFixed(4)),
        burst_n: p.burst_n
      };
    },
    getState() {
      const on = ICONS.filter((c) => M.get(c.id).on).map((c) => c.id);
      return {
        total: ICONS.length, onCount: on.length, on,
        focus: ST.focus, hover: ST.hover,
        motion: ST.reduced ? 'reduced' : 'full', reduced: ST.reduced,
        speed: ST.speed, frozen: ST.frozen
      };
    },
    setSpeed(x) {
      if (F.speed_levels.indexOf(x) < 0) return false;
      ST.speed = x;
      hud();
      return true;
    },
    setReducedMotion(b) {
      ST.reduced = !!b;
      tasks.length = 0;
      rafId = 0;
      M.forEach((e) => {
        if (ST.reduced) { undeco(e); paint(e, e.on ? 'on' : 'idle', 1); }
        else { deco(e); settle(e); }
      });
      hud();
      return ST.reduced;
    },
    durations() {
      const k = 1 / ST.speed;
      return {
        press: Math.round(T.press_ms * k * 10) / 10,
        hover: Math.round(T.hover_ms * k * 10) / 10,
        toggle: Math.round(T.toggle_ms * k * 10) / 10,
        burst: Math.round(T.burst_ms * k * 10) / 10
      };
    },
    reset() {
      tasks.length = 0;
      rafId = 0;
      ST.hover = null; ST.frozen = null; ST.speed = 1;
      ICONS.forEach((c) => {
        const e = M.get(c.id);
        e.on = false;
        e.card.setAttribute('aria-pressed', 'false');
        paint(e, 'idle', 1);
      });
      say('');
      focusAt(0, false);
      hud();
      return true;
    }
  };

  /* ---------------- 启动 ---------------- */
  document.getElementById('grid').innerHTML = markup();

  ICONS.forEach((ic, i) => {
    const card = document.querySelector('[data-icon-id="' + ic.id + '"]');
    const inks = Array.prototype.slice.call(card.querySelectorAll('.ink'));
    inks.forEach((p) => {
      const L = p.getTotalLength();
      p.dataset.len = String(L);
      p.style.strokeDasharray = String(L);
      p.style.strokeDashoffset = '0';
    });
    const e = {
      id: ic.id, name: ic.name, burst: ic.burst, seeds: ic.seeds, idx: i, on: false, blend: 0,
      card, body: card.querySelector('.body'), glyph: card.querySelector('.glyph'),
      burstG: card.querySelector('.burst'), ripple: card.querySelector('.ripple'),
      inks, fills: Array.prototype.slice.call(card.querySelectorAll('.fill'))
    };
    M.set(ic.id, e);
    card.addEventListener('mouseenter', () => api.hover(ic.id));
    card.addEventListener('mouseleave', () => api.leave(ic.id));
    card.addEventListener('mousedown', () => api.press(ic.id));
    card.addEventListener('click', () => api.toggle(ic.id));
    card.addEventListener('focus', () => { ST.focus = i; hud(); });
  });

  document.addEventListener('keydown', (ev) => {
    const k = ev.key;
    if (k === '1' || k === '2' || k === '3') { api.setSpeed([0.5, 1, 2][Number(k) - 1]); ev.preventDefault(); return; }
    if (k === 'r' || k === 'R') { api.reset(); ev.preventDefault(); return; }
    if (k === 'm' || k === 'M') { api.setReducedMotion(!ST.reduced); ev.preventDefault(); return; }
    if (k === 'ArrowRight' || k === 'ArrowLeft' || k === 'ArrowDown' || k === 'ArrowUp') {
      const i = ST.focus;
      const row = Math.floor(i / COLS);
      const col = i % COLS;
      let next = i;
      if (k === 'ArrowRight' && col < COLS - 1) next = i + 1;
      if (k === 'ArrowLeft' && col > 0) next = i - 1;
      if (k === 'ArrowDown' && row < Math.floor((ICONS.length - 1) / COLS)) next = i + COLS;
      if (k === 'ArrowUp' && row > 0) next = i - COLS;
      ev.preventDefault();
      focusAt(next, true);
      return;
    }
    if (k === 'Enter' || k === ' ' || k === 'Spacebar') {
      ev.preventDefault();
      api.toggle(ICONS[ST.focus].id);
    }
  });

  document.querySelector('[data-testid="speed-05"]').addEventListener('click', () => api.setSpeed(0.5));
  document.querySelector('[data-testid="speed-1"]').addEventListener('click', () => api.setSpeed(1));
  document.querySelector('[data-testid="speed-2"]').addEventListener('click', () => api.setSpeed(2));
  document.querySelector('[data-testid="btn-motion"]').addEventListener('click', () => api.setReducedMotion(!ST.reduced));
  document.querySelector('[data-testid="btn-reset"]').addEventListener('click', () => api.reset());

  const mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  if (mq && mq.matches) { ST.reduced = true; }

  M.forEach((e) => { if (ST.reduced) { undeco(e); } else { deco(e); } });
  window.IconLab = api;
  focusAt(0, false);
  api.ready = true;
})();
