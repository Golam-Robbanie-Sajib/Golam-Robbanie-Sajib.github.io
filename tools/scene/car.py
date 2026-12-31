import sys; sys.path.insert(0, '/home/claude/scenic')
from lib import *
from bpy_extras.object_utils import world_to_camera_view as w2c
pct = int(sys.argv[1]); smp = int(sys.argv[2]); s = reset()
paint = mat('paint', '#1f3fff', rough=.34, coat=1); white = mat('white', '#f3f6fb', rough=.32, coat=1); cyan = mat('cyan', '#00c8f0', rough=.32, coat=1); carbon = mat('carbon', '#15181f', rough=.38, coat=.5); dark = mat('dark', '#08090d', rough=.6)
rub = mat('rub', '#17181b', rough=.78); alloy = mat('alloy', '#b9c0cc', rough=.28, metal=.9); vis = mat('vis', '#1b2036', rough=.06, metal=.4, coat=1); led = mat('led', '#ffffff', emit=('#ffffff', 5)); stl = mat('stl', '#2a2e38', rough=.35, metal=.4)
def sub(o, n=2):
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n; return o
def loft(secs, seg=20, mats=(paint,), pick=None, cap=True, y0=0):
    """secs: x, half width, z bottom, z top, squareness, y centre"""
    V, F, M = [], [], []
    for x, w, zb, zt, e, yc in secs:
        for k in range(seg):
            a = k/seg*2*math.pi; c, n = math.cos(a), math.sin(a); V.append((x, yc+w*math.copysign(abs(c)**(2/e), c), (zb+zt)/2+(zt-zb)/2*math.copysign(abs(n)**(2/e), n)))
    for i in range(len(secs)-1):
        for k in range(seg): F.append((i*seg+k, (i+1)*seg+k, (i+1)*seg+(k+1) % seg, i*seg+(k+1) % seg)); M.append(pick(i, k/seg*360, secs[i][0]) if pick else 0)
    if cap: F += [tuple(range(seg)), tuple(reversed(range(len(V)-seg, len(V))))]; M += [M[0], M[-1]]
    return sub(put(mesh('loft', V, F, mats, matidx=M)))
def tube(pts, r, m=carbon, res=12):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True; sp = c.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u = True; sp.order_u = min(3, len(pts)); sp.resolution_u = res
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    c.materials.append(m); o = bpy.data.objects.new('t', c); s.collection.objects.link(o); return o
def plate(poly, y, th, m, axis='y'):
    V = [(x, y-th/2, z) for x, z in poly]+[(x, y+th/2, z) for x, z in poly]; n = len(poly); F = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
    o = put(mesh('pl', V, F, [m], smooth=False)); b = o.modifiers.new('b', 'BEVEL'); b.width = .006; b.segments = 2; return o
def foil(x, z, chord, ang, span, m, th=.018, camber=.12, sweep=0, dih=0, y0=0):
    V, F = [], []; n = 12; st = 14
    for j in range(st+1):
        t = j/st*2-1; yy = y0+t*span
        for up in (1, -1):
            for i in range(n+1) if up == 1 else range(n-1, 0, -1):
                u = i/n; tk = th*2.6*(math.sqrt(u+1e-6)-u)*(1.1-.3*u); cz = -camber*chord*4*u*(1-u); px, pz = u*chord, cz+up*tk; a = math.radians(ang); V.append((x-(px*math.cos(a)+pz*math.sin(a))-abs(t)*sweep, yy, z+px*math.sin(a)-pz*math.cos(a)*-1+t*t*dih))
    r = 2*n
    for j in range(st):
        for i in range(r): F.append((j*r+i, j*r+(i+1) % r, (j+1)*r+(i+1) % r, (j+1)*r+i))
    F += [tuple(range(r)), tuple(reversed(range(st*r, st*r+r)))]; return put(mesh('foil', V, F, [m]))
