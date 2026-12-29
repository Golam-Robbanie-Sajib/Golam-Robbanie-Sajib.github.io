/* grsajib.dev — the five result-tile animations, drawn live as SVG. No dependencies.
   Each scene is a pure function of time on a 900 x 600 stage that runs for 6 seconds.
   The page ships a still of every scene; this script takes the still over and animates it
   while the tile is on screen. Under reduced motion the stills stay as they are. */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg", DUR = 6;
  var INK = [10, 16, 56], PAPER = [244, 247, 253], WHITE = [255, 255, 255], SIGNAL = [31, 63, 255],
      CURRENT = [0, 200, 240], ULTRA = [106, 59, 255], PERI = [122, 147, 255], DIM = [38, 47, 92];
  var PI = Math.PI, sin = Math.sin, cos = Math.cos, max = Math.max, min = Math.min;

  function clamp(x) { return max(0, min(1, x)); }
  function p(t, a, b) { return clamp((t - a) / (b - a)); }             /* progress of t through a..b */
  function e(x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }   /* ease in-out */
  function eo(x) { return 1 - Math.pow(1 - x, 3); }                    /* ease out */
  function mix(c1, c2, k) { return [c1[0] + (c2[0] - c1[0]) * k, c1[1] + (c2[1] - c1[1]) * k, c1[2] + (c2[2] - c1[2]) * k]; }
  function rgb(c) { return "rgb(" + Math.round(c[0]) + "," + Math.round(c[1]) + "," + Math.round(c[2]) + ")"; }
  function n(v) { return Math.round(v * 100) / 100; }

  /* ---- drawing surface: shapes are drawn in order each frame, and nodes are reused ---- */
  function G(svg, doc) { this.svg = svg; this.doc = doc; this.pool = []; this.i = 0; }
  G.prototype.begin = function () { this.i = 0; };
  G.prototype.end = function () {
    for (var j = this.i; j < this.pool.length; j++) {
      var s = this.pool[j];
      if (!s.off) { s.el.setAttribute("display", "none"); s.off = true; }
    }
  };
  G.prototype.put = function (tag, attrs, text) {
    var s = this.pool[this.i], k;
    if (!s || s.tag !== tag) {
      var el = this.doc.createElementNS(NS, tag);
      if (s) this.svg.replaceChild(el, s.el); else this.svg.appendChild(el);
      s = this.pool[this.i] = { tag: tag, el: el, a: {}, off: false, text: null };
    }
    this.i++;
    if (s.off) { s.el.removeAttribute("display"); s.off = false; }
    for (k in s.a) if (!(k in attrs)) { s.el.removeAttribute(k); delete s.a[k]; }
    for (k in attrs) if (s.a[k] !== attrs[k]) { s.a[k] = attrs[k]; s.el.setAttribute(k, attrs[k]); }
    if (text !== undefined && s.text !== text) { s.text = text; s.el.textContent = text; }
  };
  G.prototype.rect = function (x, y, w, h, col, a, r) {
    if (a === undefined) a = 1;
    if (a <= 0 || w <= 0 || h <= 0) return;
    var at = { x: n(x), y: n(y), width: n(w), height: n(h), fill: rgb(col) };
    if (r) at.rx = n(min(r, w / 2, h / 2));
    if (a < 1) at["fill-opacity"] = n(a);
    this.put("rect", at);
  };
  G.prototype.outline = function (x, y, w, h, col, lw, a, r) {
    if (a <= 0) return;
    var at = { x: n(x + lw / 2), y: n(y + lw / 2), width: n(w - lw), height: n(h - lw), fill: "none", stroke: rgb(col), "stroke-width": lw };
    if (r) at.rx = n(max(0, r - lw / 2));
    if (a < 1) at["stroke-opacity"] = n(a);
    this.put("rect", at);
  };
  G.prototype.circle = function (x, y, r, col, a) {
    if (a === undefined) a = 1;
    if (a <= 0 || r <= 0) return;
    var at = { cx: n(x), cy: n(y), r: n(r), fill: rgb(col) };
    if (a < 1) at["fill-opacity"] = n(a);
    this.put("circle", at);
  };
  /* A polyline with square ends and mitred corners, drawn up to `frac` of its length. */
  G.prototype.line = function (pts, col, lw, a, frac) {
    if (a === undefined) a = 1;
    if (frac === undefined) frac = 1;
    if (a <= 0 || frac <= 0) return;
    var segs = [], total = 0, i, out;
    for (i = 0; i < pts.length - 1; i++) { segs.push(Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])); total += segs[i]; }
    var left = total * clamp(frac);
    out = [n(pts[0][0]) + "," + n(pts[0][1])];
    for (i = 0; i < segs.length; i++) {
      if (left <= 0) break;
      var k = segs[i] ? min(1, left / segs[i]) : 1;
      out.push(n(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k) + "," + n(pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k));
      left -= segs[i];
    }
    var at = { points: out.join(" "), fill: "none", stroke: rgb(col), "stroke-width": lw, "stroke-linejoin": "miter" };
    if (a < 1) at["stroke-opacity"] = n(a);
    this.put("polyline", at);
  };
  G.prototype.text = function (s, x, y, size, col, a, wt, anchor) {
    if (a <= 0) return;
    var at = { x: n(x), y: n(y), "font-size": size, "font-weight": wt === "b" ? 700 : 400, fill: rgb(col) };
    if (anchor === "c") at["text-anchor"] = "middle";
    if (a < 1) at["fill-opacity"] = n(a);
    this.put("text", at, s);
  };
  /* A reviewer: head and flat-cut shoulders, 88 wide and 92 tall at k = 1, centred on cx. */
  G.prototype.person = function (cx, top, k, col) {
    var r = 25 * k, w = 88 * k, h = 36 * k, rr = 26 * k, y0 = top + 56 * k, cy = top + r;
    var d = "M" + n(cx - r) + " " + n(cy) + "a" + n(r) + " " + n(r) + " 0 1 0 " + n(2 * r) + " 0a" + n(r) + " " + n(r) + " 0 1 0 " + n(-2 * r) + " 0Z" +
            "M" + n(cx - w / 2) + " " + n(y0 + h) + "V" + n(y0 + rr) + "a" + n(rr) + " " + n(rr) + " 0 0 1 " + n(rr) + " " + n(-rr) +
            "H" + n(cx + w / 2 - rr) + "a" + n(rr) + " " + n(rr) + " 0 0 1 " + n(rr) + " " + n(rr) + "V" + n(y0 + h) + "Z";
    this.put("path", { d: d, fill: rgb(col) });
  };

  /* ---- scenes ---------------------------------------------------------------------- */
  function platforms(g, t) {
    var names = ["Android", "Desktop", "Browser", "Web"], cw = 178, gap = 20;
    var pulse = e(p(t, 0.7, 1.5)), fade = 1 - e(p(t, 2.6, 3.2));
    var aBox = e(p(t, 1.45, 1.8)) * fade, arrivals = 0;
    for (var i = 0; i < 4; i++) {
      var x = 64 + i * (cw + gap), cx = x + cw / 2;
      g.rect(cx - 7, 116, 14, 124, DIM);
      g.rect(cx - 7, 116, 14, 124 * pulse, CURRENT, fade);
      var st = 3.3 + i * 0.45, q = p(t, st, st + 0.7);
      if (q > 0 && q < 1) g.rect(cx - 7, 240 - 22 - (124 - 22) * e(q), 14, 22, WHITE);
      arrivals = max(arrivals, t >= st + 0.7 ? 1 - p(t, st + 0.7, st + 1.0) : 0);
      g.rect(x, 240, cw, 60, CURRENT, aBox, 16);
      g.outline(x, 240, cw, 60, PAPER, 3, 1 - aBox, 16);
      g.text(names[i], cx, 279, 23, PAPER, 1 - aBox, "r", "c");
      g.text(names[i], cx, 279, 23, INK, aBox, "r", "c");
    }
    g.rect(64, 56, 772, 60, PAPER, 1, 16);
    var blink = max(t >= 0.6 ? 1 - p(t, 0.6, 1.2) : 0, arrivals);
    g.rect(88, 77, 18, 18, mix(INK, CURRENT, 0.25 + 0.75 * blink));
    g.text("One API", 450, 96, 28, INK, 1, "b", "c");
  }

  var ROWS = [[70, 44, 90], [52, 110, 40], [86, 60, 48], [40, 96, 56]];
  function cited(ri, ti) { return ti === 1 && (ri === 1 || ri === 3); }

  function human(g, t) {
    var cy = 140, ch = 152, cwid = 300;
    g.outline(536, cy, cwid, ch, INK, 3, 0.32, 22);                       /* where approved work goes */
    var bump = t > 1.5 && t < 2.1 ? sin(PI * p(t, 1.5, 2.1)) : 0;
    var slide = e(p(t, 3.5, 4.5)), out = e(p(t, 4.8, 5.3));
    var cx = 64 + 30 * bump + 472 * slide;
    if (out < 1) {                                                        /* the drafted message */
      g.rect(cx, cy, cwid, ch, WHITE, 1 - out, 22);
      var k = 0;
      for (var ri = 0; ri < ROWS.length; ri++) {
        var x = cx + 28;
        for (var ti = 0; ti < ROWS[ri].length; ti++) {
          var wd = ROWS[ri][ti], grow = eo(p(t, 0.12 + k * 0.11, 0.12 + k * 0.11 + 0.14));
          g.rect(x, cy + 27 + ri * 28, wd * grow, 16, cited(ri, ti) ? SIGNAL : INK, 1 - out);
          x += wd + 10; k++;
        }
      }
    }
    g.rect(64, cy, cwid, ch, WHITE, e(p(t, 5.35, 5.9)), 22);              /* a fresh sheet for the next loop */
    var opened = e(p(t, 3.0, 3.4)) * (1 - e(p(t, 5.0, 5.5)));
    g.rect(443, 142, 14, (cy + ch - 142) * (1 - opened), mix(INK, WHITE, bump));   /* the gate */
    g.person(450, 14 - 3 * bump, 1.34, INK);                              /* the person who decides */
    var pop = eo(p(t, 2.45, 2.8)), gone = 1 - e(p(t, 5.0, 5.4));
    if (pop > 0 && gone > 0) {                                            /* their approval */
      g.circle(528, 44, 25 * (0.6 + 0.4 * pop), WHITE, pop * gone);
      g.line([[516, 45], [525, 54], [541, 34]], INK, 7, pop * gone, e(p(t, 2.6, 2.95)));
    }
  }

  var TURNS = [[1, 8, 0, 0.3], [9, 17, 1, 1.1], [21, 25, 0, 2.2], [26, 34, 1, 0.7]];

  function latency(g, t) {
    g.text("you", 64, 128, 25, WHITE, 1, "r");
    g.text("agent", 64, 240, 25, WHITE, 1, "r");
    var x0 = 176, pitch = 18, slots = 37, sweep = t / 5.0 * slots, vis = 1 - e(p(t, 5.0, 5.55)), born, k;
    for (var ti = 0; ti < TURNS.length; ti++) {
      var a = TURNS[ti][0], b = TURNS[ti][1], who = TURNS[ti][2], ph = TURNS[ti][3], cnt = b - a + 1;
      for (k = a; k <= b; k++) {
        born = sweep - k;
        if (born <= 0) continue;
        var win = Math.pow(sin(PI * (k - a + 0.5) / cnt), 0.7);
        var hgt = 14 + 78 * win * (0.45 + 0.55 * Math.abs(sin(k * 1.37 + ph)));
        hgt *= eo(clamp(born / 1.2)) * (1 + 0.10 * sin(t * 9 + k) * clamp(1 - born / 6));
        g.rect(x0 + k * pitch, (who === 0 ? 118 : 230) - hgt / 2, 10, hgt, who === 0 ? WHITE : CURRENT, vis);
      }
    }
    for (var j = 8; j <= 25; j += 17) {                                   /* the hand-off: no pause between turns */
      born = sweep - (j + 0.6);
      if (born > 0) {
        var xx = x0 + j * pitch + 14, ring = clamp(born / 3);
        g.outline(xx - 5 - 16 * ring, 174 - 5 - 16 * ring, 10 + 32 * ring, 10 + 32 * ring, WHITE, 3, (1 - ring) * vis, 0);
        g.rect(xx - 5, 169, 10, 10, WHITE, eo(clamp(born / 1.0)) * vis);
      }
    }
    g.rect(x0 + min(sweep, slots) * pitch, 62, 3, 232, WHITE, 0.55 * vis * e(p(t, 0.0, 0.3)));
  }

  var LANES = [[120, CURRENT, [30, 58, 84, 46, 70, 96, 40, 64, 88, 52, 34, 76], "Arabic"],
               [232, PERI, [44, 72, 36, 90, 56, 28, 80, 60, 94, 38, 66, 50], "English"]];
  var WORDS = [44, 70, 30, 56, 84, 38], WORD_GAP = (432 - 322) / 6;

  function languages(g, t) {
    var v = 72, li, k, x;
    for (li = 0; li < 2; li++) {
      var yc = LANES[li][0], col = LANES[li][1], hs = LANES[li][2], pos = 0;
      for (k = 0; k < hs.length; k++) {
        x = 64 - 36 + (k * 36 + v * t) % 432;
        g.rect(x, yc - hs[k] / 2, 14, hs[k], col, clamp((x - 50) / 50));
      }
      for (k = 0; k < WORDS.length; k++) {
        x = 520 - 90 + (pos + v * t) % 432;
        g.rect(x, yc - 10, WORDS[k], 20, col, x + WORDS[k] > 836 - 50 ? clamp((836 - (x + WORDS[k])) / 50 + 1) : 1);
        pos += WORDS[k] + WORD_GAP;
      }
      g.rect(836, yc - 60, 64, 120, INK);                                 /* clean right edge */
    }
    g.rect(380, 64, 140, 224, PAPER, 1, 30);
    g.rect(441, 160, 18, 18, mix(INK, CURRENT, 0.5 + 0.5 * sin(2 * PI * t / 1.5)));
    g.text("model", 450, 214, 24, INK, 1, "b", "c");
    for (li = 0; li < 2; li++) g.text(LANES[li][3], 548, LANES[li][0] - 30, 22, LANES[li][1], 1, "r");
  }

  var DIALECTS = ["Chittagonian", "Sylheti", "Noakhailla"], DY = [84, 176, 268], ORDER = [0, 2, 1], WAVE = [34, 70, 48, 96, 58, 82];

  function dialects(g, t) {
    var seg = Math.floor(t / 2) % 3, u = t - 2 * Math.floor(t / 2);
    var cur = ORDER[seg], prev = ORDER[(seg + 2) % 3];
    var act = e(p(u, 0.3, 0.6)) * (1 - e(p(u, 1.7, 2.0)));
    for (var k = 0; k < 12; k++) {
      var x = 64 - 26 + (k * 26 + 78 * t) % 312, hgt = WAVE[k % 6];
      g.rect(x, 176 - hgt / 2, 12, hgt, WHITE, clamp((x - 52) / 40) * clamp((338 - x) / 40));
    }
    for (var i = 0; i < 3; i++) {
      var on = i === cur ? act : 0, y = DY[i];
      var pts = [[398, 176], [438, 176], [438, y], [478, y]];
      g.line(pts, WHITE, 4, 0.35);
      g.line(pts, CURRENT, 8, 1, on);
      g.rect(692, y - 4, 44, 8, WHITE, 0.35);
      g.rect(692, y - 5, 44 * on, 10, CURRENT);
      g.rect(478, y - 30, 214, 60, CURRENT, on, 16);
      g.outline(478, y - 30, 214, 60, WHITE, 3, 1 - on, 16);
      g.text(DIALECTS[i], 585, y + 8, 21, WHITE, 1 - on, "r", "c");
      g.text(DIALECTS[i], 585, y + 8, 21, INK, on, "r", "c");
    }
    g.rect(736, 54, 100, 244, WHITE, 1, 22);
    g.rect(777, 150, 18, 18, mix(ULTRA, CURRENT, act));
    g.text("model", 786, 204, 21, INK, 1, "b", "c");
    var from = Math.atan2(DY[prev] - 176, 66), to = Math.atan2(DY[cur] - 176, 66);
    var ang = from + (to - from) * e(p(u, 0.0, 0.4));
    g.circle(372, 176, 28, WHITE);
    g.line([[372 - 14 * cos(ang), 176 - 14 * sin(ang)], [372 + 18 * cos(ang), 176 + 18 * sin(ang)]], INK, 7);
  }

  /* name: [scene, the moment shown as the still] */
  var SCENES = {
    "four-platforms": [platforms, 1.9], "human-in-the-loop": [human, 3.2], "under-500-ms": [latency, 4.6],
    "two-languages": [languages, 1.0], "dialect-routing": [dialects, 1.0]
  };

  function draw(g, name, t) { g.begin(); SCENES[name][0](g, t); g.end(); }

  if (typeof module !== "undefined" && module.exports) {                  /* the build uses this to bake the stills */
    module.exports = { G: G, SCENES: SCENES, draw: draw };
    return;
  }

  /* ---- in the page: animate the tiles that are on screen --------------------------- */
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  var tiles = Array.prototype.slice.call(document.querySelectorAll("svg[data-tile]")).filter(function (svg) {
    return SCENES[svg.getAttribute("data-tile")];
  }).map(function (svg) {
    var name = svg.getAttribute("data-tile");
    return { svg: svg, name: name, g: null, still: SCENES[name][1], played: 0, done: false, visible: false };
  });
  if (!tiles.length || !window.requestAnimationFrame) return;

  function hex(name, into) {                                               /* read a colour from the page's scheme */
    var v = window.getComputedStyle(document.documentElement).getPropertyValue(name).trim(), m = /^#([0-9a-f]{6})$/i.exec(v);
    if (!m) return;
    var n = parseInt(m[1], 16); into[0] = n >> 16; into[1] = (n >> 8) & 255; into[2] = n & 255;
  }
  function recolor() {
    hex("--tile-deep", INK); hex("--car", SIGNAL); hex("--car-2", CURRENT); hex("--tile-third", ULTRA);
    for (var k = 0; k < 3; k++) { PERI[k] = SIGNAL[k] + (255 - SIGNAL[k]) * 0.42; DIM[k] = INK[k] + (PERI[k] - INK[k]) * 0.22; }
    tiles.forEach(function (tl) {
      if (!tl.g) { tl.svg.textContent = ""; tl.g = new G(tl.svg, document); }
      tl.done = true; draw(tl.g, tl.name, tl.still);
    });
  }
  document.addEventListener("scheme:change", recolor);

  var raf = 0, last = 0;
  function frame(now) {
    raf = 0;
    if (reduce.matches || document.hidden) { last = 0; return; }
    var dt = last ? min((now - last) / 1000, 0.1) : 0, any = false;
    last = now;
    tiles.forEach(function (tl) {
      if (!tl.visible || tl.done) return;
      any = true;
      if (!tl.g) { tl.svg.textContent = ""; tl.g = new G(tl.svg, document); }   /* take over the baked still */
      tl.played += dt;
      if (tl.played >= DUR) { tl.done = true; draw(tl.g, tl.name, tl.still); return; }   /* one cycle, then rest on the still */
      draw(tl.g, tl.name, (tl.still + tl.played) % DUR);
    });
    if (any) raf = window.requestAnimationFrame(frame); else last = 0;
  }
  function wake() { if (!raf) { last = 0; raf = window.requestAnimationFrame(frame); } }

  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        for (var i = 0; i < tiles.length; i++) if (tiles[i].svg === en.target) {
          if (en.isIntersecting && !tiles[i].visible) { tiles[i].played = 0; tiles[i].done = false; }
          tiles[i].visible = en.isIntersecting;
        }
      });
      wake();
    }, { rootMargin: "80px 0px", threshold: 0.1 });
    tiles.forEach(function (tl) { io.observe(tl.svg); });
  } else {
    tiles.forEach(function (tl) { tl.visible = true; });
    wake();
  }
  document.addEventListener("visibilitychange", wake);
  if (reduce.addEventListener) reduce.addEventListener("change", wake);
})();
