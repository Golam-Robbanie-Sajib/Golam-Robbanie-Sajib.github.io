/* Skill chips that drift in the hero's empty space. They are placed by measuring the free room
   around the text, the panel and the road, so they never sit on top of anything at any width. */
(function () {
  "use strict";
  var main = document.getElementById("main"), hero = document.getElementById("top");
  var box = document.querySelector(".floaters");
  if (!main || !hero || !box) return;
  var chips = [].slice.call(box.children);
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  var items = [], raf = 0, inView = true, timer = 0, px = -1e5, py = -1e5, t0 = performance.now();
  document.documentElement.classList.add("js-float");

  function hit(a, b) { return a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1]; }

  function layout() {
    var mr = main.getBoundingClientRect(), hr = hero.getBoundingClientRect(), W = main.clientWidth;
    var phone = W < 620, amp = phone ? 4 : 8, keep = phone ? 7 : 9, gap = phone ? 84 : 108;
    var max = phone ? 4 : W < 1000 ? 6 : W < 1680 ? 8 : 10;
    var obs = [];
    var add = function (r) { if (r.width > 2 && r.height > 2) obs.push([r.left - mr.left, r.top - mr.top, r.right - mr.left, r.bottom - mr.top]); };
    var each = function (sel, fn) { [].forEach.call(hero.querySelectorAll(sel), fn); };
    each("h1 span, .lead, .hero__copy > .small", function (el) {            /* the text itself, line by line */
      var rg = document.createRange(); rg.selectNodeContents(el); [].forEach.call(rg.getClientRects(), add);
    });
    each(".tag, .btn, .panel", function (el) { add(el.getBoundingClientRect()); });

    var cs = window.getComputedStyle(hero), pl = parseFloat(cs.paddingLeft), reach = phone ? 8 : 170;   /* how far into the side margins */
    var left = Math.max(8, hr.left - mr.left + pl - reach), right = Math.min(W - 8, hr.right - mr.left - pl + reach);
    var road = document.querySelector(".journey"), rd = road && road.getAttribute("data-road");
    if (rd) { rd = rd.split(" "); right = Math.min(right, +rd[0] - +rd[1] / 2 - 6); }
    var br = hero.querySelector(".breadth"), step = phone ? 5 : 8;
    var top = hr.top - mr.top - (phone ? 0 : 14), bottom = (br ? br.getBoundingClientRect().top : hr.bottom) - mr.top - 6;

    var placed = [];
    items = [];
    chips.forEach(function (el, i) {
      el.classList.remove("is-on");
      if (placed.length >= max) { el.style.transform = "translate3d(-999px,-999px,0)"; return; }
      var s = [1, 0.9, 1.06, 0.94][i % 4], w = el.offsetWidth * s, h = el.offsetHeight * s, m = amp + keep;
      var best = null, bestScore = -1;
      for (var cy = top + h / 2 + amp; cy <= bottom - h / 2 - amp; cy += step) {
        for (var cx = left + w / 2 + amp; cx <= right - w / 2 - amp; cx += step) {
          var r = [cx - w / 2 - m, cy - h / 2 - m, cx + w / 2 + m, cy + h / 2 + m], ok = true;
          for (var k = 0; k < obs.length && ok; k++) if (hit(r, obs[k])) ok = false;
          if (!ok) continue;
          var score;
          if (!placed.length) score = 1e6 - Math.abs(cx - (left + (right - left) * 0.52)) - cy * 4;   /* the first one goes top centre */
          else {
            score = 1e9;
            for (var p = 0; p < placed.length; p++) {
              var dx = (cx - placed[p][0]) * 0.72, dy = cy - placed[p][1], dd = Math.sqrt(dx * dx + dy * dy);
              if (dd < score) score = dd;
            }
            if (score < gap) continue;
            score -= Math.abs(cy - (top + bottom) / 2) * 0.05;                 /* slight pull away from the far corners */
          }
          if (score > bestScore) { bestScore = score; best = [cx, cy]; }
        }
      }
      if (!best) { el.style.transform = "translate3d(-999px,-999px,0)"; return; }
      placed.push(best);
      var it = { el: el, x: best[0] - el.offsetWidth / 2, y: best[1] - el.offsetHeight / 2, cx: best[0], cy: best[1], s: s, amp: amp,
        ta: 6.5 + (i * 1.7) % 4.5, tb: 8 + (i * 2.3) % 5, pa: i * 1.3, pb: i * 2.1 + 0.7, ox: 0, oy: 0 };
      items.push(it);
      el.style.transitionDelay = (0.15 + i * 0.09).toFixed(2) + "s";
      el.classList.add("is-on");
    });
    paint(performance.now());
    play();
  }

  function paint(now) {
    var t = (now - t0) / 1000, mr = fine && px > -1e4 ? main.getBoundingClientRect() : null;
    for (var i = 0; i < items.length; i++) {
      var it = items[i], dx = 0, dy = 0, rot = 0;
      if (!still) {
        dx = Math.sin(t * 6.283 / it.ta + it.pa) * it.amp;
        dy = Math.cos(t * 6.283 / it.tb + it.pb) * it.amp * 0.85;
        rot = Math.sin(t * 6.283 / (it.ta + it.tb) + it.pb) * 2.2;
        var tx = 0, ty = 0;
        if (mr) {                                                              /* the pointer nudges a chip aside */
          var vx = it.cx + mr.left - px, vy = it.cy + mr.top - py, d = Math.sqrt(vx * vx + vy * vy);
          if (d < 120 && d > 0.5) { var f = (1 - d / 120) * 20; tx = vx / d * f; ty = vy / d * f; }
        }
        it.ox += (tx - it.ox) * 0.1; it.oy += (ty - it.oy) * 0.1;
      }
      it.el.style.transform = "translate3d(" + (it.x + dx + it.ox).toFixed(2) + "px," + (it.y + dy + it.oy).toFixed(2) + "px,0) rotate(" + rot.toFixed(2) + "deg) scale(" + it.s + ")";
    }
  }
  function tick(now) { raf = 0; paint(now); play(); }
  function play() { if (!raf && !still && inView && !document.hidden && items.length) raf = window.requestAnimationFrame(tick); }

  function relayout() { window.clearTimeout(timer); timer = window.setTimeout(layout, 140); }
  window.addEventListener("resize", relayout);
  document.addEventListener("journey:built", relayout);
  document.addEventListener("visibilitychange", play);
  if (fine) window.addEventListener("pointermove", function (e) { px = e.clientX; py = e.clientY; }, { passive: true });
  if ("IntersectionObserver" in window) new IntersectionObserver(function (en) { inView = en[0].isIntersecting; play(); }).observe(hero);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(relayout);
  layout();
})();