# tub and nose
def ptub(i, a, x): return 1 if (x > 3.72) else (2 if (20 < a < 40 or 140 < a < 160) else 0)
loft([(4.62, .05, .235, .30, 2.2, 0), (4.5, .10, .20, .355, 2.4, 0), (4.2, .135, .205, .435, 2.6, 0), (3.72, .175, .225, .55, 2.8, 0), (3.66, .18, .226, .56, 2.8, 0), (3.2, .235, .215, .635, 3, 0), (2.75, .29, .17, .675, 3.2, 0), (2.35, .335, .12, .68, 3.4, 0), (1.9, .36, .10, .665, 3.4, 0), (1.45, .37, .10, .66, 3.2, 0), (1.0, .34, .10, .64, 3, 0), (.4, .24, .10, .5, 2.8, 0), (-.25, .12, .16, .36, 2.4, 0)], mats=(paint, white, cyan), pick=ptub)
# cockpit surround and opening
loft([(2.42, .10, .66, .70, 2.4, 0), (2.3, .22, .64, .735, 2.6, 0), (2.0, .285, .60, .765, 2.8, 0), (1.6, .30, .60, .80, 2.8, 0), (1.35, .25, .6, .83, 2.6, 0), (1.2, .18, .6, .84, 2.4, 0)], mats=(paint,))
loft([(2.28, .10, .70, .748, 2.2, 0), (2.05, .20, .70, .779, 2.4, 0), (1.62, .215, .70, .813, 2.4, 0), (1.42, .16, .7, .826, 2.2, 0)], mats=(dark,))
# air box and engine cover with a thin fin
def pcov(i, a, x): return 1 if x < .62 else 0
loft([(1.40, .085, .80, .985, 2.4, 0), (1.34, .115, .74, 1.02, 2.6, 0), (1.15, .135, .62, 1.025, 2.6, 0), (.8, .15, .5, .955, 2.4, 0), (.62, .148, .44, .90, 2.3, 0), (.58, .146, .43, .888, 2.3, 0), (.1, .115, .32, .72, 2.2, 0), (-.35, .06, .28, .50, 2.2, 0)], mats=(paint, white), pick=pcov)
loft([(1.412, .062, .835, .955, 2.4, 0), (1.36, .062, .835, .955, 2.4, 0)], mats=(dark,))
plate([(.75, .9), (.2, .84), (-.28, .74), (-.30, .46), (.1, .6), (.6, .8)], 0, .012, carbon)
# side pods: tall intake, undercut, sloping tail
for sg in (1, -1):
    def pp(i, a, x): return 2 if (195 < a < 345) else (1 if x < .75 else 0)
    pod = loft([(2.20, .165, .36, .60, 3.4, .50*sg), (2.12, .20, .32, .625, 3.4, .51*sg), (1.8, .225, .24, .63, 3.2, .52*sg), (1.3, .225, .17, .60, 3, .51*sg), (.75, .20, .13, .52, 2.8, .46*sg), (.70, .197, .13, .512, 2.8, .455*sg), (.2, .14, .11, .38, 2.6, .36*sg), (-.15, .07, .11, .25, 2.4, .27*sg)], mats=(paint, white, carbon), pick=pp)
    loft([(2.213, .13, .40, .575, 3.4, .50*sg), (2.15, .13, .40, .575, 3.4, .50*sg)], mats=(dark,))
    foil(2.02, .81, .06, 0, .075, paint, th=.09, camber=0, y0=.50*sg); tube([(2.0, .33*sg, .70), (1.99, .44*sg, .79)], .010)
    plate([(2.5, .10), (2.42, .36), (2.3, .40), (2.24, .1)], .62*sg, .01, carbon)
# floor and diffuser
V = []; pts = [(2.95, .30), (2.7, .60), (2.3, .74), (1.2, .78), (.55, .76), (.35, .55), (-.55, .52)]; poly = [(x, -y) for x, y in pts]+[(x, y) for x, y in reversed(pts)]; n = len(poly)
fl = put(mesh('floor', [(x, y, .055) for x, y in poly]+[(x, y, .085) for x, y in poly], [tuple(range(n)), tuple(reversed(range(n, 2*n)))]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)], [carbon], smooth=False))
for sg in (-1, 1): plate([(2.3, .085), (1.2, .085), (.6, .085), (.6, .125), (1.2, .13), (2.2, .15)], .765*sg, .008, cyan)
for y in (-.4, -.2, 0, .2, .4): plate([(.1, .06), (-.62, .10), (-.64, .30), (-.3, .2)], y, .008, carbon)
put(mesh('dif', [(.1, -.5, .08), (.1, .5, .08), (-.62, .5, .30), (-.62, -.5, .30)], [(0, 1, 2, 3)], [carbon]))
# wings
for i, (x, z, c, a, m) in enumerate(((4.86, .085, .30, 4, carbon), (4.60, .115, .20, 14, paint), (4.42, .165, .16, 24, white), (4.28, .235, .13, 32, cyan))): foil(x, z, c, a, .92, m, th=.012, sweep=.16-.02*i, dih=.035)
for sg in (-1, 1):
    plate([(4.80, .06), (4.84, .10), (4.52, .30), (4.12, .37), (4.05, .33), (4.08, .06)], .935*sg, .012, paint); tube([(4.42, .07*sg, .23), (4.5, .075*sg, .12)], .016, white)
