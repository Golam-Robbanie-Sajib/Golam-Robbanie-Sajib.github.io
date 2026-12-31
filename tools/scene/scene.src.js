/* A light scroll scene. Every layer is a picture rendered ahead of time, with its light stored beside its colour,
   so one small drawing pass can move the sun, the water, the lamps and the car. No 3D library. */
(function () {
  "use strict";
  var root = document.documentElement, canvas = document.getElementById("scene");
  if (!canvas) return;
  var gl = canvas.getContext("webgl2", { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: "low-power" });
  if (!gl) return;
  var small = Math.min(window.innerWidth, window.innerHeight) < 600 && window.innerWidth < 900;
  var motion = window.matchMedia("(prefers-reduced-motion: reduce)");

  var VERT = "#version 300 es\nin vec2 p;void main(){gl_Position=vec4(p,0.,1.);}";
  var FRAG = `#version 300 es
precision highp float;
out vec4 frag;
uniform vec2 uRes; uniform float uT, uZoom, uCoast, uMid, uFar, uShore, uRoad, uCloud, uFront, uSpeed, uSpin, uCarX, uLift, uGust;
uniform vec3 uZen, uMidS, uHor, uKey, uAmb, uRim, uHaze, uSunC; uniform float uLamp, uStars, uHazeK, uExp; uniform vec2 uSun; uniform float uMoon;
uniform sampler2D tCloud, tFar, tMid, tCoast, tShore, tRoad, tFront, tRig, tCargo, tShadow; uniform vec3 uLoad; uniform float uRigW;
const float YW = .420;                                   /* the waterline, in screen heights from the bottom */
const vec3 LAMP = vec3(1.55, .92, .42);
float hash(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
vec3 lin(vec3 c){ return c*(c*(c*.305306011+.682171111)+.012522878); }
vec4 tap(sampler2D t, vec2 uv, out vec3 d){
  if (uv.y < 0. || uv.y > 1.) { d = vec3(0); return vec4(0); }
  float h = float(textureSize(t, 0).y)*.5, v = clamp(1.-uv.y, .75/h, 1.-.75/h)*.5;
  vec4 c = textureLod(t, vec2(uv.x, v), 0.); d = textureLod(t, vec2(uv.x, v+.5), 0.).rgb; d *= d; c.rgb = lin(c.rgb); return c;
}
/* one of the three loads: speech, model, apps. They share one picture. */
vec4 load(vec2 uv, float k, out vec3 d){
  if (uv.y < 0. || uv.y > 1. || uv.x < 0. || uv.x > 1.) { d = vec3(0); return vec4(0); }
  float h = float(textureSize(tCargo, 0).y)/6., v = (k+clamp(1.-uv.y, .75/h, 1.-.75/h))/6.;
  vec4 c = textureLod(tCargo, vec2(uv.x, v), 0.); d = textureLod(tCargo, vec2(uv.x, v+.5), 0.).rgb; d *= d; c.rgb = lin(c.rgb); return c;
}
vec3 lit(vec3 c, vec3 d, float key, float rim, float lamp){ return c*(uAmb+uKey*d.r*4.*key)+uRim*d.g*rim+LAMP*d.b*uLamp*lamp; }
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
vec3 back(vec2 q, float detail){
  vec3 col = sky(q), d; vec4 c;
  c = tap(tCloud, vec2((q.x+uCloud)/3.9, (q.y-YW-.02)/.60), d);
  { vec3 k = uKey*(d.r*1.02)+uAmb*c.rgb*1.05+uRim*d.g*.62; k = mix(k, uHaze, .16+.26*smoothstep(.62, .40, q.y)); over(col, k, smoothstep(.02, .95, c.a)*.96); }
  c = tap(tFar, vec2((q.x+uFar)/4.5, (q.y-.371)/.516), d);
  { vec3 k = lit(c.rgb, d, .30, .5, 0.); float hz = clamp(uHazeK*(.86-.55*smoothstep(YW, YW+.22, q.y)), 0., 1.); over(col, mix(k, uHaze, hz), c.a); }
  c = tap(tMid, vec2((q.x+uMid)/4.1, (q.y-.374)/.400), d);
  { vec3 k = lit(c.rgb, d, .34, .8, 0.); float hz = clamp(uHazeK*(.52-.40*smoothstep(YW, YW+.12, q.y)), 0., 1.); over(col, mix(k, uHaze, hz), c.a); }
  return col;
}
void coast(inout vec3 col, vec2 q){
  vec3 d; vec4 c = tap(tCoast, vec2((q.x+uCoast)/6.4, (q.y-.363)/.422), d);
  vec3 k = lit(c.rgb, d, .32, .8, 1.25); float hz = clamp(uHazeK*(.24-.12*smoothstep(YW, YW+.2, q.y)), 0., 1.); over(col, mix(k, uHaze, hz)+LAMP*d.b*uLamp*.5, c.a);
}
void main(){
  vec2 q = gl_FragCoord.xy/uRes.y; q.y = q.y/uZoom+uLift; q.x /= uZoom;
  vec3 col, d; vec4 c;
  if (q.y >= YW) { col = back(q, 1.); coast(col, q); }
  else {
    /* the sea: a rippled mirror of everything above it */
    float dep = YW-q.y, per = 1./(dep+.012);
    vec2 w = vec2((q.x+uCoast)*per*.55, per*1.25); float n = noise(w*vec2(1., 2.2)+vec2(uT*.35, uT*.9))-.5, n2 = noise(w*vec2(2.6, 5.)+vec2(-uT*.5, uT*1.5))-.5;
    float rip = n*.65+n2*.45; vec2 m = vec2(q.x+rip*dep*.55, 2.*YW-q.y+dep*.35+abs(rip)*dep*1.9);
    col = back(m, 0.); vec3 b = col; coast(b, m); col = b;
    float fr = mix(.80, .46, smoothstep(0., .11, dep)); vec3 body = mix(vec3(.012, .085, .125), uHaze*vec3(.18, .42, .50), .42)*(.35+dot(uAmb, vec3(.6)))+uKey*vec3(.004, .035, .04);
    col = mix(body, col, fr); float glit = smoothstep(.16, .52, rip)*exp(-pow((q.x-uSun.x)*(4.5-dep*9.), 2.)); col += uSunC*glit*(.9-.35*uMoon)*smoothstep(0., .02, dep);
    col += (uKey*.10+uAmb*.05)*smoothstep(.30, .55, rip)*smoothstep(.0, .05, dep);
    coast(col, q);
  }
  /* the near shore: palms, trees, grass, with a breath of wind */
  if (q.y < .60 && q.y > .19) {
    float v = (q.y-.208)/.3613; float sw = sin(uT*1.15+(q.x+uShore)*5.)*.55+sin(uT*2.3+(q.x+uShore)*11.)*.25; float bend = max(0., v-.34); 
    c = tap(tShore, vec2((q.x+uShore+sw*uGust*bend*bend*.020)/3.7, v), d); over(col, mix(lit(c.rgb, d, .36, 1., 0.), uHaze, uHazeK*.07), c.a);
  }
  /* the road */
  float fog = 0.;
  if (q.y < .57) {
    float v = (q.y-.02)/.545; vec3 dd; vec4 cc; c = vec4(0); d = vec3(0); float bl = clamp(uSpeed*.010, 0., .028);
    if (v < .010) v = .036;
    for (int i = 0; i < 4; i++) { cc = tap(tRoad, vec2((q.x+uRoad+(float(i)-1.5)*bl)/4.555, v), dd); c += vec4(cc.rgb*cc.a, cc.a)*.25; d += dd*cc.a*.25; }
    vec3 rc = c.rgb/max(c.a, .001), rd = d/max(c.a, .001); vec3 k = lit(rc, rd, .36, .55, 1.); over(col, k, c.a);
    /* lamp heads bloom at night */
    float lx = fract((q.x+uRoad)/4.555*2.)-.5; vec2 lp = vec2(lx*2.2775, q.y-.4495); col += LAMP*uLamp*(.020/(dot(lp, lp)*70.+.03))*.28;
  }
  /* the self-driving platform: shadows, lights on the road, body, turning wheels, and what it carries */
  const float HA = .475, GV = 0.01267, DECK = 0.33256; float cw = uRigW, gy = .0785; vec2 cu = vec2((q.x-uCarX)/cw+.5, (q.y-gy)/(cw*HA)+GV);
  if (cu.x > -.45 && cu.x < 1.6 && cu.y > -.5 && cu.y < 1.) {
    vec2 su = vec2((cu.x-.5)*.8+.5, 1.-((-0.11728)+(cu.y-GV)*HA*.8/.3));
    if (all(greaterThan(su, vec2(0.))) && all(lessThan(su, vec2(1.)))) { vec3 s = texture(tShadow, su).rgb; float kl = dot(uKey, vec3(.33)); col *= 1.-s.r*.78; col *= 1.-s.g*.50*clamp(kl*1.4, 0., 1.)*(1.-s.r); }
    vec2 hb = vec2(cu.x-1.16, (cu.y-GV)*.72); col += col*LAMP*uLamp*5.5*exp(-dot(hb*vec2(3.6, 17.), hb*vec2(3.6, 17.)))*smoothstep(.92, 1.0, cu.x);
    vec2 rb = vec2(cu.x+.01, (cu.y-GV)*.72); col += vec3(.55, .02, .03)*uLamp*.16*exp(-dot(rb*vec2(8., 18.), rb*vec2(8., 18.)));
    float ph = fract((uCarX+uRoad)/4.555*2.)-.5, pass = exp(-pow((ph*2.2775-(cu.x-.5)*cw)*3.4, 2.)); vec4 cs = vec4(0); vec3 ds;
    for (int k = 0; k < 2; k++) {
      vec2 ce = vec2(k == 0 ? 0.21395 : 0.78605, 0.13669), sz = vec2(0.06057, 0.06057/HA), r = (cu-ce)/sz; float rr = length(r);
      if (rr < .955) { int N = uSpeed > .6 ? 7 : 1; float arc = clamp(uSpeed*.16, 0., .62); vec4 acc = vec4(0);
        for (int i = 0; i < 7; i++) { if (i >= N) break; float a = uSpin+(N > 1 ? (float(i)/6.-.5)*arc : 0.); float sa = sin(a), ca = cos(a); vec3 t_; acc += tap(tRig, ce+vec2(ca*r.x-sa*r.y, sa*r.x+ca*r.y)*sz, t_); }
        cs = acc/float(N); }
    }
    c = tap(tRig, cu, ds); if (cs.a > 0.) c.rgb = cs.rgb;
    vec3 tint = cu.x < .07 ? vec3(1.6, .06, .05) : cu.x > .93 ? vec3(1.3, 1.35, 1.5) : vec3(.10, .95, 1.25);
    vec3 k = c.rgb*(uAmb*(1.12+uLamp*.55)+uKey*ds.r*1.44)+uRim*ds.g*1.1+c.rgb*LAMP*uLamp*(.10+.95*pass)*(.35+.65*smoothstep(.1, .6, cu.y))+tint*ds.b*(.35+uLamp*1.4); over(col, k, c.a);
    /* the load rises out of the deck, and sinks back into it when the next one is due */
    for (int j = 0; j < 3; j++) {
      float up = j == 0 ? uLoad.x : j == 1 ? uLoad.y : uLoad.z; if (up < .004 || cu.y < DECK-.075) continue;
      vec2 v = vec2(cu.x, cu.y+(1.-up)*.70); float base = DECK-(j == 2 ? .03 : .0); if (up < .999 && cu.y < base) continue; float glow_ = 1.;
      if (j == 0) { float i = floor((v.x-0.14948)/0.04579+.5); float s = .80+.36*abs(sin(uT*2.3+i*1.7)*cos(uT*1.35+i*.83)); s = mix(1., s, step(.001, uT)); v.y = DECK+(v.y-DECK)/s; }
      if (j == 1) { float w = fract(uT*.42)*1.5-.2; glow_ = .35+3.2*exp(-pow((v.x-(.14+w*.74))*8., 2.)); }
      if (j == 2) glow_ = .85+.15*sin(uT*2.+v.x*9.);
      vec3 dc; vec4 g = load(v, float(j), dc); if (g.a < .004) continue;
      vec3 m = g.rgb*(uAmb*(1.14+uLamp*.9)+uKey*dc.r*1.44)+uRim*dc.g*1.1+g.rgb*LAMP*uLamp*(.08+.8*pass)+(j == 1 ? vec3(.12, .95, 1.25) : vec3(.72, .95, 1.15))*dc.b*glow_*(.30+uLamp*.75); over(col, m, g.a);
    }
  }
  /* out-of-focus grass right at the lens */
  { float v = (q.y+.030)/.200; if (v < 1.) { float s = sin(uT*1.4+(q.x+uFront)*3.)*uGust*v*v*.012; c = tap(tFront, vec2((q.x+uFront+s)/4.545, max(v, .01)), d); over(col, lit(c.rgb, d, .30, .7, 0.)*.82, c.a); } }
  /* film response, then a grain fine enough to hide banding */
  col *= uExp; col = (col*(2.51*col+.03))/(col*(2.43*col+.59)+.14); col = pow(clamp(col, 0., 1.), vec3(1./2.2)); col += (hash(gl_FragCoord.xy+fract(uT)*61.)-.5)/160.;
  frag = vec4(col, 1.);
}`;

  function shader(type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; }
  var prog = gl.createProgram(); gl.attachShader(prog, shader(gl.VERTEX_SHADER, VERT)); var fs = shader(gl.FRAGMENT_SHADER, FRAG); gl.attachShader(prog, fs); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { console.warn("scene:", gl.getShaderInfoLog(fs)); return; }
  gl.useProgram(prog); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(prog, 0, "p"); gl.vertexAttribPointer(gl.getAttribLocation(prog, "p"), 2, gl.FLOAT, false, 0, 0);
  var U = {}; function u(n) { return U[n] || (U[n] = gl.getUniformLocation(prog, n)); }

  /* ---- the pictures ---- */
  var LAYERS = [["tCloud", "clouds", 1], ["tFar", "far", 2], ["tMid", "mid", 1], ["tCoast", "coast", 2], ["tShore", "shore", 1], ["tRoad", "road", 1], ["tFront", "front", 1], ["tRig", "rig", 0], ["tCargo", "cargo", 0], ["tShadow", "shadow", 0]];
  var left = LAYERS.length, failed = false;
  LAYERS.forEach(function (l, i) {
    var im = new Image(); im.decoding = "async";
    im.onload = function () {
      var t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, l[2] === 1 ? gl.REPEAT : l[2] === 2 ? gl.MIRRORED_REPEAT : gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.uniform1i(u(l[0]), i);
      if (--left === 0 && !failed) start();
    };
    im.onerror = function () { failed = true; };
    im.src = "assets/img/scene/" + l[1] + (small && l[1] !== "shadow" ? "-s" : "") + ".avif";
  });

  /* ---- one day, told over the length of the page: hero, three beats, contact ---- */
  var DAY = [
    { zen: [.13, .40, .86], mids: [.40, .70, .95], hor: [.86, .94, .98], key: [1.30, 1.16, .92], amb: [.44, .54, .68], rim: [.10, .10, .08], haze: [.70, .84, .94], sun: [1.0, .93, .78], pos: [.92, .90], lamp: 0, stars: 0, hz: .80, exp: .86, moon: 0 },
    { zen: [.06, .29, .80], mids: [.24, .58, .93], hor: [.72, .89, .98], key: [1.46, 1.34, 1.10], amb: [.42, .53, .68], rim: [.12, .12, .10], haze: [.56, .77, .92], sun: [1.0, .95, .84], pos: [.80, 1.02], lamp: 0, stars: 0, hz: .66, exp: .86, moon: 0 },
    { zen: [.13, .15, .44], mids: [.92, .30, .30], hor: [1.55, .62, .14], key: [.42, .17, .08], amb: [.31, .25, .43], rim: [2.7, 1.12, .36], haze: [1.02, .42, .22], sun: [1.9, .90, .30], pos: [.585, .640], lamp: .30, stars: 0, hz: .62, exp: .88, moon: 0 },
    { zen: [.018, .034, .17], mids: [.13, .10, .30], hor: [.92, .27, .30], key: [.02, .02, .05], amb: [.105, .105, .25], rim: [.55, .20, .32], haze: [.26, .13, .27], sun: [.9, .30, .30], pos: [.60, .33], lamp: .85, stars: .35, hz: .62, exp: 1.0, moon: 0 },
    { zen: [.003, .010, .050], mids: [.008, .036, .105], hor: [.022, .125, .19], key: [.030, .055, .105], amb: [.030, .054, .120], rim: [.12, .20, .34], haze: [.018, .075, .135], sun: [.80, .90, 1.0], pos: [.80, .80], lamp: 1, stars: 1, hz: .55, exp: 1.18, moon: 1 }
  ];
  function mix(a, b, t) { return typeof a === "number" ? a + (b - a) * t : a.map(function (v, i) { return v + (b[i] - v) * t; }); }
  function step(a, b, x) { var t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }
  function ease(t) { return t * t * (3 - 2 * t); }

  var W = 0, H = 0, asp = 1, zoom = 1, anchors = [0, 1], shows = [], shown = -1, cruise = 0, speed = 0, spin = 0, last = 0, raf = 0, lastRoad = 0, paused = false, clock = 0, sway = 0, lift = 0, night = root.getAttribute("data-theme") === "dark", calm = 0, scale = 1, slow = 0, seen = 0;
  function target() {
    var y = window.scrollY, n = anchors.length - 1;
    for (var k = 0; k < n; k++) if (y <= anchors[k + 1] || k === n - 1) return Math.max(0, Math.min(1, (k + (y - anchors[k]) / Math.max(1, anchors[k + 1] - anchors[k])) / n));
    return 0;
  }
  function visible() { var y = window.scrollY, h = window.innerHeight; return shows.some(function (s) { return y + h > s[0] && y < s[1]; }); }
  function draw(p) {
    var f = (night ? .90 + .10 * p : p) * (DAY.length - 1), i = Math.min(DAY.length - 2, Math.floor(f)), t = f - i, A = DAY[i], B = DAY[i + 1], tall = asp < .8;
    function g(k, e) { return mix(A[k], B[k], e ? ease(t) : t); }
    /* the moon rises in its own right instead of the sun sliding back up */
    var pos = g("pos"), moon = 0, sunC = g("sun"); if (i === 3) { moon = t > .35 ? 1 : 0; pos = moon ? [.80, .52 + .28 * ease((t - .35) / .65)] : [.60, .33]; var m = moon ? Math.min(1, (t - .35) / .25) : 1 - t / .35; sunC = (moon ? B.sun : A.sun).map(function (v) { return v * m; }); }
    var wide = asp / zoom, sx = tall ? .72 : pos[0];
    gl.uniform2f(u("uSun"), wide * sx, pos[1] + (tall && !moon && pos[1] > .7 ? .10 * (pos[1] - .7) / .3 : 0)); gl.uniform1f(u("uMoon"), moon); gl.uniform3fv(u("uSunC"), sunC);
    gl.uniform3fv(u("uZen"), g("zen")); gl.uniform3fv(u("uMidS"), g("mids")); gl.uniform3fv(u("uHor"), g("hor")); gl.uniform3fv(u("uKey"), g("key")); gl.uniform3fv(u("uAmb"), g("amb")); gl.uniform3fv(u("uRim"), g("rim")); gl.uniform3fv(u("uHaze"), g("haze"));
    gl.uniform1f(u("uLamp"), g("lamp")); gl.uniform1f(u("uStars"), g("stars")); gl.uniform1f(u("uHazeK"), g("hz")); gl.uniform1f(u("uExp"), g("exp"));
    var focus = tall ? .5 : .66, rigW = tall ? Math.min(.66, wide * .98) : .70, carX = wide * (tall ? .5 : .69) + Math.min(.05, speed * .006) + sway, road = p * 46 + cruise;
    gl.uniform1f(u("uCoast"), 1.30 + 4.50 * p - wide * focus - (tall ? .02 : .13) * ease(Math.max(0, (p - .8) / .2))); gl.uniform1f(u("uMid"), 1.1 + p * 1.9); gl.uniform1f(u("uFar"), .15 + p * .8); gl.uniform1f(u("uCloud"), .35 + p * 1.0 + clock * .0045);
    gl.uniform1f(u("uShore"), .72 + p * 13 + cruise * .30); gl.uniform1f(u("uRoad"), road % 4.555); gl.uniform1f(u("uFront"), (p * 88 + cruise * 1.9) % 4.545);
    gl.uniform1f(u("uSpeed"), speed); gl.uniform1f(u("uSpin"), (road * 13 / .36) % (Math.PI * 2)); gl.uniform1f(u("uCarX"), carX); gl.uniform1f(u("uRigW"), rigW); gl.uniform3f(u("uLoad"), step(.13, .09, p), step(.115, .165, p) * step(.68, .64, p), step(.665, .715, p)); gl.uniform1f(u("uT"), clock); gl.uniform1f(u("uGust"), 1);
    gl.uniform2f(u("uRes"), W, H); gl.uniform1f(u("uZoom"), zoom); gl.uniform1f(u("uLift"), -(tall ? .05 : 0) - lift * ease(Math.max(0, Math.min(1, (p - .86) / .14))));
    gl.drawArrays(gl.TRIANGLES, 0, 3); root.style.setProperty("--world-p", p.toFixed(4)); lastRoad = road;
  }
  function frame(now) {
    raf = 0; var gap = now - last, dt = Math.min(.05, gap / 1000 || .016); last = now;
    if (open_ && ++calm > 50 && gap > 4 && gap < 400) { seen++; slow += gap > 26 ? 1 : 0; if (seen >= 45) { if (slow > 26 && scale > .5) { scale *= .78; measure(); } seen = slow = 0; } } var open_ = visible(), still = motion.matches || paused || !open_, goal = target();
    if (veil(open_)) measure();
    if (shown < 0 || motion.matches) shown = goal;
    var before = shown; shown += (goal - shown) * (1 - Math.exp(-dt * 6.5)); if (Math.abs(goal - shown) < .00004) shown = goal;
    if (!still) { clock += dt; cruise += dt * .62; sway = Math.sin(clock * .5) * .010; }
    var v = still && before === shown ? 0 : Math.abs(shown - before) * 46 / dt + (still ? 0 : .62); speed += (v - speed) * (1 - Math.exp(-dt * 5)); if (motion.matches) speed = 0;
    draw(shown);
    if (!document.hidden && (!still || shown !== goal || speed > .01)) raf = requestAnimationFrame(frame);
  }
  function ask() { if (!raf && started) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  /* on small screens the glass has no live blur, so the picture behind a full pane is simply drawn small and soft */
  var veiled = false;
  function veil(open_) { var v = small && !open_; if (v === veiled) return false; veiled = v; return true; }
  function measure() {
    var max = document.documentElement.scrollHeight - window.innerHeight, list = [0]; shows = [];
    [].forEach.call(document.querySelectorAll(".beat"), function (el) { list.push(Math.min(max, el.getBoundingClientRect().top + window.scrollY)); }); list.push(max); anchors = list;
    [].forEach.call(document.querySelectorAll(".hero,.beat,.contact"), function (el) { var r = el.getBoundingClientRect(), y = r.top + window.scrollY; shows.push([y - 160, y + r.height + 160]); }); shows.push([max - 200, max + 9999]);
    var w = canvas.clientWidth, h = canvas.clientHeight; asp = w / h; zoom = asp < .8 ? .86 : asp < 1.25 ? .92 : 1;
    var foot = document.querySelector(".foot"); lift = foot ? Math.min(.2, foot.offsetHeight / h * .92) / zoom : 0;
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
