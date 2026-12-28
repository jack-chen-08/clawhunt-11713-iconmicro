/* 11713 starter · 图标微交互实验室【初始工程，待补全】
 * 已做：12 枚图标入格、卡片/名牌/无障碍属性、点亮切换与 HUD 计数、极简 API。
 * 待补全（对照 04_rubric/rubric.md）：阻尼弹伸曲线、涟漪环、爆发粒子、悬停描线、
 * 键盘方向键导航、倍速档与 durations()、减弱动态、aria-live 播报。
 */
(function () {
  'use strict';

  var S = window.__SCENE;
  var ICONS = S.icons;
  var entries = [];
  var ST = { focus: 0, hover: null, frozen: null };

  function f4(x) { return Number(x.toFixed(4)).toFixed(4); }
  function f2(x) { return Number(x.toFixed(2)).toFixed(2); }

  function build() {
    var grid = document.getElementById('grid');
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
        '<svg class="glyph" viewBox="0 0 48 48" aria-hidden="true">' +
          '<circle class="halo" cx="24" cy="24" r="21"></circle>' +
          '<g class="body">' +
            '<path class="ink main" d="' + ic.main + '"></path>' +
            '<path class="fill main" d="' + ic.main + '"></path>' +
            (ic.extra ? '<path class="ink extra" d="' + ic.extra + '"></path>' +
                        '<path class="fill extra" d="' + ic.extra + '"></path>' : '') +
          '</g>' +
        '</svg>' +
        '<span class="name">' + ic.name + '</span>';
      grid.appendChild(card);
      var e = {
        idx: idx, id: ic.id, name: ic.name, burst: ic.burst, card: card, on: false,
        body: card.querySelector('.body'), glyph: card.querySelector('.glyph'),
        fills: Array.prototype.slice.call(card.querySelectorAll('.fill'))
      };
      card.addEventListener('mouseenter', function () { card.setAttribute('data-icon-state', 'hover'); });
      card.addEventListener('mouseleave', function () {
        card.setAttribute('data-icon-state', e.on ? 'on' : 'idle');
      });
      card.addEventListener('mousedown', function () { api.press(e.id); });
      card.addEventListener('click', function () { api.toggle(e.id); });
      entries.push(e);
    });
  }

  function paint(e, kind, pose) {
    var d = e.card.dataset;
    d.iconState = kind;
    d.glyphScale = f4(pose.scale);
    d.draw = f4(pose.draw);
    d.blend = f4(pose.blend);
    d.lift = f2(pose.lift);
    d.rippleR = f2(pose.ripple_r);
    d.rippleOp = f4(pose.ripple_op);
    d.burstN = String(pose.burst_n);
    e.body.setAttribute('transform', 'translate(24 24) scale(' + pose.scale + ') translate(-24 -24)');
    e.glyph.style.transform = 'translateY(' + pose.lift + 'px)';
    e.fills.forEach(function (p) { p.style.opacity = String(pose.blend); });
  }

  // 只有线性插值，没有阻尼弹伸、涟漪、爆发（待补全）
  function computePose(e, kind, u) {
    var p = { scale: 1, draw: 1, lift: 0, blend: e.on ? 1 : 0, ripple_r: 0, ripple_op: 0, burst_n: 0 };
    if (kind === 'press') { p.scale = 1 - 0.16 * u; }
    if (kind === 'hover') { p.draw = u; p.lift = -4 * u; }
    if (kind === 'toggle') { p.blend = u; }
    return p;
  }

  function find(id) {
    for (var i = 0; i < entries.length; i++) { if (entries[i].id === id) return entries[i]; }
    return null;
  }

  function updateHud() {
    var on = entries.filter(function (e) { return e.on; }).map(function (e) { return e.id; });
    document.querySelector('[data-testid="hud-count"]').textContent = '已点亮 ' + on.length + ' / ' + entries.length;
    document.querySelector('[data-testid="hud-focus"]').textContent =
      '聚焦：' + (entries[ST.focus] ? entries[ST.focus].name : '—');
  }

  var api = {
    ready: false,
    catalog: function () {
      return ICONS.map(function (c) { return { id: c.id, name: c.name, accent: c.accent, burst: c.burst }; });
    },
    press: function (id) {
      var e = find(id);
      if (!e) return null;
      paint(e, 'press', computePose(e, 'press', 0.2));
      return true;
    },
    toggle: function (id) {
      var e = find(id);
      if (!e) return null;
      e.on = !e.on;
      e.card.setAttribute('aria-pressed', e.on ? 'true' : 'false');
      paint(e, e.on ? 'on' : 'idle', computePose(e, e.on ? 'toggle' : 'idle', 1));
      updateHud();
      return e.on;
    },
    sample: function (id, kind, u) {
      var e = find(id);
      return computePose(e, kind, u);
    },
    freeze: function (id, kind, u) {
      var e = find(id);
      if (!e) return null;
      var p = computePose(e, kind, u);
      paint(e, kind, p);
      ST.frozen = { id: id, kind: kind, u: u };
      return p;
    },
    getState: function () {
      var on = entries.filter(function (e) { return e.on; }).map(function (e) { return e.id; });
      return {
        total: entries.length, onCount: on.length, on: on, focus: ST.focus,
        hover: ST.hover, motion: 'full', reduced: false, speed: 1, frozen: ST.frozen
      };
    },
    reset: function () {
      entries.forEach(function (e) {
        e.on = false;
        e.card.setAttribute('aria-pressed', 'false');
        paint(e, 'idle', computePose(e, 'idle', 1));
      });
      ST.focus = 0; ST.hover = null; ST.frozen = null;
      updateHud();
      return true;
    }
  };

  build();
  updateHud();
  window.IconLab = api;
  api.ready = true;
})();
