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
      /* the tabs no longer advance on their own: they change when the visitor picks one */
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

  /* ---- the menu: glass once the page moves, and it marks where you are --- */
  var nav = document.querySelector(".nav");
  if (nav && root.classList.contains("has-scene")) {
    var spots = [].slice.call(nav.querySelectorAll('.nav__links a[href^="#"]')).map(function (a) { return [a, document.querySelector(a.getAttribute("href"))]; });
    var here = function () {
      nav.classList.toggle("is-stuck", window.scrollY > 24);
      var line = window.scrollY + window.innerHeight * 0.4, on = null;
      spots.forEach(function (s) { if (s[1] && s[1].getBoundingClientRect().top + window.scrollY <= line) on = s[0]; });
      spots.forEach(function (s) { if (s[0] === on) s[0].setAttribute("aria-current", "true"); else s[0].removeAttribute("aria-current"); });
    };
    window.addEventListener("scroll", here, { passive: true }); window.addEventListener("resize", here); here();
    /* on phones the theme button moves to the footer, to leave the menu its room */
    var phone = window.matchMedia("(max-width: 560px)"), end = nav.querySelector(".nav__end"), foot = document.querySelector(".foot");
    var place = function () { if (!toggle || !foot) return; if (phone.matches) foot.appendChild(toggle); else end.insertBefore(toggle, end.firstChild); };
    if (phone.addEventListener) phone.addEventListener("change", place);
    place();
    /* and the shorter write-ups open on request */
    var shorts = [].slice.call(document.querySelectorAll(".pairs .case")), slim = window.matchMedia("(max-width: 640px)");
    shorts.forEach(function (c) {
      var b = document.createElement("button"), text = c.querySelector(".case__text"), title = c.querySelector("h3");
      text.id = c.id + "-text"; b.type = "button"; b.className = "more"; b.textContent = "What I did"; b.setAttribute("aria-controls", text.id); b.setAttribute("aria-expanded", "false"); b.setAttribute("aria-label", "What I did: " + title.textContent);
      b.addEventListener("click", function () { b.setAttribute("aria-expanded", String(c.classList.toggle("is-open"))); });
      title.insertAdjacentElement("afterend", b);
    });
    var fold = function () { shorts.forEach(function (c) { c.classList.toggle("has-more", slim.matches); }); window.dispatchEvent(new Event("resize")); };
    if (slim.addEventListener) slim.addEventListener("change", fold);
    fold();
  }

  /* ---- footer year ------------------------------------------------------ */
  var y = document.getElementById("year");
  if (y) y.textContent = String(new Date().getFullYear());
})();
