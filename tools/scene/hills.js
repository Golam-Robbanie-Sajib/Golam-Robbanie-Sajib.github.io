/* The land behind the page: sound as a landscape. Each bar is one instance; its height comes from a small table that is
   worked out once, with the shade between bars and the shadows they throw. The drawing itself is a few thousand boxes. */
export const F = 2.975, HOR = .5802, EYE = 6.5, FAR = 41, UNIT = FAR / F;      /* lens, horizon, camera height and distance; one screen height of road, in metres */
var FORM = { _: [], s: [[.80, .20, 1], [.55, .16, .5]], a: [[.10, .06, 1], [.26, .07, .95], [.52, .08, .55]], j: [[.08, .06, .5], [.45, .12, .8], [.68, .10, .5]], i: [[.05, .05, .9], [.50, .07, .95], [.66, .08, .7]], b: [[.05, .06, .8], [.2, .08, .25]] }, SEQ = "_ssaaajjiiibb_";
/* the mountains, placed for each heading: [sideways, distance, width, depth, height] in metres */
var PEAKS = [
  [[-31, 112, 9, 34, 17], [-18, 122, 16, 40, 9], [10, 112, 8.5, 30, 15.5], [-4, 128, 10, 36, 8], [47, 150, 8, 24, 8]],
  [[28, 118, 9, 34, 17], [12, 122, 13, 36, 9.5], [42, 132, 10, 30, 11], [-34, 150, 12, 30, 8]],
  [[-29, 124, 9, 34, 12.5], [9, 112, 8.5, 32, 15.5], [24, 126, 14, 36, 9.5], [46, 140, 9, 28, 10]],
  [[40, 116, 10, 34, 15.5], [22, 126, 9, 30, 9], [48, 142, 10, 30, 12], [-30, 146, 14, 34, 8]],
  [[24, 114, 9.5, 34, 16.5], [39, 130, 9, 30, 13.5], [8, 134, 12, 34, 8.5], [-32, 150, 12, 30, 7]]
];
function fract(v) { return v - Math.floor(v); }
function hash(x, y) { return fract(Math.sin(x * 127.1 + y * 311.7) * 43758.5453); }
function noise(x, y) { var i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v; }
function ramp(a, b, x) { var t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }
function voice(x, f) {
  var t = fract(x / 172 + .5) * SEQ.length, i = Math.floor(t), u = ramp(.25, .75, t - i), q = 0;
  [[SEQ[i], 1 - u], [SEQ[(i + 1) % SEQ.length], u]].forEach(function (c) { FORM[c[0]].forEach(function (g) { var d = (f - g[0]) / g[1]; q += c[1] * g[2] * Math.exp(-d * d); }); });
  return q;
}
export function rows(small) { var out = [], y = 11, grow = small ? 1.18 : 1; while (y < 245) { var c = (.95 + y * .0085) * grow; out.push([y, c]); y += c; } return out; }
/* stages: camera positions in metres; spread: how much of the wide layout's sideways room this screen has */
export function shape(R, stages, length, pad, spread) {
  var cols = R.map(function (r) { return Math.ceil(length / r[1]); }), W = Math.max.apply(null, cols), n = R.length, A = new Float32Array(W * n * 4), B = new Float32Array(W * n * 4), rowAt = [];
  for (var m = 0; m < 260; m++) { var b = 0; for (var r = 0; r < n; r++) if (R[r][0] <= m) b = r; rowAt.push(b); }
  for (r = 0; r < n; r++) {
    var y = R[r][0], cell = R[r][1], f = (y - 11) / 234;
    for (var i = 0; i < cols[r]; i++) {
      var x = (i + .5) * cell - pad, e = voice(x * 1.15 + 8 * Math.sin(y * .013) + 14, Math.min(1, f * 1.25)), n1 = noise(x * .20 + 40, y * .14), s = hash(i * 1.7 + .3, r * 2.3 + .7), h = 3.5 * ramp(.10, .62, f) * Math.pow(Math.min(1.1, e), 1.35) * (.5 + n1);
      stages.forEach(function (c, k) { PEAKS[k].forEach(function (p) { var dx = (x - c - p[0] * spread) / (p[2] * Math.max(.62, spread)), dy = (y - p[1]) / p[3]; if (dx * dx < 9 && dy * dy < 9) h += p[4] * .80 * Math.exp(-dx * dx - dy * dy) * (.74 + .42 * n1); }); });
      h = h * (.91 + .18 * s) + .14 + .16 * s + 1.7 * (1 - ramp(.15, .5, f)) * Math.max(0, noise(x * .17 + 9, y * .11 + 31) - .40);
      var o = (r * W + i) * 4; A[o] = h; A[o + 1] = ramp(.30, .70, noise(x * .032 + 4, y * .024 + 9)); A[o + 2] = hash(i + .5, r + 91.3); A[o + 3] = s;
    }
  }
  function at(x, y) { if (y < 11 || y > 244) return 0; var r = rowAt[Math.floor(y)], i = Math.floor((x + pad) / R[r][1]); return i < 0 || i >= cols[r] ? 0 : A[(r * W + i) * 4]; }
  function reach(x, y, sx, sy, sz, step, count) { var l = Math.hypot(sx, sy), z = 0; for (var k = 1; k <= count; k++) { var d = step * k; z = Math.max(z, at(x + sx / l * d, y + sy / l * d) - sz / l * d); } return z; }
  for (r = 0; r < n; r++) for (i = 0; i < cols[r]; i++) {
    y = R[r][0]; cell = R[r][1]; x = (i + .5) * cell - pad; o = (r * W + i) * 4; h = A[o];
    var over = 0; [[cell, 0], [-cell, 0], [0, cell], [0, -cell]].forEach(function (d) { over += Math.max(0, Math.min(1.5, (at(x + d[0], y + d[1]) - h) / cell)); });
    B[o] = at(x, y - cell); B[o + 1] = 1 - .16 * over; B[o + 2] = reach(x, y, -.485, -.62, .616, cell * .9, 10); B[o + 3] = reach(x, y, .849, .451, .276, cell * 1.3, 14);
  }
  return { W: W, H: n, A: A, B: B };
}
export const VERT = `#version 300 es
precision highp float; precision highp sampler2D;
layout(location=0) in vec3 aBox; layout(location=1) in vec4 aRow;      /* corner of a face; row depth, cell size, row number, place in the row */
uniform sampler2D tA, tB; uniform float uCam, uPad, uWide, uZoom, uLift, uT; uniform vec2 uRes;
out vec3 vP; out vec3 vN; flat out vec4 vA; flat out vec4 vB; flat out vec2 vC;
const vec3 N[3] = vec3[3](vec3(0,-1,0), vec3(0,0,1), vec3(1,0,0));
void main(){
  float y = aRow.x, c = aRow.y; float ix = floor((uCam+uPad)/c)+aRow.w; ivec2 id = ivec2(int(ix), int(aRow.z)); if (ix < 0. || id.x >= textureSize(tA, 0).x) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vA = texelFetch(tA, id, 0); vB = texelFetch(tB, id, 0); if (vA.x <= 0.) { gl_Position = vec4(2., 2., 2., 1.); return; } float x = (ix+.5)*c-uPad;
  /* the peaks answer the sound: a level that keeps moving, passed along from bar to bar */
  float big = smoothstep(2.5, 11., vA.x); vA.x *= 1.+step(.001, uT)*big*(.085*sin(uT*1.9-x*.42+y*.05)+.055*sin(uT*3.1+vA.w*6.28));
  int f = gl_VertexID/6; vN = N[f]; float face = f == 2 && x > uCam ? -1. : 1.; vN.x *= face; vec3 p = vec3(aBox.x*face*.5*c*.78, aBox.y*.5*c*.78, aBox.z*vA.x); vP = vec3(aBox.x*face*.5, p.z, aBox.y*.5); vC = vec2(c, y);
  float D = y+p.y+${FAR}.; vec2 q = vec2(uWide*.5+${F}*(x+p.x-uCam)/D, ${HOR}+${F}*(p.z-${EYE})/D); vec2 s = vec2(q.x*uZoom*uRes.y/uRes.x, (q.y-uLift)*uZoom)*2.-1.;
  gl_Position = vec4(s*D, (D-60.)/320.*D, D);
}`;
export const FRAG = `#version 300 es
precision highp float;
in vec3 vP; in vec3 vN; flat in vec4 vA; flat in vec4 vB; flat in vec2 vC; out vec4 frag;
uniform vec3 uKey, uAmb, uRim, uLand, uSunD; uniform float uDusk, uLamp, uExp, uT;
vec3 lin(vec3 c){ return c*(c*(c*.305306011+.682171111)+.012522878); }
void main(){
  float h = vA.x, c = vC.x, t = min(1., h/12.5), z = vP.y, b = c*.11, D = vC.y+${FAR}.;
  vec3 SIG = lin(vec3(.122, .247, 1.)), top = mix(lin(vec3(0., .784, .941)), lin(vec3(.416, .231, 1.)), vA.y), col = mix(lin(vec3(.70, .83, 1.)), lin(vec3(.66, .765, 1.)), smoothstep(0., .22, t));
  col = mix(col, lin(vec3(.50, .616, 1.)), smoothstep(.2, .48, t)); col = mix(col, SIG, smoothstep(.42, .78, t)); vec3 tip = mix(col, top, max(smoothstep(.34, .66, t), .22*smoothstep(.05, .3, t)));
  float hh = c*(.30+.45*t), cap = t > .2 ? smoothstep(h-hh-.02*c, h-hh+.02*c, z) : 0., seam = t > .2 ? smoothstep(.05*c, .0, abs(z-(h-hh))) : 0.; if (vN.z > .5) { cap = t > .2 ? 1. : 0.; seam = 0.; } col = mix(col, tip, cap);
  /* soft edges: near a corner the surface leans the way it would on a rounded bar */
  vec3 n = vN; float up = vN.z > .5 ? 0. : smoothstep(b, 0., h-z), side = smoothstep(b, 0., (.5-abs(vN.x == 0. ? vP.x : vP.z))*c*.78); n = normalize(n+vec3(0., 0., 1.)*up*1.1+(vN.x == 0. ? vec3(sign(vP.x), 0., 0.) : vec3(0.))*side*.7);
  float open_ = vN.z > .5 ? vB.y : mix(.34, 1., clamp((z-vB.x*.97)/(c*1.25), 0., 1.)); open_ *= 1.-.45*seam; if (vN.x != 0.) open_ *= .62;
  float shade = mix(smoothstep(-.35, .35, z-vB.z), smoothstep(-.5, .5, z-vB.w), uDusk), sun = max(0., dot(n, uSunD))*shade;
  vec3 k = col*(uAmb*open_*(.80+.28*n.z)*(1.-.25*uLamp)+uKey*sun*.98+uRim*sun*.34*uDusk);
  /* light of their own: the caps after dark, and a few quiet bars that blink */
  float hot = step(.36, vA.z)*smoothstep(.26, .38, t)*cap, wave = .72+.28*sin(uT*1.6-vA.w*9.+vC.y*.06), dot_ = step(.965, vA.z)*step(t, .2)*(vN.z > .5 ? 1. : 0.)*(.55+.45*sin(uT*1.3+vA.w*40.));
  k += tip*hot*(.10+uLamp*1.05*wave)*(.8+.2*open_)+top*dot_*uLamp*.85;
  k = mix(k, uLand, 1.-exp(-max(0., D-50.)/430.)); k *= uExp; k = (k*(2.51*k+.03))/(k*(2.43*k+.59)+.14); frag = vec4(pow(clamp(k, 0., 1.), vec3(1./2.2)), 1.);
}`;
