/* grsajib.dev — the journey. A road runs down the page in the side margins and crosses over in the gap
   between sections; a car drives it as the page is scrolled, and each section is a stop that lights up
   when the car arrives. No dependencies. The car is an original design in the site's colours. */
(function () {
  "use strict";
  var main = document.getElementById("main");
  if (!main || !document.createElementNS || !main.getBoundingClientRect) return;
  var NS = "http://www.w3.org/2000/svg";
  var STOPS = ["#work", "#capabilities", "#together", "#about", "#contact"];
  var ASPHALT = "#262C4F", EDGE = "#F4F7FD", SIGNAL = "#1F3FFF", CURRENT = "#00C8F0";

  /* The car, seen from above and pointing up the page. Drawn 200 units wide, centred on 0,0. */
  var CAR =
    '<path d="M-40-58-60-38Q-72 48-60 158l16 36h88l16-36Q72 48 60-38L40-58Z" fill="#000" opacity=".26" transform="translate(8 10)"/>' +
    '<rect x="-78" y="184" width="156" height="32" rx="5" fill="#0B0E1F"/><rect x="-74" y="210" width="148" height="3.5" fill="#2C3040"/><rect x="-74" y="171" width="148" height="14" rx="3" fill="#1F3FFF"/>' +
    '<rect x="-87" y="163" width="11" height="62" rx="3" fill="#1F3FFF"/><rect x="76" y="163" width="11" height="62" rx="3" fill="#1F3FFF"/>' +
    '<rect x="-87" y="212" width="11" height="13" rx="3" fill="#00C8F0"/><rect x="76" y="212" width="11" height="13" rx="3" fill="#00C8F0"/>' +
    '<path d="M-40-66-60-46Q-72 40-60 140l22 32h76l22-32Q72 40 60-46L40-66Z" fill="#0B0E1F"/>' +
    '<path d="M-20-140-70-146M-22-112l-48-16M20-140l50-6M22-112l48-16M-26 112l-40 8M-24 146l-42-6M26 112l40 8M24 146l42-6" stroke="#0B0E1F" stroke-width="5" stroke-linecap="round" fill="none"/>' +
    '<rect x="-98" y="-166" width="30" height="58" rx="10" fill="#101218"/><rect x="-93" y="-159" width="7" height="44" rx="3.5" fill="#2C3040"/>' +
    '<rect x="68" y="-166" width="30" height="58" rx="10" fill="#101218"/><rect x="86" y="-159" width="7" height="44" rx="3.5" fill="#2C3040"/>' +
    '<rect x="-100" y="92" width="38" height="74" rx="12" fill="#101218"/><rect x="-95" y="100" width="8" height="58" rx="4" fill="#2C3040"/>' +
    '<rect x="62" y="92" width="38" height="74" rx="12" fill="#101218"/><rect x="87" y="100" width="8" height="58" rx="4" fill="#2C3040"/>' +
    '<path d="M-94-184Q-58-214-12-218h24Q58-214 94-184v16Q58-194 12-198h-24Q-58-194-94-168Z" fill="#0B0E1F"/>' +
    '<path d="M-90-170Q-56-190-18-192M90-170Q56-190 18-192" stroke="#00C8F0" stroke-width="5" fill="none" stroke-linecap="round"/>' +
    '<rect x="-99" y="-197" width="8" height="40" rx="3" fill="#1F3FFF"/><rect x="91" y="-197" width="8" height="40" rx="3" fill="#1F3FFF"/>' +
    '<path d="M-34-60-58-44Q-66 10-54 72-46 114-26 146h52Q46 114 54 72 66 10 58-44L34-60Z" fill="#1F3FFF"/>' +
    '<path d="M-58-44Q-66 10-54 72-46 114-26 146h8Q-36 110-42 70-50 12-44-50Z" fill="#1630C9"/><path d="M58-44Q66 10 54 72 46 114 26 146h-8Q36 110 42 70 50 12 44-50Z" fill="#1630C9"/>' +
    '<path d="M-56-42-38-54-36-45-52-35Z" fill="#05070F"/><path d="M56-42 38-54 36-45 52-35Z" fill="#05070F"/>' +
    '<path d="M-8-236H8Q12-160 22-100l8 48v72h-60v-72l8-48Q-12-160-8-236Z" fill="#1F3FFF"/><path d="M-8-236H8l1 15h-18Z" fill="#00C8F0"/>' +
    '<path d="M-24 14Q-14 96-7 170H7Q14 96 24 14Z" fill="#1630C9"/>' +
    '<path d="M-3-221h6v149h-6ZM-3 28h6v138h-6Z" fill="#00C8F0"/>' +
    '<rect x="-45" y="-71" width="15" height="7" rx="2" fill="#1F3FFF"/><rect x="30" y="-71" width="15" height="7" rx="2" fill="#1F3FFF"/>' +
    '<path d="M-16-62Q0-74 16-62l1 58Q0 10-17-4Z" fill="#05070F"/>' +
    '<path d="M-12-10Q0-2 12-10l1 18Q0 16-13 8Z" fill="#0B0E1F"/>' +
    '<circle cx="0" cy="-26" r="11.5" fill="#FFFFFF"/><path d="M-11-30Q0-42 11-30l-2 4Q0-34-9-26Z" fill="#05070F"/><rect x="-2" y="-27" width="4" height="12" fill="#00C8F0"/>' +
    '<path d="M0-70v14M0-56Q-19-50-17-6M0-56Q19-50 17-6" stroke="#3A4052" stroke-width="5.5" fill="none" stroke-linecap="round"/>' +
    '<ellipse cx="0" cy="14" rx="9" ry="5.5" fill="#05070F"/><rect x="-4" y="212" width="8" height="6" rx="1.5" fill="#00C8F0"/>';

  var svg = document.createElementNS(NS, "svg");
  svg.setAttribute("class", "journey"); svg.setAttribute("aria-hidden", "true"); svg.setAttribute("focusable", "false");
  main.appendChild(svg);
  var pieces = [], lap = 0, yStart = 0, yEnd = 0, lane = null, trace = null, car = null, marks = [], last = -1, queued = false, timer = 0;

  function add(tag, attrs) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    svg.appendChild(e);
    return e;
  }
  function f(v) { return Math.round(v * 10) / 10; }

  function build() {
    var mr = main.getBoundingClientRect(), top = mr.top + window.scrollY, W = main.clientWidth, H = main.offsetHeight, vh = window.innerHeight;
    var ref = document.querySelector("#work .split") || main;
    var margin = Math.max(16, ref.getBoundingClientRect().left);              /* free space at each side of the content */
    var w = Math.max(14, Math.min(18, margin * 0.72));                         /* road width */
    var xl = Math.max(w / 2 + 2.5, Math.min(margin / 2, 64)), xr = W - xl;
    var hero = document.getElementById("top");
    if (!hero) return;
    var rel = function (el) { var r = el.getBoundingClientRect(); return { top: r.top + window.scrollY - top, bottom: r.bottom + window.scrollY - top }; };

    var x = xr, prevBottom = rel(hero).bottom, y = Math.max(60, Math.min(vh * 0.5 - top, prevBottom - 120));
    var d = "M" + f(x) + " " + f(y - 44) + "V" + f(y), kerbs = "", len = 0, stops = [];
    pieces = []; yStart = y;
    for (var i = 0; i < STOPS.length; i++) {
      var sec = document.querySelector(STOPS[i]);
      if (!sec) continue;
      var box = rel(sec), pad = parseFloat(window.getComputedStyle(sec).paddingTop) || 0;
      var gapTop = prevBottom, gapBottom = box.top + pad;
      if (gapBottom - gapTop < w + 22) { gapTop -= 14; gapBottom += 14; }
      var yc = (gapTop + gapBottom) / 2, r = Math.max(8, Math.min(30, (gapBottom - gapTop - w) / 2 - 4));
      var nx = x === xr ? xl : xr, dir = nx > x ? 1 : -1;
      pieces.push({ y0: y, y1: yc - r, d0: len, d1: len + (yc - r - y) });   /* straight down the margin */
      len += yc - r - y;
      d += "V" + f(yc - r) + "A" + f(r) + " " + f(r) + " 0 0 " + (dir > 0 ? 0 : 1) + " " + f(x + dir * r) + " " + f(yc) +
           "H" + f(nx - dir * r) + "A" + f(r) + " " + f(r) + " 0 0 " + (dir > 0 ? 1 : 0) + " " + f(nx) + " " + f(yc + r);
      kerbs += "M" + f(x) + " " + f(yc - r) + "A" + f(r) + " " + f(r) + " 0 0 " + (dir > 0 ? 0 : 1) + " " + f(x + dir * r) + " " + f(yc) +
               "M" + f(nx - dir * r) + " " + f(yc) + "A" + f(r) + " " + f(r) + " 0 0 " + (dir > 0 ? 1 : 0) + " " + f(nx) + " " + f(yc + r);
      var cross = Math.PI * r + Math.abs(nx - x) - 2 * r;
      pieces.push({ y0: yc - r, y1: yc + r, d0: len, d1: len + cross });      /* across the gap to the other side */
      len += cross;
      x = nx; y = yc + r; prevBottom = box.bottom;
      stops.push({ el: sec, x: x, y: y + 18, d: len + 18 });
    }
    yEnd = Math.max(y + 60, prevBottom - 54);
    pieces.push({ y0: y, y1: yEnd, d0: len, d1: len + (yEnd - y) });
    len += yEnd - y;
    d += "V" + f(yEnd + 26);
    lap = len;

    svg.textContent = "";
    svg.setAttribute("width", W); svg.setAttribute("height", H); svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    add("path", { d: d, fill: "none", stroke: EDGE, "stroke-width": f(w + 3), "stroke-linecap": "round", "stroke-linejoin": "round" });
    add("path", { d: kerbs, fill: "none", stroke: SIGNAL, "stroke-width": f(w + 4.4), "stroke-dasharray": "4 4" });
    lane = add("path", { d: d, fill: "none", stroke: ASPHALT, "stroke-width": f(w), "stroke-linecap": "round", "stroke-linejoin": "round" });
    add("path", { d: d, fill: "none", stroke: EDGE, "stroke-opacity": ".26", "stroke-width": f(Math.max(0.8, w * 0.055)), "stroke-dasharray": "6 9" });
    var gx = xr - w / 2, cell = w / 4;                                        /* start line and two grid slots */
    add("rect", { x: f(gx), y: f(yStart - w * 1.05), width: f(w), height: 1.4, fill: EDGE });
    add("path", { d: "M" + f(gx + 1.5) + " " + f(yStart + w * 0.9) + "v-3h" + f(w * 0.42) + "v3M" + f(gx + w * 0.5) + " " + f(yStart + w * 2.1) + "v-3h" + f(w * 0.42) + "v3", fill: "none", stroke: EDGE, "stroke-opacity": ".7", "stroke-width": "1" });
    for (var rr = 0; rr < 2; rr++) for (var cc = 0; cc < 4; cc++) {           /* the chequered finish */
      add("rect", { x: f(x - w / 2 + cc * cell), y: f(yEnd + 10 + rr * cell), width: f(cell), height: f(cell), fill: (rr + cc) % 2 ? "#0A1038" : EDGE });
    }
    marks = stops.map(function (s) {
      s.dot = add("circle", { cx: f(s.x), cy: f(s.y), r: f(w * 0.27), fill: ASPHALT, stroke: EDGE, "stroke-width": "1.3", class: "journey__stop" });
      return s;
    });
    trace = add("path", { d: d, fill: "none", stroke: CURRENT, "stroke-width": f(Math.max(1.4, w * 0.11)), "stroke-linecap": "round", "stroke-linejoin": "round", "stroke-opacity": ".9" });
    var whole = lane.getTotalLength();
    trace.setAttribute("stroke-dasharray", f(whole)); trace.setAttribute("stroke-dashoffset", f(whole));
    car = add("g", { class: "journey__car" });
    car.innerHTML = '<g transform="scale(' + (w * 0.82 / 200).toFixed(4) + ')">' + CAR + "</g>";
    last = -1;
    drive();
  }

  function drive() {
    queued = false;
    if (!lane || !pieces.length) return;
    var span = document.documentElement.scrollHeight - window.innerHeight;
    var p = span > 0 ? Math.max(0, Math.min(1, window.scrollY / span)) : 0;
    if (Math.abs(p - last) < 0.00015) return;
    last = p;
    var y = yStart + p * (yEnd - yStart), piece = pieces[pieces.length - 1];
    for (var i = 0; i < pieces.length; i++) if (y <= pieces[i].y1) { piece = pieces[i]; break; }
    var k = piece.y1 > piece.y0 ? Math.max(0, Math.min(1, (y - piece.y0) / (piece.y1 - piece.y0))) : 1;
    var d = piece.d0 + k * (piece.d1 - piece.d0) + 44;                        /* 44: the run-up before the start line */
    var at = lane.getPointAtLength(d), a = lane.getPointAtLength(Math.max(0, d - 2)), b = lane.getPointAtLength(d + 2);
    var turn = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI - 90;
    car.setAttribute("transform", "translate(" + at.x.toFixed(1) + " " + at.y.toFixed(1) + ") rotate(" + (turn + 180).toFixed(1) + ")");
    trace.setAttribute("stroke-dashoffset", f(Math.max(0, lane.getTotalLength() - d)));
    for (var j = 0; j < marks.length; j++) {
      var on = d - 44 >= marks[j].d;
      if (marks[j].on !== on) {
        marks[j].on = on;
        marks[j].dot.setAttribute("fill", on ? CURRENT : ASPHALT);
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