foil(-.22, .80, .34, 10, .47, carbon, th=.022, camber=.14); foil(-.52, .885, .17, 34, .47, cyan, th=.016, camber=.1); foil(-.36, .42, .2, 16, .42, carbon, th=.014)
for sg in (-1, 1):
    plate([(-.14, .52), (-.14, .90), (-.20, .945), (-.76, .985), (-.79, .95), (-.76, .66), (-.62, .42), (-.4, .36)], .485*sg, .014, paint)
tube([(-.30, .06, .34), (-.36, .06, .62), (-.38, .06, .79)], .016); tube([(-.30, -.06, .34), (-.36, -.06, .62), (-.38, -.06, .79)], .016)
plate([(-.60, .27), (-.56, .27), (-.56, .37), (-.60, .37)], 0, .07, led)
# halo, helmet, camera, small lights
hy = .275
tube([(2.42, 0, .70), (2.33, 0, .84), (2.22, 0, .925)], .021, stl); tube([(1.28, -hy, .80), (1.5, -hy, .90), (1.95, -hy*.92, .935), (2.2, -.12, .93), (2.23, 0, .93), (2.2, .12, .93), (1.95, hy*.92, .935), (1.5, hy, .90), (1.28, hy, .80)], .025, stl)
def ball(c, r, m, sc=(1, 1, 1), seg=32):
    V, F = [], []
    for i in range(17):
        for j in range(seg): p = i/16*math.pi; t = j/seg*2*math.pi; V.append((math.sin(p)*math.cos(t)*r, math.sin(p)*math.sin(t)*r, math.cos(p)*r))
    for i in range(16):
        for j in range(seg): F.append((i*seg+j, (i+1)*seg+j, (i+1)*seg+(j+1) % seg, i*seg+(j+1) % seg))
    return put(mesh('b', V, F, [m]), c, scale=sc)
ball((1.66, 0, .872), .128, white, (1.12, .95, 1.02)); ball((1.685, 0, .876), .1285, vis, (1.06, .90, .44)); ball((1.655, 0, .925), .110, cyan, (1.0, .30, .82))
foil(1.30, 1.045, .10, 0, .08, cyan, th=.05, camber=0); tube([(1.26, 0, 1.0), (1.25, 0, 1.05)], .014)
for sg in (-1, 1): plate([(4.545, .285), (4.40, .335), (4.40, .322), (4.545, .272)], .118*sg, .012, led)
# suspension
for sg in (-1, 1):
    for a, b in (((3.35, .19, .56), (3.58, .66, .47)), ((3.85, .16, .50), (3.62, .66, .47)), ((3.3, .2, .30), (3.58, .66, .24)), ((3.95, .15, .28), (3.62, .66, .24)), ((3.6, .19, .56), (3.6, .66, .26)), ((3.45, .2, .42), (3.45, .66, .38)), ((.35, .2, .46), (.04, .60, .47)), ((-.2, .1, .42), (-.02, .60, .47)), ((.45, .2, .22), (.04, .6, .24)), ((-.25, .1, .24), (-.02, .6, .24)), ((0, .12, .33), (0, .6, .36))): tube([(a[0], a[1]*sg, a[2]), (b[0], b[1]*sg, b[2])], .0125)
