/* Panels that wake from manga into anime. Every layer is one drawing in three parts: ink, tone level, colour.
   The dots are drawn here at screen size, so they stay crisp on any phone and can swell into colour. */
(function () {
  'use strict';
  var TOP = 'precision highp float;varying vec2 v;uniform sampler2D uC,uI,uT,uG;uniform vec2 uRes,uScale,uOff,uSrc;uniform vec4 uRect;uniform vec3 uWav,uFlow;uniform float uP,uK,uPx,uTime,uSky,uBand,uRain,uMote,uGlow;const vec3 INK=vec3(.043,.063,.188);const vec3 PAPER=vec3(.984,.988,1.);float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}';
  var VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;v.y=1.-v.y;gl_Position=vec4(p,0.,1.);}';
  var UV = 'vec2 uv=(v-.5)*uScale+.5+uOff;uv.y+=uWav.x*(sin(uv.x*uWav.y+uTime*uWav.z)+.6*sin(uv.x*uWav.y*.47-uTime*uWav.z*.7));';
  var CUT = UV + 'vec2 cv=(uv-uRect.xy)/(uRect.zw-uRect.xy);if(uSky<.5&&(cv.x<0.||cv.y<0.||cv.x>1.||cv.y>1.))discard;vec4 c=texture2D(uC,cv);float al=uSky>.5?1.:smoothstep(.06,.94,c.a);if(al<.003)discard;';
  var INKF = TOP + [
    'float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}',
    'float dot45(vec2 px,float pitch,float lev){vec2 q=mat2(.7071,-.7071,.7071,.7071)*px/pitch;q-=floor(q)+.5;float d=length(q)*pitch;float r=(lev<.62?sqrt(max(lev,0.)/3.14159):mix(.4442,.76,(lev-.62)/.38))*pitch;return lev<.012?0.:/*DOT*/clamp(r-d+.5,0.,1.);}',
    'void main(){' + CUT + 'vec2 px=v*uRes/uPx;float ink=texture2D(uI,cv).r,lev=texture2D(uT,cv).r;',
    ' float k=0.;if(uK>0.){vec2 as=vec2(uRes.x/uRes.y,1.);float d=distance(v*as,uSrc*as)/length(as);d+=(ns(px/70.)-.5)*.10+(ns(px/19.)-.5)*.03;k=clamp((uK*(1.15+uBand)-d)/uBand,0.,1.);}',
    ' float grow=smoothstep(.0,.82,k);float l2=lev+(1.-lev)*grow;float dm=dot45(px,5.2,l2);dm=mix(dm,1.,smoothstep(.80,1.,k));',
    ' vec3 dc=mix(INK,c.rgb,smoothstep(.02,.34,k));vec3 m=mix(PAPER,dc,dm*mix(.94,1.,k));',
    ' float keep=ink*(1.-smoothstep(.45,1.,k));m=mix(m,mix(INK,c.rgb,smoothstep(.55,1.,k)),keep);',
    ' float fr=smoothstep(0.,.10,k)*smoothstep(.34,.10,k);m=mix(m,vec3(.62,.93,1.),fr*.42*(1.-ink));',
    ' gl_FragColor=vec4(m*al,al);}'].join('\n');
  var COLF = TOP + 'void main(){' + CUT + 'gl_FragColor=vec4(c.rgb*al,al);}';
  var AIRF = TOP + [
    'void main(){' + UV + 'vec3 g=vec3(0.);float a=0.;vec2 px=v*uRes/uPx;',
    ' if(uGlow>0.){vec2 gv=(uv-uRect.xy)/(uRect.zw-uRect.xy);if(gv.x<0.||gv.y<0.||gv.x>1.||gv.y>1.)discard;g=texture2D(uG,gv).rgb*uGlow;if(uFlow.z>0.){vec2 as=vec2(uRes.x/uRes.y,1.);float d=distance(v*as,uSrc*as);float w=.5+.5*sin(d*uFlow.x-uTime*uFlow.y);g*=1.-uFlow.z+uFlow.z*2.4*w*w*w;}}',
    ' if(uRain>0.){for(int i=0;i<3;i++){float f=float(i);float sz=mix(1.,2.1,f*.5);vec2 q=vec2(px.x+px.y*.19,px.y)/sz;float c=floor(q.x/15.);float s=h1(vec2(c,f*7.));float t=floor(uTime*12.)/12.;float y=fract(q.y/520.+s*9.-t*(1.5+s*.6));float w=smoothstep(.0,.02,y)*smoothstep(.16+.1*s,.02,y);float x=abs(fract(q.x/15.)-.5)*15.;a+=step(.72,h1(vec2(c*3.1,f)))*w*clamp(.9-x,0.,1.)*(.34+.2*f);}}',
    ' vec3 rc=mix(INK,vec3(.78,.9,1.),uP);a*=uRain*mix(.55,.5,uP);vec3 mo=vec3(0.);',
    ' if(uMote>0.){for(int i=0;i<2;i++){float f=float(i);vec2 q=px/mix(120.,76.,f)+vec2(uTime*(.05+.03*f),-uTime*(.09+.04*f));vec2 id=floor(q);vec2 o=vec2(h1(id+f),h1(id+9.3+f))*.7+.15;float r=mix(.012,.030,h1(id+3.1));float d=length(fract(q)-o);mo+=vec3(1.,.93,.78)*smoothstep(r,r*.2,d)*step(.58,h1(id+5.7))*(.45+.55*sin(uTime*1.1+h1(id)*6.28));}mo=max(mo,0.)*uMote*.55;}',
    ' gl_FragColor=vec4(g+mo+rc*a,a);}'].join('\n');
  function sm(a, b, x) { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); }

  /* ---- loading: download early, unpack in a worker, hand pictures to the graphics card a few at a time ---- */
  var PK = window.WAKE_MAP || {}, DIR = window.WAKE_DIR || '', SHEET = {}, WAIT = {}, JOB = {}, GPU = [], WARM = {}, wk = null, pumping = false;
  Object.keys(PK).forEach(function (n) { (SHEET[PK[n][0]] = SHEET[PK[n][0]] || []).push([n].concat(PK[n].slice(1, 5))); });
  function slot(n) { return WAIT[n] || (WAIT[n] = (function () { var s = {}; s.p = new Promise(function (a, b) { s.ok = a; s.no = b; }); s.p.catch(function () { }); return s; })()); }
  function main(file, blob) {
    return createImageBitmap(blob).then(function (sh) { return SHEET[file].reduce(function (p, c) { return p.then(function () { return createImageBitmap(sh, c[1], c[2], c[3], c[4], { premultiplyAlpha: 'none' }); }).then(function (b) { slot(c[0]).ok(b); }); }, Promise.resolve()).then(function () { sh.close && sh.close(); }); }).catch(function (x) { SHEET[file].forEach(function (c) { slot(c[0]).no(x); }); });
  }
  try {
    wk = new Worker(DIR + 'decode.js');
    wk.onmessage = function (e) { var m = e.data, j = JOB[m.id]; if (m.bmp) { if (j) slot(m.name).ok(m.bmp); else m.bmp.close(); } else if (m.fail && j) main(m.id, j.blob); if (m.done && j) j.blob = null; };
    wk.onerror = function () { var w = wk; wk = null; w && w.terminate(); Object.keys(JOB).forEach(function (f) { if (JOB[f].blob) main(f, JOB[f].blob); }); };
  } catch (x) { wk = null; }
  function fetchSheet(file, hot) {
    if (JOB[file]) return; var j = JOB[file] = {}, pre = window.WAKE_PRE && window.WAKE_PRE[file]; if (pre) delete window.WAKE_PRE[file]; WARM[file] = 1;
    (pre || fetch(DIR + file, { priority: hot ? 'high' : 'low' })).then(function (r) { if (!r.ok) throw new Error(file + ' ' + r.status); return r.blob(); }).then(function (b) { j.blob = b; if (wk) wk.postMessage({ id: file, blob: b, cuts: SHEET[file] }); else main(file, b); }).catch(function (x) { SHEET[file].forEach(function (c) { slot(c[0]).no(x); }); delete JOB[file]; });
  }
  function img(n, hot) { fetchSheet(PK[n][0], hot); return slot(n).p; }
  function pump() { var t = performance.now(); do { var f = GPU.shift(); if (f) f(); } while (GPU.length && performance.now() - t < 4); if (GPU.length) requestAnimationFrame(pump); else pumping = false; }
  function onGpu(f, hot) { return new Promise(function (ok, no) { var g = function () { try { ok(f()); } catch (x) { no(x); } }; if (hot) GPU.unshift(g); else GPU.push(g); if (!pumping) { pumping = true; requestAnimationFrame(pump); } }); }

  /* ---- a few drawing surfaces, shared by all scenes: shaders are built once, early ---- */
  var POOL = [], MAX = window.WAKE_V === 'p' ? 3 : 4, dead = false;
  function Surface() {
    var cv = document.createElement('canvas'); cv.setAttribute('aria-hidden', 'true'); var gl = cv.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'high-performance' }); if (!gl) { dead = true; return null; }
    function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }
    function prog(fs) { var pr = gl.createProgram(), U = { pr: pr }; gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs)); gl.bindAttribLocation(pr, 0, 'p'); gl.linkProgram(pr); return U; }
    function ready(U) { if (!gl.getProgramParameter(U.pr, gl.LINK_STATUS)) throw new Error('shader: ' + gl.getProgramInfoLog(U.pr)); gl.useProgram(U.pr); 'uC uI uT uG uRes uScale uOff uSrc uWav uFlow uP uK uPx uTime uSky uBand uRain uMote uGlow uRect'.split(' ').forEach(function (n) { U[n] = gl.getUniformLocation(U.pr, n); }); ['uC', 'uI', 'uT', 'uG'].forEach(function (n, i) { gl.uniform1i(U[n], i); }); }
    var s = { cv: cv, gl: gl, INK: prog(INKF), COL: prog(COLF), AIR: prog(AIRF), owner: null }; [s.INK, s.COL, s.AIR].forEach(ready);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.enable(gl.SCISSOR_TEST);
    cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); var o = s.owner; POOL.splice(POOL.indexOf(s), 1); if (o) { s.lost = true; o.drop(); } });
    POOL.push(s); return s;
  }
  function take(o) { for (var i = 0; i < POOL.length; i++) if (!POOL[i].owner) { POOL[i].owner = o; return POOL[i]; } if (POOL.length < MAX && !dead) { var s = Surface(); if (s) s.owner = o; return s; } return null; }

  window.Wake = function (host, sc, opt) {
    opt = opt || {}; var self = { p: 0, ready: false, mx: 0, my: 0, host: host, sc: sc, shake: 0 }, S = null, gl, L = [], gen = 0, W = 0, H = 0, D = 1, tmx = 0, tmy = 0, last = -1, moving = false, q = 1, prev = 0, slow = 0, drawn = 0, calm = 0, map = null;
    var names = []; sc.layers.forEach(function (l) { [l.n].concat(l.cels || []).forEach(function (n, i) { ['c', 'i', 't', 'g'].forEach(function (k) { if (PK[n + '-' + k]) names.push([n + '-' + k, i]); }); }); });
    var files = {}, fx = {}; names.forEach(function (n) { (n[1] ? fx : files)[PK[n[0]][0]] = 1; });
    function tex(i, grey) { var t = gl.createTexture(), fm = grey ? gl.LUMINANCE : gl.RGBA; gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texImage2D(gl.TEXTURE_2D, 0, fm, fm, gl.UNSIGNED_BYTE, i); if (i.close) i.close(); [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(function (r) { gl.texParameteri(gl.TEXTURE_2D, r[0], r[1]); }); return t; }
    function load(n, hot, g0) { return Promise.all(['c', 'i', 't', 'g'].map(function (k, i) { var m = n + '-' + k; return PK[m] ? img(m, hot).then(function (b) { return onGpu(function () { if (g0 !== gen) { b.close && b.close(); throw 0; } return tex(b, i === 1 || i === 2); }, hot); }) : null; })).then(function (r) { r.rc = PK[n + '-c'].slice(5, 9); r.rg = PK[n + '-g'] ? PK[n + '-g'].slice(5, 9) : null; r.ref = PK[n + '-c'][9]; return r; }); }
    self.warm = function (x) { Object.keys(x ? fx : files).forEach(function (f) { if (WARM[f]) return; WARM[f] = 1; fetch(DIR + f, { priority: 'low' }).then(function (r) { return r.blob(); }).catch(function () { delete WARM[f]; }); }); };
    self.load = function (hot) {
      if (self.loading) return self.loading; S = take(self); if (!S) return Promise.reject(0); gl = S.gl; var g0 = ++gen;
      S.cv.className = ''; host.appendChild(S.cv); W = H = 0;
      return self.loading = Promise.all(sc.layers.map(function (l) { return load(l.n, hot, g0); })).then(function (r) { if (g0 !== gen) throw 0; L = r.map(function (t, i) { return { t: t, def: sc.layers[i], d: sc.layers[i].depth || 0, sky: sc.layers[i].sky ? 1 : 0, cels: null, at: 0 }; }); self.ready = true; self.draw(performance.now(), true); S.cv.className = 'on'; host.classList.add('awake'); return self.more(g0); }).catch(function (x) { if (x) { self.failed = (self.failed || 0) + 1; self.drop(); } });
    };
    /* first the scene, then, quietly, the extra drawings of whoever moves in it */
    self.more = function (g0) { return L.reduce(function (p, l) { return p.then(function () { if (!l.def.cels || g0 !== gen) return; var C = [l.t]; return Promise.all(l.def.cels.map(function (n, i) { return load(n, false, g0).then(function (c) { c.base = c.ref ? [l.def.n].concat(l.def.cels).indexOf(c.ref) : -1; C[i + 1] = c; }); })).then(function () { if (g0 === gen) { l.cels = C; last = -1; } }); }); }, Promise.resolve()); };
    self.drop = function () {
      if (!S) return; gen++; self.ready = false; self.loading = null; host.classList.remove('awake');
      if (!S.lost) L.forEach(function (l) { (l.cels || [l.t]).forEach(function (c) { c && c.forEach(function (t) { t && gl.deleteTexture(t); }); }); });
      names.forEach(function (n) { delete WAIT[n[0]]; delete JOB[PK[n[0]][0]]; }); L = []; if (S.cv.parentNode) S.cv.parentNode.removeChild(S.cv); S.cv.width = S.cv.height = 2; S.owner = null; S = null; last = -1;
    };
    self.size = function () { D = Math.min(window.devicePixelRatio || 1, 2) * (moving ? q : 1); var w = Math.max(2, Math.round(host.offsetWidth * D)), h = Math.max(2, Math.round(host.offsetHeight * D)); if (w !== W || h !== H) { W = S.cv.width = w; H = S.cv.height = h; last = -1; } };
    /* run an action from its first drawing, whenever asked */
    self.fire = function () { var t = performance.now() / 1000; L.forEach(function (l) { if ((l.def.play || []).some(function (a) { return a.k === 'act'; })) { l.at = t; l.hit = 0; } }); };
    function cel(l, p, t) {
      var P = l.def.play || [], r = 0; if (opt.still) { P.forEach(function (a, i) { if (a.k === 'scrub') r = a.n; else if (a.k === 'talk') r = a.calm; else if (a.k === 'act') r = a.seq[a.seq.length - 1]; }); return r; }
      for (var i = 0; i < P.length; i++) {
        var a = P[i], n, c, f;
        if (a.k === 'scrub') { n = Math.round(Math.max(0, Math.min(1, (p - a.a) / (a.b - a.a))) * a.n); if (n < a.n) return n; r = a.n; }
        else if (a.k === 'talk') return p > a.after ? a.calm : p > a.stop ? a.hush : (t * 7 | 0) % 4;
        else if (a.k === 'act') { if (p < a.at - .12) { l.at = 0; l.hit = 0; } if (!l.at) { if (p < a.at) return a.seq[0]; l.at = t; } n = (t - l.at) * a.fps | 0; if (a.hit != null && n >= a.hit && !l.hit) { l.hit = 1; self.shake = t; if (self.onhit) self.onhit(); } if (n < a.seq.length) return a.seq[n]; if (a.hold && t - l.at < a.hold) return a.seq[a.seq.length - 1]; if (i === P.length - 1) return a.seq[a.seq.length - 1]; }
        else if (p < .5) return r;
        else if (a.k === 'say') { c = t % a.every; f = c * 9 | 0; if (f < a.n && f % 2) return a.mouth; }
        else if (a.k === 'blink') { c = (t + (a.off || 0)) % a.every; f = c * 12 | 0; if (f === 0 || f === 3) return a.half; if (f < 3) return a.shut; }
        else if (a.k === 'loop') return a.seq[(t * a.fps | 0) % a.seq.length];
      } return r;
    }
    self.draw = function (time, force) {
      if (!self.ready) return; var p = self.p, life = opt.still ? 0 : sm(.50, .80, p), go = Math.abs(p - last) > 1e-5, look = Math.abs(self.mx - tmx) + Math.abs(self.my - tmy) > .004, t = time / 1000;
      if (go && last >= 0) { var dt = time - prev; if (moving && dt < 200) { slow = slow * .85 + dt * .15; if (slow > 23 && q > .5) { q = Math.max(.5, q * .85); slow = 16; } } moving = true; calm = time; } else if (moving && time - calm > 140) { moving = false; force = true; }
      prev = time; self.size(); var hit = t - self.shake < .42; if (!force && !go && last >= 0) { if (life === 0 && !moving) return; if (time - drawn < (look || hit ? 15 : 31)) return; } last = p; drawn = time;
      var k = sm(.06, .74, p); k = .5 * k + .5 * Math.max(0, Math.min(1, (p - .06) / .68)); var awake = k > .95;
      tmx += (self.mx - tmx) * .08; tmy += (self.my - tmy) * .08; gl.viewport(0, 0, W, H); [S.INK, S.COL, S.AIR].forEach(function (P) { gl.useProgram(P.pr); gl.uniform2f(P.uRes, W, H); gl.uniform1f(P.uPx, D); gl.uniform1f(P.uTime, opt.still ? 0 : t % 3600); gl.uniform1f(P.uK, k); gl.uniform1f(P.uP, sm(.2, .7, p)); gl.uniform1f(P.uBand, .30); });
      var ca = W / H, ia = 16 / 9, sx = ca < ia ? ca / ia : 1, sy = ca < ia ? 1 : ia / ca, over = sc.over || .95, tall = ca < (sc.ca > .9 && window.WAKE_V === 'p' ? sc.ca : .9) * 1.02, f = (tall && sc.tall) || sc.focus || [.5, .5], dr = sm(.40, 1, p), jx = 0, jy = 0;
      if (hit && !opt.still) { var e = 1 - (t - self.shake) / .42, n0 = t * 24 | 0; jx = (n0 % 2 ? 1 : -1) * .0065 * e * e; jy = (n0 % 3 - 1) * .011 * e * e; }
      var cx = (f[0] - .5) * (1 - sx * over), cy = (f[1] - .5) * (1 - sy * over), srx = Math.max(0, Math.min(1, (sc.src[0] - .5 - cx) / (sx * over) + .5)), sry = (sc.src[1] - .5 - cy) / (sy * over) + .5; [S.INK, S.AIR].forEach(function (P) { gl.useProgram(P.pr); gl.uniform2f(P.uSrc, srx, sry); });
      map = function (u, w, d) { var z = over * (1 - dr * d * .055); return [((u - .5 - (f[0] - .5) * (1 - sx * z) + dr * d * .010) / (sx * z) + .5), ((w - .5 - (f[1] - .5) * (1 - sy * z)) / (sy * z) + .5)]; };
      for (var i = 0; i < L.length; i++) {
        var l = L[i], o = l.def, z = over * (1 - dr * l.d * .055); if (o.rush && life) z *= 1 + [0, .035, -.03, .06, .015][(t * 12 | 0) % 5] * life; if (o.spin && life) z *= 1 - .012 * (1 + Math.sin(t * .8)) * life;
        var ox = (f[0] - .5) * (1 - sx * z) + dr * l.d * (-.010 + tmx * .012 + (life ? Math.sin(t * .35) * .0035 * life : 0)) + jx * l.d, oy = (f[1] - .5) * (1 - sy * z) + dr * l.d * (tmy * .007) + jy * l.d; if (o.bob && life) oy += Math.round(Math.sin(t * 1.7) * 12) / 12 * .006 * life; if (o.sway && life) { oy += Math.sin(t * 1.1) * .010 * life; ox += Math.sin(t * .7 + 1) * .006 * life; }
        var ux = sx * z, uy = sy * z, h = tall ? o.tall : ca > 1.2 && o.wide; if (h) { ux *= h.k; uy *= h.k; ox += h.c[0] - .5 - (h.at[0] - .5) * ux - (f[0] - .5) * (1 - sx * z); oy += h.c[1] - .5 - (h.at[1] - .5) * uy - (f[1] - .5) * (1 - sy * z); }
        var x = l.t, n = o.play ? cel(l, p, t) : 0; if (l.cels && l.cels[n]) x = l.cels[n]; var b = x.base > -1 && l.cels ? l.cels[x.base] : null; if (b) sheet(b); sheet(x);
        var gt = b || x, gw = sm(.40, .85, p) * (opt.still ? 1 : .94 + .06 * Math.sin(t * 2.1 + i)) * (o.flick && life ? .9 + .1 * ((Math.sin(Math.floor(t * 9) * 12.9) * 43758) % 1) : 1); if (gt[3] && gw > .003) glows(gt[3], gt.rg, gw, o);
        if (sc.rainAfter === i && sc.rain) air(sc.rain, 0);
      }
      if (sc.motes && life) air(0, sc.motes * life);
      if (self.ondraw) self.ondraw(map, p);
      function sheet(x) { var U = awake ? S.COL : S.INK; gl.useProgram(U.pr); for (var j = 0; j < (awake ? 1 : 3); j++) { gl.activeTexture(gl.TEXTURE0 + j); gl.bindTexture(gl.TEXTURE_2D, x[j]); } box(l.sky ? null : x.rc, o.swell ? .02 : 0); wav(U, o); gl.uniform2f(U.uScale, ux, uy); gl.uniform2f(U.uOff, ox, oy); gl.uniform4f(U.uRect, x.rc[0], x.rc[1], x.rc[2], x.rc[3]); gl.uniform1f(U.uSky, l.sky); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
      function wav(U, o) { var s = o && o.swell && life ? o.swell : null; gl.uniform3f(U.uWav, s ? s[0] * life : 0, s ? s[1] : 0, s ? s[2] : 0); }
      function box(r, m) { if (!r) return gl.scissor(0, 0, W, H); var x0 = Math.max(0, Math.floor(((r[0] - .5 - ox) / ux + .5) * W)), x1 = Math.min(W, Math.ceil(((r[2] - .5 - ox) / ux + .5) * W)), y0 = Math.max(0, Math.floor(((r[1] - m - .5 - oy) / uy + .5) * H)), y1 = Math.min(H, Math.ceil(((r[3] + m - .5 - oy) / uy + .5) * H)); gl.scissor(x0, H - y1, Math.max(0, x1 - x0), Math.max(0, y1 - y0)); }
      function glows(tx, r, g, o) { var P = S.AIR; gl.useProgram(P.pr); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, tx); box(r, 0); wav(P, o); gl.uniform4f(P.uRect, r[0], r[1], r[2], r[3]); gl.uniform2f(P.uScale, ux, uy); gl.uniform2f(P.uOff, ox, oy); gl.uniform1f(P.uGlow, g); var w = o.flow && life ? o.flow : [0, 0, 0]; gl.uniform3f(P.uFlow, w[0], w[1], w[2] * life); gl.uniform1f(P.uRain, 0); gl.uniform1f(P.uMote, 0); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_COLOR); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); }
      function air(r, m) { var P = S.AIR; gl.useProgram(P.pr); gl.scissor(0, 0, W, H); gl.uniform3f(P.uWav, 0, 0, 0); gl.uniform2f(P.uScale, sx * over, sy * over); gl.uniform2f(P.uOff, cx, cy); gl.uniform1f(P.uGlow, 0); gl.uniform1f(P.uRain, r); gl.uniform1f(P.uMote, m); if (m) gl.blendFunc(gl.ONE, gl.ONE); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); }
    };
    self.still = function (f) { opt.still = f; last = -1; }; self.live = function () { return !!S; }; return self;
  };
  window.Wake.sm = sm; window.Wake.pool = POOL; window.Wake.spare = function () { if (POOL.length < MAX && !dead) Surface(); return POOL.length < MAX && !dead; }; window.Wake.ok = function () { if (!POOL.length && !dead) Surface(); return !dead; };
})();
