/* grsajib.dev — the scroll world. An original valley circuit in real 3D (three.js): sculpted car with clear-coat paint,
   cast shadows, reflections, water, clouds. Scrolling drives the car, moves the camera and turns morning into night. */
import {
  WebGLRenderer, Scene, PerspectiveCamera, Color, Fog, Vector3, CatmullRomCurve3, PlaneGeometry, BufferAttribute, BufferGeometry,
  MeshStandardMaterial, MeshPhysicalMaterial, MeshBasicMaterial, Mesh, HemisphereLight, DirectionalLight, SpotLight, ConeGeometry, CylinderGeometry,
  BoxGeometry, SphereGeometry, IcosahedronGeometry, TorusGeometry, LatheGeometry, CircleGeometry, InstancedMesh, Object3D, Group, ShaderMaterial,
  BackSide, Points, PointsMaterial, DoubleSide, SRGBColorSpace, ACESFilmicToneMapping, PMREMGenerator, CanvasTexture,
  RepeatWrapping, Vector2, Float32BufferAttribute
} from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { Tree } from "./eztree/index.js";
import { TextureLoader, Box3 } from "three";

(function () {
  var canvas = document.getElementById("world");
  if (!canvas) return;
  var renderer;
  try { renderer = new WebGLRenderer({ canvas: canvas, antialias: true, powerPreference: "high-performance" }); } catch (e) { return; }
  var root = document.documentElement, phone = Math.min(window.innerWidth, window.innerHeight) < 600;
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, phone ? 1.5 : 1.75));

  var seed = 7;
  function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
  function smooth(a, b, x) { var t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function tex(w, h, paint, rx, ry) {
    var cv = document.createElement("canvas"); cv.width = w; cv.height = h; paint(cv.getContext("2d"), w, h);
    var t = new CanvasTexture(cv); t.colorSpace = SRGBColorSpace; t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(rx || 1, ry || 1); t.anisotropy = 8; return t;
  }
  function speckle(g, w, h, n, lo, hi) { for (var q = 0; q < n; q++) { var v = Math.round(lo + rnd() * (hi - lo)); g.fillStyle = "rgb(" + v + "," + v + "," + v + ")"; g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2.5, 1 + rnd() * 2.5); } }

  var scene = new Scene();
  scene.fog = new Fog(0xcfe8ff, 170, 820);
  var pm = new PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;          /* soft reflections for paint, metal and water */

  /* ---- the road line ---- */
  var ctrl = [], i;
  for (i = 0; i <= 13; i++) ctrl.push(new Vector3(Math.sin(i * 0.95) * 62 + Math.sin(i * 0.37 + 1) * 34, Math.sin(i * 0.7) * 3.2 + 1.2, 40 - i * 78));
  var path = new CatmullRomCurve3(ctrl, false, "catmullrom", 0.5);
  var N = 520, samples = path.getSpacedPoints(N), STEP = path.getLength() / N;
  function nearest(x, z) {
    var best = 1e9, by = 0;
    for (var k = 0; k <= N; k += 3) { var s = samples[k], dx = s.x - x, dz = s.z - z, d = dx * dx + dz * dz; if (d < best) { best = d; by = s.y; } }
    return [Math.sqrt(best), by];
  }
  function ground(x, z) {
    var raw = 9 * Math.sin(x * 0.021) * Math.cos(z * 0.017) + 6 * Math.sin(x * 0.043 + 1.3) * Math.sin(z * 0.039 + 0.7) + 2.2 * Math.sin(x * 0.11 + z * 0.09) + 0.5 * Math.sin(x * 0.4) * Math.cos(z * 0.37);
    var n = nearest(x, z), d = n[0];
    var far = smooth(70, 230, d) * (46 + 34 * Math.sin(x * 0.016 + 2) * Math.cos(z * 0.013 + 1) + 16 * Math.sin(x * 0.05) * Math.sin(z * 0.047));
    return [lerp(n[1] - 0.3, raw + far, smooth(8, 50, d)), d];
  }

  /* ---- terrain: smooth-shaded, coloured by height and slope, with a fine grain ---- */
  var tg = new PlaneGeometry(680, 1260, phone ? 84 : 132, phone ? 170 : 260);
  tg.rotateX(-Math.PI / 2); tg.translate(0, 0, -470);
  var pos = tg.attributes.position, col = new Float32Array(pos.count * 3), c = new Color();
  var MEADOW = new Color(0x5f8f47), MEADOW2 = new Color(0x86a653), DIRT = new Color(0x8f7f5c), ROCK = new Color(0x7d786f), SNOW = new Color(0xffffff);
  for (i = 0; i < pos.count; i++) {
    var gq = ground(pos.getX(i), pos.getZ(i)), hh = gq[0];
    pos.setY(i, hh);
    c.copy(MEADOW).lerp(MEADOW2, rnd() * 0.8).lerp(DIRT, smooth(9.5, 6.2, gq[1]) * 0.75).lerp(ROCK, smooth(15, 34, hh + rnd() * 7)).lerp(SNOW, smooth(46, 62, hh + rnd() * 8));
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  tg.computeVertexNormals();
  var nrm = tg.attributes.normal, CLIFF = new Color(0x6f6a61), SAND = new Color(0xcbb688), DEEP = new Color(0x3c6b36), FLOWER = new Color(0x9fae58);
  for (i = 0; i < pos.count; i++) {
    var px0 = pos.getX(i), pz0 = pos.getZ(i), py0 = pos.getY(i), up0 = nrm.getY(i), patch = 0.5 + 0.5 * Math.sin(px0 * 0.045 + 1.7) * Math.cos(pz0 * 0.038 + 0.4);
    c.setRGB(col[i * 3], col[i * 3 + 1], col[i * 3 + 2]);
    if (py0 < 30) c.lerp(DEEP, patch * 0.45).lerp(FLOWER, smooth(0.72, 0.95, 0.5 + 0.5 * Math.sin(px0 * 0.13) * Math.sin(pz0 * 0.11)) * 0.35);
    c.lerp(CLIFF, smooth(0.86, 0.66, up0)).lerp(SAND, smooth(-3.6, -5.2, py0));
    if (py0 > 40) c.lerp(SNOW, smooth(0.6, 0.85, up0) * smooth(40, 56, py0));
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  tg.setAttribute("color", new BufferAttribute(col, 3));
  /* far peaks behind the valley, for depth */
  var peakMat = new MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 1, envMapIntensity: 0.2 });
  for (i = 0; i < 16; i++) {
    var pg = new ConeGeometry(110 + rnd() * 90, 150 + rnd() * 130, 7, 3).toNonIndexed(), pp0 = pg.attributes.position, pc = new Float32Array(pp0.count * 3), ph = pg.parameters ? 0 : 0, top0 = -1e9, k0;
    for (k0 = 0; k0 < pp0.count; k0++) { pp0.setX(k0, pp0.getX(k0) + (rnd() - 0.5) * 26); pp0.setZ(k0, pp0.getZ(k0) + (rnd() - 0.5) * 26); top0 = Math.max(top0, pp0.getY(k0)); }
    for (k0 = 0; k0 < pp0.count; k0++) { c.set(0x6c6a66).lerp(SNOW, smooth(top0 * 0.25, top0 * 0.7, pp0.getY(k0))); pc[k0 * 3] = c.r; pc[k0 * 3 + 1] = c.g; pc[k0 * 3 + 2] = c.b; }
    pg.setAttribute("color", new BufferAttribute(pc, 3)); pg.computeVertexNormals();
    var pk = new Mesh(pg, peakMat), side0 = i % 2 ? 1 : -1; pk.position.set(side0 * (400 + rnd() * 170), 40 + rnd() * 30, 120 - i * 78 + rnd() * 40); pk.rotation.y = rnd() * 6; scene.add(pk);
  }
  var TL = new TextureLoader();
  function photo(file, rx, ry) { var t = TL.load("assets/img/world/" + file, function () { window.dispatchEvent(new Event("world:texture")); }); t.colorSpace = SRGBColorSpace; t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 8; return t; }
  var grain = photo("ground-detail.jpg", 120, 222);
  var land = new Mesh(tg, new MeshStandardMaterial({ vertexColors: true, map: grain, roughness: 1, metalness: 0, envMapIntensity: 0.3 }));
  land.receiveShadow = true; scene.add(land);

  /* ---- water in the low ground ---- */
  var water = new Mesh(new PlaneGeometry(900, 1500), new MeshPhysicalMaterial({ color: 0x2b78c2, roughness: 0.06, metalness: 0.2, envMapIntensity: 1.4, transparent: true, opacity: 0.94 }));
  water.rotation.x = -Math.PI / 2; water.position.set(0, -5.6, -470); scene.add(water);

  /* ---- road with a painted surface, kerbs, guard rails ---- */
  function ribbon(inner, outer, lift, vrep, top) {
    var v = [], uv = [], idx = [], t = new Vector3(), s = new Vector3(), up = new Vector3(0, 1, 0);
    for (var k = 0; k <= N; k++) {
      var p = samples[k]; t.copy(samples[Math.min(N, k + 1)]).sub(samples[Math.max(0, k - 1)]).normalize(); s.crossVectors(t, up).normalize();
      v.push(p.x + s.x * inner, p.y + lift, p.z + s.z * inner, p.x + s.x * outer, p.y + (top === undefined ? lift : top), p.z + s.z * outer);
      uv.push(0, k * STEP / vrep, 1, k * STEP / vrep);
      if (k < N) { var a = k * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    }
    var bg = new BufferGeometry(); bg.setAttribute("position", new Float32BufferAttribute(v, 3)); bg.setAttribute("uv", new Float32BufferAttribute(uv, 2)); bg.setIndex(idx); bg.computeVertexNormals(); return bg;
  }
  var roadTex = tex(256, 512, function (g, w, h) {
    g.fillStyle = "#474c5f"; g.fillRect(0, 0, w, h); speckle(g, w, h, 9000, 52, 108);
    g.fillStyle = "rgba(20,22,30,.28)"; g.fillRect(w * 0.24, 0, w * 0.1, h); g.fillRect(w * 0.66, 0, w * 0.1, h);     /* rubbered-in lines */
    g.fillStyle = "#f2f4fb"; g.fillRect(w * 0.035, 0, w * 0.022, h); g.fillRect(w * 0.943, 0, w * 0.022, h); g.fillRect(w * 0.492, 0, w * 0.016, h * 0.42);
  });
  var road = new Mesh(ribbon(-5.4, 5.4, 0.03, 14), new MeshStandardMaterial({ map: roadTex, roughness: 0.82, metalness: 0.02, envMapIntensity: 0.5, side: DoubleSide }));
  road.receiveShadow = true; scene.add(road);
  var verge = new Mesh(ribbon(-7.6, 7.6, 0.0, 7), new MeshStandardMaterial({ map: photo("dirt.jpg", 2.2, 1), color: 0xc9bfa6, roughness: 1, envMapIntensity: 0.2, side: DoubleSide })); verge.receiveShadow = true; scene.add(verge);
  var steel = new MeshStandardMaterial({ color: 0xc9d0dc, roughness: 0.32, metalness: 0.9, side: DoubleSide });
  [[8.4, 8.42], [-8.4, -8.42]].forEach(function (o) { var m = new Mesh(ribbon(o[0], o[1], 0.42, 4, 0.92), steel); m.castShadow = true; scene.add(m); });
  var dummy = new Object3D(), posts = new InstancedMesh(new BoxGeometry(0.12, 0.95, 0.12), steel, Math.floor(N / 4) * 2 + 2), pn = 0;
  for (i = 0; i < N; i += 4) [8.5, -8.5].forEach(function (o) {
    var a = samples[i], b = samples[i + 1], tx = b.x - a.x, tz = b.z - a.z, tl = Math.hypot(tx, tz) || 1;
    dummy.position.set(a.x + tz / tl * o, a.y + 0.47, a.z - tx / tl * o); dummy.rotation.set(0, Math.atan2(tx, tz), 0); dummy.scale.set(1, 1, 1); dummy.updateMatrix(); posts.setMatrixAt(pn++, dummy.matrix);
  });
  posts.count = pn; posts.castShadow = true; scene.add(posts);
  var kerbs = new InstancedMesh(new BoxGeometry(1.3, 0.14, STEP * 2.02), new MeshStandardMaterial({ roughness: 0.6, envMapIntensity: 0.5 }), 700), kn = 0, RED = new Color(0xe5383b), WH = new Color(0xf7f7f7);
  for (i = 2; i < N - 2 && kn < 698; i += 2) {
    var pa = samples[i - 2], pb = samples[i], pc = samples[i + 2], turn = (pb.x - pa.x) * (pc.z - pb.z) - (pb.z - pa.z) * (pc.x - pb.x);
    if (Math.abs(turn) < 0.3) continue;
    var tx0 = pc.x - pa.x, tz0 = pc.z - pa.z, tl0 = Math.hypot(tx0, tz0), sd = turn > 0 ? 1 : -1;
    dummy.position.set(pb.x + tz0 / tl0 * sd * 6.05, pb.y + 0.05, pb.z - tx0 / tl0 * sd * 6.05); dummy.rotation.set(0, Math.atan2(tx0, tz0), sd * 0.07); dummy.updateMatrix();
    kerbs.setMatrixAt(kn, dummy.matrix); kerbs.setColorAt(kn, (i / 2) % 2 ? RED : WH); kn++;
  }
  kerbs.count = kn; kerbs.receiveShadow = true; scene.add(kerbs);

  function frameAt(u) { var p = path.getPointAt(u), t = path.getTangentAt(u), s = new Vector3().crossVectors(t, new Vector3(0, 1, 0)).normalize(); return { p: p, t: t, s: s }; }
  function place(obj, u, side, lift) { var f = frameAt(u); obj.position.copy(f.p).addScaledVector(f.s, side || 0); obj.position.y += lift || 0; obj.lookAt(obj.position.clone().add(f.t)); scene.add(obj); return obj; }
  function shade(g) { g.traverse(function (o) { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; }
  function box(w, h, d, mat, x, y, z, parent) { var m = new Mesh(new BoxGeometry(w, h, d), mat); m.position.set(x, y, z); parent.add(m); return m; }

  /* ---- start gantry with its five lights, a grandstand, and the chequered finish ---- */
  var dark = new MeshStandardMaterial({ color: 0x20242f, roughness: 0.55, metalness: 0.6 }), concrete = new MeshStandardMaterial({ color: 0xcfd4de, roughness: 0.9 });
  var lampMat = new MeshStandardMaterial({ color: 0x3a0b0c, emissive: 0xff2a2a, emissiveIntensity: 2.4, roughness: 0.4 });
  var gantry = new Group();
  [-9.4, 9.4].forEach(function (x) { box(0.5, 8.6, 0.5, dark, x, 4.3, 0, gantry); box(1.3, 0.3, 1.3, concrete, x, 0.15, 0, gantry); });
  box(19.3, 0.34, 0.5, dark, 0, 8.4, 0, gantry); box(19.3, 0.34, 0.5, dark, 0, 7.2, 0, gantry);
  for (i = -9; i < 9; i++) { var br = box(0.14, 1.75, 0.14, dark, i + 0.5, 7.8, 0, gantry); br.rotation.z = i % 2 ? 0.6 : -0.6; }
  for (i = 0; i < 5; i++) { box(1.25, 2.1, 0.5, dark, -3.4 + i * 1.7, 6.0, 0, gantry); [5.5, 6.4].forEach(function (y) { var l = new Mesh(new CylinderGeometry(0.32, 0.32, 0.12, 20), lampMat); l.rotation.x = Math.PI / 2; l.position.set(-3.4 + i * 1.7, y, -0.3); gantry.add(l); }); }
  place(shade(gantry), 0.012);
  var stand = new Group(), seat = new MeshStandardMaterial({ color: 0x2f55d6, roughness: 0.7 });
  for (i = 0; i < 6; i++) { box(34, 0.7, 1.6, concrete, 0, 0.5 + i * 0.75, i * 1.5, stand); box(33.4, 0.22, 0.7, seat, 0, 1.0 + i * 0.75, i * 1.5 + 0.2, stand); }
  box(36, 0.3, 11.5, dark, 0, 8.6, 4.2, stand).rotation.x = -0.08; [-16.5, -5.5, 5.5, 16.5].forEach(function (x) { box(0.4, 8.4, 0.4, dark, x, 4.2, 9.4, stand); });
  var st = place(shade(stand), 0.045, 22); st.rotateY(Math.PI / 2);
  var flagTex = tex(256, 64, function (g, w, h) { for (var a = 0; a < 16; a++) for (var b = 0; b < 4; b++) { g.fillStyle = (a + b) % 2 ? "#0e1016" : "#ffffff"; g.fillRect(a * 16, b * 16, 16, 16); } });
  var finish = new Group();
  [-9.4, 9.4].forEach(function (x) { box(0.5, 8.6, 0.5, dark, x, 4.3, 0, finish); });
  box(19.3, 2.2, 0.3, new MeshStandardMaterial({ map: flagTex, roughness: 0.7 }), 0, 7.6, 0, finish);
  place(shade(finish), 0.985);
  var lineMat = new MeshBasicMaterial({ map: flagTex, polygonOffset: true, polygonOffsetFactor: -4 });
  [0.03, 0.9795].forEach(function (u) { var m = new Mesh(new PlaneGeometry(10.6, 1.6), lineMat); m.rotation.x = -Math.PI / 2; var gq2 = new Group(); gq2.add(m); place(gq2, u, 0, 0.06); });

  /* ---- lamp posts that come on at night ---- */
  var bulbMat = new MeshStandardMaterial({ color: 0xfff1cf, emissive: 0xffd9a0, emissiveIntensity: 0, roughness: 0.4 });
  for (i = 1; i < 26; i++) { var lp = new Group(); var pole = new Mesh(new CylinderGeometry(0.09, 0.13, 7.5, 8), dark); pole.position.y = 3.75; lp.add(pole); box(0.12, 0.12, 2.2, dark, 0, 7.45, 0, lp).rotation.y = Math.PI / 2; var bulb = new Mesh(new SphereGeometry(0.3, 12, 10), bulbMat); bulb.position.set(i % 2 ? -1.1 : 1.1, 7.3, 0); lp.add(bulb); place(shade(lp), i / 26.5 + 0.02, i % 2 ? 10.2 : -10.2); }

  /* ---- clouds ---- */
  var cloudMat = new MeshStandardMaterial({ color: 0xffffff, roughness: 1, envMapIntensity: 0.25, fog: false }), puff = new IcosahedronGeometry(1, 3);
  for (i = 0; i < (phone ? 9 : 14); i++) {
    var parts = [], np = 5 + Math.floor(rnd() * 4);
    for (var q = 0; q < np; q++) { var gq3 = puff.clone(), sc0 = 7 + rnd() * 9; gq3.scale(sc0 * 1.5, sc0 * 0.7, sc0); gq3.translate((q - np / 2) * 11 + rnd() * 5, rnd() * 4, rnd() * 9 - 4); parts.push(gq3); }
    var cl = new Mesh(mergeGeometries(parts), cloudMat); cl.position.set(-320 + rnd() * 640, 95 + rnd() * 70, 60 - rnd() * 1100); cl.rotation.y = rnd() * 3; scene.add(cl);
  }

  /* ---- the car: an original open-wheel racer, lofted from smooth sections ---- */
  function loft(st, seg) {                                             /* stations: [z, half width, height, centre y, squareness] */
    seg = seg || 22; var v = [], idx = [], n = st.length;
    for (var a = 0; a < n; a++) for (var b = 0; b < seg; b++) {
      var th = b / seg * Math.PI * 2, e = 2 / st[a][4], cx = Math.cos(th), sy = Math.sin(th);
      v.push(st[a][1] * Math.sign(cx) * Math.pow(Math.abs(cx), e), st[a][3] + st[a][2] / 2 * Math.sign(sy) * Math.pow(Math.abs(sy), e), st[a][0]);
    }
    for (a = 0; a < n - 1; a++) for (b = 0; b < seg; b++) { var p0 = a * seg + b, p1 = a * seg + (b + 1) % seg, p2 = p0 + seg, p3 = p1 + seg; idx.push(p0, p1, p2, p1, p3, p2); }
    [0, n - 1].forEach(function (a2) { var cidx = v.length / 3; v.push(0, st[a2][3], st[a2][0]); for (var b2 = 0; b2 < seg; b2++) { var q0 = a2 * seg + b2, q1 = a2 * seg + (b2 + 1) % seg; if (a2) idx.push(cidx, q0, q1); else idx.push(cidx, q1, q0); } });
    var g = new BufferGeometry(); g.setAttribute("position", new Float32BufferAttribute(v, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
  }
  var paint = new MeshPhysicalMaterial({ color: 0xf5f7ff, roughness: 0.32, metalness: 0.1, clearcoat: 1, clearcoatRoughness: 0.06, envMapIntensity: 1.25 });
  var blue = new MeshPhysicalMaterial({ color: 0x1b3bff, roughness: 0.3, metalness: 0.15, clearcoat: 1, clearcoatRoughness: 0.06, envMapIntensity: 1.3 });
  var cyan = new MeshPhysicalMaterial({ color: 0x00c2ee, roughness: 0.3, metalness: 0.1, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 1.2 });
  var carbon = new MeshStandardMaterial({ color: 0x14161d, roughness: 0.42, metalness: 0.45, envMapIntensity: 0.9 });
  var rubber = new MeshStandardMaterial({ color: 0x0c0d11, roughness: 0.93, metalness: 0, envMapIntensity: 0.35 });
  var alloy = new MeshStandardMaterial({ color: 0xbfc5d2, roughness: 0.25, metalness: 0.95 });
  var car = new Group();
  function add(g, mat, x, y, z) { var m = new Mesh(g, mat); m.position.set(x || 0, y || 0, z || 0); car.add(m); return m; }
  add(loft([[2.78, 0.07, 0.1, 0.3, 2.4], [2.3, 0.14, 0.17, 0.33, 2.6], [1.5, 0.25, 0.3, 0.4, 2.8], [0.8, 0.36, 0.46, 0.46, 3], [0.1, 0.43, 0.56, 0.5, 3.2], [-0.8, 0.42, 0.6, 0.53, 3], [-1.6, 0.3, 0.5, 0.5, 2.6], [-2.4, 0.15, 0.3, 0.45, 2.4]]), paint);   /* nose and tub */
  add(loft([[0.35, 0.1, 0.16, 0.88, 2.2], [-0.1, 0.17, 0.34, 0.95, 2.4], [-1.1, 0.13, 0.5, 0.84, 2.2], [-1.9, 0.06, 0.42, 0.74, 2], [-2.45, 0.025, 0.3, 0.66, 2]]), blue);   /* air box and engine cover */
  [-1, 1].forEach(function (sx) {
    add(loft([[1.0, 0.08, 0.16, 0.42, 2.6], [0.55, 0.27, 0.36, 0.44, 3.2], [-0.5, 0.3, 0.36, 0.42, 3], [-1.5, 0.2, 0.24, 0.37, 2.6], [-2.0, 0.08, 0.12, 0.33, 2.4]], 18), paint, sx * 0.63);   /* side pods */
    add(new BoxGeometry(0.34, 0.2, 0.05), carbon, sx * 0.63, 0.46, 0.99);                                           /* intake */
    add(new BoxGeometry(0.05, 0.05, 0.3), carbon, sx * 0.52, 0.86, 0.72); add(new BoxGeometry(0.2, 0.11, 0.07), blue, sx * 0.62, 0.9, 0.84);   /* mirror */
  });
  add(new BoxGeometry(1.72, 0.04, 3.9), carbon, 0, 0.13, -0.35);                                                    /* floor */
  add(new BoxGeometry(1.2, 0.26, 0.9), carbon, 0, 0.26, -2.62).rotation.x = -0.32;                                    /* diffuser */
  add(new BoxGeometry(0.18, 0.02, 2.3), blue, 0, 0.555, 1.7).rotation.x = 0.118;                                      /* nose stripe */
  /* front wing: main plane, two flaps, end plates, pylons */
  add(new BoxGeometry(2.0, 0.035, 0.42), paint, 0, 0.2, 2.92); 
  [-1, 1].forEach(function (sx) {
    var f1 = add(new BoxGeometry(0.78, 0.03, 0.26), blue, sx * 0.6, 0.29, 2.76); f1.rotation.x = -0.32; var f2 = add(new BoxGeometry(0.78, 0.03, 0.2), cyan, sx * 0.6, 0.38, 2.6); f2.rotation.x = -0.55;
    add(new BoxGeometry(0.035, 0.3, 0.62), blue, sx * 1.0, 0.3, 2.84); add(new BoxGeometry(0.03, 0.2, 0.3), carbon, sx * 0.1, 0.27, 2.74);
  });
  /* rear wing: two planes, end plates, pillars, beam wing, rain light */
  var rw = add(new BoxGeometry(1.06, 0.04, 0.36), blue, 0, 1.0, -2.5); rw.rotation.x = 0.16; var rw2 = add(new BoxGeometry(1.06, 0.035, 0.22), cyan, 0, 1.13, -2.68); rw2.rotation.x = 0.5;
  [-1, 1].forEach(function (sx) { add(new BoxGeometry(0.03, 0.62, 0.72), paint, sx * 0.545, 0.88, -2.52); add(new BoxGeometry(0.04, 0.5, 0.1), carbon, sx * 0.11, 0.74, -2.44); });
  add(new BoxGeometry(0.98, 0.03, 0.2), carbon, 0, 0.56, -2.56);
  var rainMat = new MeshStandardMaterial({ color: 0x400808, emissive: 0xff1a1a, emissiveIntensity: 0.6 }); add(new BoxGeometry(0.09, 0.14, 0.04), rainMat, 0, 0.42, -2.82);
  /* cockpit, helmet, halo */
  add(new BoxGeometry(0.5, 0.08, 0.86), carbon, 0, 0.775, 0.42);
  add(new SphereGeometry(0.155, 20, 16), cyan, 0, 0.9, 0.28); add(new SphereGeometry(0.158, 16, 10, 0, Math.PI * 2, 1.05, 0.75), carbon, 0, 0.9, 0.3).rotation.x = -1.2;
  var halo = add(new TorusGeometry(0.31, 0.034, 10, 28, Math.PI), carbon, 0, 0.99, 0.36); halo.rotation.x = -Math.PI / 2;
  var hp = add(new CylinderGeometry(0.03, 0.036, 0.34, 10), carbon, 0, 0.87, 0.71); hp.rotation.x = 0.55;
  add(new BoxGeometry(0.06, 0.07, 0.12), blue, 0, 1.2, -0.1);                                                         /* camera pod */
  /* wheels: lathed tyres with rounded shoulders, alloy rims with spokes, wishbones */
  function wheel(r, w) {
    var pr = [], hw = w / 2, rr = 0.07;
    [[r - 0.13, -hw], [r - rr, -hw], [r - 0.02, -hw + 0.02], [r, -hw + rr], [r, hw - rr], [r - 0.02, hw - 0.02], [r - rr, hw], [r - 0.13, hw]].forEach(function (pt) { pr.push(new Vector2(pt[0], pt[1])); });
    var g = new Group(), ty = new Mesh(new LatheGeometry(pr, 36), rubber); g.add(ty);
    var rim = new Mesh(new CylinderGeometry(r - 0.125, r - 0.125, w * 0.86, 28, 1, true), alloy); g.add(rim);
    var face = new Mesh(new CylinderGeometry(r - 0.13, r - 0.13, 0.03, 28), carbon); face.position.y = w * 0.2; g.add(face);
    for (var k = 0; k < 7; k++) { var sp = new Mesh(new BoxGeometry(0.035, 0.03, r - 0.15), alloy); sp.position.y = w * 0.24; sp.rotation.y = k / 7 * Math.PI * 2; sp.translateZ((r - 0.15) / 2); g.add(sp); }
    var nut = new Mesh(new CylinderGeometry(0.045, 0.045, 0.07, 10), cyan); nut.position.y = w * 0.27; g.add(nut);
    return g;
  }
  var wheels = [];
  [[-0.86, 1.72, 0.345, 0.34], [0.86, 1.72, 0.345, 0.34], [-0.84, -1.78, 0.36, 0.42], [0.84, -1.78, 0.36, 0.42]].forEach(function (w) {
    var hub = new Group(), wh = wheel(w[2], w[3]); wh.rotation.z = w[0] < 0 ? Math.PI / 2 : -Math.PI / 2; hub.add(wh); hub.position.set(w[0], w[2], w[1]); car.add(hub); wheels.push(hub);
    [[0.52, 0.34], [0.36, -0.3]].forEach(function (arm) {                                                               /* wishbones to the tub */
      [0.18, -0.18].forEach(function (dz) {
        var a = new Vector3(w[0] * 0.82, arm[0] * 0.6 + 0.12, w[1]), b = new Vector3(Math.sign(w[0]) * 0.3, arm[0], w[1] + dz + arm[1] * 0.4), m = new Mesh(new CylinderGeometry(0.014, 0.014, a.distanceTo(b), 6), carbon);
        m.position.copy(a).add(b).multiplyScalar(0.5); m.lookAt(b); m.rotateX(Math.PI / 2); car.add(m);
      });
    });
  });
  shade(car);
  var beams = new SpotLight(0xdfe9ff, 0, 70, 0.5, 0.6, 1.4); beams.position.set(0, 0.5, 2.4); beams.target.position.set(0, 0, 14); car.add(beams); car.add(beams.target);
  scene.add(car);

  /* ---- sky dome, sun or moon, stars ---- */
  var sky = new Mesh(new SphereGeometry(900, 32, 16), new ShaderMaterial({
    side: BackSide, depthWrite: false, fog: false, toneMapped: false, uniforms: { top: { value: new Color() }, bottom: { value: new Color() } },
    vertexShader: "varying float h; void main(){ h = normalize(position).y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
    fragmentShader: "uniform vec3 top; uniform vec3 bottom; varying float h; void main(){ float t = smoothstep(-0.04, 0.7, h); gl_FragColor = vec4(pow(mix(bottom, top, t), vec3(1.0/2.2)), 1.0); }"
  }));
  scene.add(sky);
  var disc = new Mesh(new CircleGeometry(30, 48), new MeshBasicMaterial({ color: 0xfff4d6, fog: false, toneMapped: false }));
  var glow = new Mesh(new CircleGeometry(92, 48), new MeshBasicMaterial({ color: 0xfff4d6, fog: false, transparent: true, opacity: 0.2, depthWrite: false, toneMapped: false }));
  scene.add(glow); scene.add(disc);
  var sp2 = new Float32Array(420 * 3);
  for (i = 0; i < 420; i++) { var th2 = rnd() * Math.PI * 2, ph2 = 0.1 + rnd() * 1.35; sp2[i * 3] = Math.cos(th2) * Math.cos(ph2) * 860; sp2[i * 3 + 1] = Math.sin(ph2) * 860; sp2[i * 3 + 2] = Math.sin(th2) * Math.cos(ph2) * 860; }
  var sg = new BufferGeometry(); sg.setAttribute("position", new BufferAttribute(sp2, 3));
  var stars = new Points(sg, new PointsMaterial({ color: 0xffffff, size: 2.1, sizeAttenuation: false, transparent: true, opacity: 0, fog: false, depthWrite: false, toneMapped: false }));
  scene.add(stars);

  var hemi = new HemisphereLight(0xffffff, 0x6fa37a, 1.5), sun = new DirectionalLight(0xffffff, 3);
  sun.castShadow = true; sun.shadow.mapSize.set(phone ? 1024 : 2048, phone ? 1024 : 2048);
  var sc = sun.shadow.camera; sc.left = -42; sc.right = 42; sc.top = 42; sc.bottom = -42; sc.near = 1; sc.far = 260; sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.5; sun.shadow.radius = 3;
  scene.add(hemi); scene.add(sun); scene.add(sun.target);

  /* ---- the day, keyed to the story: hero, three beats, contact ---- */
  var DAY = [
    { at: 0.00, top: 0x2f7dff, bottom: 0xcfe6ff, sun: 0xfff3d0, light: 0xfff4e0, li: 1.15, amb: 0.95, gnd: 0x7fb388, elev: 0.36, stars: 0, exp: 1.0, wat: 0x2b78c2, night: 0 },
    { at: 0.25, top: 0x1463ff, bottom: 0xb7e6f2, sun: 0xffffff, light: 0xffffff, li: 1.25, amb: 1.0, gnd: 0x7fb388, elev: 0.5, stars: 0, exp: 1.02, wat: 0x1f6fc0, night: 0 },
    { at: 0.50, top: 0x5a3fd0, bottom: 0xff8f66, sun: 0xff7a40, light: 0xff9463, li: 1.2, amb: 0.62, gnd: 0x8a566a, elev: 0.13, stars: 0.05, exp: 1.0, wat: 0xb5557a, night: 0.25 },
    { at: 0.75, top: 0x112a78, bottom: 0x5f73e8, sun: 0xe3ebff, light: 0x8ea8ff, li: 0.7, amb: 0.55, gnd: 0x26387a, elev: 0.32, stars: 0.6, exp: 1.05, wat: 0x1f3f9a, night: 0.8 },
    { at: 1.00, top: 0x050922, bottom: 0x1d2f86, sun: 0xeaf0ff, light: 0x8ea8ff, li: 0.6, amb: 0.42, gnd: 0x1a2764, elev: 0.38, stars: 1, exp: 1.1, wat: 0x0f2466, night: 1 }
  ];
  var ca = new Color(), cb = new Color();
  function mixc(target, a, b, t) { target.copy(ca.set(a)).lerp(cb.set(b), t); }
  function setDay(p) {
    var a = DAY[0], b = DAY[DAY.length - 1];
    for (var k = 0; k < DAY.length - 1; k++) if (p >= DAY[k].at && p <= DAY[k + 1].at) { a = DAY[k]; b = DAY[k + 1]; break; }
    var t = smooth(a.at, b.at, p), U = sky.material.uniforms, night = lerp(a.night, b.night, t);
    mixc(U.top.value, a.top, b.top, t); mixc(U.bottom.value, a.bottom, b.bottom, t); scene.fog.color.copy(U.bottom.value);
    mixc(disc.material.color, a.sun, b.sun, t); glow.material.color.copy(disc.material.color);
    mixc(sun.color, a.light, b.light, t); sun.intensity = lerp(a.li, b.li, t) * 3.5; hemi.intensity = lerp(a.amb, b.amb, t) * 1.2;
    mixc(hemi.groundColor, a.gnd, b.gnd, t); hemi.color.copy(U.top.value).lerp(cb.set(0xffffff), 0.6);
    mixc(water.material.color, a.wat, b.wat, t); stars.material.opacity = lerp(a.stars, b.stars, t);
    scene.environmentIntensity = lerp(a.amb, b.amb, t) * 0.6; renderer.toneMappingExposure = lerp(a.exp, b.exp, t);
    bulbMat.emissiveIntensity = night * 3.2; beams.intensity = night * 260; rainMat.emissiveIntensity = 0.6 + night * 2.6;
    cloudMat.color.copy(U.bottom.value).lerp(cb.set(0xffffff), 0.55 - night * 0.3);
    return lerp(a.elev, b.elev, t);
  }

  /* ---- camera views relative to the car: [right, up, ahead, look ahead, look up] ---- */
  var VIEWS = [
    { at: 0.00, v: [6.0, 1.45, 8.6, 0.3, 0.7] },     /* hero: on the grid, front three-quarter */
    { at: 0.12, v: [2.6, 2.4, -8.5, 6, 1.4] },       /* pulling away */
    { at: 0.25, v: [3.4, 2.1, -8.4, 7, 1.3] },       /* beat one: chase through the bends */
    { at: 0.38, v: [-10, 30, -22, 10, 1] },          /* high over the valley */
    { at: 0.50, v: [8.0, 1.15, 2.4, 0.4, 0.75] },     /* beat two: from the track side, at dusk */
    { at: 0.62, v: [-3.2, 1.5, -6.8, 7, 1.5] },      /* low and close */
    { at: 0.75, v: [-8.0, 1.25, 4.4, 0.6, 0.85] },     /* beat three: the other side, blue hour */
    { at: 0.88, v: [3, 2.2, -8.4, 7, 1.4] },
    { at: 1.00, v: [6.8, 1.7, 9.6, 0.3, 0.3] }       /* contact: at the finish, at night */
  ];
  function view(p) {
    var a = VIEWS[0], b = VIEWS[VIEWS.length - 1];
    for (var k = 0; k < VIEWS.length - 1; k++) if (p >= VIEWS[k].at && p <= VIEWS[k + 1].at) { a = VIEWS[k]; b = VIEWS[k + 1]; break; }
    var t = smooth(a.at, b.at, p), out = [];
    for (var q = 0; q < 5; q++) out.push(lerp(a.v[q], b.v[q], t));
    return out;
  }

  /* ---- pines and rocks, planted clear of every camera position and its view of the car ---- */
  (function plant() {
    var clear = [];
    for (var q = 0; q <= 200; q++) [1, 1.3].forEach(function (nf) {
      var pp = q / 200, f = frameAt(0.03 + 0.945 * pp), vv = view(pp);
      clear.push([f.p.x + f.s.x * vv[0] * nf + f.t.x * vv[2] * nf, f.p.z + f.s.z * vv[0] * nf + f.t.z * vv[2] * nf, f.p.x, f.p.z]);
    });
    function blocked(x, z) {
      for (var q = 0; q < clear.length; q++) {
        var cl = clear[q], ex = cl[2] - cl[0], ez = cl[3] - cl[1], len = ex * ex + ez * ez || 1, tt = Math.max(0, Math.min(1, ((x - cl[0]) * ex + (z - cl[1]) * ez) / len));
        var px = cl[0] + ex * tt - x, pz = cl[1] + ez * tt - z, lim = tt < 0.25 ? 10 : 5;
        if (px * px + pz * pz < lim * lim) return true;
      }
      return false;
    }
    function tint(g, a, b) { var n = g.attributes.position.count, arr = new Float32Array(n * 3), y0 = 1e9, y1 = -1e9, k; for (k = 0; k < n; k++) { y0 = Math.min(y0, g.attributes.position.getY(k)); y1 = Math.max(y1, g.attributes.position.getY(k)); } for (k = 0; k < n; k++) { c.set(a).lerp(cb.set(b), (g.attributes.position.getY(k) - y0) / (y1 - y0 || 1)); arr[k * 3] = c.r; arr[k * 3 + 1] = c.g; arr[k * 3 + 2] = c.b; } g.setAttribute("color", new BufferAttribute(arr, 3)); return g; }
    function colored(g, fn) { var P0 = g.attributes.position, arr = new Float32Array(P0.count * 3); for (var k = 0; k < P0.count; k++) { fn(P0.getX(k), P0.getY(k), P0.getZ(k), k); arr[k * 3] = c.r; arr[k * 3 + 1] = c.g; arr[k * 3 + 2] = c.b; } g.setAttribute("color", new BufferAttribute(arr, 3)); return g; }
    function bough(r, h, y, n, droop, rot) {                       /* one ring of branches: convex on top, scalloped and drooping at the rim */
      var v = [], cl2 = [], idx = [], INNER = new Color(0x123a2c), MID = new Color(0x1f5f44), TIP = new Color(0x4aa869);
      for (var k = 0; k < n; k++) {
        var a2 = rot + k / n * Math.PI * 2, long = k % 2 ? 1 : 0.72, rr = r * long * (0.9 + rnd() * 0.2), dy = (k % 2 ? droop : droop * 0.35) * (0.8 + rnd() * 0.4), cx = Math.cos(a2), sz = Math.sin(a2);
        v.push(cx * r * 0.08, y + h, sz * r * 0.08, cx * rr * 0.5, y + h * 0.5, sz * rr * 0.5, cx * rr * 0.86, y + h * 0.12 - dy * 0.4, sz * rr * 0.86, cx * rr, y - dy, sz * rr);
        [INNER, MID, c.copy(MID).lerp(TIP, 0.55).clone(), c.copy(TIP).lerp(cb.set(0x8fd47a), rnd() * 0.5).clone()].forEach(function (q) { cl2.push(q.r, q.g, q.b); });
        var p0 = k * 4, p1 = ((k + 1) % n) * 4; for (var row = 0; row < 3; row++) idx.push(p0 + row, p1 + row, p0 + row + 1, p1 + row, p1 + row + 1, p0 + row + 1);
      }
      var g = new BufferGeometry(); g.setAttribute("position", new Float32BufferAttribute(v, 3)); g.setAttribute("color", new Float32BufferAttribute(cl2, 3)); g.setIndex(idx); g.computeVertexNormals(); return g.toNonIndexed();
    }
    function conifer(H, R, tiers, lean) {
      var parts = [], trunk = new CylinderGeometry(0.07, 0.3 + R * 0.04, H, 8, 4); trunk.translate(0, H / 2, 0);
      var tp = trunk.attributes.position; for (var k = 0; k < tp.count; k++) tp.setX(k, tp.getX(k) + Math.sin(tp.getY(k) / H * 2.4) * lean);
      parts.push(colored(trunk.toNonIndexed(), function (x, y) { c.set(0x3d2e24).lerp(cb.set(0x6e5642), 0.3 + 0.5 * rnd()); }));
      for (var t = 0; t < tiers; t++) {
        var f = t / (tiers - 1), y = H * (0.2 + 0.72 * f), r = R * Math.pow(1 - f, 0.85) + 0.22, h = H * 0.78 / tiers * 2.1;
        parts.push(bough(r, h, y, 12 + Math.round(r * 2) * 2, 0.5 + r * 0.22, rnd() * 3));
      }
      var tip = new ConeGeometry(0.2, H * 0.14, 7); tip.translate(0, H * 1.0, 0); parts.push(colored(tip.toNonIndexed(), function () { c.set(0x3f9a63); }));
      var g = mergeGeometries(parts.map(function (q) { q.deleteAttribute("uv"); return q; })); g.computeVertexNormals(); return g;
    }
    function blob(r, x, y, z, light) {                                /* a lumpy leaf mass, lighter on top */
      var g = new IcosahedronGeometry(r, 3), P0 = g.attributes.position;
      for (var k = 0; k < P0.count; k++) { var px = P0.getX(k), py = P0.getY(k), pz = P0.getZ(k), d = 1 + 0.13 * Math.sin(px * 4.1 + y) * Math.cos(pz * 3.7 + x) + 0.07 * Math.sin(py * 7 + z); P0.setXYZ(k, px * d + x, py * d * 0.86 + y, pz * d + z); }
      return colored(g.toNonIndexed(), function (px2, py2) { c.set(0x1f6a3a).lerp(cb.set(light), smooth(y - r, y + r, py2) * (0.75 + rnd() * 0.25)); });
    }
    function broadleaf(H, light) {
      var parts = [], trunk = new CylinderGeometry(0.16, 0.34, H * 0.62, 8, 3); trunk.translate(0, H * 0.31, 0);
      parts.push(colored(trunk.toNonIndexed(), function () { c.set(0x4a3a2c).lerp(cb.set(0x7a6248), rnd() * 0.6); }));
      [[0, 0.7, 0, 0.42], [0.9, 0.62, 0.3, 0.3], [-0.8, 0.6, 0.5, 0.3], [0.2, 0.6, -0.9, 0.31], [-0.5, 0.86, -0.3, 0.27], [0.5, 0.9, 0.5, 0.25], [-0.2, 0.5, 0.2, 0.3]].forEach(function (q) { parts.push(blob(H * q[3], q[0] * H * 0.28, H * q[1], q[2] * H * 0.28, light)); });
      var g = mergeGeometries(parts.map(function (q) { q.deleteAttribute("uv"); return q; })); g.computeVertexNormals(); return g;
    }
    function bushGeo() { var parts = [blob(0.75, 0, 0.5, 0, 0x6fc070), blob(0.55, 0.6, 0.38, 0.2, 0x86cf6a), blob(0.5, -0.5, 0.35, -0.3, 0x5fb565)]; var g = mergeGeometries(parts.map(function (q) { q.deleteAttribute("uv"); return q; })); g.computeVertexNormals(); return g; }
    var treeMat = new MeshStandardMaterial({ vertexColors: true, roughness: 0.95, envMapIntensity: 0.2, side: DoubleSide });
    /* near the road: trees grown by the open-source ez-tree generator, with real bark and leaf textures */
    function grown(preset, height, leaves) {
      var t = new Tree(); t.loadPreset(preset);
      var pine = t.options.type === "evergreen";
      t.options.leaves.count = Math.max(3, Math.round(t.options.leaves.count * leaves * (pine ? 1.5 : 1.15))); t.options.leaves.size *= pine ? 1.7 : 1.25; t.options.leaves.alphaTest = pine ? 0.1 : 0.25; t.generate();
      var bb = new Box3().setFromBufferAttribute(t.branchesMesh.geometry.attributes.position);
      t.branchesMesh.material.shininess = 4; t.leavesMesh.material.shininess = 6;
      return { b: t.branchesMesh, l: t.leavesMesh, k: height / Math.max(1, bb.max.y) };
    }
    var NEAR = [["Oak Medium", 10.5, phone ? 0.5 : 0.85, 0.36], ["Ash Medium", 12, phone ? 0.5 : 0.85, 0.3], ["Oak Small", 6.5, phone ? 0.5 : 0.85, 0.2], ["Ash Small", 7, phone ? 0.5 : 0.85, 0.14], ["Bush 1", 2.2, phone ? 0.5 : 0.8, 0.14]];
    var NEARN = phone ? 60 : 150;
    NEAR.forEach(function (q, ki) {
      var kind = grown(q[0], q[1], q[2]), want = Math.round(NEARN * q[3] * (ki === 4 ? 2.4 : 1)), mats = [], n = 0, guard = 0, bush = ki === 4;
      while (n < want && guard++ < 20000) {
        var sp = samples[Math.floor(rnd() * N)], ang = rnd() * Math.PI * 2, dist = (bush ? 10.6 : 15) + Math.pow(rnd(), 1.7) * (bush ? 40 : 62), x = sp.x + Math.cos(ang) * dist, z = sp.z + Math.sin(ang) * dist, gg = ground(x, z);
        if (gg[1] < (bush ? 10.4 : 14.5) || gg[0] > 20 || gg[0] < -4.4 || blocked(x, z)) continue;
        var s1 = kind.k * (0.8 + rnd() * 0.45); dummy.position.set(x, gg[0] - 0.1, z); dummy.rotation.set(0, rnd() * 6.28, 0); dummy.scale.set(s1, s1 * (0.92 + rnd() * 0.2), s1); dummy.updateMatrix(); mats.push(dummy.matrix.clone()); n++;
      }
      [kind.b, kind.l].forEach(function (m, mi) {
        var im = new InstancedMesh(m.geometry, m.material, mats.length); mats.forEach(function (mx, k) { im.setMatrixAt(k, mx); });
        im.castShadow = !(phone && mi === 1); im.receiveShadow = true; scene.add(im);
      });
    });
    /* conifers: boughed pines among the leafy trees near the road, and a far forest softened by the haze */
    var KINDS = [conifer(11.5, 2.5, 9, 0.12), conifer(8.6, 2.2, 7, 0.05), conifer(5.6, 1.7, 5, 0.03)];
    [[phone ? 110 : 240, 15, 62, 14.5, true, 0.62], [phone ? 240 : 480, 72, 110, 66, false, 0.42]].forEach(function (zone) {
      KINDS.forEach(function (geo) {
        var want = Math.round(zone[0] / 3), mesh = new InstancedMesh(geo, treeMat, want), n = 0, guard = 0;
        while (n < want && guard++ < 20000) {
          var sp = samples[Math.floor(rnd() * N)], ang = rnd() * Math.PI * 2, dist = zone[1] + Math.pow(rnd(), 1.4) * zone[2], x = sp.x + Math.cos(ang) * dist, z = sp.z + Math.sin(ang) * dist, gg = ground(x, z);
          if (gg[1] < zone[3] || gg[0] > 42 || gg[0] < -4.4 || (zone[4] && blocked(x, z))) continue;
          var s1 = 0.9 + rnd() * 0.7; dummy.position.set(x, gg[0] - 0.12, z); dummy.rotation.set(0, rnd() * 6.28, 0); dummy.scale.set(s1, s1 * (0.92 + rnd() * 0.3), s1); dummy.updateMatrix();
          mesh.setMatrixAt(n, dummy.matrix); mesh.setColorAt(n, c.setHSL(0.36 + rnd() * 0.05, 0.25, zone[5] + rnd() * 0.16)); n++;
        }
        mesh.count = n; mesh.castShadow = zone[4]; mesh.receiveShadow = true; scene.add(mesh);
      });
    });
    /* grass tufts and small flowers on the meadow near the road */
    var bladeTex = tex(128, 128, function (g, w, h) { g.clearRect(0, 0, w, h); for (var k = 0; k < 26; k++) { var x0 = 8 + rnd() * (w - 16), lean2 = (rnd() - 0.5) * 34, top2 = h * (0.08 + rnd() * 0.5), v2 = Math.round(150 + rnd() * 105); g.strokeStyle = "rgb(" + v2 + "," + v2 + "," + v2 + ")"; g.lineWidth = 2 + rnd() * 3; g.lineCap = "round"; g.beginPath(); g.moveTo(x0, h); g.quadraticCurveTo(x0 + lean2 * 0.3, h * 0.6, x0 + lean2, top2); g.stroke(); } });
    var tuftG = mergeGeometries([new PlaneGeometry(1.5, 1.1), new PlaneGeometry(1.5, 1.1).rotateY(Math.PI / 2), new PlaneGeometry(1.5, 1.1).rotateY(Math.PI / 4)]); tuftG.translate(0, 0.5, 0);
    var tufts = new InstancedMesh(tuftG, new MeshStandardMaterial({ map: bladeTex, alphaTest: 0.45, side: DoubleSide, roughness: 1, envMapIntensity: 0.2 }), phone ? 1500 : 3600), gn = 0; guard = 0;
    while (gn < tufts.instanceMatrix.count && guard++ < 40000) {
      var sg2 = samples[Math.floor(rnd() * N)], ag = rnd() * Math.PI * 2, dg = 9.2 + Math.pow(rnd(), 1.6) * 34, xg = sg2.x + Math.cos(ag) * dg, zg = sg2.z + Math.sin(ag) * dg, gg2 = ground(xg, zg);
      if (gg2[1] < 9 || gg2[0] > 18 || gg2[0] < -4.8) continue;
      var s4 = 0.5 + rnd() * 0.9; dummy.position.set(xg, gg2[0] - 0.04, zg); dummy.rotation.set(0, rnd() * 6.28, 0); dummy.scale.set(s4, s4 * (0.7 + rnd() * 0.7), s4); dummy.updateMatrix(); tufts.setMatrixAt(gn, dummy.matrix);
      tufts.setColorAt(gn, rnd() < 0.08 ? c.set(rnd() < 0.5 ? 0xfff2a8 : 0xffffff) : c.setHSL(0.27 + rnd() * 0.1, 0.5, 0.34 + rnd() * 0.2)); gn++;
    }
    tufts.count = gn; tufts.receiveShadow = true; scene.add(tufts);
    var rocks = new InstancedMesh(new IcosahedronGeometry(1, 1), new MeshStandardMaterial({ color: 0x8a90a6, roughness: 0.9, flatShading: true, envMapIntensity: 0.3 }), 220), rn = 0; guard = 0;
    while (rn < 220 && guard++ < 6000) {
      var s2 = samples[Math.floor(rnd() * N)], a2 = rnd() * Math.PI * 2, d2 = 10.5 + rnd() * 60, x2 = s2.x + Math.cos(a2) * d2, z2 = s2.z + Math.sin(a2) * d2, g2 = ground(x2, z2);
      if (g2[1] < 10 || blocked(x2, z2)) continue;
      var r2 = 0.3 + Math.pow(rnd(), 2.2) * 1.9; dummy.position.set(x2, g2[0] + r2 * 0.25, z2); dummy.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3); dummy.scale.set(r2, r2 * 0.7, r2 * (0.8 + rnd() * 0.5)); dummy.updateMatrix(); rocks.setMatrixAt(rn++, dummy.matrix);
    }
    rocks.count = rn; rocks.castShadow = true; rocks.receiveShadow = true; scene.add(rocks);
  })();

  var camera = new PerspectiveCamera(phone ? 52 : 40, 1, 0.3, 1900);
  var target = 0, shown = -1, raf = 0, still = window.matchMedia("(prefers-reduced-motion: reduce)").matches, lastU = 0;
  var P = new Vector3(), T = new Vector3(), S = new Vector3(), UP = new Vector3(0, 1, 0), L = new Vector3(), Tb = new Vector3();

  function draw(p) {
    var u = 0.03 + 0.945 * p;
    path.getPointAt(u, P); path.getTangentAt(u, T); S.crossVectors(T, UP).normalize();
    car.position.copy(P); car.position.y += 0.035; L.copy(P).add(T); car.lookAt(L);
    path.getTangentAt(Math.min(1, u + 0.012), Tb); car.rotateZ(Math.max(-0.05, Math.min(0.05, (T.x * Tb.z - T.z * Tb.x) * 0.9)));   /* a touch of body roll in the bends */
    var spin = (u - lastU) * path.getLength() / 0.35; lastU = u;
    for (var k = 0; k < 4; k++) wheels[k].rotation.x += spin;
    var v = view(p), narrow = camera.aspect < 0.8 ? 1.3 : 1;
    camera.position.set(P.x + S.x * v[0] * narrow + T.x * v[2] * narrow, P.y + v[1] * narrow, P.z + S.z * v[0] * narrow + T.z * v[2] * narrow);
    var gy = ground(camera.position.x, camera.position.z)[0] + 0.7; if (camera.position.y < gy) camera.position.y = gy;
    L.set(P.x + T.x * v[3], P.y + v[4], P.z + T.z * v[3]); camera.lookAt(L);
    var el = setDay(p);
    var fx = L.x - camera.position.x, fz = L.z - camera.position.z, an = Math.atan2(fz, fx) - 0.42;      /* sun or moon: ahead of the camera, to one side */
    var dx = Math.cos(an) * Math.cos(el), dy = Math.sin(el), dz = Math.sin(an) * Math.cos(el);
    sky.position.copy(camera.position); stars.position.copy(camera.position);
    disc.position.set(camera.position.x + dx * 800, camera.position.y + dy * 800, camera.position.z + dz * 800); disc.lookAt(camera.position);
    glow.position.copy(disc.position); glow.lookAt(camera.position);
    sun.position.set(P.x + dx * 110, P.y + Math.max(0.22, dy) * 110 + 14, P.z + dz * 110); sun.target.position.copy(P); sun.target.updateMatrixWorld();
    root.style.setProperty("--world-p", p.toFixed(4));
    renderer.render(scene, camera);
  }
  var anchors = [0, 1];
  function measure() {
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
    if (w / h < 0.8) camera.setViewOffset(w, h, 0, Math.round(h * 0.2), w, h);
    else camera.setViewOffset(w, h, -Math.round(w * 0.16), Math.round(h * 0.05), w, h);
    camera.updateProjectionMatrix(); measure(); ask();
  }
  window.addEventListener("scroll", ask, { passive: true });
  window.addEventListener("resize", size);
  if ("ResizeObserver" in window) new ResizeObserver(function () { measure(); ask(); }).observe(document.body);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) ask(); });
  window.addEventListener("world:texture", function () { shown = shown < 0 ? -1 : shown; if (!raf) raf = window.requestAnimationFrame(tick); });
  canvas.addEventListener("webglcontextlost", function (e) { e.preventDefault(); root.classList.remove("world-on"); });
  size();
  root.classList.add("world-on");
})();
