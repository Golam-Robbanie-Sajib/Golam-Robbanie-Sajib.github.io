/* grsajib.dev — theme, the three-signal panel, the selected-work stage. No dependencies. */
(function () {
  "use strict";
  var root = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");

  /* ---- theme ---------------------------------------------------------- */
  var toggle = document.getElementById("theme-toggle");
  function setTheme(theme, save) {
    root.setAttribute("data-theme", theme);
    if (toggle) {
      toggle.setAttribute("aria-label", theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
      toggle.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
    }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#070B1F" : "#F4F7FD");
    if (save) { try { localStorage.setItem("theme", theme); } catch (e) { /* private mode */ } }
  }
  setTheme(root.getAttribute("data-theme") === "dark" ? "dark" : "light", false);
  if (toggle) {
    toggle.addEventListener("click", function () {
      setTheme(root.getAttribute("data-theme") === "dark" ? "light" : "dark", true);
    });
  }
  var scheme = window.matchMedia("(prefers-color-scheme: dark)");
  var onScheme = function (ev) {
    var saved = null;
    try { saved = localStorage.getItem("theme"); } catch (e) { /* private mode */ }
    if (!saved) setTheme(ev.matches ? "dark" : "light", false);
  };
  if (scheme.addEventListener) scheme.addEventListener("change", onScheme);

  /* ---- the three-signal panel ------------------------------------------ */
  var tablist = document.querySelector('[role="tablist"]');
  if (tablist) {
    var tabs = Array.prototype.slice.call(tablist.querySelectorAll('[role="tab"]'));
    var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute("aria-controls")); });
    var current = 0, timer = null, touched = false, inView = true;
    var HOLD = 6500;

    var select = function (i, focus) {
      current = (i + tabs.length) % tabs.length;
      tabs.forEach(function (t, k) {
        var on = k === current;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        panels[k].hidden = !on;
        panels[k].classList.remove("is-on");
      });
      void panels[current].offsetWidth;            /* restart the entrance */
      panels[current].classList.add("is-on");
      if (focus) tabs[current].focus();
    };
    var stop = function () { if (timer) { clearInterval(timer); timer = null; } };
    var start = function () {
      stop();
      if (touched || reduce.matches || !inView || document.hidden) return;
      timer = setInterval(function () { select(current + 1, false); }, HOLD);
    };
    var userTook = function () { touched = true; stop(); };

    tabs.forEach(function (t, k) {
      t.addEventListener("click", function () { userTook(); select(k, false); });
      t.addEventListener("keydown", function (ev) {
        var key = ev.key, next = null;
        if (key === "ArrowRight" || key === "ArrowDown") next = current + 1;
        else if (key === "ArrowLeft" || key === "ArrowUp") next = current - 1;
        else if (key === "Home") next = 0;
        else if (key === "End") next = tabs.length - 1;
        if (next !== null) { ev.preventDefault(); userTook(); select(next, true); }
      });
    });
    var panelBox = tablist.parentNode;
    panelBox.addEventListener("pointerenter", stop);
    panelBox.addEventListener("pointerleave", start);
    panelBox.addEventListener("focusin", stop);
    panelBox.addEventListener("focusout", start);
    document.addEventListener("visibilitychange", start);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        inView = entries[0].isIntersecting; start();
      }, { threshold: 0.3 }).observe(panelBox);
    }
    var onMotion = function () { start(); };
    if (reduce.addEventListener) reduce.addEventListener("change", onMotion);
    select(0, false);
    start();
  }

  /* ---- selected work: one stage, moved by swipe, index, arrows or keys --- */
  var deck = document.querySelector("[data-deck]");
  if (deck) {
    var track = deck.querySelector(".deck__track");
    var cases = Array.prototype.slice.call(track.children);
    var dtabs = Array.prototype.slice.call(deck.querySelectorAll(".deck__tab"));
    var prevBtn = deck.querySelector(".deck__prev"), nextBtn = deck.querySelector(".deck__next"), count = deck.querySelector(".deck__count");
    var at = -1, queued = false;
    var leftOf = function (i) { return cases[i].offsetLeft - cases[0].offsetLeft; };
    var mark = function (i) {
      if (i === at) return;
      at = i;
      dtabs.forEach(function (b, k) { b.setAttribute("aria-current", k === i ? "true" : "false"); });
      prevBtn.disabled = i === 0;
      nextBtn.disabled = i === cases.length - 1;
      count.textContent = (i + 1) + " of " + cases.length;
    };
    var go = function (i) {
      i = Math.max(0, Math.min(cases.length - 1, i));
      track.scrollTo({ left: leftOf(i), behavior: reduce.matches ? "auto" : "smooth" });
    };
    var nearest = function () {
      queued = false;
      var x = track.scrollLeft, best = 0, gap = Infinity;
      if (x >= track.scrollWidth - track.clientWidth - 2) best = cases.length - 1;      /* hard against the end */
      else cases.forEach(function (c, k) { var d = Math.abs(leftOf(k) - x); if (d < gap) { gap = d; best = k; } });
      mark(best);
    };
    track.addEventListener("scroll", function () {
      if (!queued) { queued = true; window.requestAnimationFrame(nearest); }
    }, { passive: true });
    dtabs.forEach(function (b, k) { b.addEventListener("click", function () { go(k); }); });
    prevBtn.addEventListener("click", function () { go(at - 1); });
    nextBtn.addEventListener("click", function () { go(at + 1); });
    track.addEventListener("keydown", function (ev) {
      if (ev.target !== track) return;
      if (ev.key === "ArrowRight") { ev.preventDefault(); go(at + 1); }
      else if (ev.key === "ArrowLeft") { ev.preventDefault(); go(at - 1); }
    });
    window.addEventListener("resize", nearest);
    nearest();
  }

  /* ---- the track at the left edge: a car runs one lap of it as the page is read ---- */
  var rail = document.querySelector(".rail");
  if (rail && rail.querySelector(".rail__lane") && rail.querySelector(".rail__lane").getTotalLength) {
    var lane = rail.querySelector(".rail__lane"), car = rail.querySelector(".rail__car"), trace = rail.querySelector(".rail__trace");
    var lap = lane.getTotalLength(), railQueued = false, railAt = -1;
    trace.style.strokeDasharray = lap.toFixed(1);
    var drive = function () {
      railQueued = false;
      var span = document.documentElement.scrollHeight - window.innerHeight;
      var p = span > 0 ? Math.max(0, Math.min(1, window.scrollY / span)) : 0;
      if (Math.abs(p - railAt) < 0.0004) return;
      railAt = p;
      var d = p * lap, at = lane.getPointAtLength(d), a = lane.getPointAtLength(Math.max(0, d - 1.5)), b = lane.getPointAtLength(Math.min(lap, d + 1.5));
      var turn = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI + 90;
      car.setAttribute("transform", "translate(" + at.x.toFixed(2) + " " + at.y.toFixed(2) + ") rotate(" + turn.toFixed(1) + ")");
      trace.style.strokeDashoffset = (lap - d).toFixed(1);
    };
    window.addEventListener("scroll", function () { if (!railQueued) { railQueued = true; window.requestAnimationFrame(drive); } }, { passive: true });
    window.addEventListener("resize", drive);
    drive();
  }

  /* ---- motion: smooth scrolling, sections that stack as layers, statements that fill in -- */
  if (!reduce.matches) {
    if (window.Lenis) { try { new window.Lenis({ autoRaf: true, anchors: true, allowNestedScroll: true }); } catch (err) { /* native scrolling still works */ } }
    var pins = Array.prototype.slice.call(document.querySelectorAll(".pin"));
    var says = Array.prototype.slice.call(document.querySelectorAll(".say h3"));
    says.forEach(function (h) {
      var words = h.textContent.split(" ");
      h.textContent = "";
      words.forEach(function (w, i) {
        var sp = document.createElement("span");
        sp.className = "w"; sp.textContent = w;
        h.appendChild(sp);
        if (i < words.length - 1) h.appendChild(document.createTextNode(" "));
      });
    });
    var vh = window.innerHeight, motionQueued = false;
    var measure = function () {
      vh = window.innerHeight;
      pins.forEach(function (p) { p.style.setProperty("--pin-top", Math.min(0, vh - p.offsetHeight) + "px"); });
    };
    var paint = function (all) {
      motionQueued = false;
      pins.forEach(function (p) {
        var next = p.nextElementSibling;
        if (!next) return;
        var c = Math.max(0, Math.min(1, (vh - next.getBoundingClientRect().top) / vh)).toFixed(3);
        if (p.dataset.cover !== c) { p.dataset.cover = c; p.style.setProperty("--cover", c); }
      });
      says.forEach(function (h) {
        var r = h.getBoundingClientRect();
        if (all !== true && (r.bottom < -80 || r.top > vh + 80)) return;
        var q = (vh * 0.88 - r.top) / (vh * 0.4), ws = h.children, n = ws.length;
        for (var i = 0; i < n; i++) ws[i].style.opacity = (0.24 + 0.76 * Math.max(0, Math.min(1, q * n - i))).toFixed(2);
      });
    };
    if (pins.length) {
      root.classList.add("js-stack");
      measure();
      if ("ResizeObserver" in window) { var ro = new ResizeObserver(function () { measure(); paint(true); }); pins.forEach(function (p) { ro.observe(p); }); }
    }
    window.addEventListener("scroll", function () { if (!motionQueued) { motionQueued = true; window.requestAnimationFrame(paint); } }, { passive: true });
    window.addEventListener("resize", function () { measure(); paint(true); });
    paint(true);
  }

  /* ---- footer year ------------------------------------------------------ */
  var y = document.getElementById("year");
  if (y) y.textContent = String(new Date().getFullYear());
})();
