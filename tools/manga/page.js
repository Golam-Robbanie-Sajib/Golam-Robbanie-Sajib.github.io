(function () {
  'use strict';
  var SC = /*SCENES*/{};
  function boot() {
    var Wake = window.Wake, sm = Wake.sm, root = document.documentElement, $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || document).querySelectorAll(s)); };
    var rm = matchMedia('(prefers-reduced-motion:reduce)'), frozen = rm.matches, phone = window.WAKE_V === 'p', clamp = function (x) { return Math.max(0, Math.min(1, x)); };
    var gl = Wake.ok(), lenis = null, Y = scrollY, VH = innerHeight, VW = document.documentElement.clientWidth;
    var V = $$('[data-scene]').map(function (el) {
      var art = $('.art', el), n = art.dataset.wake, v = { el: el, name: n, mode: el.dataset.mode || 'pass', w: gl ? Wake(art, SC[n], { still: frozen }) : null, p: 0, t0: 0, top: 0, h: 1, key: '', st: $('.stage', el), cut: $('.stage', el), rim: $('.rim', el), a: $('.side.a', el), b: $('.side.b', el), at: $$('[data-at]', el).map(function (e) { return { e: e, at: +e.dataset.at }; }), pins: $$('[data-pin]', el).map(function (e) { var q = e.dataset.pin.split(','); return { e: e, x: +q[0], y: +q[1] }; }), bb: $$('.stage .bub', el), art: art };
      if (v.w && v.pins.length) v.w.ondraw = function (map, p) { var W = art.offsetWidth, H = art.offsetHeight; v.pins.forEach(function (q) { var r = map(q.x, q.y, .4), w = q.w || (q.w = q.e.offsetWidth), h = q.h || (q.h = q.e.offsetHeight), x = Math.max(8, Math.min(W - w - 8, r[0] * W - w / 2)), y = Math.max(8, Math.min(H - h - H * .05, r[1] * H - h / 2)); q.e.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)'; q.e.classList.toggle('in', p > .62 || frozen); }); };
      return v;
    });
    /* no graphics card: the finished painting spreads from where the sound is, as a plain picture */
    function paint(v) { if (gl && !(v.w.failed > 1)) return; if (!v.col) { v.col = new Image(); v.col.alt = ''; v.col.className = 'base col'; v.col.decoding = 'async'; v.col.src = window.WAKE_DIR + 'col-' + v.name + '-' + window.WAKE_V + '.webp'; v.art.appendChild(v.col); } var s = SC[v.name], r = (v.p * 190 - 30).toFixed(1), g = 'radial-gradient(circle farthest-side at ' + s.src[0] * 100 + '% ' + s.src[1] * 100 + '%,#000 ' + Math.max(0, r) + '%,transparent ' + Math.max(0, +r + 30) + '%)'; if (v.p > .97) g = 'none'; v.col.style.webkitMaskImage = v.col.style.maskImage = g; v.col.style.opacity = v.p > .02 ? 1 : 0; }
    function still(v) { $$('[data-src]', v.el).forEach(function (i) { i.src = i.dataset.src; i.removeAttribute('data-src'); }); $$('[data-srcset]', v.el).forEach(function (i) { i.srcset = i.dataset.srcset; i.removeAttribute('data-srcset'); }); }
    /* where everything is, measured once and again only when the layout changes */
    function measure() { VH = innerHeight; VW = document.documentElement.clientWidth; var y = scrollY; V.forEach(function (v) { var r = v.el.getBoundingClientRect(); v.top = r.top + y; v.h = r.height; v.key = ''; v.pins.forEach(function (q) { q.w = q.h = 0; }); }); DOC = root.scrollHeight - VH; secs = SEC.map(function (s) { return [s, s.el.getBoundingClientRect().top + y]; }); }
    var DOC = 1, secs = [], SEC = $$('.bar nav a[href^="#"]').map(function (a) { return { a: a, el: $(a.getAttribute('href')) }; }).filter(function (s) { return s.el; });
    /* near scenes are on the graphics card, the next ones are downloaded, far ones are let go */
    function tend() {
      var D = V.map(function (v) { var d = Y + VH < v.top ? v.top - Y - VH : Y > v.top + v.h ? Y - v.top - v.h : 0; return { v: v, d: d / VH, ahead: v.top > Y }; }).sort(function (a, b) { return a.d - b.d; }), cap = phone ? 3 : 4, first = V[0].w && !V[0].w.ready && Y < VH * .3;
      D.forEach(function (o, i) { if (o.d < 1.4) still(o.v); if (o.v.w && o.v.w.live() && (o.d > 2.6 || i >= cap)) o.v.w.drop(); });
      if (!gl) return; if (first && !V[0].w.failed) { V[0].w.load(true); return; }
      if (warmOn && !save) D.forEach(function (o) { if (o.ahead && o.d < 6) { o.v.w.warm(0); if (o.d < 3) o.v.w.warm(1); } });
      D.slice(0, cap).forEach(function (o) { if (o.d < 1.5 && !(o.v.w.failed > 1)) o.v.w.load(o.d < .5); });
    }
    var save = navigator.connection && navigator.connection.saveData;
    /* the next few scenes are fetched while you read, so nobody downloads a story they never scroll to */
    var warmOn = false; function warm() { warmOn = true; tendY = -1e9; }
    if (gl) { V[0].w.load(true).then(function () { tend(); var f = function () { if (Wake.spare()) idle(f); }; idle(f); setTimeout(warm, 1200); }); } else V.forEach(still);
    function idle(f) { (window.requestIdleCallback || function (g) { setTimeout(g, 250); })(f, { timeout: 1500 }); }

    /* panels that open until they fill the screen */
    var BT = [['5%', '58%'], ['34%', '9%'], ['5%', '59%']], BW = [['56%', '11%'], ['5%', '57%'], ['60%', '66%']];
    function place(v, p) {
      if (v.st) {
        var H = VH, m = VW < 720, e = frozen ? 1 : sm(.0, .30, p), two = !!v.a, t0 = m ? 70 : 76, l0 = m ? 12 : VW * .07, b0 = two ? H * .33 : (m ? 28 : 40), k = 1 - e, s = v.st.style;
        s.setProperty('--t', t0 * k + 'px'); s.setProperty('--l', l0 * k + 'px'); s.setProperty('--r', l0 * k + 'px'); s.setProperty('--b', b0 * k + 'px'); v.rim.style.opacity = e > .995 ? 0 : 1;
        if (two) { var g = m ? 12 : 16, h = b0 - g - (m ? 20 : 28), w = VW - 2 * l0, y = H - b0 + g + e * b0 * 1.2, aw = (w - g) * .42; var sz = VW + 'x' + H; if (v.sz !== sz) { v.sz = sz; v.a.style.width = aw + 'px'; v.b.style.width = (w - g - aw) + 'px'; v.a.style.height = v.b.style.height = h + 'px'; } v.a.style.transform = 'translate3d(' + l0 + 'px,' + y.toFixed(1) + 'px,0)'; v.b.style.transform = 'translate3d(' + (l0 + aw + g) + 'px,' + y.toFixed(1) + 'px,0)';
          var BP = VW / H < .9 ? BT : BW; v.bb.forEach(function (b, i) { b.style.left = BP[i][0]; b.style.top = BP[i][1]; b.classList.toggle('in', i === 0 ? (frozen ? !m : p < .84) : i === 1 ? (p > .60 || frozen) : (p > .86 || frozen)); }); }
      }
      v.at.forEach(function (o) { o.e.classList.toggle('in', frozen || (o.e.classList.contains('ask') ? p > o.at && p < .56 : p > o.at)); });
    }
    function want(v, now) {
      if (frozen) return 1; if (v.mode === 'load') { if (v.w && !v.w.ready && !(v.w.failed > 1)) return 0; if (!v.t0) v.t0 = now; return clamp((now - v.t0 - 350) / 2600); }
      if (v.mode === 'pin') return clamp((Y - v.top) / Math.max(1, v.h - VH)); return clamp((Y + VH * .80 - v.top - v.h * .12) / (VH * .30 + v.h * .36));
    }
    var prev = performance.now(), lastTend = 0, tendY = -1e9, topEl = $('.top'), dir = 0, away = false, peek = false, prog = $('.prog'), turn = Y;
    function tick(now) {
      requestAnimationFrame(tick); if (lenis) lenis.raf(now); Y = scrollY; var dt = Math.min(64, now - prev), ease = 1 - Math.exp(-dt / (lenis ? 70 : 90)); prev = now;
      V.forEach(function (v) {
        if (v.top + v.h < Y - 60 || v.top > Y + VH + 60) { v.p = want(v, now); v.off = true; return; }
        var g = want(v, now); v.p = frozen || v.off ? g : v.p + (g - v.p) * ease; v.off = false; if (Math.abs(g - v.p) < .0006) v.p = g;
        var key = v.p.toFixed(4) + VW + VH + frozen; if (key !== v.key) { v.key = key; place(v, v.p); paint(v); } if (v.w) { v.w.p = v.p; v.w.draw(now); }
      });
      if (Math.abs(Y - tendY) > 80 || now - lastTend > 900) { tendY = Y; lastTend = now; tend(); }
      if (Y > turn + 10) { dir = 1; turn = Y; } else if (Y < turn - 10) { dir = -1; turn = Y; }
      var a = dir > 0 && Y > VH * .5 && !menuOpen && !peek; if (a !== away) { away = a; topEl.classList.toggle('away', a); } prog.style.setProperty('--p', clamp(Y / Math.max(1, DOC)).toFixed(4));
      var cur = null; secs.forEach(function (s) { if (Y + VH * .4 > s[1]) cur = s[0]; }); if (cur !== tick.cur) { tick.cur && tick.cur.a.removeAttribute('aria-current'); cur && cur.a.setAttribute('aria-current', 'true'); tick.cur = cur; }
    }
    /* headings are lettered in as they arrive */
    if ('IntersectionObserver' in window) { var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.__ink.forEach(function (x) { x.classList.add('in'); }); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -12% 0px' }); $$('.ink').forEach(function (e) { var w = e.parentElement; (w.__ink = w.__ink || []).push(e); io.observe(w); }); } else $$('.ink').forEach(function (e) { e.classList.add('in'); });
    addEventListener('pointermove', function (e) { if (e.pointerType !== 'mouse' || !(e.movementX || e.movementY)) return; peek = e.clientY < 72; if (frozen) return; var x = e.clientX / VW * 2 - 1, y = e.clientY / VH * 2 - 1; V.forEach(function (v) { if (v.w) { v.w.mx = x; v.w.my = y; } }); }, { passive: true });
    var rs = 0; function re() { cancelAnimationFrame(rs); rs = requestAnimationFrame(measure); } addEventListener('resize', re); if (window.ResizeObserver) new ResizeObserver(re).observe($('#main')); if (document.fonts) document.fonts.ready.then(re); measure();
    function smooth() { if (lenis) { lenis.destroy(); lenis = null; } if (!frozen && matchMedia('(pointer:fine)').matches && window.Lenis) lenis = new window.Lenis({ lerp: .115, wheelMultiplier: 1, anchors: { offset: 0 } }); }
    /* motion switch */
    var mo = $('.mo'); function setF(f) { var mid = Y + VH * .4, v = V.filter(function (x) { return x.top < mid && x.top + x.h > mid; })[0]; frozen = f; root.classList.toggle('frozen', f); mo.setAttribute('aria-pressed', f); mo.setAttribute('aria-label', f ? 'Play motion' : 'Pause motion'); mo.title = f ? 'Play motion' : 'Pause motion'; V.forEach(function (x) { if (x.w) x.w.still(f); x.key = ''; }); smooth(); if (v) v.el.scrollIntoView({ block: 'start' }); measure(); }
    mo.onclick = function () { setF(!frozen); }; if (frozen) setF(true); else smooth(); if (rm.addEventListener) rm.addEventListener('change', function () { setF(rm.matches); });
    /* menu */
    var mn = $('.mn'), menu = $('#menu'), menuOpen = false; function setM(o) { menuOpen = o; menu.hidden = !o; mn.setAttribute('aria-expanded', o); mn.setAttribute('aria-label', o ? 'Close menu' : 'Menu'); document.body.style.overflow = o ? 'hidden' : ''; if (lenis) lenis[o ? 'stop' : 'start'](); if (o) { topEl.classList.remove('away'); away = false; $('a', menu).focus(); } }
    mn.onclick = function () { setM(!menuOpen); }; $$('a', menu).forEach(function (a) { a.onclick = function () { setM(false); }; }); addEventListener('keydown', function (e) { if (e.key === 'Escape' && menuOpen) { setM(false); mn.focus(); } }); matchMedia('(min-width:1061px)').addEventListener && matchMedia('(min-width:1061px)').addEventListener('change', function (e) { if (e.matches && menuOpen) setM(false); });
    /* a person decides */
    var ap = $('#approve'), dr = $('.draft'), ds = $('.ds'), sv = V.filter(function (v) { return v.name === 'approve'; })[0];
    ap.onclick = function () {
      if (dr.dataset.state === 'done') { dr.dataset.state = 'wait'; ap.textContent = 'Approve it'; ds.textContent = 'Waiting for a person. Nothing has been sent.'; return; }
      ap.disabled = true; var live = sv && sv.w && sv.w.ready && !frozen && sv.top + sv.h > Y && sv.top < Y + VH; if (live) sv.w.fire();
      setTimeout(function () { dr.dataset.state = 'done'; ds.textContent = 'Approved by you, then sent. That is the whole idea.'; ap.textContent = 'Undo'; ap.disabled = false; }, live ? 430 : 60);
    };
    var cp = $('#copy'); cp.onclick = function () { var t = cp.dataset.copy, ok = function () { cp.textContent = 'Copied'; setTimeout(function () { cp.textContent = 'Copy my address'; }, 2200); }; if (navigator.clipboard) navigator.clipboard.writeText(t).then(ok, function () { location.href = 'mailto:' + t; }); else location.href = 'mailto:' + t; };
    window.__V = V; requestAnimationFrame(tick);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
