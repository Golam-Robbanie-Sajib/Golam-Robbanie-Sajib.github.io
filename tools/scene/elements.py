import sys; which, pct, smp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
src = open('/home/claude/scenic/alt.py').read(); src2 = open('/home/claude/scenic/car.py').read()
a = src2.index('# tub and nose'); sys.argv = ['x', str(pct), str(smp)]; exec(src2[:a]); src3 = src2
exec(src2[src2.index('def ball('):src2.index("ball((1.66")]); exec(src2[src2.index('def word('):src2.index('import glob')])
exec(src[src.index('glass = mat('):src.index('WAVE = (')]); FONT = '/home/claude/brand/GRSSignal-Bold.ttf'
OUT = '/home/claude/sigroad/img/'; import builtins
ink = mat('ink', '#0a1038', rough=.3, coat=1); core = mat('core', '#bfeeff', rough=.4, emit=('#ffffff', 1.4)); quiet = mat('quiet', '#c3cce6', rough=.45); frame = mat('frame', '#1a2140', rough=.3, metal=.6, coat=.4); plate = mat('plate', '#cfe0ff', rough=.12, coat=1)
next(n for n in plate.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = .24
FR = [(0, 10), (0, 8), (1, 52), (1, 80), (0, 12), (1, 108), (1, 136), (1, 96), (0, 10), (1, 66), (1, 46), (0, 8), (1, 88), (1, 118), (0, 12), (1, 100), (1, 68), (0, 10), (0, 8)]
def picture(path, w, h, loc, rot=(0, 0, 0)):
    m = bpy.data.materials.new('pic'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Roughness'].default_value = .25; b.inputs['Coat Weight'].default_value = .25; m['emit'] = .9; b.inputs['Emission Strength'].default_value = 0
    return put(mesh('pic', [(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [(0, 1, 2, 3)], [m], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False), loc, rot)
def group_rot(objs, ang, piv):
    M = Matrix.Translation(piv) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation(-Vector(piv)); bpy.context.view_layer.update()
    for o in objs: o.matrix_world = M @ o.matrix_world
T = '/home/claude/sigroad/tex/'
def sound():
    for i, (v, h) in enumerate(FR):
        x = (i-9)*.27; hh = max(.12, h/136*1.62)
        rbox((x, 0, 1.02), (.165, .165, hh), (cyan if i in (6, 13) else paint) if v else quiet, r=.0815, seg=8)
        if v: rbox((x, -.079, 1.02), (.028, .02, hh*.56), core, r=.009)
def pieces():
    P = [('s', -1.62, .86, -.18), ('a', -.80, 1.34, .14), ('j', .02, .78, -.10), ('i', .84, 1.30, .16), ('b', 1.66, .92, -.12)]
    for k, (ch, x, z, r) in enumerate(P):
        before = set(s.objects); rbox((x, 0, z), (.60, .34, .60), white, r=.11, seg=8); w_ = word(ch, .50, (x, -.1735, z), ink); zz = [v.co.y for v in w_.data.vertices]; xx = [v.co.x for v in w_.data.vertices]; w_.location.z -= (max(zz)+min(zz))/2; w_.location.x -= (max(xx)+min(xx))/2; new = [o for o in s.objects if o not in before]
        M = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(r, 4, 'Y') @ Matrix.Rotation(-.30+.1*k, 4, 'Z') @ Matrix.Rotation(.10, 4, 'X') @ Matrix.Translation((-x, 0, -z)); bpy.context.view_layer.update()
        for o in new: o.matrix_world = M @ o.matrix_world
    r3 = random.Random(8)
    for i, (x, z, d) in enumerate(((-2.30, 1.26, .20), (-2.14, .60, .15), (-1.28, .42, .17), (-1.16, 1.78, .14), (-.42, .34, .20), (-.20, 1.80, .17), (.40, 1.92, .18), (.42, 1.26, .12), (1.24, .42, .19), (1.30, 1.84, .15), (2.12, 1.50, .19), (2.26, .56, .16))): cb = rbox((x, r3.uniform(-.3, .3), z), (d, d, d), (paint, cyan, ultra)[i % 3], r=d*.2, rot=[r3.uniform(0, 1.4) for _ in range(3)]); cb.visible_diffuse = False; cb.visible_shadow = False
def model():
    A_ = math.radians(34); X = (-1.62, -.54, .54, 1.62); G = [(3, 1), (4, 1), (4, 1), (2, 1)]; col = (cyan, paint, white, ultra); ys = (-.36, 0, .36); N_ = []
    for l, x in enumerate(X):
        c_ = Vector((-math.sin(A_), math.cos(A_), 0)); R_ = .20; Q = []
        for cx, cz, a0 in ((.56-R_, .81-R_, 0), (-.56+R_, .81-R_, 90), (-.56+R_, -.81+R_, 180), (.56-R_, -.81+R_, 270)):
            for k in range(9): an = math.radians(a0+k*11.25); Q.append((cx+math.cos(an)*R_, cz+math.sin(an)*R_))
        P3 = [tuple(Vector((x, 0, 1.02+q))+c_*p) for p, q in Q]; o = put(mesh('pl', P3, [tuple(range(len(P3)))], [plate], smooth=False)); o.visible_shadow = False
        crv = bpy.data.curves.new('rim', 'CURVE'); crv.dimensions = '3D'; crv.bevel_depth = .014; crv.bevel_resolution = 4; sp = crv.splines.new('POLY'); sp.points.add(len(P3)-1); sp.use_cyclic_u = True
        for q_, v_ in zip(sp.points, P3): q_.co = (*v_, 1)
        crv.materials.append(col[l]); s.collection.objects.link(bpy.data.objects.new('rim', crv))
        rows = {0: (.5, 0, -.5), 1: (.54, .18, -.18, -.54), 2: (.54, .18, -.18, -.54), 3: (.27, -.27)}[l]; L_ = []
        for z in rows:
            for y in ((-.27, .27) if l in (1, 2) else (0,)): p = Vector((x, 0, 1.02+z))+c_*y; L_.append(p); ball(tuple(p), .098 if l in (1, 2) else .125, col[l], seg=28)
        N_.append(L_)
    r2 = random.Random(5)
    for l in range(3):
        for i, p in enumerate(N_[l]):
            for q in r2.sample(N_[l+1], min(2, len(N_[l+1]))): tube([tuple(p), tuple(q)], .0075, core if r2.random() < .42 else soft, 4)
def apps():
    b4 = set(s.objects); w, h = .80, 1.64; rbox((0, 0, h/2+.16), (w+.07, .085, h+.07), frame, r=.04, seg=6); picture(T+'phone.png', w-.02, h-.02, (0, -.0445, h/2+.16)); g1 = [o for o in s.objects if o not in b4]; group_rot(g1, math.radians(20), (0, 0, 0)); [setattr(o, 'location', o.location+Vector((-1.86, -.30, 0))) for o in g1]
    b4 = set(s.objects); w, h = 2.02, 1.2625; rbox((0, .40, h/2+.20), (w+.09, .06, h+.09), alloy, r=.028); picture(T+'laptop.png', w, h, (0, .366, h/2+.20)); rbox((0, -.20, .12), (w+.12, 1.16, .065), alloy, r=.03); rbox((0, -.06, .156), (w-.2, .62, .01), frame, r=.004); rbox((0, -.56, .156), (.62, .30, .008), soft, r=.003); g2 = [o for o in s.objects if o not in b4]; [setattr(o, 'location', o.location+Vector((-.06, .12, 0))) for o in g2]
    b4 = set(s.objects); w, h = 1.24, 1.55; rbox((0, 0, h/2+.16), (w+.08, .075, h+.08), white, r=.036, seg=6); picture(T+'window.png', w-.03, h-.03, (0, -.0395, h/2+.16)); g3 = [o for o in s.objects if o not in b4]; group_rot(g3, math.radians(-20), (0, 0, 0)); [setattr(o, 'location', o.location+Vector((1.92, -.22, 0))) for o in g3]
{'sound': sound, 'pieces': pieces, 'model': model, 'apps': apps}[which]()
g = put(mesh('g', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], [mat('gr', '#7a8090')])); g.visible_camera = False
WIDE, HP = 5.8, 800
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); s.camera = co; el = math.radians(9); D = 15; aim = Vector((0, 0, 1.0)); co.location = aim+Vector((0, -D*math.cos(el), D*math.sin(el))); co.rotation_euler = (math.pi/2-el, 0, 0); c.sensor_width = 36; c.lens = 36*D/WIDE
s.render.resolution_x = 1600; s.render.resolution_y = HP; s.render.resolution_percentage = pct
i0 = src3.index("w = s.world; w.use_nodes"); exec(src3[i0:src3.index("lights(key=(-42, 44)", i0)]); lights(key=(-42, 44), back=(30, 18)); shoot(which, smp, ('sky', 'key', 'rim', 'emit'), pct)
for o in s.objects:
    if o.type in ('MESH', 'CURVE') and o is not g: o.visible_camera = False
g.visible_camera = True; g.is_shadow_catcher = True; shoot(which+'-sh', 32, ('sky', 'key'), pct)
bpy.context.view_layer.update(); print('ground', 1-w2c(s, co, Vector((0, 0, 0))).y)
