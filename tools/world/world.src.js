/* grsajib.dev — the scroll world. An original low-poly valley circuit drawn with three.js:
   scrolling drives a car along the road, moves the camera between views and turns morning into night. */
import {
  WebGLRenderer, Scene, PerspectiveCamera, Color, Fog, Vector3, CatmullRomCurve3, PlaneGeometry, BufferAttribute, BufferGeometry,
  MeshStandardMaterial, MeshBasicMaterial, Mesh, HemisphereLight, DirectionalLight, ConeGeometry, CylinderGeometry, BoxGeometry, SphereGeometry,
  CircleGeometry, InstancedMesh, Object3D, Group, ShaderMaterial, BackSide, Points, PointsMaterial, DoubleSide, SRGBColorSpace, MathUtils
} from "three";

(function () {
  var canvas = document.getElementById("world");
  if (!canvas) return;
  var renderer;
  try { renderer = new WebGLRenderer({ canvas: canvas, antialias: true, powerPreference: "high-performance" }); } catch (e) { return; }
  var root = document.documentElement, phone = Math.min(window.innerWidth, window.innerHeight) < 600;
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, phone ? 1.5 : 1.75));

  /* ---- small helpers ---- */
  var seed = 7;
  function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
  function smooth(a, b, x) { var t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }
  function lerp(a, b, t) { return a + (b - a) * t; }

  /* ---- the road: one winding line through the valley ---- */
  var ctrl = [];
  for (var i = 0; i <= 13; i++) {
    var z = 40 - i * 78, x = Math.sin(i * 0.95) * 62 + Math.sin(i * 0.37 + 1) * 34;
    ctrl.push(new Vector3(x, Math.sin(i * 0.7) * 3.2 + 1.2, z));
  }
  var path = new CatmullRomCurve3(ctrl, false, "catmullrom", 0.5);
  var N = 420, samples = path.getSpacedPoints(N);

  function nearest(x, z) {                                           /* distance to the road, and the road height there */
    var best = 1e9, by = 0;
    for (var k = 0; k <= N; k += 3) { var s = samples[k], dx = s.x - x, dz = s.z - z, d = dx * dx + dz * dz; if (d < best) { best = d; by = s.y; } }
    return [Math.sqrt(best), by];
  }
  function ground(x, z) {
    var raw = 9 * Math.sin(x * 0.021) * Math.cos(z * 0.017) + 6 * Math.sin(x * 0.043 + 1.3) * Math.sin(z * 0.039 + 0.7) + 2.2 * Math.sin(x * 0.11 + z * 0.09);
    var n = nearest(x, z), d = n[0];
    var far = smooth(70, 230, d) * (46 + 34 * Math.sin(x * 0.016 + 2) * Math.cos(z * 0.013 + 1) + 16 * Math.sin(x * 0.05) * Math.sin(z * 0.047));
    return [lerp(n[1] - 0.25, raw + far, smooth(7, 46, d)), d];
  }

  var scene = new Scene();
  scene.fog = new Fog(0xcfe8ff, 150, 760);

  /* ---- terrain, coloured by height: meadow, rock, snow ---- */
  var tg = new PlaneGeometry(640, 1240, phone ? 56 : 80, phone ? 124 : 170);
  tg.rotateX(-Math.PI / 2); tg.translate(0, 0, -470);
  var pos = tg.attributes.position, col = new Float32Array(pos.count * 3), c = new Color();
  var MEADOW = new Color(0x7fd08a), MEADOW2 = new Color(0xb4e08a), ROCK = new Color(0x8790ad), SNOW = new Color(0xffffff);
  for (i = 0; i < pos.count; i++) {
    var g = ground(pos.getX(i), pos.getZ(i)), h = g[0];
    pos.setY(i, h);
    c.copy(MEADOW).lerp(MEADOW2, rnd() * 0.7).lerp(ROCK, smooth(16, 34, h + rnd() * 6)).lerp(SNOW, smooth(46, 64, h + rnd() * 8));
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  tg.setAttribute("color", new BufferAttribute(col, 3));
  var flat = tg.toNonIndexed(); flat.computeVertexNormals();
  scene.add(new Mesh(flat, new MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 1, metalness: 0 })));

  /* ---- road ribbon with white edges and red-white kerbs on the bends ---- */
  function ribbon(half, lift, inner) {
    var v = [], idx = [], t = new Vector3(), s = new Vector3(), up = new Vector3(0, 1, 0);
    for (var k = 0; k <= N; k++) {
      var p = samples[k]; t.copy(samples[Math.min(N, k + 1)]).sub(samples[Math.max(0, k - 1)]).normalize(); s.crossVectors(t, up).normalize();
      v.push(p.x + s.x * inner, p.y + lift, p.z + s.z * inner, p.x + s.x * half, p.y + lift, p.z + s.z * half);
      if (k < N) { var a = k * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    }
    var bg = new BufferGeometry(); bg.setAttribute("position", new BufferAttribute(new Float32Array(v), 3)); bg.setIndex(idx); bg.computeVertexNormals(); return bg;
  }
  var asphalt = new MeshStandardMaterial({ color: 0x4d5268, roughness: 0.95, side: DoubleSide });
  var white = new MeshStandardMaterial({ color: 0xf4f6ff, roughness: 0.9, side: DoubleSide });
  scene.add(new Mesh(ribbon(5.2, 0.02, -5.2), asphalt));
  scene.add(new Mesh(ribbon(5.2, 0.05, 4.7), white)); scene.add(new Mesh(ribbon(-4.7, 0.05, -5.2), white));
  var dash = new InstancedMesh(new BoxGeometry(0.28, 0.02, 2.4), white, Math.floor(N / 6)), dummy = new Object3D();
  for (i = 0; i < dash.count; i++) { var k0 = i * 6 + 2, a0 = samples[k0], b0 = samples[Math.min(N, k0 + 1)]; dummy.position.set(a0.x, a0.y + 0.06, a0.z); dummy.lookAt(b0.x, b0.y + 0.06, b0.z); dummy.updateMatrix(); dash.setMatrixAt(i, dummy.matrix); }
  scene.add(dash);
  var kerbs = new InstancedMesh(new BoxGeometry(1.1, 0.16, 1.5), new MeshStandardMaterial({ roughness: 0.8 }), 900), kn = 0, RED = new Color(0xe5383b), WH = new Color(0xffffff);
  for (i = 2; i < N - 2 && kn < 898; i++) {
    var pa = samples[i - 2], pb = samples[i], pc = samples[i + 2];
    var turn = (pb.x - pa.x) * (pc.z - pb.z) - (pb.z - pa.z) * (pc.x - pb.x);
    if (Math.abs(turn) < 0.55) continue;
    var tx = pc.x - pa.x, tz = pc.z - pa.z, tl = Math.hypot(tx, tz), sx = tz / tl, sz = -tx / tl, side = turn > 0 ? 1 : -1;
    dummy.position.set(pb.x + sx * side * 5.9, pb.y + 0.06, pb.z + sz * side * 5.9); dummy.lookAt(pc.x + sx * side * 5.9, pc.y + 0.06, pc.z + sz * side * 5.9); dummy.updateMatrix();
    kerbs.setMatrixAt(kn, dummy.matrix); kerbs.setColorAt(kn, i % 2 ? RED : WH); kn++;
  }
  kerbs.count = kn; scene.add(kerbs);

  /* ---- start gantry and finish arch ---- */
  function frame(u) {
    var p = path.getPointAt(u), t = path.getTangentAt(u), s = new Vector3().crossVectors(t, new Vector3(0, 1, 0)).normalize();
    return { p: p, t: t, s: s };
  }
  function arch(u, banner) {
    var f = frame(u), grp = new Group(), post = new MeshStandardMaterial({ color: 0x1c2030, roughness: 0.7 });
    [-7, 7].forEach(function (o) { var m = new Mesh(new BoxGeometry(0.7, 9, 0.7), post); m.position.set(o, 4.5, 0); grp.add(m); });
    var beam = new Mesh(new BoxGeometry(15, 1.6, 0.8), post); beam.position.set(0, 9, 0); grp.add(beam);
    for (var q = 0; q < 10; q++) {
      var m2 = new Mesh(new BoxGeometry(1.3, banner ? 1.3 : 0.9, 0.9), new MeshBasicMaterial({ color: banner ? (q % 2 ? 0x101319 : 0xffffff) : 0xe5383b }));
      m2.position.set(-5.85 + q * 1.3, 9, 0); grp.add(m2);
    }
    grp.position.copy(f.p); grp.lookAt(f.p.clone().add(f.t)); scene.add(grp); return grp;
  }
  arch(0.012, false); arch(0.985, true);

  /* ---- the car: an original open-wheel racer built from simple solids ---- */
  var car = new Group(), body = new MeshStandardMaterial({ color: 0xf7f9ff, roughness: 0.45, metalness: 0.1 }), accent = new MeshStandardMaterial({ color: 0x1f3fff, roughness: 0.4, metalness: 0.15 });
  var cyan = new MeshStandardMaterial({ color: 0x00c8f0, roughness: 0.4 }), tyre = new MeshStandardMaterial({ color: 0x0b0d14, roughness: 0.9 }), carbon = new MeshStandardMaterial({ color: 0x151824, roughness: 0.6 });
  function part(geo, mat, x, y, z2) { var m = new Mesh(geo, mat); m.position.set(x, y, z2); car.add(m); return m; }
  part(new BoxGeometry(1.5, 0.42, 3.0), body, 0, 0.5, -0.2);                       /* tub */
  part(new BoxGeometry(0.62, 0.3, 2.2), body, 0, 0.44, 2.1);                       /* nose */
  part(new BoxGeometry(0.5, 0.06, 1.6), accent, 0, 0.6, 2.2);                      /* nose stripe */
  part(new BoxGeometry(0.9, 0.5, 1.8), accent, 0, 0.82, -1.0);                     /* engine cover */
  part(new BoxGeometry(0.5, 0.36, 1.5), body, -1.0, 0.46, -0.3); part(new BoxGeometry(0.5, 0.36, 1.5), body, 1.0, 0.46, -0.3);   /* side pods */
  part(new BoxGeometry(3.3, 0.08, 0.7), body, 0, 0.24, 3.05);                      /* front wing */
  part(new BoxGeometry(0.08, 0.34, 0.8), cyan, -1.66, 0.34, 3.05); part(new BoxGeometry(0.08, 0.34, 0.8), cyan, 1.66, 0.34, 3.05);
  part(new BoxGeometry(2.5, 0.1, 0.7), accent, 0, 1.18, -2.25);                    /* rear wing */
  part(new BoxGeometry(2.5, 0.08, 0.5), cyan, 0, 0.98, -2.3);
  part(new BoxGeometry(0.1, 0.72, 0.9), body, -1.25, 0.9, -2.25); part(new BoxGeometry(0.1, 0.72, 0.9), body, 1.25, 0.9, -2.25);
  part(new BoxGeometry(0.7, 0.1, 0.9), carbon, 0, 0.74, 0.35);                     /* cockpit */
  part(new SphereGeometry(0.27, 10, 8), cyan, 0, 0.93, 0.25);                      /* helmet */
  var wheels = [];
  [[-1.42, 1.75, 0.5], [1.42, 1.75, 0.5], [-1.46, -1.75, 0.58], [1.46, -1.75, 0.58]].forEach(function (w) {
    var m = new Mesh(new CylinderGeometry(w[2], w[2], 0.62, 14), tyre); m.rotation.z = Math.PI / 2; m.position.set(w[0], w[2], w[1]); car.add(m); wheels.push(m);
  });
  var shadow = new Mesh(new CircleGeometry(2.6, 20), new MeshBasicMaterial({ color: 0x05070f, transparent: true, opacity: 0.32, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2; shadow.scale.set(0.8, 1.35, 1); shadow.position.y = 0.09; car.add(shadow);
  scene.add(car);

  /* ---- sky dome, sun or moon, stars ---- */
  var sky = new Mesh(new SphereGeometry(900, 24, 14), new ShaderMaterial({
    side: BackSide, depthWrite: false, fog: false, uniforms: { top: { value: new Color() }, bottom: { value: new Color() } },
    vertexShader: "varying float h; void main(){ h = normalize(position).y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
    fragmentShader: "uniform vec3 top; uniform vec3 bottom; varying float h; void main(){ float t = smoothstep(-0.05, 0.75, h); gl_FragColor = vec4(mix(bottom, top, t), 1.0); }"
  }));
  scene.add(sky);
  var disc = new Mesh(new CircleGeometry(34, 40), new MeshBasicMaterial({ color: 0xfff4d6, fog: false })), halo = new Mesh(new CircleGeometry(78, 40), new MeshBasicMaterial({ color: 0xfff4d6, fog: false, transparent: true, opacity: 0.22, depthWrite: false }));
  scene.add(halo); scene.add(disc);
  var sp2 = new Float32Array(360 * 3);
  for (i = 0; i < 360; i++) { var th = rnd() * Math.PI * 2, ph = 0.12 + rnd() * 1.3, r = 860; sp2[i * 3] = Math.cos(th) * Math.cos(ph) * r; sp2[i * 3 + 1] = Math.sin(ph) * r; sp2[i * 3 + 2] = Math.sin(th) * Math.cos(ph) * r; }
  var sg = new BufferGeometry(); sg.setAttribute("position", new BufferAttribute(sp2, 3));
  var stars = new Points(sg, new PointsMaterial({ color: 0xffffff, size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0, fog: false, depthWrite: false }));
  scene.add(stars);

  var hemi = new HemisphereLight(0xffffff, 0x6fa37a, 2), sun = new DirectionalLight(0xffffff, 3);
  scene.add(hemi); scene.add(sun); scene.add(sun.target);

  /* ---- the day, as the page is read: morning, afternoon, dusk, blue hour, night ---- */
  var DAY = [                                                          /* keyed to the story: hero, three beats, contact */
    { at: 0.00, top: 0x3f8cff, bottom: 0xdcefff, sun: 0xfff3d0, light: 0xfff6e6, li: 1.2, amb: 0.9, gnd: 0x6fa37a, elev: 0.30, stars: 0 },
    { at: 0.25, top: 0x1f6bff, bottom: 0xbfeff2, sun: 0xffffff, light: 0xffffff, li: 1.3, amb: 0.95, gnd: 0x6fa37a, elev: 0.44, stars: 0 },
    { at: 0.50, top: 0x6a4bd6, bottom: 0xffa07a, sun: 0xff7f45, light: 0xff9a6e, li: 1.2, amb: 0.72, gnd: 0x8a5a6a, elev: 0.12, stars: 0.05 },
    { at: 0.75, top: 0x16307a, bottom: 0x6a7be6, sun: 0xe3ebff, light: 0x8fa8ff, li: 0.75, amb: 0.62, gnd: 0x2a3c7a, elev: 0.3, stars: 0.6 },
    { at: 1.00, top: 0x070b2a, bottom: 0x22348a, sun: 0xeaf0ff, light: 0x8fa8ff, li: 0.62, amb: 0.5, gnd: 0x1c2a66, elev: 0.36, stars: 1 }
  ];
  var ca = new Color(), cb = new Color();
  function mixc(target, a, b, t) { target.copy(ca.set(a)).lerp(cb.set(b), t); }
  function setDay(p) {
    var a = DAY[0], b = DAY[DAY.length - 1];
    for (var k = 0; k < DAY.length - 1; k++) if (p >= DAY[k].at && p <= DAY[k + 1].at) { a = DAY[k]; b = DAY[k + 1]; break; }
    var t = smooth(a.at, b.at, p);
    mixc(sky.material.uniforms.top.value, a.top, b.top, t); mixc(sky.material.uniforms.bottom.value, a.bottom, b.bottom, t);
    scene.fog.color.copy(sky.material.uniforms.bottom.value);
    mixc(disc.material.color, a.sun, b.sun, t); halo.material.color.copy(disc.material.color);
    mixc(sun.color, a.light, b.light, t); sun.intensity = lerp(a.li, b.li, t) * 2.5; hemi.intensity = lerp(a.amb, b.amb, t) * 2.3;
    mixc(hemi.groundColor, a.gnd, b.gnd, t);
    hemi.color.copy(sky.material.uniforms.top.value).lerp(cb.set(0xffffff), 0.55);
    stars.material.opacity = lerp(a.stars, b.stars, t);
    return lerp(a.elev, b.elev, t);
  }

  /* ---- camera views, relative to the car: [right, up, ahead, look ahead, look up] ---- */
  var VIEWS = [
    { at: 0.00, v: [7.5, 1.9, 10.5, 0, 1.6] },       /* hero: on the grid, front three-quarter */
    { at: 0.12, v: [3.5, 3.6, -12, 8, 2.2] },        /* pulling away */
    { at: 0.25, v: [5, 3.2, -11, 9, 2.4] },          /* beat one: chase through the bends */
    { at: 0.38, v: [-12, 34, -26, 12, 2] },          /* high over the valley */
    { at: 0.50, v: [24, 4.5, 4, 2, 4.5] },           /* beat two: wide from the side, at dusk */
    { at: 0.62, v: [-4.5, 2.2, -9.5, 9, 2.6] },      /* low and close */
    { at: 0.75, v: [-24, 5.5, 10, 0, 5] },           /* beat three: the other side, blue hour */
    { at: 0.88, v: [4, 3, -11, 9, 2.4] },
    { at: 1.00, v: [8, 2.1, 11, 0, 2.2] }            /* contact: at the finish, at night */
  ];
  function view(p) {
    var a = VIEWS[0], b = VIEWS[VIEWS.length - 1];
    for (var k = 0; k < VIEWS.length - 1; k++) if (p >= VIEWS[k].at && p <= VIEWS[k + 1].at) { a = VIEWS[k]; b = VIEWS[k + 1]; break; }
    var t = smooth(a.at, b.at, p), out = [];
    for (var q = 0; q < 5; q++) out.push(lerp(a.v[q], b.v[q], t));
    return out;
  }

  /* ---- pines along the valley, planted clear of every camera position and its view of the car ---- */
  function plant() {
  var clear = [];
  for (var q = 0; q <= 200; q++) [1, 1.25].forEach(function (nf) {
    var pp = q / 200, uu = 0.03 + 0.945 * pp, A = path.getPointAt(uu), Tn = path.getTangentAt(uu), Sn = new Vector3().crossVectors(Tn, new Vector3(0, 1, 0)).normalize(), vv = view(pp);
    clear.push([A.x + Sn.x * vv[0] * nf + Tn.x * vv[2] * nf, A.z + Sn.z * vv[0] * nf + Tn.z * vv[2] * nf, A.x, A.z]);
  });
  function blocked(x, z) {
    for (var q = 0; q < clear.length; q++) {
      var cl = clear[q], ex = cl[2] - cl[0], ez = cl[3] - cl[1], len = ex * ex + ez * ez || 1, tt = Math.max(0, Math.min(1, ((x - cl[0]) * ex + (z - cl[1]) * ez) / len));
      var px = cl[0] + ex * tt - x, pz = cl[1] + ez * tt - z, lim = tt < 0.25 ? 11 : 5.5;
      if (px * px + pz * pz < lim * lim) return true;
    }
    return false;
  }
  var TREES = phone ? 520 : 900, leaves = new InstancedMesh(new ConeGeometry(1.7, 6.8, 6), new MeshStandardMaterial({ flatShading: true, roughness: 1 }), TREES);
  var trunks = new InstancedMesh(new CylinderGeometry(0.35, 0.45, 2.2, 5), new MeshStandardMaterial({ color: 0x5a4636, roughness: 1 }), TREES), tn = 0, guard = 0;
  var G1 = new Color(0x2f8f6a), G2 = new Color(0x55b87c);
  while (tn < TREES && guard++ < 20000) {
    var k1 = Math.floor(rnd() * N), sp = samples[k1], ang = rnd() * Math.PI * 2, dist = 19 + Math.pow(rnd(), 1.5) * 120;
    var tx2 = sp.x + Math.cos(ang) * dist, tz2 = sp.z + Math.sin(ang) * dist, gg = ground(tx2, tz2);
    if (gg[1] < 17 || gg[0] > 40 || blocked(tx2, tz2)) continue;
    var sc = 0.7 + rnd() * 0.9;
    dummy.rotation.set(0, rnd() * 6, 0); dummy.scale.set(sc, sc * (0.9 + rnd() * 0.5), sc);
    dummy.position.set(tx2, gg[0] + 2.0 * sc + 3.3 * dummy.scale.y, tz2); dummy.updateMatrix(); leaves.setMatrixAt(tn, dummy.matrix); leaves.setColorAt(tn, c.copy(G1).lerp(G2, rnd()));
    dummy.scale.set(sc, sc, sc); dummy.position.set(tx2, gg[0] + 1.1 * sc, tz2); dummy.updateMatrix(); trunks.setMatrixAt(tn, dummy.matrix); tn++;
  }
  leaves.count = trunks.count = tn; scene.add(leaves); scene.add(trunks);
  }

  plant();

  var camera = new PerspectiveCamera(phone ? 58 : 46, 1, 0.5, 1900);
  var target = 0, shown = -1, raf = 0, still = window.matchMedia("(prefers-reduced-motion: reduce)").matches, lastU = 0;
  var P = new Vector3(), T = new Vector3(), S = new Vector3(), UP = new Vector3(0, 1, 0), L = new Vector3();

  function draw(p) {
    var u = 0.03 + 0.945 * p;
    path.getPointAt(u, P); path.getTangentAt(u, T); S.crossVectors(T, UP).normalize();
    car.position.copy(P); car.position.y += 0.02; L.copy(P).add(T); car.lookAt(L);
    var spin = (u - lastU) * path.getLength() / 0.55; lastU = u;
    for (var k = 0; k < 4; k++) wheels[k].rotation.x += spin;
    var v = view(p), narrow = camera.aspect < 0.8 ? 1.25 : 1;
    camera.position.set(P.x + S.x * v[0] * narrow + T.x * v[2] * narrow, P.y + v[1] * narrow, P.z + S.z * v[0] * narrow + T.z * v[2] * narrow);
    var gy = ground(camera.position.x, camera.position.z)[0] + 1.2; if (camera.position.y < gy) camera.position.y = gy;
    L.set(P.x + T.x * v[3], P.y + v[4], P.z + T.z * v[3]); camera.lookAt(L);
    var el = setDay(p);
    /* the sun or moon hangs in the direction the camera faces, a little to one side */
    var fx = L.x - camera.position.x, fz = L.z - camera.position.z, fl = Math.hypot(fx, fz) || 1, an = Math.atan2(fz, fx) - 0.42;
    var dx = Math.cos(an) * Math.cos(el), dy = Math.sin(el), dz = Math.sin(an) * Math.cos(el);
    sky.position.copy(camera.position); stars.position.copy(camera.position);
    disc.position.set(camera.position.x + dx * 800, camera.position.y + dy * 800, camera.position.z + dz * 800); disc.lookAt(camera.position);
    halo.position.copy(disc.position); halo.lookAt(camera.position);
    sun.position.set(P.x + dx * 100, P.y + dy * 100 + 25, P.z + dz * 100); sun.target.position.copy(P);
    root.style.setProperty("--world-p", p.toFixed(4));
    renderer.render(scene, camera);
  }
  var anchors = [0, 1];
  function measure() {                                               /* scroll positions of the hero, each beat and the end */
    var max = Math.max(1, root.scrollHeight - window.innerHeight), list = [0];
    [].forEach.call(document.querySelectorAll(".beat"), function (el) { list.push(Math.min(max, el.getBoundingClientRect().top + window.scrollY)); });
    list.push(max); anchors = list;
  }
  function progress() {
    var y = window.scrollY, n = anchors.length - 1;
    for (var k = 0; k < n; k++) if (y <= anchors[k + 1] || k === n - 1) return Math.max(0, Math.min(1, (k + (y - anchors[k]) / Math.max(1, anchors[k + 1] - anchors[k])) / n));
    return 1;
  }
  function tick() {
    raf = 0;
    shown = still || shown < 0 ? target : shown + (target - shown) * 0.12;
    if (Math.abs(target - shown) < 0.00015) shown = target;
    draw(shown);
    if (shown !== target) raf = window.requestAnimationFrame(tick);
  }
  function ask() { target = progress(); if (!raf) raf = window.requestAnimationFrame(tick); }
  function size() {
    var w = window.innerWidth, h = window.innerHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h;
    if (w / h < 0.8) camera.setViewOffset(w, h, 0, Math.round(h * 0.2), w, h);      /* tall screen: the car sits above the text */
    else camera.setViewOffset(w, h, -Math.round(w * 0.21), Math.round(h * 0.04), w, h);   /* wide screen: the car sits beside it */
    camera.updateProjectionMatrix(); measure(); ask();
  }
  window.addEventListener("scroll", ask, { passive: true });
  window.addEventListener("resize", size);
  if ("ResizeObserver" in window) new ResizeObserver(function () { measure(); ask(); }).observe(document.body);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) ask(); });
  canvas.addEventListener("webglcontextlost", function (e) { e.preventDefault(); root.classList.remove("world-on"); });
  size();
  root.classList.add("world-on");
})();
