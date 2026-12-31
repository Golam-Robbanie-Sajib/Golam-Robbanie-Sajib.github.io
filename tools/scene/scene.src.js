/* A light scroll scene. Every layer is a picture rendered ahead of time, with its light stored beside its colour,
   so a few small drawing passes can move the sun, the water and the lamps. Beside the road stand the signal's four
   stages: sound, the pieces it breaks into, a model, and the apps that come out. No 3D library. */
import SIGNAL from "./signal.json";
import * as LAND from "./hills.js";
(function () {
  "use strict";
  var root = document.documentElement, canvas = document.getElementById("scene");
  if (!canvas) return;
  var gl = canvas.getContext("webgl2", { alpha: false, antialias: true, depth: true, stencil: false, powerPreference: "low-power" });
  if (!gl) return;
  var small = Math.min(window.innerWidth, window.innerHeight) < 600 && window.innerWidth < 900;
  var motion = window.matchMedia("(prefers-reduced-motion: reduce)");

  var VERT = "#version 300 es\nin vec2 p;void main(){gl_Position=vec4(p,1.,1.);}";
  var FRAG = `#version 300 es
precision highp float;
out vec4 frag;
uniform vec2 uRes; uniform float uT, uZoom, uCloud, uLift, uCam, uWide; uniform vec3 uLand;
uniform vec3 uZen, uMidS, uHor, uKey, uAmb, uRim, uHaze, uSunC; uniform float uLamp, uStars, uHazeK, uExp; uniform vec2 uSun; uniform float uMoon;
uniform sampler2D tCloud;
const float YW = .420, HOR = ${LAND.HOR}, F = ${LAND.F}, EYE = ${LAND.EYE}, FAR = ${LAND.FAR}.;   /* where the sky's colours start; then the horizon, lens and camera of the land */
float hash(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
vec3 lin(vec3 c){ return c*(c*(c*.305306011+.682171111)+.012522878); }
vec4 tap(sampler2D t, vec2 uv, out vec3 d){
  if (uv.y < 0. || uv.y > 1.) { d = vec3(0); return vec4(0); }
  float h = float(textureSize(t, 0).y)*.5, v = clamp(1.-uv.y, .75/h, 1.-.75/h)*.5;
  vec4 c = textureLod(t, vec2(uv.x, v), 0.); d = textureLod(t, vec2(uv.x, v+.5), 0.).rgb; d *= d; c.rgb = lin(c.rgb); return c;
}
void over(inout vec3 col, vec3 c, float a){ col = mix(col, c, a); }
vec3 sky(vec2 q){
  float h = clamp((q.y-YW)/.58, 0., 1.);
  vec3 c = mix(uHor, uMidS, smoothstep(0., .34, h)); c = mix(c, uZen, smoothstep(.22, 1., h));
  vec2 s = q-uSun; float r = length(s);
  c += uSunC*mix(exp(-r*r*9.)*.20+exp(-r*5.)*.18+exp(-r*16.)*.5, exp(-r*7.)*.10+exp(-r*22.)*.12, uMoon);
  float disc = smoothstep(.0385, .0368, r); vec3 face = uSunC*mix(3.2, .92-.22*noise(s*46.+3.)-.12*noise(s*110.), uMoon);
  c = mix(c, face, disc*step(YW-.05, q.y));
  if (uStars > .01) { vec2 g = q*78.; vec2 i = floor(g); float n = hash(i); vec2 o = vec2(hash(i+7.1), hash(i+3.7))*.7+.15; float tw = .65+.35*sin(uT*(1.+n*2.)+n*60.); c += uStars*smoothstep(.955, 1., n)*smoothstep(.10, .0, length(fract(g)-o))*tw*smoothstep(.02, .3, h)*(1.-disc)*1.3; }
  return c;
}
void main(){
  vec2 q = gl_FragCoord.xy/uRes.y; q.y = q.y/uZoom+uLift; q.x /= uZoom; vec3 col, d;
  if (q.y >= HOR) {
    col = sky(q); vec4 c = tap(tCloud, vec2((q.x+uCloud)/3.9, (q.y-YW-.02)/.60), d);
    vec3 k = uKey*(d.r*1.02)+uAmb*c.rgb*1.05+uRim*d.g*.62; k = mix(k, uHaze, .16+.26*smoothstep(.62, .40, q.y)); over(col, k, smoothstep(.02, .95, c.a)*.96); col = mix(col, uLand, .55*smoothstep(.09, 0., q.y-HOR));
  } else {
    /* the floor: where this pixel meets the ground, in metres */
    float D = F*EYE/max(.0008, HOR-q.y), y = D-FAR, x = (q.x-uWide*.5)*D/F+uCam, px = D/(F*uRes.y*uZoom); vec3 lit = (uAmb*.92+uKey*.50+uRim*.03)*(1.-.45*uLamp), a = vec3(.46, .64, 1.);
    float strip = smoothstep(-3.05-px, -3.05+px, y)*smoothstep(2.3+px, 2.3-px, y); a = mix(a, vec3(.19, .32, .84), strip*.88);
    float lip = smoothstep(.10+px, .10-px, abs(y+3.12)); a = mix(a, vec3(1.), lip*.45); a *= 1.-.10*smoothstep(-3.1, -9., y);
    float kerb = smoothstep(.17+px, .17-px, abs(y-2.05)); a = mix(a, mix(vec3(.93, .96, 1.), vec3(.014, .05, 1.), step(.5, fract(x/6.4))), kerb);
    col = a*lit; float fres = pow(1.-clamp(EYE/length(vec2(D, EYE)), 0., 1.), 3.)*.30*(1.-.6*uLamp); col = mix(col, uHor*.55+uMidS*.35, fres*(1.-kerb));
    col *= mix(1., .62, smoothstep(5.5, 11., y)*smoothstep(13., 11., y));
    /* the signal running along the path */
    float run = fract(x/5.4-uT*.16), dash = smoothstep(.0, .02+px*.2, run)*smoothstep(.58, .56-px*.2, run)*smoothstep(.07+px, .07-px*.5, abs(y+2.1)), halo = smoothstep(.0, .29, run)*smoothstep(.58, .29, run)*exp(-abs(y+2.1)*2.2); col += vec3(0., .62, .95)*(dash*(.30+uLamp*1.1)+halo*uLamp*.10);
    col = mix(col, uLand, 1.-exp(-max(0., D-50.)/430.));
  }
  /* film response, then a grain fine enough to hide banding */
  col *= uExp; col = (col*(2.51*col+.03))/(col*(2.43*col+.59)+.14); col = pow(clamp(col, 0., 1.), vec3(1./2.2)); col += (hash(gl_FragCoord.xy+fract(uT)*61.)-.5)/160.;
  frag = vec4(col, 1.);
}`;

  /* everything that stands on the road, as small quads drawn over the view */
  var QVERT = `#version 300 es
layout(location=0) in vec2 aQ; layout(location=1) in vec2 aUv; layout(location=2) in vec4 aM;
uniform vec2 uRes; uniform float uZoom, uLift; out vec2 q; out vec2 uv; out vec4 m;
void main(){ q = aQ; uv = aUv; m = aM; vec2 s = vec2(aQ.x*uZoom*uRes.y/uRes.x, (aQ.y-uLift)*uZoom); gl_Position = vec4(s*2.-1., 0., 1.); }`;
  var QFRAG = `#version 300 es
precision highp float;
in vec2 q; in vec2 uv; in vec4 m; out vec4 frag;     /* m: what it is, how solid, how lit, where along its element */
uniform float uT, uLamp, uExp; uniform vec3 uKey, uAmb, uRim; uniform sampler2D tSignal, tGround;
const vec3 GLOW = vec3(.55, .85, 1.25);
vec3 lin(vec3 c){ return c*(c*(c*.305306011+.682171111)+.012522878); }
vec3 film(vec3 c){ c *= uExp; c = (c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); return pow(clamp(c, 0., 1.), vec3(1./2.2)); }
void main(){
  if (m.x < .5) {                                    /* its shadow: soft contact, and the sun's */
    vec3 s = texture(tGround, uv).rgb; float kl = dot(uKey, vec3(.33)); float a = 1.-(1.-s.r*.74)*(1.-s.g*.60*clamp(kl*1.4, 0., 1.)*(1.-s.r)); a *= m.y; frag = vec4(vec3(.035, .05, .13)*a, a); return;
  }
  if (m.x < 1.5) { float r = length(uv); float a = exp(-r*r*3.2)*smoothstep(1., .6, r)*m.y*uLamp; frag = vec4(vec3(.20, .40, .62)*a*.5, 0.); return; }   /* light a screen or a model throws on the road */
  vec4 c = texture(tSignal, uv); if (c.a < .004) discard; vec3 d = texture(tSignal, uv+vec2(0., .5)).rgb; d *= d; c.rgb = lin(c.rgb);
  vec3 k = c.rgb*(uAmb*(1.2+uLamp*1.5)+uKey*d.r*1.44)+uRim*d.g*1.2+c.rgb*GLOW*uLamp*.10;
  if (m.x < 2.5) k += vec3(.80, .97, 1.15)*d.b*(.14+uLamp*.95);
  else if (m.x < 3.5) { float w = fract(uT*.36)*1.7-.35, g = exp(-pow((m.w-w)*7., 2.)); k += mix(vec3(.75, .95, 1.15), vec3(.10, .90, 1.25), g*.8)*d.b*(.12+uLamp*.55+g*(1.1+uLamp*1.7)*step(.001, uT)); }
  else if (m.x < 4.5) k = k*mix(.24, 1., m.z)+c.rgb*d.b*(.10+uLamp*.85)*m.z;
  float a = c.a*m.y; frag = vec4(film(k)*a, a);
}`;

  function shader(type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; }
  function program(v, f) {
    var p = gl.createProgram(), fs = shader(gl.FRAGMENT_SHADER, f); gl.attachShader(p, shader(gl.VERTEX_SHADER, v)); gl.attachShader(p, fs); gl.bindAttribLocation(p, 0, "p"); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { console.warn("scene:", gl.getProgramInfoLog(p), gl.getShaderInfoLog(fs)); return null; }
    var at = {}; return { use: function () { gl.useProgram(p); }, u: function (n) { return n in at ? at[n] : (at[n] = gl.getUniformLocation(p, n)); } };
  }
  var view = program(VERT, FRAG), props = program(QVERT, QFRAG), land = program(LAND.VERT, LAND.FRAG); if (!view || !props || !land) return;
  var STEP = 8, MAX = 90, quads = new Float32Array(MAX * 6 * STEP), used = 0;
  var full = gl.createVertexArray(); gl.bindVertexArray(full); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  var list = gl.createVertexArray(), listBuf = gl.createBuffer(); gl.bindVertexArray(list); gl.bindBuffer(gl.ARRAY_BUFFER, listBuf); gl.bufferData(gl.ARRAY_BUFFER, quads.byteLength, gl.DYNAMIC_DRAW);
  [[0, 2, 0], [1, 2, 8], [2, 4, 16]].forEach(function (a) { gl.enableVertexAttribArray(a[0]); gl.vertexAttribPointer(a[0], a[1], gl.FLOAT, false, STEP * 4, a[2]); });
  /* three faces of a bar: front, top, and whichever side is turned to the camera */
  var box = gl.createVertexArray(), rowBuf = gl.createBuffer(), bars = 0, rowsOf = null, table = [gl.createTexture(), gl.createTexture()], built = "";
  gl.bindVertexArray(box); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([[[-1, -1, 0], [1, -1, 0], [1, -1, 1], [-1, -1, 1]], [[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], [[1, -1, 0], [1, 1, 0], [1, 1, 1], [1, -1, 1]]].map(function (f) { return [0, 1, 2, 0, 2, 3].map(function (i) { return f[i]; }); }).flat(2)), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, rowBuf); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(1, 1);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);

  /* ---- the pictures ---- */
  var LAYERS = [["tCloud", "clouds", 1], ["tSignal", "signal", 0], ["tGround", "ground", 0]];
  var left = LAYERS.length, failed = false;
  LAYERS.forEach(function (l, i) {
    var im = new Image(); im.decoding = "async";
    im.onload = function () {
      var t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, l[2] === 1 ? gl.REPEAT : l[2] === 2 ? gl.MIRRORED_REPEAT : gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); [view, props].forEach(function (g) { g.use(); gl.uniform1i(g.u(l[0]), i); });
      if (--left === 0 && !failed) start();
    };
    im.onerror = function () { failed = true; };
    im.src = "assets/img/scene/" + l[1] + (small && l[1] !== "ground" ? "-s" : "") + ".avif";
  });

  /* ---- one day, told over the length of the page: hero, three beats, contact ---- */
  var DAY = [
    { zen: [.13, .40, .86], mids: [.40, .70, .95], hor: [.86, .94, .98], key: [1.30, 1.16, .92], amb: [.44, .54, .68], rim: [.10, .10, .08], haze: [.70, .84, .94], land: [.62, .80, .95], from: [-.485, -.62, .616], dusk: 0, sun: [1.0, .93, .78], pos: [.92, .90], lamp: 0, stars: 0, hz: .80, exp: .86, moon: 0 },
    { zen: [.06, .29, .80], mids: [.24, .58, .93], hor: [.72, .89, .98], key: [1.46, 1.34, 1.10], amb: [.42, .53, .68], rim: [.12, .12, .10], haze: [.56, .77, .92], land: [.56, .76, .95], from: [-.485, -.62, .616], dusk: 0, sun: [1.0, .95, .84], pos: [.80, 1.02], lamp: 0, stars: 0, hz: .66, exp: .86, moon: 0 },
    { zen: [.13, .15, .44], mids: [.92, .30, .30], hor: [1.55, .62, .14], key: [.42, .17, .08], amb: [.31, .25, .43], rim: [2.7, 1.12, .36], haze: [1.02, .42, .22], land: [.62, .27, .30], from: [.849, .451, .276], dusk: 1, sun: [1.9, .90, .30], pos: [.585, .640], lamp: .30, stars: 0, hz: .62, exp: .88, moon: 0 },
    { zen: [.018, .034, .17], mids: [.13, .10, .30], hor: [.92, .27, .30], key: [.02, .02, .05], amb: [.105, .105, .25], rim: [.55, .20, .32], haze: [.26, .13, .27], land: [.19, .095, .25], from: [.70, .30, .65], dusk: 1, sun: [.9, .30, .30], pos: [.60, .33], lamp: .85, stars: .35, hz: .62, exp: 1.0, moon: 0 },
    { zen: [.003, .010, .050], mids: [.008, .036, .105], hor: [.022, .125, .19], key: [.030, .055, .105], amb: [.030, .054, .120], rim: [.12, .20, .34], haze: [.018, .075, .135], land: [.012, .050, .115], from: [.478, -.569, .669], dusk: 0, sun: [.80, .90, 1.0], pos: [.90, .80], lamp: 1, stars: 1, hz: .55, exp: 1.18, moon: 1 }
  ];
  /* What stands where, on a 1440 by 810 page: [element, left, width]. A phone gets one element, large.
     S sound, P pieces, M model, A apps. */
  var CHAIN = [["S", 18, 340], ["P", 349, 320], ["M", 611, 400], ["A", 947, 470]];
  var WIDE = [CHAIN, [["S", 40, 640], ["P", 690, 700]], [["P", 60, 560], ["M", 560, 880]], [["M", -40, 560], ["A", 430, 980]], CHAIN];
  var TALL = [["S", 1.09], ["P", 1.11], ["M", 1.34], ["A", 1.09], ["S", 1.09]];
  var ORDER = { S: 0, P: 1, M: 2, A: 3 }, SPAN = { S: [.066, .934], P: [.072, .911], M: [.172, .849], A: [.092, .955] }, GROUND = .4185;   /* how much of its picture each one fills, and where its picture meets the road */
  var PIECES = SIGNAL.pieces.map(function (p, i) { var x = p[4] + p[6] / 2; return { u: p, x: x, y: p[5] + p[7] / 2, late: x * .21 + (i % 3) * .008, turn: (i % 2 ? 1 : -1) * (i < 5 ? .10 : .5), own: i * 1.7 }; });
  function mix(a, b, t) { return typeof a === "number" ? a + (b - a) * t : a.map(function (v, i) { return v + (b[i] - v) * t; }); }
  function step(a, b, x) { var t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }
  function unit(v) { var l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; }
  function ease(t) { return t * t * (3 - 2 * t); }

  var W = 0, H = 0, H_ = 1, asp = 1, zoom = 1, anchors = [0, 1], shows = [], shown = -1, speed = 0, last = 0, raf = 0, paused = false, clock = 0, sway = 0, lift = 0, stages = [], cover = [], pace = 1, night = root.getAttribute("data-theme") === "dark", calm = 0, scale = 1, slow = 0, seen = 0;
  function target() {
    var y = window.scrollY, n = anchors.length - 1;
    for (var k = 0; k < n; k++) if (y <= anchors[k + 1] || k === n - 1) return Math.max(0, Math.min(1, (k + (y - anchors[k]) / Math.max(1, anchors[k + 1] - anchors[k])) / n));
    return 0;
  }
  function visible() { var y = window.scrollY, h = window.innerHeight; return shows.some(function (s) { return y + h > s[0] && y < s[1]; }); }
  /* how far down the page a moment of the day is, and how far along the road that puts us: things by the road keep to the road */
  function along(p) { var n = anchors.length - 1, f = Math.max(0, Math.min(n - 1e-6, p * n)), k = Math.floor(f); return anchors[k] + (anchors[k + 1] - anchors[k]) * (f - k); }
  function quad(x, y, w, h, u, kind, a, b, c0, c1, turn) {
    if (used >= MAX) return; var o = used++ * 6 * STEP, co = Math.cos(turn || 0), si = Math.sin(turn || 0), cx = x + w / 2, cy = y + h / 2;
    [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]].forEach(function (v) {
      var dx = (v[0] - .5) * w, dy = (v[1] - .5) * h; quads[o++] = cx + dx * co - dy * si; quads[o++] = cy + dx * si + dy * co; quads[o++] = u[0] + u[2] * v[0]; quads[o++] = u[1] + u[3] * (1 - v[1]); quads[o++] = kind; quads[o++] = a; quads[o++] = b; quads[o++] = c0 + (c1 - c0) * v[0];
    });
  }
  function part(e, u, kind, a, b) { quad(e.x + u[4] * e.w, e.y + (GROUND - u[5] - u[7]) * e.w, u[6] * e.w, u[7] * e.w, u, kind, a, b, u[4], u[4] + u[6]); }
  function tiles(e, from, to, wide, solid) {
    PIECES.forEach(function (t) {
      /* hang by name for a while, tip into the model one by one, then come out of the sound again */
      var ph = (clock / 14 + t.late) % 1, x = e.x + t.x * e.w, y = e.y + (GROUND - t.y) * e.w + Math.sin(clock * 1.1 + t.own) * .006 * (clock > 0), k = 1, a = 1, r = Math.sin(clock * .7 + t.own) * t.turn * .5 * (clock > 0), g;
      if (ph > .56 && ph < .69) { g = (ph - .56) / .13; g = g * g * (2.2 - 1.2 * g); if (to[2]) { x += (to[0] - e.x - .5 * e.w) * g; y += .05 * g; } else { x += (to[0] - x) * g; y += (to[1] - y) * g + Math.sin(g * Math.PI) * .07; } k = to[2] ? 1 : 1 - .84 * g; r += g * t.turn * 7; a = to[2] ? 1 : 1 - step(.82, 1, g); }
      else if (ph >= .69 && ph < .70) return;
      else if (ph >= .70 && ph < .85) { g = ease((ph - .70) / .15); if (from[2]) { x -= (e.x + 1.2 * e.w) * (1 - g); y += .05 * (1 - g); } else { x = from[0] + (x - from[0]) * g; y = from[1] + (y - from[1]) * g + Math.sin(g * Math.PI) * .05; } k = from[2] ? 1 : .14 + .86 * g; r -= (1 - g) * t.turn * 6; a = from[2] ? 1 : step(0, .18, g); }
      var w = t.u[6] * e.w * k, h = t.u[7] * e.w * k; if (x + w < 0 || x - w > wide) return; quad(x - w / 2, y - h / 2, w, h, t.u, 5, a * solid, 0, 0, 0, r);
    });
  }
  function group(st, dx, wide, lamp, front, up, yy) {
    var by = {}, shown_ = false;
    st.items.forEach(function (it) { var e = { x: it.x + dx, y: st.y, w: it.w }; if (e.x > wide + .1 || e.x + e.w < -.1) { if (it.id !== "P") return; } else shown_ = true; by[it.id] = e; });
    if (!shown_) { st.age = 0; return; }
    /* step back while a heading or a pane of glass passes in front */
    var high = Math.max.apply(null, st.items.map(function (it) { return it.w; })) * .32, base = H_ - (st.y - up) * zoom * H_, head = base - high * zoom * H_, solid = 1;
    cover.forEach(function (c) { var t = c[0] - yy, b = c[1] - yy; solid = Math.min(solid, c[2] ? step(head + .15 * (base - head), base + 4, t < 0 && b < head ? base + 9 : t) : c[0] - st.at > .75 * H_ ? step(base - 10, base + 40, t) : step(head + 24, head - 12, b)); });
    if (solid < .01) { st.age = 0; return; }
    if (st.age < 9) st.age += front;
    var wake = function (k) { return motion.matches || paused ? 1 : step(.35 + k * .4, .85 + k * .4, st.age); };
    st.items.forEach(function (it) { var e = by[it.id]; if (e) quad(e.x, e.y + (GROUND - .5) * e.w, e.w, e.w / 2, [0, ORDER[it.id] / 4, 1, .25], 0, solid, 0, 0, 0); });
    if (lamp > .02) { if (by.A) [[.17, .17], [.5, .27], [.85, .17]].forEach(function (v, k) { quad(by.A.x + (v[0] - v[1]) * by.A.w, by.A.y - .075 * by.A.w, v[1] * 2 * by.A.w, .15 * by.A.w, [-1, -1, 2, 2], 1, wake(k) * solid, 0, 0, 0); }); if (by.M) quad(by.M.x + .1 * by.M.w, by.M.y - .06 * by.M.w, .82 * by.M.w, .12 * by.M.w, [-1, -1, 2, 2], 1, .55 * solid, 0, 0, 0); }
    if (by.S) SIGNAL.sound.forEach(function (b, i) {
      var f = 1; if (b[8] && clock > 0) f = .72 + .42 * Math.abs(Math.sin(clock * 2.1 + i * 1.7) * Math.cos(clock * 1.25 + i * .83)) + .06 * Math.sin(clock * .8 + i);
      var h = b[7] * by.S.w, y = by.S.y + (GROUND - b[5] - b[7] / 2) * by.S.w; quad(by.S.x + b[4] * by.S.w, y - h * f / 2, b[6] * by.S.w, h * f, b, 2, solid, 0, 0, 0);
    });
    if (by.M) part(by.M, SIGNAL.model, 3, solid, 0);
    if (by.A) [[0, .285], [.285, .72], [.72, 1]].forEach(function (c, k) { var u = SIGNAL.apps, x0 = Math.max(c[0], u[4]), x1 = Math.min(c[1], u[4] + u[6]), f0 = (x0 - u[4]) / u[6], f1 = (x1 - u[4]) / u[6]; part(by.A, [u[0] + u[2] * f0, u[1], u[2] * (f1 - f0), u[3], x0, u[5], x1 - x0, u[7]], 4, solid, wake(k)); });
    if (by.P) { var e = by.P, mid = e.y + .17 * e.w; tiles(e, by.S ? [by.S.x + .84 * by.S.w, by.S.y + .17 * by.S.w, 0] : [-.25 * e.w, mid + .05, 1], by.M ? [by.M.x + .215 * by.M.w, by.M.y + .185 * by.M.w, 0] : [wide + .7 * e.w, mid, 1], wide, solid); }
  }
  function draw(p, dt) {
    var f = (night ? .90 + .10 * p : p) * (DAY.length - 1), i = Math.min(DAY.length - 2, Math.floor(f)), t = f - i, A = DAY[i], B = DAY[i + 1], tall = asp < .8;
    function g(k, e) { return mix(A[k], B[k], e ? ease(t) : t); }
    /* the moon rises in its own right instead of the sun sliding back up */
    var pos = g("pos"), moon = 0, sunC = g("sun"); if (i === 3) { moon = t > .35 ? 1 : 0; pos = moon ? [.90, .52 + .28 * ease((t - .35) / .65)] : [.60, .33]; var m = moon ? Math.min(1, (t - .35) / .25) : 1 - t / .35; sunC = (moon ? B.sun : A.sun).map(function (v) { return v * m; }); }
    var wide = asp / zoom, sx = tall ? .72 : pos[0], focus = tall ? .5 : .66, y = along(p), road = y / H_ * pace + sway, cam = road * LAND.UNIT, lamp = g("lamp"), up = -(tall ? .05 : 0) - lift * ease(Math.max(0, Math.min(1, (p - .86) / .14)));
    [view, props, land].forEach(function (P) {
      P.use(); gl.uniform3fv(P.u("uKey"), g("key")); gl.uniform3fv(P.u("uAmb"), g("amb")); gl.uniform3fv(P.u("uRim"), g("rim")); gl.uniform1f(P.u("uLamp"), lamp); gl.uniform1f(P.u("uExp"), g("exp"));
      gl.uniform1f(P.u("uT"), clock); gl.uniform2f(P.u("uRes"), W, H); gl.uniform1f(P.u("uZoom"), zoom); gl.uniform1f(P.u("uLift"), up); gl.uniform1f(P.u("uCam"), cam); gl.uniform1f(P.u("uWide"), wide); gl.uniform3fv(P.u("uLand"), g("land"));
    });
    view.use(); var u = view.u;
    gl.uniform2f(u("uSun"), wide * sx, pos[1] + (tall && !moon && pos[1] > .7 ? .10 * (pos[1] - .7) / .3 : 0)); gl.uniform1f(u("uMoon"), moon); gl.uniform3fv(u("uSunC"), sunC);
    gl.uniform3fv(u("uZen"), g("zen")); gl.uniform3fv(u("uMidS"), g("mids")); gl.uniform3fv(u("uHor"), g("hor")); gl.uniform3fv(u("uHaze"), g("haze")); gl.uniform1f(u("uStars"), g("stars")); gl.uniform1f(u("uHazeK"), g("hz"));
    gl.uniform1f(u("uCloud"), .35 + p * 1.0 + clock * .0045);
    /* the land first, nearest bars first, so the sky is only worked out where it shows */
    gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.clear(gl.DEPTH_BUFFER_BIT);
    land.use(); gl.uniform3fv(land.u("uSunD"), unit(g("from"))); gl.uniform1f(land.u("uDusk"), g("dusk")); gl.uniform1f(land.u("uPad"), PAD); gl.bindVertexArray(box); gl.drawArraysInstanced(gl.TRIANGLES, 0, 18, bars);
    view.use(); gl.bindVertexArray(full); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.DEPTH_TEST);
    used = 0; if (!veiled) stages.forEach(function (st) { group(st, (st.at - y) / H_ * pace - sway, wide, lamp, dt || 0, up, window.scrollY); });
    props.use(); gl.enable(gl.BLEND); gl.bindVertexArray(list); gl.bindBuffer(gl.ARRAY_BUFFER, listBuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, quads.subarray(0, used * 6 * STEP)); gl.drawArrays(gl.TRIANGLES, 0, used * 6);
    root.style.setProperty("--world-p", p.toFixed(4));
  }
  function frame(now) {
    raf = 0; var gap = now - last, dt = Math.min(.05, gap / 1000 || .016), open_ = visible(), still = motion.matches || paused || !open_, goal = target(); last = now;
    if (open_ && ++calm > 50 && gap > 4 && gap < 400) { seen++; slow += gap > 26 ? 1 : 0; if (seen >= 45) { if (slow > 26 && scale > .5) { scale *= .78; measure(); } seen = slow = 0; } }
    if (veil(open_)) measure();
    if (shown < 0 || motion.matches) shown = goal;
    var before = shown; shown += (goal - shown) * (1 - Math.exp(-dt * 6.5)); if (Math.abs(goal - shown) < .00004) shown = goal;
    if (!still) { clock += dt; sway = Math.sin(clock * .33) * .012; }
    var v = before === shown ? 0 : Math.abs(along(shown) - along(before)) / H_ * pace * 2.2 / dt; speed += (v - speed) * (1 - Math.exp(-dt * 8)); if (motion.matches) speed = 0;
    draw(shown, still ? 0 : dt);
    if (!document.hidden && (!still || shown !== goal || speed > .01)) raf = requestAnimationFrame(frame);
  }
  /* the land is shaped once for this page's length and this screen's width, and again only if those change */
  var PAD = 110;
  function terrain(wide, max) {
    var key = [Math.round(wide * 20), Math.round(pace * 40)].concat(stages.map(function (s) { return Math.round(s.at / H_ * 12); })).join(); if (key === built) return; built = key;
    rowsOf = LAND.rows(small); var inst = []; rowsOf.forEach(function (r, i) { var half = Math.ceil((r[0] + LAND.FAR + r[1]) * wide / 2 / LAND.F / r[1]) + 1; for (var k = -half; k <= half; k++) inst.push(r[0], r[1], i, k); });
    bars = inst.length / 4; gl.bindBuffer(gl.ARRAY_BUFFER, rowBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(inst), gl.STATIC_DRAW);
    var T = LAND.shape(rowsOf, stages.map(function (s) { return s.at / H_ * pace * LAND.UNIT; }), max / H_ * pace * LAND.UNIT + PAD * 2, PAD, Math.min(1.1, wide / 1.7778));
    [T.A, T.B].forEach(function (data, i) { gl.activeTexture(gl.TEXTURE8 + i); gl.bindTexture(gl.TEXTURE_2D, table[i]); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, T.W, T.H, 0, gl.RGBA, gl.FLOAT, data); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); land.use(); gl.uniform1i(land.u(i ? "tB" : "tA"), 8 + i); });
  }
  /* put each group on the road where its heading will be, and keep it clear of the words above it */
  function arrange(max) {
    var h = H_, tall = asp < .8, wide = asp / zoom, k = Math.min(1.12, asp / 1.7778), y0 = window.scrollY, heads = [[".hero__copy", ".hero .panel"], null, null, null, [".contact__copy", ".contact .cta"]], beats = document.querySelectorAll(".beat"), first;
    cover = [];
    [].forEach.call(document.querySelectorAll(".beat__title,.beat__line,.contact__copy,.contact .cta"), function (e) { var r = e.getBoundingClientRect(); cover.push([r.top + y0, r.bottom + y0, 0]); });
    [].forEach.call(document.querySelectorAll("#sheet-a,.band.pin,.glass"), function (e) { var r = e.getBoundingClientRect(); cover.push([r.top + y0, r.bottom + y0, 1]); });
    var old = stages; first = beats[0] ? (beats[0].getBoundingClientRect().top + y0) / h : 1; pace = Math.max(tall ? .62 : 1.3, (wide + .1) / Math.max(.5, first));
    stages = WIDE.map(function (row, i) {
      var beat = beats[i - 1], at = i === 0 ? 0 : i === 4 ? max : Math.min(max, beat.getBoundingClientRect().top + y0), y = tall ? .082 : i % 4 ? .092 : .1086;
      var words = (heads[i] ? heads[i].map(function (s) { return document.querySelector(s); }) : [].slice.call(beat.children)).filter(Boolean).map(function (e) { var r = e.getBoundingClientRect(); return [r.left / h / zoom, r.right / h / zoom, r.bottom + y0 - at]; });
      var up = -(tall ? .05 : 0) - (i === 4 ? lift : 0), floor = h - (y - up) * zoom * h;      /* the road, in pixels from the top */
      var items = (tall ? [TALL[i]] : row).map(function (it) {
        var w = tall ? it[1] * wide : it[2] / 810 / zoom * k, c = tall ? wide / 2 : (it[1] + it[2] / 2) / 1440 * wide, s = SPAN[it[0]], l = c - w / 2 + s[0] * w, r = c - w / 2 + s[1] * w, room = 9;
        words.forEach(function (b) { if (b[0] < r && b[1] > l) room = Math.min(room, (floor - b[2] - 14) / h / zoom); }); w = Math.min(w, room / (it[0] === "P" ? .348 : .322)); return { id: it[0], x: c - w / 2, w: w };
      }).filter(function (it) { return it.w > (tall ? .5 * wide : .12); });
      return { at: at, y: y, items: items, age: old[i] ? old[i].age : 0 };
    });
    terrain(wide, max);
  }
  function ask() { if (!raf && started) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  /* on small screens the glass has no live blur, so the picture behind a full pane is simply drawn small and soft */
  var veiled = false;
  function veil(open_) { var v = small && !open_; if (v === veiled) return false; veiled = v; return true; }
  function measure() {
    var max = document.documentElement.scrollHeight - window.innerHeight, list = [0]; shows = [];
    [].forEach.call(document.querySelectorAll(".beat"), function (el) { list.push(Math.min(max, el.getBoundingClientRect().top + window.scrollY)); }); list.push(max); anchors = list;
    [].forEach.call(document.querySelectorAll(".hero,.beat,.contact"), function (el) { var r = el.getBoundingClientRect(), y = r.top + window.scrollY; shows.push([y - 160, y + r.height + 160]); }); shows.push([max - 200, max + 9999]);
    var w = canvas.clientWidth, h = canvas.clientHeight; H_ = h; asp = w / h; zoom = asp < .8 ? .86 : asp < 1.25 ? .92 : 1;
    var foot = document.querySelector(".foot"); lift = foot ? Math.min(.2, foot.offsetHeight / h * .92) / zoom : 0; arrange(max);
    var dpr = Math.min(window.devicePixelRatio || 1, small ? 1.6 : 1.5), cap = Math.sqrt(2.6e6 / Math.max(1, w * h)); dpr = veiled ? .16 : Math.min(dpr, cap) * scale;
    var nw = Math.round(w * dpr), nh = Math.round(h * dpr); if (nw !== W || nh !== H) { W = canvas.width = nw; H = canvas.height = nh; gl.viewport(0, 0, W, H); }
  }
  var started = false;
  function start() {
    new MutationObserver(function () { var n = root.getAttribute("data-theme") === "dark"; if (n !== night) { night = n; ask(); } }).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
    started = true; measure(); shown = target(); draw(shown); root.classList.add("world-on"); ask();
    window.addEventListener("scroll", ask, { passive: true }); window.addEventListener("resize", function () { measure(); if (visible()) draw(shown < 0 ? target() : shown); ask(); });
    document.addEventListener("visibilitychange", ask); if ("ResizeObserver" in window) new ResizeObserver(function () { measure(); ask(); }).observe(document.body);
    motion.addEventListener && motion.addEventListener("change", ask);
    var b = document.getElementById("motion"); if (b && !motion.matches) { b.hidden = false; b.addEventListener("click", function () { paused = !paused; b.setAttribute("aria-pressed", String(paused)); b.lastElementChild.textContent = paused ? "Play motion" : "Pause motion"; b.classList.toggle("is-paused", paused); ask(); }); }
  }
  canvas.addEventListener("webglcontextlost", function (e) { e.preventDefault(); root.classList.remove("world-on"); started = false; });
})();