# wheels: rounded tyre, deep rim, ten spokes, coloured ring on the wall
R = .36
def wheel(x, y, wd, sg):
    prof = [(.05, .30, 'a'), (.05, .245, 'a'), (.20, .235, 'a'), (.226, .10, 'a'), (.228, .012, 'a'), (.242, -.004, 'a'), (.248, .010, 'r'), (.268, -.010, 'r'), (.300, -.010, 'r'), (.330, .004, 'r'), (.350, .030, 'r'), (.3595, .070, 'r'), (.36, wd-.07, 'r'), (.350, wd-.03, 'r'), (.33, wd-.004, 'r'), (.25, wd-.004, 'r'), (.2, wd-.03, 'r')]
    V, F, M = [], [], []; n = 96
    for r, d, _ in prof:
        for k in range(n): a = k/n*2*math.pi; V.append((x+math.cos(a)*r, y+sg*(-d), R+math.sin(a)*r))
    for i in range(len(prof)-1):
        for k in range(n):
            q = (i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k); F.append(q if sg > 0 else q[::-1]); on = i == 7 and (k % 32) not in (0, 1, 2, 3, 4, 5); M.append(2 if on else (0 if prof[i][2] == 'a' else 1))
    put(mesh('w', V, F, [alloy, rub, cyan], matidx=M))
    for k in range(10):
        a = k/10*2*math.pi; V = []; 
        for r, h, dp in ((.045, .017, .02), (.12, .011, .038), (.232, .015, .012)):
            for hh in (-h, h):
                for dd in (0, .022): V.append((x+math.cos(a)*r-math.sin(a)*hh, y-sg*(dp+dd), R+math.sin(a)*r+math.cos(a)*hh))
        F = [];
        for b0 in (0, 4): F += [(b0, b0+4, b0+6, b0+2), (b0+1, b0+3, b0+7, b0+5), (b0, b0+1, b0+5, b0+4), (b0+2, b0+6, b0+7, b0+3)]
        put(mesh('sp', V, F, [alloy], smooth=False))
    V = []; F = []; n = 32
    for r, d in ((.0001, .004), (.034, .004), (.052, .018), (.054, .06)):
        for k in range(n): a = k/n*2*math.pi; V.append((x+math.cos(a)*r, y-sg*d, R+math.sin(a)*r))
    for i in range(3):
        for k in range(n): F.append((i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k))
    put(mesh('hub', V, F, [cyan if False else stl])); put(mesh('brake', [(x+math.cos(k/40*6.2832)*.19, y-sg*.12, R+math.sin(k/40*6.2832)*.19) for k in range(40)], [tuple(range(40))], [mat('disc'+str(x)+str(sg), '#4a4d55', rough=.4, metal=.7)]))
W = [(0, .985, .40), (3.6, .985, .31)]
for x, y, wd in W:
    wheel(x, y, wd, 1); wheel(x, -y, wd, -1)
# lettering in the site's own typeface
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
import glob
FONT = (glob.glob('/home/claude/**/GRSSignal-Bold.ttf', recursive=True) or glob.glob('/home/claude/**/*ignal*old*.[to]tf', recursive=True) or [None])[0]; print('font', FONT)
if FONT: word('grs', .15, (-.47, -.4935, .68), white); word('grsajib', .175, (1.44, -.80, .385), white, pod)
# ground seen only by light, so the belly picks up road colour
g = put(mesh('g', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], [mat('gr', '#5a5e68')])); g.visible_camera = False
# camera
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); s.camera = co; el = math.radians(9); D = 15; aim = Vector((2.03, 0, .50)); co.location = aim+Vector((0, -D*math.cos(el), D*math.sin(el))); co.rotation_euler = (math.pi/2-el, 0, 0)
s.render.resolution_x = 1600; s.render.resolution_y = 380; s.render.resolution_percentage = pct; c.sensor_width = 36; c.lens = 36*D/6.15
bpy.context.view_layer.update(); info = {}
for nm, (x, y, wd) in zip(('rear', 'front'), W):
    q = [w2c(s, co, Vector(p)) for p in ((x, -y, R), (x+R, -y, R), (x, -y, 2*R), (x, -y, 0))]; info[nm] = [[round(v.x, 5), round(1-v.y, 5)] for v in q]
a = w2c(s, co, Vector((2.03, -.985, 0))); info['ground'] = round(1-a.y, 5); info['mPerWidth'] = 6.15; json.dump(info, open(OUT+'car.json', 'w')); print(info)
w = s.world; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links; B = next(n for n in N if n.type == 'BACKGROUND'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); rp = N.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
e[0].position = .0; e[0].color = (.16, .17, .2, 1); e[1].position = 1; e[1].color = (1.5, 1.5, 1.5, 1)
for q_, v in ((.02, .30), (.12, .34), (.30, .62), (.36, 1.25)): k = e.new(q_); k.color = (v, v, v, 1)
L.new(tc.outputs['Generated'], sp.inputs[0]); L.new(sp.outputs['Z'], rp.inputs[0]); L.new(rp.outputs[0], B.inputs[0])
lights(key=(-42, 44), back=(30, 18)); shoot('car', smp, ('sky', 'key', 'rim', 'emit'), pct)
# soft contact shadow and sun shadow, on their own
for o in s.objects:
    if o.type in ('MESH', 'CURVE', 'FONT') and o is not g: o.visible_camera = False
g.visible_camera = True; g.is_shadow_catcher = True; c.lens *= .8; s.render.resolution_x = 1000; s.render.resolution_y = 300; shoot('carsh', smp, ('sky', 'key'), pct)
