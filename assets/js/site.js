/* grsajib.dev — theme, the three-signal panel, tile videos. No dependencies. */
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

  /* ---- tile videos: play in view, never under reduced motion ------------ */
  var videos = Array.prototype.slice.call(document.querySelectorAll("video[data-loop]"));
  if (videos.length) {
    var visible = new Set();
    var sync = function () {
      videos.forEach(function (v) {
        if (visible.has(v) && !reduce.matches && !document.hidden) {
          if (v.preload === "none") v.preload = "auto";
          var p = v.play();
          if (p && p.catch) p.catch(function () { /* autoplay refused: the poster stays */ });
        } else if (!v.paused) {
          v.pause();
        }
      });
    };
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) visible.add(en.target); else visible.delete(en.target); });
        sync();
      }, { rootMargin: "120px 0px", threshold: 0.15 });
      videos.forEach(function (v) { io.observe(v); });
    } else {
      videos.forEach(function (v) { visible.add(v); });
      sync();
    }
    document.addEventListener("visibilitychange", sync);
    if (reduce.addEventListener) reduce.addEventListener("change", sync);
  }

  /* ---- footer year ------------------------------------------------------ */
  var y = document.getElementById("year");
  if (y) y.textContent = String(new Date().getFullYear());
})();
