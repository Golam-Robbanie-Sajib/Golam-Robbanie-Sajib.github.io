import sys; sys.path.insert(0, '/home/claude/scenic')
from lib import *
which, pct = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 100
smp = int(sys.argv[3]) if len(sys.argv) > 3 else 48
passes = sys.argv[4].split(',') if len(sys.argv) > 4 else ('sky', 'key', 'rim', 'emit')
s = reset()
def sm(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def box(V, F, M, c, d, m=0, rot=0):
    b = len(V); cx, cy, cz = c; dx, dy, dz = [q/2 for q in d]; ca, sa = math.cos(rot), math.sin(rot)
    for z in (-dz, dz):
        for x, y in ((-dx, -dy), (dx, -dy), (dx, dy), (-dx, dy)): V.append((cx+x*ca-y*sa, cy+x*sa+y*ca, cz+z))
    F += [(b+3, b+2, b+1, b), (b+4, b+5, b+6, b+7)]+[(b+i, b+(i+1) % 4, b+4+(i+1) % 4, b+4+i) for i in range(4)]; M += [m]*6
def beam(V, F, M, a, b_, w, m=0, seg=6):
    a, b_ = Vector(a), Vector(b_); d = (b_-a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); i = len(V)
    for p in (a, b_):
        for k in range(seg): t = k/seg*2*math.pi; V.append(tuple(p+(u*math.cos(t)+v*math.sin(t))*w))
    for k in range(seg): F.append((i+k, i+(k+1) % seg, i+seg+(k+1) % seg, i+seg+k)); M.append(m)
def terrain(name, x0, x1, y0, y1, nx, ny, hf, cf, m):
    V, C, F = [], [], []; ys = np.linspace(y0, y1, ny); xs = np.linspace(x0, x1, nx)
    hh = np.array([[hf(x, y) for x in xs] for y in ys])
    for j, y in enumerate(ys):
        for i, x in enumerate(xs): V.append((x, y, hh[j, i])); C.append(cf(x, y, hh[j, i], (hh[j, min(nx-1, i+1)]-hh[j, max(0, i-1)])/(xs[2]-xs[0]), (hh[min(ny-1, j+1), i]-hh[max(0, j-1), i])/(ys[2]-ys[0])))
    F = [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    return put(mesh(name, V, F, [m], cols=C))
def lin(h): return np.array(srgb(h)[:3])

if which == 'far':      # 1 screen height = 1600 m ; strip 7200 x 740 m
    W = 7200
    def hf(x, y):
        env = .45+.55*(.5+.5*math.sin(x*.0017+.6))*(.6+.4*math.sin(x*.0041+2)); d = sm(-100, 900, y)*(1-sm(1500, 2300, y))
        r = noise.ridged_multi_fractal(Vector((x*.0011, y*.0011, 3)), 1.0, 2.1, 9, 1.0, 2.0)
        return -20+d*env*(55+270*r)+fbm(x*.02, y*.02, 1, 5)*9*d
    g1, g2, rk = lin('#4d7444'), lin('#6f8b4c'), lin('#8b8377')
    def cf(x, y, h, sx, sy):
        sl = math.hypot(sx, sy); k = min(1, max(0, .5+fbm(x*.006, y*.006, 9, 4)*.7)); r = sm(.75, 1.35, sl+fbm(x*.03, y*.03, 4, 3)*.25); return (g1*(1-k)+g2*k)*(1-r)+rk*r
    terrain('far', -200, W+200, -100, 2300, 1900, 420, hf, cf, mat('far', attr='col', rough=.95))
    cam_ortho(W, W/2, 335, 4, dist=2500, W=4096, H=470); lights(key=(-62, 30), back=(35, 14))

if which == 'mid':      # 1 screen height = 170 m ; strip 773 x 57 m
    W = 773
    def hf(x, y):
        x %= W; e = 0
        for c, w, a in ((40, 95, 25), (165, 60, 13), (330, 90, 30), (440, 60, 17), (575, 45, 9), (690, 80, 27)):
            for o in (-W, 0, W): e = max(e, a*math.exp(-((x-c-o)/w)**2*1.5))
        t = x/W*2*math.pi; cx, sx = math.cos(t)*1.9, math.sin(t)*1.9
        d = sm(-2, 55, y)*(1-sm(120, 190, y)*.6); return -2.2+(e+3.5)*d*(1+.5*noise.fractal(Vector((cx+y*.012, sx, y*.012)), 1, 2, 5))+max(0, 1.6*(e/20)*d)
    ga, gb, sd = lin('#5c7a34'), lin('#7f9a45'), lin('#c2ab7c')
    def cf(x, y, h, sx, sy):
        k = min(1, max(0, .5+fbm(x*.05, y*.05, 2, 4)*.8)); g = ga*(1-k)+gb*k; q = 1-sm(-.2, 1.1, h); return g*(1-q)+sd*q
    terrain('mid', -30, W+30, -12, 190, 1000, 240, hf, cf, mat('mid', attr='col', rough=.95))
    kinds = [(tree('oak', 9), 3), (tree('ash', 10), 3), (tree('oak2', 7), 2), (tree('ash2', 7), 2), (tree('pine2', 11, grow=1.5), 1), (palm('pa', 10, 1), 1.2), (palm('pb', 8.5, 5), 1.2)]
    bag = [k for k, w in kinds for _ in range(int(w*10))]; n = 0
    while n < 5200:
        x, y = rnd.uniform(0, W), rnd.uniform(6, 165); h = hf(x, y)
        if h < .7 or fbm(x*.03, y*.03, 5, 3) < -.22+rnd.random()*.12: continue
        me = rnd.choice(bag); sc = rnd.uniform(.55, 1.15)
        for o in (-W, 0, W):
            if -14 < x+o < W+14: put(me, (x+o, y, h-.15), (0, 0, (hash((n, 3)) % 628)/100), (sc, sc, sc*(.9+(n % 7)*.03)))
        n += 1
    cam_ortho(W, W/2, 29, 6, dist=500, W=4096, H=400); lights(key=(-62, 34), back=(35, 14))

if which == 'shore':    # 1 screen height = 40 m ; tile 182 m wide, 17 m tall view
    W = 182
    def per(x, y, f, z, o=4): t = x/W*2*math.pi; R = W*f/(2*math.pi); return noise.fractal(Vector((math.cos(t)*R, math.sin(t)*R+y*f*.7, z+y*f*.7)), 1, 2, o)
    def edge(x): return 13+per(x, 0, .05, 2)*7
    def hf(x, y): return .9*(1-sm(edge(x)-5, edge(x)+1.5, y))-.5+per(x, y, .16, 1)*.35*(1-sm(edge(x)-3, edge(x)+2, y))+sm(-2, -14, y)*.4
    ga, gb, sd = lin('#66852f'), lin('#94a84c'), lin('#cdb588')
    def cf(x, y, h, sx, sy): k = min(1, max(0, .5+per(x, y, .3, 5)*.9)); q = sm(edge(x)-5.5, edge(x)-1.5, y+per(x, y, .5, 8)*1.5); return (ga*(1-k)+gb*k)*(1-q)+sd*q
    terrain('sh', -4, W+4, -16, 24, 900, 200, hf, cf, mat('shg', attr='col', rough=.95))
    def pl(me, x, y, sc, rz=None):
        rz = rnd.uniform(0, 6.28) if rz is None else rz
        for o in (-W, 0, W):
            if -14 < x+o < W+14: put(me, (x+o, y, hf(x, y)-.06), (0, 0, rz), sc)
    P = [palm(f'p{i}', h, i*3+1) for i, h in enumerate((9.5, 11, 8, 10, 7))]
    for x, y, k, c in ((9, 4, 0, 1), (13, 7, 2, 1), (17.5, 5, 1, .95), (52, 6, 3, 1), (56, 3, 4, 1), (86, 7, 1, .9), (90.5, 5, 2, 1), (95, 6, 0, .92), (121, 4, 4, 1.05), (149, 6, 3, .95), (153, 4, 0, .9), (156, 7, 2, .95), (174, 5, 4, .9)): pl(P[k], x, y, c)
    T = [tree('oak', 7.5), tree('ash', 8), tree('ash2', 5.5), tree('oak2', 5), tree('pine2', 8.5, grow=1.5)]
    for x, y, k in ((31, 3, 0), (36, 6, 2), (68, 4, 1), (74, 6, 3), (107, 3, 0), (112, 6, 2), (133, 4, 1), (139, 5, 3), (165, 2, 0)): pl(T[k], x, y, rnd.uniform(.85, 1.05))
    B = [tree('bush', 2.0), tree('bush2', 1.7), tree('bush3', 1.6)]
    for _ in range(150):
        x = rnd.uniform(0, W); y = rnd.uniform(-9, 8)
        if y < edge(x)-6 and per(x, y, .12, 7) > -.1: pl(rnd.choice(B), x, y, rnd.uniform(.5, 1.05))
    G = [grass(f'g{i}', i, blades=90, h=.75, spread=.7, col=c) for i, c in enumerate(('#6d8f34', '#8aa246', '#a8a85a', '#5d8030'))]
    for _ in range(6500):
        x = rnd.uniform(0, W); y = rnd.uniform(-15, 11)
        if y < edge(x)-4.5+rnd.random()*2: pl(rnd.choice(G), x, y, rnd.uniform(.6, 1.35))
    stone = mesh('st', *(lambda V, F: (V, F))(*[[(math.cos(a)*math.sin(b)*(1+.25*noise.noise(Vector((a, b, 1)))), math.sin(a)*math.sin(b), .6*math.cos(b)) for b in np.linspace(0, math.pi, 9) for a in np.linspace(0, 2*math.pi, 13)[:-1]], [(i*12+j, i*12+(j+1) % 12, (i+1)*12+(j+1) % 12, (i+1)*12+j) for i in range(8) for j in range(12)]]), [mat('stone', '#8f8a80', rough=.9, vary=.2)])
    for _ in range(70): x = rnd.uniform(0, W); pl(stone, x, edge(x)-rnd.uniform(-.5, 4.5), rnd.uniform(.15, .65))
    cam_ortho(W, W/2, 5.2, 9, dist=200, W=4096, H=400); lights(key=(-55, 36), back=(35, 15))

if which == 'road':     # 1 screen height = 13 m ; tile 59.2 m wide
    W = 59.2
    asp = mat('asp', '#4b4e57', rough=.86); nt = asp.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    def noisecol(m, base, scale, amt, stretch=(1, 1, 1)):
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N = nt.nodes; L = nt.links; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 8; r = N.new('ShaderNodeValToRGB')
        c = np.array(srgb(base)[:3]); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = [*(c*(1-amt)), 1]; r.color_ramp.elements[1].color = [*(c*(1+amt)), 1]
        L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], n1.inputs['Vector']); L.new(n1.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; bp.inputs['Distance'].default_value = .02; n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 60; L.new(tc.outputs['Object'], n2.inputs['Vector']); L.new(n2.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    noisecol(asp, '#50545e', 3.0, .22, (.25, 2.2, 1))
    q = lambda x0, x1, y0, y1, z: [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    put(mesh('road', q(-3, W+3, -5.6, 4.6, 0), [(0, 1, 2, 3)], [asp]))
    ln = mat('line', '#e9ebee', rough=.6); noisecol(ln, '#e4e6ea', 5, .1)
    for y in (4.05, -5.2): put(mesh('l', q(-3, W+3, y, y+.16, .006), [(0, 1, 2, 3)], [ln]))
    for i in range(9): x = W/8*i-1.8; put(mesh('d', q(x, x+3.4, -.62, -.47, .006), [(0, 1, 2, 3)], [ln]))
    # kerb, verge, rail, lamps
    V, F, M = [], [], []; n = 37
    for i in range(-2, n+2): box(V, F, M, (W/n*(i+.5), 4.86, .05), (W/n, .5, .16), i % 2)
    put(mesh('kerb', V, F, [mat('kw', '#eceef2', rough=.6), mat('kb', '#1f3fff', rough=.6)], matidx=M, smooth=False))
    vg = mat('verge', '#7f8a4e', rough=.95); noisecol(vg, '#76823f', 2.2, .35); put(mesh('verge', q(-3, W+3, 5.1, 9.5, .02), [(0, 1, 2, 3)], [vg]))
    G = [grass(f'g{i}', i+20, blades=60, h=.42, spread=.34, col=c) for i, c in enumerate(('#6d8f34', '#8aa246', '#a8a85a'))]
    for _ in range(1500):
        x = rnd.uniform(0, W); y = rnd.uniform(5.25, 9.3); me = rnd.choice(G); sc = rnd.uniform(.5, 1.25); rz = rnd.uniform(0, 6)
        for o in (-W, 0, W):
            if -2 < x+o < W+2: put(me, (x+o, y, 0), (0, 0, rz), sc)
    V, F, M = [], [], []; prof = [(0, .42), (.05, .47), (.05, .54), (-.02, .585), (.05, .63), (.05, .70), (0, .75)]
    for k in range(len(prof)-1): (a, z), (c, z2) = prof[k], prof[k+1]; b0 = len(V); V += [(-3, 5.9-a, z), (W+3, 5.9-a, z), (W+3, 5.9-c, z2), (-3, 5.9-c, z2)]; F.append((b0, b0+1, b0+2, b0+3)); M.append(0)
    for i in range(-1, 21): box(V, F, M, (W/20*i+.8, 6.02, .36), (.1, .12, .76), 0)
    put(mesh('rail', V, F, [mat('steel', '#c9ced8', rough=.34, metal=.85)], matidx=M, smooth=False))
    V, F, M = [], [], []
    for x in (W*.25, W*.75):
        beam(V, F, M, (x, 6.6, 0), (x, 6.6, 4.1), .055, 0, 10); beam(V, F, M, (x, 6.6, 4.08), (x, 5.2, 4.34), .04, 0, 8); box(V, F, M, (x, 5.05, 4.34), (.2, .62, .07), 0); box(V, F, M, (x, 5.05, 4.29), (.15, .52, .03), 1); box(V, F, M, (x, 6.6, .12), (.2, .2, .24), 0)
        for o in (-W, 0, W):
            l = bpy.data.lights.new('lamp', 'SPOT'); l.energy = 420; l.spot_size = math.radians(140); l.spot_blend = .9; l.shadow_soft_size = .15; ob = bpy.data.objects.new('lamp', l); ob.location = (x+o, 5.0, 4.2); s.collection.objects.link(ob)
    put(mesh('lamps', V, F, [mat('post', '#2b3350', rough=.4, metal=.5), mat('bulb', '#ffffff', emit=('#ffffff', 6))], matidx=M))
    cam_ortho(W, W/2, 2.35, 12, dist=120, W=4096, H=490); lights(key=(-50, 40), back=(35, 16))

if which == 'front':    # out-of-focus plants at the very bottom ; 1 screen height = 4.4 m
    W = 20
    G = [grass(f'g{i}', i+40, blades=26, h=.8, spread=.22, col=c) for i, c in enumerate(('#5f8230', '#7f9a3e', '#9aa652', '#4d7030'))]
    fl = mat('fl', '#fff3d0', rough=.5, trans=.3); V, F = [], []
    for i in range(7): a = i/7*6.28; b0 = len(V); V += [(0, 0, 0), (math.cos(a-.3)*.05, -.02, math.sin(a-.3)*.05), (math.cos(a)*.075, -.03, math.sin(a)*.075), (math.cos(a+.3)*.05, -.02, math.sin(a+.3)*.05)]; F.append((b0, b0+1, b0+2, b0+3))
    flo = mesh('flo', V, F, [fl])
    for _ in range(330):
        x = rnd.uniform(0, W); y = rnd.uniform(-1, 1); k = .55+.45*math.sin(x/W*6.28*3)*math.sin(x/W*6.28*2+1); me = rnd.choice(G); sc = rnd.uniform(.5, 1)*(.5+.65*k); rz = rnd.uniform(0, 6)
        for o in (-W, 0, W):
            if -1.5 < x+o < W+1.5: put(me, (x+o, y, -.1), (0, 0, rz), sc)
    for _ in range(26):
        x = rnd.uniform(0, W); z = rnd.uniform(.2, .62)
        for o in (-W, 0, W): put(flo, (x+o, -1.1, z), (rnd.uniform(-.4, .4), rnd.uniform(0, 6), 0), rnd.uniform(.6, 1))
    cam_ortho(W, W/2, .4, 4, dist=30, W=2048, H=90); lights(key=(-50, 40), back=(35, 16))


if which == 'coast':    # 1 screen height = 300 m ; strip 1920 x 142 m ; things to see at 390, 726, 1065, 1401, 1740
    W = 1920
    names = ['conc', 'red', 'blue', 'white', 'yellow', 'dark', 'glass', 'winw', 'winc', 'spot', 'redl', 'sand', 'green', 'steel', 'orange', 'teal']
    mats = [mat('conc', '#b9bcc2', rough=.85), mat('red', '#b8392c', rough=.5), mat('blue', '#1f3fd0', rough=.5), mat('white', '#eef1f5', rough=.5), mat('yellow', '#e2a21c', rough=.5), mat('dark', '#1c2338', rough=.5), mat('glass', '#5b7698', rough=.12, metal=.35),
            mat('winw', '#cfd9e6', rough=.25, emit=('#ffffff', .85)), mat('winc', '#9fb6cc', rough=.2, emit=('#ffffff', .4)), mat('spot', '#ffffff', emit=('#ffffff', 9)), mat('redl', '#ff3322', emit=('#ffffff', 5)), mat('sand', '#c4ae82', rough=.95), mat('greenl', '#55753a', rough=.95), mat('steel', '#8f98a8', rough=.45, metal=.6), mat('orange', '#d2642a', rough=.5), mat('teal', '#1d7f86', rough=.5)]
    I = {n: i for i, n in enumerate(names)}
    def done(n, V, F, M, loc=(0, 0, 0), smooth=False, rot=0): return put(mesh(n, V, F, mats, matidx=M, smooth=smooth), loc, (0, 0, rot))
    # low land: headland, port island, city shore
    def hf(x, y):
        def blob(c, w, h): return h*(1-sm(w*.72, w, abs(x-c)+fbm(x*.02, y*.03, 2, 4)*16))
        d = sm(-7, 4, y+fbm(x*.03, 3, 1, 4)*5)
        return -2.5+max(blob(478, 62, 8.5), blob(1068, 178, 5.2), blob(1745, 190, 5.4))*d+fbm(x*.03, y*.03, 1, 4)*.7*d
    ga, sd = lin('#5b7836'), lin('#bfa97c')
    def cf(x, y, h, sx, sy): q = 1-sm(.6, 2.2, h); return ga*(1-q)+sd*q
    terrain('land', 0, W, -14, 150, 1500, 90, hf, cf, mat('land', attr='col', rough=.95))
    TT = [tree('oak', 9), tree('ash', 9), palm('pa', 11, 1), palm('pb', 9, 5), tree('ash2', 7)]
    for _ in range(900):
        x = rnd.choice((478, 1068, 1745))+rnd.gauss(0, 85); y = rnd.uniform(3, 110); h = hf(x, y)
        if h > 2 and not (930 < x < 1200 and y < 60): put(rnd.choice(TT), (x, y, h-.2), (0, 0, rnd.uniform(0, 6)), rnd.uniform(.6, 1.1))
    # lighthouse
    V, F, M = [], [], []; n = 20; lv = [(0, 4.2, 'white'), (9, 3.7, 'red'), (18, 3.2, 'white'), (27, 2.8, 'red'), (36, 2.4, 'white'), (40, 2.3, 'dark'), (40.2, 3.4, 'dark'), (41, 3.4, 'dark'), (41.2, 1.7, 'spot'), (44.6, 1.7, 'dark'), (44.8, 2.3, 'dark'), (47.6, .15, 'dark')]
    for z, r, m in lv:
        for k in range(n): a = k/n*6.2832; V.append((math.cos(a)*r, math.sin(a)*r, z))
    for i in range(len(lv)-1):
        for k in range(n): F.append((i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k)); M.append(I[lv[i][2]])
    done('light', V, F, M, (486, 18, 5), smooth=True)
    V, F, M = [], [], []; box(V, F, M, (0, 0, 2.5), (15, 9, 5), I['white']); box(V, F, M, (0, 0, 5.4), (16.5, 10.5, 1), I['red']); [box(V, F, M, (dx, -4.55, 2.4), (1.6, .2, 1.8), I['winw']) for dx in (-5, -1.6, 1.8, 5.2)]; done('house', V, F, M, (510, 15, 5))
    # wooden fishing boats (sampan hulls, high stern)
    def hull(L, B, D, sh, m, m2):
        V, F, M = [], [], []; ns, nr = 26, 9
        for i in range(ns+1):
            t = i/ns*2-1; w = B/2*(1-abs(t)**2.6)**.7+.02; top = D*(.42+sh*t*t*(1.25 if t < 0 else .8)); bot = -D*.35*(1-t*t)+sh*D*.35*t*t
            for k in range(nr): a = k/(nr-1)*math.pi; V.append((t*L/2, math.cos(a)*w, top-(top-bot)*math.sin(a)**.8))
        for i in range(ns):
            for k in range(nr-1): a = i*nr+k; F.append((a, a+1, a+nr+1, a+nr)); M.append(m2 if k in (0, nr-2) else m)
            a = i*nr; F.append((a, a+nr, a+2*nr-1, a+nr-1)); M.append(I['orange'])
        return V, F, M
    for x, y, L, r, c in ((318, -26, 21, .1, 'dark'), (352, -44, 26, 0.02, 'teal'), (398, -20, 17, -.15, 'red'), (428, -38, 23, .06, 'dark'), (610, -30, 20, .1, 'teal'), (838, -36, 22, 0, 'red'), (1290, -40, 23, -.08, 'dark'), (1346, -28, 18, .1, 'teal'), (1500, -34, 22, .05, 'red'), (70, -30, 22, 0, 'dark'), (180, -40, 24, .1, 'red')):
        V, F, M = hull(L, L*.2, L*.15, 1.15, I[c], I['white']); box(V, F, M, (-L*.16, 0, L*.16), (L*.22, L*.13, L*.12), I['white']); box(V, F, M, (-L*.16, 0, L*.225), (L*.26, L*.16, .3), I['blue']); box(V, F, M, (-L*.16, -L*.068, L*.17), (L*.12, .1, L*.05), I['winw']); beam(V, F, M, (L*.12, 0, 0), (L*.12, 0, L*.52), .12, I['dark']); beam(V, F, M, (L*.12, 0, L*.5), (L*.44, 0, L*.16), .05, I['dark']); beam(V, F, M, (L*.12, 0, L*.5), (-L*.4, 0, L*.2), .05, I['dark']); box(V, F, M, (L*.12, 0, L*.53), (.5, .5, .5), I['spot']); done('boat', V, F, M, (x, y, -.2), rot=r)
    # ships
    CC = ['red', 'blue', 'white', 'orange', 'teal', 'yellow', 'steel']
    def ship(x, y, L, hullc, load=1, flip=1):
        V, F, M = [], [], []; B = L*.15; D = L*.075; ns = 40; nr = 6
        for i in range(ns+1):
            t = i/ns; bw = sm(0, .06, t)*.25+.75 if t < .5 else (1-max(0, (t-.8)/.2)**2.2); w = B/2*max(.02, bw)
            for k, (wz, z) in enumerate(((1, D*(1+.35*max(0, (t-.82)/.18)**2)), (.98, D*.55), (.97, D*.24), (.95, D*.22), (.9, -.5), (.7, -4))): rake = max(0, (t-.8)/.2)*L*.045*(z/D); V += [(t*L+rake, -w*wz, z), (t*L+rake, w*wz, z)]
        st = nr*2
        for i in range(ns):
            for k in range(nr-1):
                for sd_ in (0, 1): a = i*st+k*2+sd_; F.append((a, a+st, a+st+2, a+2)); M.append(I['red'] if k >= 3 else I[hullc])
            a = i*st; F.append((a, a+1, a+st+1, a+st)); M.append(I['steel'])
        F.append(tuple(k*2 for k in range(nr))+tuple(k*2+1 for k in reversed(range(nr)))); M.append(I[hullc])
        sx = L*.13; box(V, F, M, (sx, 0, D+L*.065), (L*.055, B*.86, L*.13), I['white']); box(V, F, M, (sx, 0, D+L*.138), (L*.06, B*1.06, L*.018), I['white']); box(V, F, M, (sx-L*.05, 0, D+L*.06), (L*.03, B*.3, L*.13), I['orange'])
        for r in range(6):
            for c in range(9): box(V, F, M, (sx-L*.022+c*L*.0055, -B*.435, D+L*.018+r*L*.019), (L*.0028, .15, L*.007), I['winw'])
        for c in range(12): box(V, F, M, (sx+L*.031, -B*.5+c*B/11, D+L*.139), (.2, B*.05, L*.008), I['winw'])
        beam(V, F, M, (sx, 0, D+L*.14), (sx, 0, D+L*.2), .4, I['white']); box(V, F, M, (sx, 0, D+L*.2), (1, 1, 1), I['redl'])
        cl, cw, ch = 6.1*L/140, B/7.4, 2.7*L/140
        for i in range(int((L*.66)/(cl*1.09))):
            for j in range(7):
                hgt = int(load*(3.2+1.6*noise.noise(Vector((i*.6, j*.3, x))))+.8)
                for k in range(max(1, hgt)): box(V, F, M, (L*.2+i*cl*1.09+cl/2, -B/2+cw*(j+.7), D+.6+ch*(k+.5)), (cl*.985, cw*.95, ch*.96), I[rnd.choice(CC)])
        for i in range(9): box(V, F, M, (L*(.05+i*.11), -B/2-.05, D*.94), (.7, .3, .7), I['spot'])
        ob = done('ship', V, F, M, (x, y, 0)); ob.scale = (flip, 1, 1); return ob
    ship(650, -14, 158, 'blue'); ship(1128, -16, 128, 'dark', .8); ship(206, 60, 92, 'red', .7)
    # quay, cranes, container yard
    V, F, M = [], [], []; box(V, F, M, (1068, 14, 1.2), (300, 30, 5), I['conc']); [box(V, F, M, (922+i*12.2, -1.3, .6), (1.2, .8, 3.8), I['dark']) for i in range(25)]; done('quay', V, F, M)
    def crane(x):
        V, F, M = [], [], []; c = I['blue']; H1, H2 = 34, 58
        for dx in (-8, 8):
            for dy in (-9, 9): beam(V, F, M, (dx, dy, 0), (dx*.9, dy, H1), .85, c)
            beam(V, F, M, (dx, -9, 14), (dx, 9, 14), .7, c); beam(V, F, M, (dx*.95, -9, 14), (dx*.92, 9, H1), .4, c); beam(V, F, M, (dx*.9, 0, H1), (0, 2, H2), .6, c)
        for dy in (-9, 9): beam(V, F, M, (-8, dy, 14), (8, dy, 14), .7, c); beam(V, F, M, (-7.2, dy, H1), (7.2, dy, H1), .8, c); beam(V, F, M, (-7.6, dy, 14), (7.4, dy, H1), .4, c)
        for dz in (0, 3.2): beam(V, F, M, (-3, 26, H1+dz), (-3, -58, H1+dz), .5, c); beam(V, F, M, (3, 26, H1+dz), (3, -58, H1+dz), .5, c)
        for i in range(12): beam(V, F, M, (-3, 26-i*7, H1), (-3, 19-i*7, H1+3.2), .22, c); beam(V, F, M, (3, 26-i*7, H1), (3, 19-i*7, H1+3.2), .22, c)
        for yy in (-54, -28, 24): beam(V, F, M, (0, 2, H2), (0, yy, H1+3.2), .22, I['dark'])
        box(V, F, M, (0, 16, H1+5.5), (9, 13, 6), I['white']); box(V, F, M, (0, -24, H1-2.4), (4, 5, 3.6), I['white']); box(V, F, M, (0, -26.6, H1-2.4), (3.4, .2, 1.8), I['winw']); box(V, F, M, (0, 2, H2+1), (1.4, 1.4, 1.4), I['redl'])
        for yy in (-50, -36, -12, 6): box(V, F, M, (0, yy, H1-.8), (2, 1.2, .6), I['spot'])
        return V, F, M
    for x, r in ((962, .62), (1012, .5), (1086, .55), (1150, .66)): V, F, M = crane(x); done('crane', V, F, M, (x, 12, 3.6), rot=r)
    V, F, M = [], [], []
    for i in range(38):
        for j in range(4):
            for k in range(int(2.2+3*(.5+.5*noise.noise(Vector((i*.35, j*.8, 4)))))): box(V, F, M, (934+i*7, 38+j*7, 4+2.8*(k+.5)), (6.3, 2.6, 2.65), I[rnd.choice(CC)])
    done('yard', V, F, M); V, F, M = [], [], []
    for x in range(930, 1220, 40): beam(V, F, M, (x, 32, 3), (x, 32, 30), .35, I['steel']); box(V, F, M, (x, 31.6, 30), (4.4, 1.2, 1.3), I['spot'])
    done('masts', V, F, M)
    # cable-stayed bridge
    V, F, M = [], [], []; zb = 19; x0, x1 = 1218, 1600; y = 40; T = [1330, 1482]
    def dz(x): return zb-((x-(x0+x1)/2)/((x1-x0)/2))**2*7
    for i in range(96): a, b = x0+(x1-x0)*i/96, x0+(x1-x0)*(i+1)/96; ob = len(V); [V.append((xx, yy, dz(xx)+zz)) for xx in (a, b) for yy, zz in ((y-7, 0), (y+7, 0), (y+7, -2), (y-7, -2))]; F += [(ob, ob+4, ob+5, ob+1), (ob+3, ob+2, ob+6, ob+7), (ob, ob+3, ob+7, ob+4), (ob+1, ob+5, ob+6, ob+2)]; M += [I['dark'], I['conc'], I['white'], I['conc']]
    for x in list(range(1236, 1330, 31))+list(range(1500, 1600, 31)): [box(V, F, M, (x, y+dy, 6), (2.6, 2.6, 26), I['conc']) for dy in (-5, 5)]
    for tx in T:
        for sg in (-1, 1): beam(V, F, M, (tx, y+sg*10, -3), (tx, y+sg*8.4, zb), 1.9, I['conc'], 8); beam(V, F, M, (tx, y+sg*8.4, zb), (tx, y+sg*1.4, 82), 1.5, I['conc'], 8)
        beam(V, F, M, (tx, y-9, zb-3), (tx, y+9, zb-3), 1.5, I['conc'], 8); beam(V, F, M, (tx, y, 78), (tx, y, 90), 1.3, I['conc'], 8); box(V, F, M, (tx, y, 91), (1.8, 1.8, 1.8), I['redl'])
        for i in range(1, 13):
            for sd_ in (-1, 1): ex = tx+sd_*i*6.1; [beam(V, F, M, (tx, y+sg*1.5, 84-i*.9+4), (ex, y+sg*6.6, dz(ex)+.3), .17, I['white'], 4) for sg in (-1, 1)]
    for i in range(30): x = x0+8+(x1-x0-16)*i/29; beam(V, F, M, (x, y-7, dz(x)), (x, y-7, dz(x)+7), .16, I['steel'], 5); box(V, F, M, (x, y-6.2, dz(x)+7), (.9, 2, .7), I['spot'])
    done('bridge', V, F, M)
    # city
    def tower(x, y, w, d, h, style):
        V, F, M = [], [], []; body = I[('glass', 'white', 'conc', 'glass')[style]]; box(V, F, M, (0, 0, h/2), (w, d, h), body); fl = int(h/3.6); nc = max(3, int(w/3))
        for f in range(1, fl):
            for c in range(nc):
                if rnd.random() < .84: box(V, F, M, (-w/2+w*(c+.5)/nc, -d/2-.05, f*3.6+.2), (w/nc*(.88 if style in (0, 3) else .56), .2, 2.3 if style in (0, 3) else 1.6), I[rnd.choices(('winw', 'winc', 'glass'), (3, 3, 4))[0]])
        box(V, F, M, (0, 0, h+1), (w*.5, d*.5, 3), I['conc'])
        if h > 62: beam(V, F, M, (0, 0, h), (0, 0, h+13), .3, I['steel']); box(V, F, M, (0, 0, h+13), (1.2, 1.2, 1.2), I['redl'])
        done('tower', V, F, M, (x, y, 2))
    for i in range(46):
        x = 1625+i*5.6+rnd.uniform(-4, 4); k = math.exp(-((x-1748)/64)**2); tower(x, rnd.uniform(24, 95), rnd.uniform(11, 21), rnd.uniform(11, 18), 12+rnd.uniform(.35, 1)*(16+66*k), rnd.randrange(4))
    V, F, M = [], [], []
    for i in range(34): x = 1580+i*10; h = max(1.5, hf(x, 8)); beam(V, F, M, (x, 8, h), (x, 8, h+6), .14, I['steel'], 5); box(V, F, M, (x, 7.6, h+6), (1, 1, .8), I['spot'])
    done('prom', V, F, M)
    cam_ortho(W, W/2, 46, 4, dist=600, W=4096, H=270); lights(key=(-58, 34), back=(35, 14))

if which in ('coast', 'mid'):       # still water hides whatever is under the surface; the page draws the water itself
    o = put(mesh('sea', [(-900, -300, .05), (9000, -300, .05), (9000, 400, .05), (-900, 400, .05)], [(0, 1, 2, 3)], [mat('sea', '#808080')])); o.is_holdout = True; o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
shoot(which, smp, passes, pct)
