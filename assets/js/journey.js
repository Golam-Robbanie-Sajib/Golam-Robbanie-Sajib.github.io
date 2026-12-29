/* grsajib.dev — the journey. A circuit runs down the page in the side margins and sweeps across in the gap
   between sections; a car drives it as the page is scrolled. Each section is a stop with a map pin that lights
   up when the car arrives. Start lights, flags and sparks are small live touches. No dependencies.
   The car is an original design in the site's colours. */
(function () {
  "use strict";
  var main = document.getElementById("main");
  if (!main || !document.createElementNS || !main.getBoundingClientRect) return;
  var NS = "http://www.w3.org/2000/svg";
  var STOPS = [];                                                             /* every element with data-stop, in page order */
  var BOARDS = ["Python", "TypeScript", "FastAPI", "Node.js", "TensorFlow", "ONNX", "PostgreSQL", "Kotlin", "React", "Arduino"];   /* trackside boards */
  var ASPHALT = "#454A5C", WHITE = "#FFFFFF", RED = "#E5383B", GRASS = "#36A56F", GRAVEL = "#E6DEC9", SIGNAL = "#1F3FFF", CURRENT = "#00C8F0";

  var CAR =
    '<defs><linearGradient id="jg-body" gradientUnits="userSpaceOnUse" x1="-62" y1="0" x2="62" y2="0"><stop offset="0" stop-color="#9AA8D2"/><stop offset=".22" stop-color="#EEF2FF"/><stop offset=".42" stop-color="#FFFFFF"/><stop offset=".7" stop-color="#DCE3F6"/><stop offset="1" stop-color="#8E9CC8"/></linearGradient>' +
    '<linearGradient id="jg-blue" gradientUnits="userSpaceOnUse" x1="-24" y1="0" x2="24" y2="0"><stop offset="0" stop-color="#1024A8"/><stop offset=".4" stop-color="#4A68FF"/><stop offset=".6" stop-color="#2F4DFF"/><stop offset="1" stop-color="#0E1F96"/></linearGradient>' +
    '<linearGradient id="jg-tyre" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#030408"/><stop offset=".3" stop-color="#2B3042"/><stop offset=".46" stop-color="#565D78"/><stop offset=".66" stop-color="#1B1E2A"/><stop offset="1" stop-color="#030408"/></linearGradient>' +
    '<linearGradient id="jg-wing" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#B4BFE0"/></linearGradient>' +
    '<radialGradient id="jg-helm" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="#C8F4FF"/><stop offset=".45" stop-color="#00C8F0"/><stop offset="1" stop-color="#0079A0"/></radialGradient>' +
    '<filter id="jg-soft" x="-40%" y="-20%" width="190%" height="150%"><feGaussianBlur stdDeviation="7"/></filter></defs>' +
    '<g filter="url(#jg-soft)" opacity=".42" transform="translate(11 15)"><path d="M-40-66-60-46Q-72 40-60 150l16 36h88l16-36Q72 40 60-46L40-66Z"/><rect x="-98" y="-166" width="30" height="58" rx="10"/><rect x="68" y="-166" width="30" height="58" rx="10"/><rect x="-100" y="92" width="38" height="74" rx="12"/><rect x="62" y="92" width="38" height="74" rx="12"/><rect x="-86" y="170" width="172" height="48" rx="5"/><path d="M-94-184Q-58-214-12-218h24Q58-214 94-184v16Q58-194 12-198h-24Q-58-194-94-168Z"/><path d="M-8-236H8Q12-160 22-100l8 48h-60l8-48Q-12-160-8-236Z"/></g>' +
    '<rect x="-78" y="184" width="156" height="32" rx="5" fill="url(#jg-wing)"/><rect x="-74" y="171" width="148" height="14" rx="3" fill="#00C8F0"/><rect x="-74" y="171" width="148" height="4" rx="2" fill="#7FE6FB"/>' +
    '<rect x="-87" y="163" width="11" height="62" rx="3" fill="#F7F9FF"/><rect x="76" y="163" width="11" height="62" rx="3" fill="#C6CFEA"/>' +
    '<rect x="-87" y="212" width="11" height="13" rx="3" fill="#1F3FFF"/><rect x="76" y="212" width="11" height="13" rx="3" fill="#1F3FFF"/>' +
    '<path d="M-40-66-60-46Q-72 40-60 140l22 32h76l22-32Q72 40 60-46L40-66Z" fill="#0B0E1F"/>' +
    '<path d="M-20-140-70-146M-22-112l-48-16M20-140l50-6M22-112l48-16M-26 112l-40 8M-24 146l-42-6M26 112l40 8M24 146l42-6" stroke="#C6CFEA" stroke-width="5" stroke-linecap="round" fill="none"/>' +
    '<rect x="-98" y="-166" width="30" height="58" rx="10" fill="url(#jg-tyre)"/><rect x="68" y="-166" width="30" height="58" rx="10" fill="url(#jg-tyre)"/>' +
    '<rect x="-100" y="92" width="38" height="74" rx="12" fill="url(#jg-tyre)"/><rect x="62" y="92" width="38" height="74" rx="12" fill="url(#jg-tyre)"/>' +
    '<path d="M-94-184Q-58-214-12-218h24Q58-214 94-184v16Q58-194 12-198h-24Q-58-194-94-168Z" fill="url(#jg-wing)"/>' +
    '<path d="M-90-170Q-56-190-18-192M90-170Q56-190 18-192" stroke="#00C8F0" stroke-width="5" fill="none" stroke-linecap="round"/>' +
    '<rect x="-99" y="-197" width="8" height="40" rx="3" fill="#00C8F0"/><rect x="91" y="-197" width="8" height="40" rx="3" fill="#0098BC"/>' +
    '<path d="M-34-60-58-44Q-66 10-54 72-46 114-26 146h52Q46 114 54 72 66 10 58-44L34-60Z" fill="url(#jg-body)"/>' +
    '<path d="M-56-42-38-54-36-45-52-35Z" fill="#05070F"/><path d="M56-42 38-54 36-45 52-35Z" fill="#05070F"/>' +
    '<path d="M-8-236H8Q12-160 22-100l8 48v72h-60v-72l8-48Q-12-160-8-236Z" fill="url(#jg-body)"/><path d="M-8-236H8l1 15h-18Z" fill="#1F3FFF"/>' +
    '<path d="M-24 14Q-14 96-7 170H7Q14 96 24 14Z" fill="url(#jg-blue)"/>' +
    '<path d="M-3-221h6v149h-6Z" fill="#1F3FFF"/><path d="M-3 28h6v138h-6Z" fill="#00C8F0"/><path d="M-6-218h2v140h-2Z" fill="#FFFFFF" opacity=".7"/>' +
    '<rect x="-45" y="-71" width="15" height="7" rx="2" fill="#F7F9FF"/><rect x="30" y="-71" width="15" height="7" rx="2" fill="#C6CFEA"/>' +
    '<path d="M-16-62Q0-74 16-62l1 58Q0 10-17-4Z" fill="#05070F"/><path d="M-16-62Q0-74 16-62l.4 10Q0-64-16.4-52Z" fill="#000" opacity=".5"/>' +
    '<path d="M-12-10Q0-2 12-10l1 18Q0 16-13 8Z" fill="#0B0E1F"/>' +
    '<circle cx="0" cy="-26" r="11.5" fill="url(#jg-helm)"/><path d="M-11-30Q0-42 11-30l-2 4Q0-34-9-26Z" fill="#05070F"/><rect x="-2" y="-27" width="4" height="12" fill="#FFFFFF"/>' +
    '<path d="M0-70v14M0-56Q-19-50-17-6M0-56Q19-50 17-6" stroke="#2B3040" stroke-width="6.5" fill="none" stroke-linecap="round"/><path d="M-1.5-70v14M-1.5-56Q-19-50-18-8" stroke="#6C748E" stroke-width="2" fill="none" stroke-linecap="round"/>' +
    '<ellipse cx="0" cy="14" rx="9" ry="5.5" fill="#05070F"/><rect x="-4" y="212" width="8" height="6" rx="1.5" fill="#1F3FFF"/>' +
    '<g class="journey__sparks"><path d="M-34 232l-10 26M0 236v30M34 232l10 26" stroke="#FFC857" stroke-width="7" stroke-linecap="round" fill="none"/></g>';

  function pick(name, fallback) {
    var v = window.getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    return /^#[0-9a-f]{6}$/i.test(v) ? v : fallback;
  }
  function shade(hex, k) {                                                  /* k > 0 towards white, k < 0 towards black */
    var n = parseInt(hex.slice(1), 16), to = k > 0 ? 255 : 0, a = Math.abs(k), out = "#";
    [n >> 16, (n >> 8) & 255, n & 255].forEach(function (c) { out += ("0" + Math.round(c + (to - c) * a).toString(16)).slice(-2); });
    return out;
  }
  function tint(svg) {                                                      /* repaint the car in the scheme's two colours */
    var c1 = pick("--car", "#1F3FFF"), c2 = pick("--car-2", "#00C8F0");
    if (c1.toUpperCase() === "#1F3FFF" && c2.toUpperCase() === "#00C8F0") return svg;
    var map = { "#1F3FFF": c1, "#4A68FF": shade(c1, 0.22), "#2F4DFF": shade(c1, 0.08), "#1024A8": shade(c1, -0.38), "#0E1F96": shade(c1, -0.45),
                "#00C8F0": c2, "#7FE6FB": shade(c2, 0.5), "#C8F4FF": shade(c2, 0.75), "#0079A0": shade(c2, -0.4), "#0098BC": shade(c2, -0.25) };
    return svg.replace(/#[0-9A-Fa-f]{6}/g, function (h) { return map[h.toUpperCase()] || h; });
  }
  document.addEventListener("scheme:change", function () { window.dispatchEvent(new Event("resize")); });
  document.documentElement.classList.add("js-journey");
  var svg = document.createElementNS(NS, "svg");
  svg.setAttribute("class", "journey"); svg.setAttribute("aria-hidden", "true"); svg.setAttribute("focusable", "false");
  main.appendChild(svg);
  var ys = [], ds = [], yStart = 0, yEnd = 0, lane = null, trace = null, car = null, marks = [], last = -1, queued = false, timer = 0, slide = 0;

  function add(tag, attrs, parent) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    (parent || svg).appendChild(e);
    return e;
  }
  function f(v) { return Math.round(v * 10) / 10; }

  /* A small flag on a pole. cols x rows squares; two colours make it chequered. Each column waves on its own beat. */
  function flag(x, y, dir, cols, rows, s, a, b) {
    var g = add("g", {});
    add("rect", { x: f(x - 0.7), y: f(y - rows * s - 9), width: 1.4, height: f(rows * s + 9), fill: "#2A2D38" }, g);
    for (var c = 0; c < cols; c++) {
      var col = add("g", { class: "journey__wave", style: "--a:" + (0.5 + c * 0.55).toFixed(2) + "px;animation-delay:" + (c * 0.13).toFixed(2) + "s" }, g);
      for (var r = 0; r < rows; r++) {
        add("rect", { x: f(x + (dir > 0 ? c * s : -(c + 1) * s)), y: f(y - rows * s - 9 + r * s), width: f(s + 0.2), height: f(s + 0.2), fill: (r + c) % 2 && b ? b : a }, col);
      }
      add("rect", { x: f(x + (dir > 0 ? c * s : -(c + 1) * s)), y: f(y - rows * s - 9), width: f(s + 0.2), height: f(rows * s + 0.2), fill: "#000", class: "journey__fold", style: "animation-delay:" + (c * 0.13).toFixed(2) + "s" }, col);
    }
  }

  function build() {
    var mr = main.getBoundingClientRect(), top = mr.top + window.scrollY, W = main.clientWidth, H = main.offsetHeight, vh = window.innerHeight;
    var ref = document.querySelector("#work .workhead") || main, hero = document.getElementById("top");
    STOPS = [].map.call(main.querySelectorAll("[data-stop]"), function (el) { return [el, el.getAttribute("data-stop")]; });
    if (!hero) return;
    var margin = Math.max(16, ref.getBoundingClientRect().left);              /* free space at each side of the content */
    var w = Math.max(14, Math.min(21, margin * 0.72));                        /* road width */
    var xl = Math.max(w / 2 + 2.5, Math.min(margin / 2, 64)), xr = W - xl;
    var sway = margin >= 90 ? Math.min(15, margin / 2 - w) : 0;               /* gentle bends where the margin has room */
    var rel = function (el) { var r = el.getBoundingClientRect(); return { top: r.top + window.scrollY - top, bottom: r.bottom + window.scrollY - top }; };
    var run = function (x, ya, yb) {                                          /* down the margin */
      if (!sway || yb - ya < 320) return "V" + f(yb);
      var n = Math.max(2, 2 * Math.round((yb - ya) / 780)), dy = (yb - ya) / n, out = "", sx = x;
      for (var j = 1; j <= n; j++) {
        var nx = x + (j % 2 ? (((j - 1) / 2) % 2 ? -sway : sway) : 0), my = ya + (j - 0.5) * dy;
        out += "C" + f(sx) + " " + f(my) + " " + f(nx) + " " + f(my) + " " + f(nx) + " " + f(ya + j * dy);
        sx = nx;
      }
      return out;
    };

    var x = xr, prevBottom = rel(hero).bottom, y = Math.max(70, Math.min(vh * 0.5 - top, prevBottom - 140));
    var d = "M" + f(x) + " " + f(y - 50) + "V" + f(y), sweeps = [], stops = [], posts = [], boards = [];
    yStart = y;
    for (var i = 0; i < STOPS.length; i++) {
      var sec = STOPS[i][0];
      var box = rel(sec), pad = parseFloat(window.getComputedStyle(sec).paddingTop) || 0;
      var up = sec;                                                           /* the gap starts under whatever sits right above this stop */
      while (up && up !== main && !up.previousElementSibling) up = up.parentElement;
      if (up && up !== main && up.previousElementSibling) prevBottom = rel(up.previousElementSibling).bottom;
      var g0 = prevBottom + 6, g1 = box.top + pad - 4;
      if (g1 - g0 < 90) { var mid = (g0 + g1) / 2; g0 = mid - 45; g1 = mid + 45; }
      var c0 = g0 + 10, c1 = g1 - 38, h = c1 - c0, nx = x === xr ? xl : xr;
      d += run(x, y, c0);
      var sweep = "C" + f(x) + " " + f(c0 + 0.8 * h) + " " + f(nx) + " " + f(c1 - 0.8 * h) + " " + f(nx) + " " + f(c1);
      sweeps.push("M" + f(x) + " " + f(c0) + sweep);
      d += sweep + "V" + f(g1);
      posts.push({ x: x, y: c0, inward: x < W / 2 ? 1 : -1 });
      if (!sec.hasAttribute("data-quiet") && h >= 84) {                       /* room for a board in each free corner of the crossing */
        boards.push({ x: nx, y: c0 - 2, inward: nx < W / 2 ? 1 : -1 });
        boards.push({ x: x, y: c1 - 8, inward: x < W / 2 ? 1 : -1 });
      }
      stops.push({ el: sec, name: STOPS[i][1], x: nx, y: g1 - 6, inward: nx < W / 2 ? 1 : -1 });
      x = nx; y = g1; prevBottom = box.bottom;
    }
    yEnd = Math.max(y + 70, prevBottom - 60);
    d += run(x, y, yEnd) + "V" + f(yEnd + 30);
    var all = sweeps.join("");

    svg.textContent = "";
    svg.setAttribute("width", W); svg.setAttribute("height", H); svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    svg.setAttribute("data-road", f(xr) + " " + f(w + 30));                    /* lets the hero's floating chips keep clear of the road */
    document.dispatchEvent(new Event("journey:built"));
    add("path", { d: all, fill: "none", stroke: GRAVEL, "stroke-width": f(w + 30), "stroke-linecap": "round", pathLength: "1", "stroke-dasharray": ".3 .4 .3" });
    add("path", { d: all, fill: "none", stroke: GRASS, "stroke-width": f(w + 15), "stroke-linecap": "round" });
    add("path", { d: d, fill: "none", stroke: WHITE, "stroke-width": f(w + 3.2), "stroke-linecap": "round", "stroke-linejoin": "round" });
    add("path", { d: all, fill: "none", stroke: WHITE, "stroke-width": f(w + 6) });
    add("path", { d: all, fill: "none", stroke: RED, "stroke-width": f(w + 6), "stroke-dasharray": "5 5" });
    lane = add("path", { d: d, fill: "none", stroke: ASPHALT, "stroke-width": f(w), "stroke-linecap": "round", "stroke-linejoin": "round" });
    add("path", { d: all, fill: "none", stroke: "#15171D", "stroke-opacity": ".3", "stroke-width": f(w * 0.4), pathLength: "1", "stroke-dasharray": ".34 .32 .34" });
    add("path", { d: d, fill: "none", stroke: WHITE, "stroke-opacity": ".5", "stroke-width": f(Math.max(0.9, w * 0.06)), "stroke-dasharray": "5 8" });

    var gx = xr - w / 2, cell = w / 4, r, c;                                  /* start: chequered line, grid slots, lights */
    for (r = 0; r < 2; r++) for (c = 0; c < 4; c++) add("rect", { x: f(gx + c * cell), y: f(yStart - w * 1.25 + r * cell * 0.7), width: f(cell), height: f(cell * 0.7), fill: (r + c) % 2 ? "#15171D" : WHITE });
    add("path", { d: "M" + f(gx + 1.5) + " " + f(yStart + w * 0.95) + "v-3h" + f(w * 0.42) + "v3M" + f(gx + w * 0.5) + " " + f(yStart + w * 2.2) + "v-3h" + f(w * 0.42) + "v3", fill: "none", stroke: WHITE, "stroke-opacity": ".8", "stroke-width": "1" });
    var lw = Math.max(3.4, w * 0.24), px0 = Math.min(xr - lw * 2.5 - 2, W - lw * 5 - 6), py0 = yStart - w * 1.25 - lw - 12;
    add("rect", { x: f(px0 - 2), y: f(py0 - 2), width: f(lw * 5 + 4), height: f(lw + 4), rx: 2, fill: "#15171D" });
    add("rect", { x: f(px0 + lw * 2.5 - 0.8), y: f(py0 + lw + 2), width: 1.6, height: 8, fill: "#15171D" });
    for (c = 0; c < 5; c++) add("circle", { cx: f(px0 + lw * (c + 0.5)), cy: f(py0 + lw / 2), r: f(lw * 0.36), class: "journey__light", style: "animation-delay:" + (0.5 + c * 0.42).toFixed(2) + "s" });

    for (r = 0; r < 2; r++) for (c = 0; c < 4; c++) add("rect", { x: f(x - w / 2 + c * cell), y: f(yEnd + 10 + r * cell * 0.7), width: f(cell), height: f(cell * 0.7), fill: (r + c) % 2 ? "#15171D" : WHITE });
    flag(x + (x < W / 2 ? 1 : -1) * (w / 2 + 7), yEnd + 18, x < W / 2 ? 1 : -1, 6, 4, 3.4, WHITE, "#15171D");   /* the chequered flag */
    boards.forEach(function (b, n) {                                          /* skill boards standing beside the track */
      if (n >= BOARDS.length) return;
      var g = add("g", { class: "journey__board" }), bw = BOARDS[n].length * 6.9 + 18, x0 = b.x + b.inward * (w / 2 + 21) - (b.inward < 0 ? bw : 0);
      add("path", { d: "M" + f(x0 + 9) + " " + f(b.y + 19) + "v7M" + f(x0 + bw - 9) + " " + f(b.y + 19) + "v7", class: "journey__leg" }, g);
      add("rect", { x: f(x0), y: f(b.y), width: f(bw), height: "20", rx: "4" }, g);
      add("text", { x: f(x0 + bw / 2), y: f(b.y + 14), "text-anchor": "middle" }, g).textContent = BOARDS[n];
    });
    posts.forEach(function (p) { flag(p.x + p.inward * (w / 2 + 12), p.y + 8, p.inward, 2, 2, 2.8, "#2DBE6C"); });   /* marshal posts */

    marks = stops.map(function (s) {
      var px = s.x + s.inward * (w / 2 + 13), g = add("g", { class: "journey__pin" });
      add("path", { d: "M" + f(px) + " " + f(s.y) + "c-4.6-6-7-9.4-7-13a7 7 0 0 1 14 0c0 3.6-2.4 7-7 13z" }, g);
      add("circle", { cx: f(px), cy: f(s.y - 13), r: 2.6, fill: WHITE }, g);
      var t = add("text", { x: f(px + s.inward * 11), y: f(s.y - 8), "text-anchor": s.inward > 0 ? "start" : "end" });
      t.textContent = s.name;
      s.pin = g; s.yy = s.y - 14; s.on = null;
      return s;
    });

    trace = add("path", { d: d, fill: "none", stroke: pick("--car-2", CURRENT), "stroke-width": f(Math.max(1.5, w * 0.12)), "stroke-linecap": "round", "stroke-linejoin": "round" });
    var whole = lane.getTotalLength(), yy = -1e9;
    ys = []; ds = [];
    for (var s = 0; s <= whole; s += 5) { var pt = lane.getPointAtLength(s); yy = Math.max(yy, pt.y); ys.push(yy); ds.push(s); }
    trace.setAttribute("stroke-dasharray", f(whole)); trace.setAttribute("stroke-dashoffset", f(whole));
    car = add("g", { class: "journey__car" });
    car.innerHTML = '<g transform="scale(' + (w * 0.82 / 200).toFixed(4) + ')">' + tint(CAR) + "</g>";
    last = -1;
    drive();
  }

  function at(y) {                                                            /* how far along the road the car is when it is level with y */
    var lo = 0, hi = ys.length - 1;
    if (y <= ys[0]) return ds[0];
    if (y >= ys[hi]) return ds[hi];
    while (hi - lo > 1) { var m = (lo + hi) >> 1; if (ys[m] <= y) lo = m; else hi = m; }
    var k = ys[hi] > ys[lo] ? (y - ys[lo]) / (ys[hi] - ys[lo]) : 0;
    return ds[lo] + k * (ds[hi] - ds[lo]);
  }

  function drive() {
    queued = false;
    if (!lane || !ys.length) return;
    var span = document.documentElement.scrollHeight - window.innerHeight;
    var p = span > 0 ? Math.max(0, Math.min(1, window.scrollY / span)) : 0;
    if (Math.abs(p - last) < 0.00012) return;
    var moved = last >= 0;
    last = p;
    svg.classList.toggle("is-go", p > 0.003);
      svg.classList.toggle("is-done", p > 0.985);                           /* the finish flag waves once the car arrives */                                 /* lights out once you set off */
    var y = yStart + p * (yEnd - yStart), d = at(y);
    var pos = lane.getPointAtLength(d), a = lane.getPointAtLength(Math.max(0, d - 2)), b = lane.getPointAtLength(d + 2);
    var ang = Math.atan2(b.y - a.y, b.x - a.x);
    car.setAttribute("transform", "translate(" + pos.x.toFixed(1) + " " + pos.y.toFixed(1) + ") rotate(" + (ang * 180 / Math.PI + 90).toFixed(1) + ")");
    trace.setAttribute("stroke-dashoffset", f(Math.max(0, lane.getTotalLength() - d)));
    if (moved && Math.abs(Math.cos(ang)) > 0.4) {                             /* sparks while it sweeps across */
      car.classList.add("is-sliding");
      window.clearTimeout(slide);
      slide = window.setTimeout(function () { car.classList.remove("is-sliding"); }, 220);
    }
    for (var j = 0; j < marks.length; j++) {
      var on = y >= marks[j].yy;
      if (marks[j].on !== on) {
        marks[j].on = on;
        marks[j].pin.classList.toggle("is-on", on);
        marks[j].el.classList.toggle("is-reached", on);
      }
    }
  }

  function rebuild() { window.clearTimeout(timer); timer = window.setTimeout(build, 120); }
  window.addEventListener("scroll", function () { if (!queued) { queued = true; window.requestAnimationFrame(drive); } }, { passive: true });
  window.addEventListener("resize", rebuild);
  if ("ResizeObserver" in window) new ResizeObserver(rebuild).observe(main);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(rebuild);
  build();
})();
