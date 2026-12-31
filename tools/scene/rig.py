import sys; pct, smp = int(sys.argv[1]), int(sys.argv[2])
src = open('/home/claude/scenic/car.py').read(); a = src.index('# tub and nose'); b = src.index('# wheels: rounded tyre'); c_ = src.index('W = [(0, .985'); sys.argv = ['x', str(pct), str(smp)]
exec(src[:a]); exec(src[b:c_]); bs = src.index('def ball('); exec(src[bs:src.index("ball((1.66", bs)])
glass = mat('glass', '#dff0ff', rough=.04, coat=1); g_b = next(n for n in glass.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); g_b.inputs['Transmission Weight'].default_value = .85; g_b.inputs['Alpha'].default_value = .35
ultra = mat('ultra', '#6a3bff', rough=.3, coat=1); glow = mat('glow', '#00c8f0', rough=.3, emit=('#ffffff', 1.6)); scr = mat('scr', '#0a1038', rough=.12, coat=1); lit_ = mat('lit', '#eaf2ff', rough=.4, emit=('#ffffff', 1.1)); soft = mat('soft', '#c9d6ff', rough=.4)
def rbox(c, d, m, r=.05, rot=(0, 0, 0), seg=5):
    V = [(x*d[0]/2, y*d[1]/2, z*d[2]/2) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(3, 2, 1, 0), (4, 5, 6, 7)]+[(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]
    o = put(mesh('rb', V, F, [m]), c, rot); q = o.modifiers.new('b', 'BEVEL'); q.width = min(r, min(d)*.49); q.segments = seg; return o
def bar(x, z0, h, w, m, y=0, dp=None): return rbox((x, y, z0+h/2), (w, dp or w, h), m, r=w*.48, seg=6)
WAVE = (.22, .40, .72, .50, .95, 1.22, .80, 1.38, 1.05, .62, 1.12, .78, .44, .60, .26)
def wave(x0, x1, z, k=1, y=0, n=WAVE, w=None):
    st = (x1-x0)/(len(n)-1)
    for i, h in enumerate(n): bar(x0+i*st, z, h*k, w or st*.56, cyan if i in (4, 5, 10) else paint, y)
def net(cx, z, s=1):
    L = [[(-1.35, .25), (-1.35, .72), (-1.35, 1.19)], [(-.45, .05), (-.45, .5), (-.45, .95), (-.45, 1.40)], [(.45, .05), (.45, .5), (.45, .95), (.45, 1.40)], [(1.35, .48), (1.35, .97)]]; r2 = random.Random(3); P = [[(cx+x*s, r2.uniform(-.28, .28)*s, z+.12+q*s) for x, q in l] for l in L]
    for i in range(3):
        for p in P[i]:
            for q in P[i+1]: tube([p, q], .0085*s, soft if (hash((round(p[2], 2), round(q[2], 2))) % 3) else glow, 4)
    for i, l in enumerate(P):
        for j, p in enumerate(l): ball(p, .115*s, (cyan, paint, white, ultra)[i], seg=28)
def screen(cx, z, w, h, y=0, tilt=0, lines=4, m=white):
    rbox((cx, y, z+h/2), (w, .06, h), m, r=.05); rbox((cx, y-.034, z+h/2), (w*.92, .012, h*.90), scr, r=.03)
    for i in range(lines): ww = w*(.62, .44, .56, .34, .5)[i % 5]; rbox((cx-w*.38+ww/2, y-.045, z+h*(.80-.17*i)), (ww, .012, h*.055), (glow if i == 0 else lit_), r=.01)
def laptop(cx, z, w=1.15):
    rbox((cx, -.1, z+.03), (w, .72, .05), alloy, r=.02); screen(cx, z+.05, w, w*.64, y=.22)
def apps(cx, z):
    laptop(cx+.15, z); screen(cx-1.02, z, .40, .84, y=-.18, lines=5); screen(cx+1.28, z, .62, .84, y=-.05, lines=4)
    rbox((cx-1.55, .1, z+.27), (.42, .42, .5), paint, r=.1); rbox((cx+1.92, .05, z+.22), (.40, .40, .42), cyan, r=.09)

def cyl(c, r, d, m, n=64):
    V = [(c[0]+math.cos(k/n*6.2832)*r, c[1]+q*d/2, c[2]+math.sin(k/n*6.2832)*r) for q in (-1, 1) for k in range(n)]
    o = put(mesh('cy', V, [tuple(range(n)), tuple(reversed(range(n, 2*n)))]+[(k, k+n, (k+1) % n+n, (k+1) % n) for k in range(n)], [m], smooth=False)); q = o.modifiers.new('b', 'BEVEL'); q.width = .012; q.segments = 3; return o
FONT = '/home/claude/brand/GRSSignal-Bold.ttf'
def word(t, size, loc, m, target=None):
    c = bpy.data.curves.new('tx', 'FONT'); c.body = t; c.size = size; c.font = bpy.data.fonts.load(FONT); c.align_x = 'CENTER'; c.resolution_u = 6; o = bpy.data.objects.new('tx', c); s.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(m)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(9):
        long_ = [e for e in bm.edges if e.calc_length() > size*.05]
        if not long_: break
        bmesh.ops.subdivide_edges(bm, edges=long_, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me); bm.free(); q = put(me, loc, (math.pi/2, 0, 0))
    if target: w = q.modifiers.new('w', 'SHRINKWRAP'); w.target = target; w.wrap_method = 'PROJECT'; w.use_project_z = True; w.use_negative_direction = True; w.use_positive_direction = False; w.offset = .003
    return q

def platform():
    S = [(-1.02, .50, .36, .54, 4, 0), (-.96, .74, .27, .64, 5, 0), (-.7, .84, .20, .68, 7, 0), (1.8, .84, .19, .69, 8, 0), (4.3, .84, .20, .68, 7, 0), (4.60, .74, .27, .62, 5, 0), (4.67, .50, .36, .52, 4, 0)]
    loft(S, seg=40, mats=(white, paint, carbon), pick=lambda i, a, x: 2 if 214 < a < 326 else (1 if (a >= 326 or a < 27 or 153 < a <= 214) else 0))
    rbox((1.82, 0, .695), (4.86, 1.42, .05), carbon, r=.02); rbox((1.82, -.705, .725), (4.7, .02, .014), glow, r=.005)
    for z_, x in ((.47, 4.655), (.47, -1.005)): rbox((x, 0, z_), (.02, .86, .055), led, r=.01)
    for x in (.12, 3.52):
        for sg in (-1, 1): cyl((x, sg*.80, .37), .445, .11, dark); wheel(x, sg*1.0, .27, sg)
    tube([(4.14, .30, .70), (4.14, .30, 1.16)], .028, carbon); cyl_ = [(.001, 1.14), (.12, 1.14), (.14, 1.17), (.14, 1.31), (.115, 1.35), (.001, 1.355)]; V = []; F = []; n = 40
    for r, zz in cyl_:
        for k in range(n): V.append((4.14+math.cos(k/n*6.2832)*r, .30+math.sin(k/n*6.2832)*r, zz))
    for i in range(5):
        for k in range(n): F.append((i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k))
    put(mesh('lid', V, F, [scr])); rbox((4.14, .156, 1.24), (.17, .012, .022), glow, r=.004)
    word('grsajib', .27, (1.82, -.8485, .345), white)
Z0 = .73; frames = {}
g = put(mesh('g', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], [mat('gr', '#5a5e68')])); g.visible_camera = False
deck = put(mesh('deck', [(-.6, -.7, Z0-.005), (4.24, -.7, Z0-.005), (4.24, .7, Z0-.005), (-.6, .7, Z0-.005)], [(0, 1, 2, 3)], [carbon])); deck.visible_camera = False
base = set(s.objects)
def group(n, f): b4 = set(s.objects); f(); frames[n] = [o for o in s.objects if o not in b4]
group('rig', platform); group('speech', lambda: wave(-.40, 3.66, Z0, 1.0)); group('net', lambda: net(1.66, Z0+.02, 1.10)); group('apps', lambda: apps(1.50, Z0))
wide, hpx = 6.3, 760
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); s.camera = co; el = math.radians(9); D = 15; aim = Vector((1.82, 0, 1.24)); co.location = aim+Vector((0, -D*math.cos(el), D*math.sin(el))); co.rotation_euler = (math.pi/2-el, 0, 0); c.sensor_width = 36; c.lens = 36*D/wide
s.render.resolution_x = 1600; s.render.resolution_y = hpx; s.render.resolution_percentage = pct; bpy.context.view_layer.update()
P = lambda *v: (lambda q: [round(q.x, 5), round(q.y, 5)])(w2c(s, co, Vector(v)))
info = {'rear': P(.12, -1.0, .36), 'rearR': P(.48, -1.0, .36), 'front': P(3.52, -1.0, .36), 'top': P(.12, -1.0, .72), 'ground': P(1.82, -1.0, 0), 'deck': P(1.82, 0, Z0), 'deckfront': P(1.82, -.7, Z0), 'nose': P(4.67, 0, .47), 'tail': P(-1.02, 0, .47), 'bar0': P(-.40, 0, Z0), 'bar14': P(3.66, 0, Z0), 'bartop': P(0, 0, Z0+1.38)}
i0 = src.index("w = s.world; w.use_nodes"); exec(src[i0:src.index("lights(key=(-42, 44)", i0)])
lights(key=(-42, 44), back=(30, 18))
for n in frames:
    for q, L_ in frames.items():
        for o in L_: o.hide_render = q != n
    deck.hide_render = n == 'rig'; shoot('new-'+n, smp, ('sky', 'key', 'rim', 'emit'), pct)
for q, L_ in frames.items():
    for o in L_: o.hide_render = q not in ('rig', 'speech'); o.visible_camera = False
deck.hide_render = True; g.visible_camera = True; g.is_shadow_catcher = True; c.lens *= .8; s.render.resolution_x = 1000; s.render.resolution_y = 300; bpy.context.view_layer.update(); info['shground'] = P(1.82, -1.0, 0); shoot('newsh', 48, ('sky', 'key'), 100)
json.dump(info, open(OUT+'rig.json', 'w')); print(info)
