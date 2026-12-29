/* Preview only: a small bar for trying colour schemes on the real page. */
(function () {
  "use strict";
  var root = document.documentElement;
  var SCHEMES = [["signal", "Signal", "#1F3FFF", "#00C8F0"], ["cobalt", "Cobalt", "#0A3DFF", "#0C0E14"], ["petrol", "Petrol", "#00697A", "#A8E828"],
                 ["ember", "Ember", "#FF5A1F", "#0C1A2B"], ["circuit", "Circuit", "#D7141A", "#FFC400"]];
  var bar = document.createElement("div");
  bar.className = "schemes"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Try a colour scheme");
  function apply(id, save) {
    if (id === "signal") root.removeAttribute("data-scheme"); else { root.setAttribute("data-scheme", id); root.setAttribute("data-theme", "light"); }
    [].forEach.call(bar.children, function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-id") === id ? "true" : "false"); });
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", window.getComputedStyle(root).getPropertyValue("--paper").trim() || "#F4F7FD");
    if (save) { try { localStorage.setItem("scheme", id); } catch (e) { /* private mode */ } }
    document.dispatchEvent(new Event("scheme:change"));
  }
  SCHEMES.forEach(function (s) {
    var b = document.createElement("button");
    b.type = "button"; b.setAttribute("data-id", s[0]);
    var sw = document.createElement("i"); sw.style.background = "linear-gradient(90deg," + s[2] + " 50%," + s[3] + " 50%)";
    b.appendChild(sw); b.appendChild(document.createTextNode(s[1]));
    b.addEventListener("click", function () { apply(s[0], true); });
    bar.appendChild(b);
  });
  document.body.appendChild(bar);
  var start = null;
  try { start = new URLSearchParams(window.location.search).get("scheme") || localStorage.getItem("scheme"); } catch (e) { /* ignore */ }
  var known = SCHEMES.some(function (s) { return s[0] === start; });
  apply(known ? start : "signal", false);
})();
