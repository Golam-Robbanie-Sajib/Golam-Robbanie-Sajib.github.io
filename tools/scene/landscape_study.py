"""Technical landscapes for the scroll scene. land.py <hills|board|racks> <day|dusk|night> <percent> <samples>"""
import sys; which, tm, pct, smp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
exec(open('/home/claude/scenic/lib.py').read())
s = reset(); s.render.film_transparent = True; s.cycles.samples = smp; s.cycles.max_bounces = 4; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03
R = random.Random(11); lerp = lambda a, b, t: tuple(x+(y-x)*t for x, y in zip(a, b)); C = lambda h: tuple(srgb(h)[:3])
SKY = {'day': dict(zen=(.20, .42, .80), mid=(.45, .68, .92), hor=(.85, .93, .98), haze=(.60, .80, .96), sun=(1, .93, .82), sp=3.1, amb=.62, k=420, glow=.35, rot=(52, 0, -38)),
       'dusk': dict(zen=(.050, .040, .30), mid=(.42, .12, .50), hor=(1.15, .42, .36), haze=(.55, .24, .30), sun=(1, .46, .24), sp=3.2, amb=.42, k=260, glow=2.2, rot=(74, 0, 118)),
       'night': dict(zen=(.0015, .005, .035), mid=(.004, .022, .10), hor=(.02, .13, .30), haze=(.010, .045, .11), sun=(.45, .62, 1), sp=.30, amb=1.1, k=250, glow=5.0, rot=(48, 0, 40))}[tm]
# ---- sky, light, haze ----
w = s.world; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == 'BACKGROUND'); tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0]); rp = N.new('ShaderNodeValToRGB'); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.01; mr.inputs[2].default_value = .16
L.new(sx.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], rp.inputs[0]); e = rp.color_ramp.elements; e[0].color = (*SKY['hor'], 1); e[1].color = (*SKY['zen'], 1); m_ = e.new(.42); m_.color = (*SKY['mid'], 1); L.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = SKY['amb']
sl = bpy.data.lights.new('sun', 'SUN'); sl.energy = SKY['sp']; sl.color = SKY['sun']; sl.angle = .02; so = bpy.data.objects.new('sun', sl); so.rotation_euler = tuple(math.radians(v) for v in SKY['rot']); s.collection.objects.link(so)
def M(name, rough=.5, coat=0, metal=0, glow=0, near=1.0):
    """colour comes from the mesh; glow makes it a light; everything sinks into the haze with distance"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; N, L = n.nodes, n.links; b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); o = next(x for x in N if x.type == 'OUTPUT_MATERIAL')
    a = N.new('ShaderNodeVertexColor'); a.layer_name = 'col'; L.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Metallic'].default_value = metal
    if glow: L.new(a.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    cd = N.new('ShaderNodeCameraData'); mt = N.new('ShaderNodeMath'); mt.operation = 'SUBTRACT'; mt.inputs[1].default_value = 48; dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = -SKY['k']*near; ex = N.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; iv = N.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; iv.use_clamp = True
    L.new(cd.outputs['View Distance'], mt.inputs[0]); L.new(mt.outputs[0], dv.inputs[0]); L.new(dv.outputs[0], ex.inputs[0]); L.new(ex.outputs[0], iv.inputs[1]); lp = N.new('ShaderNodeLightPath'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(iv.outputs[0], mu.inputs[0]); L.new(lp.outputs['Is Camera Ray'], mu.inputs[1])
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*SKY['haze'], 1); mx = N.new('ShaderNodeMixShader'); L.new(mu.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs['Surface']); return m
class Bag:
    """many simple solids in one mesh"""
    def __init__(self): self.v, self.f, self.c, self.m = [], [], [], []
    def box(self, x, y, z, w_, d, h, col, cap=None, b=.06, mi=0, mc=None):
        o = len(self.v); b = min(b, w_*.3, d*.3, h*.45); W_, D_ = w_/2, d/2
        for zz, i in ((z, 0), (z+h-b, 0), (z+h, b)): self.v += [(x-W_+i, y-D_+i, zz), (x+W_-i, y-D_+i, zz), (x+W_-i, y+D_-i, zz), (x-W_+i, y+D_-i, zz)]
        self.c += [col]*8+[cap or col]*4; q = lambda a, c_: [(o+a+k, o+a+(k+1) % 4, o+c_+(k+1) % 4, o+c_+k) for k in range(4)]
        self.f += q(0, 4)+q(4, 8)+[(o+8, o+9, o+10, o+11)]; self.m += [mi]*8+[mi if mc is None else mc]
    def cyl(self, x, y, z, r, h, col, cap=None, n=28, b=.12, mi=0, mc=None):
        o = len(self.v); b = min(b, r*.4, h*.4)
        for zz, rr in ((z, r), (z+h-b, r), (z+h, r-b)): self.v += [(x+math.cos(a)*rr, y+math.sin(a)*rr, zz) for a in (2*math.pi*k/n for k in range(n))]
        self.c += [col]*(2*n)+[cap or col]*n
        for t in (0, n): self.f += [(o+t+k, o+t+(k+1) % n, o+t+n+(k+1) % n, o+t+n+k) for k in range(n)]
        self.f.append(tuple(o+2*n+k for k in range(n))); self.m += [mi]*(2*n)+[mi if mc is None else mc]
    def line(self, pts, wd, z, h, col, mi=0):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1-x0, y1-y0; l_ = math.hypot(dx, dy) or 1; nx, ny = -dy/l_*wd/2, dx/l_*wd/2; ex, ey = dx/l_*wd*.2, dy/l_*wd*.2; o = len(self.v); P = [(x0-ex+nx, y0-ey+ny), (x0-ex-nx, y0-ey-ny), (x1+ex-nx, y1+ey-ny), (x1+ex+nx, y1+ey+ny)]
            self.v += [(a, b_, z) for a, b_ in P]+[(a, b_, z+h) for a, b_ in P]; self.c += [col]*8; self.f += [(o+4, o+5, o+6, o+7)]+[(o+k, o+(k+1) % 4, o+4+(k+1) % 4, o+4+k) for k in range(4)]; self.m += [mi]*5
    def done(self, name, mats): o = put(mesh(name, self.v, self.f, mats, matidx=self.m, smooth=False, cols=self.c)); print(name, len(self.v), flush=True); return o
def floor(col, rough, coat=0, near=1.0): n = 8; put(mesh('floor', [(-700, -80, 0), (700, -80, 0), (700, 900, 0), (-700, 900, 0)], [(0, 1, 2, 3)], [M('floor', rough, coat, near=near)], smooth=False, cols=[col]*4))
SIG, CUR, ULT, INK, ICE, WHITE = C('#1F3FFF'), C('#00C8F0'), C('#6A3BFF'), C('#10194A'), C('#DCE7FF'), C('#F4F8FF')
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(max(0, min(1, (x-a)/(b-a))))
night = tm == 'night'; g = SKY['glow']
if which == 'hills':
    """the sound itself as land: time runs left to right, pitch runs away from you, loudness is height"""
    floor(lerp(WHITE, ICE, .75), .16, .6)
    form = {'s': [(.80, .20, 1.0), (.55, .16, .5)], 'a': [(.10, .06, 1.0), (.26, .07, .95), (.52, .08, .55)], 'j': [(.08, .06, .5), (.45, .12, .8), (.68, .10, .5)], 'i': [(.05, .05, .9), (.50, .07, .95), (.66, .08, .7)], 'b': [(.05, .06, .8), (.2, .08, .25)], '_': []}
    seq = '_ssaaajjiiibb_'; T_ = 172.0
    def E_(x, f):
        t = ((x/T_+.5) % 1)*len(seq); i = int(t); u = sm(.25, .75, t-i); q = 0
        for ch, k in ((seq[i], 1-u), (seq[(i+1) % len(seq)], u)): q += k*sum(a*math.exp(-((f-c_)/w_)**2) for c_, w_, a in form[ch])
        return q
    B = Bag(); y = 11.0; PK = [(R.uniform(-1, 1), R.uniform(.25, 1), R.uniform(.05, .11), R.uniform(.10, .2), R.uniform(.5, 1)) for _ in range(26)]
    while y < 250:
        cell = .95+y*.0085; f = (y-11)/239; half = (y+41)*.33+8; x = -half; grow = .9+21*sm(.02, .62, f)
        while x < half:
            u = x/(half)*1.0; e_ = .60*E_(x*1.15+8*math.sin(y*.013)+14, min(1, f*1.25))+sum(a*math.exp(-((u-p)/w1)**2-((f-q)/w2)**2) for p, q, w1, w2, a in PK)*.55; n_ = noise.noise(Vector((x*.10, y*.07, 2)))*.5+.5
            e_ = min(1.15, e_)*(.62+.55*n_); h = .10+grow*(e_**1.35)*.80*(1+R.uniform(-.09, .09))+.05; t = min(1, h/14.5); c0 = lerp(WHITE, C('#CFDEFF'), sm(0, .22, t)); c0 = lerp(c0, C('#7F9DFF'), sm(.2, .48, t)); c0 = lerp(c0, SIG, sm(.42, .78, t)); band = sm(.15, .85, noise.noise(Vector((x*.016+4, y*.012, 9)))*.5+.5)
            tip = lerp(c0, lerp(CUR, ULT, band), sm(.34, .70, t)); tip = lerp(tip, lerp(CUR, ULT, band), .25*sm(.05, .3, t)); hot = (t > (.30 if night else .42) and R.random() < (.7 if night else .5)) or R.random() < (.035 if tm != 'day' else 0)
            h += .18*R.random()+1.5*(1-sm(.15, .5, f))*max(0, noise.noise(Vector((x*.085, y*.055, 31)))+.12); wd = cell*.76
            if hot and t <= .20: c0 = lerp(c0, CUR if band < .5 else ULT, .0); B.box(x, y, 0, wd, wd, h, c0, b=cell*.05); B.box(x, y, h, wd*.8, wd*.8, .05, lerp(CUR, ULT, band), b=.01, mi=1)
            elif t > .20: hh = cell*(.30+.45*t); B.box(x, y, 0, wd, wd, h-hh-cell*.07, c0, b=cell*.03); B.box(x, y, h-hh, wd, wd, hh, tip, b=cell*.09, mi=1 if hot else 0)
            else: B.box(x, y, 0, wd, wd, h, c0, tip, b=cell*.09)
            x += cell
        y += cell
    B.done('hills', [M('bar', .28, .5), M('tip', .3, .3, glow=.30*g if not night else .85)])
    P = Bag(); P.box(0, -.4, 0, 400, 5.2, .10, C('#C7D6FA'), b=.04)
    for i in range(-60, 60): P.box(i*3.2, 2.05, .10, 3.2, .34, .05, SIG if i % 2 else WHITE, b=.01)
    for i in range(-40, 40): P.box(i*5.4+1.3, -2.1, .10, 3.0, .10, .012, CUR, b=.002, mi=1)
    P.done('path', [M('path', .22, .6), M('run', .3, glow=.8*g)])
elif which == 'board':
    """the ground is a circuit board, and the parts on it are the city"""
    BD = C('#E3ECFF') if not night else C('#1A2F9A'); floor(BD, .30, .5); T = Bag(); lt, wh = (C('#5F86FF'), SIG) if not night else (C('#3C6BFF'), CUR)
    for i in range(7): T.line([(-300, -3.4+i*.62), (300, -3.4+i*.62)], .20, 0, .05, wh if i in (0, 6) else lt)
    for i in range(46):
        x = -72+i*3.2+R.uniform(-.6, .6); y0 = .4; k = R.choice((-1, 1)); a = R.uniform(3, 9); b = R.uniform(2, 7); c_ = R.uniform(8, 40); T.line([(x, y0), (x, y0+a), (x+k*b, y0+a+b), (x+k*b, y0+a+b+c_)], .20, 0, .05, R.choice((lt, lt, wh))); T.cyl(x+k*b, y0+a+b+c_, 0, .42, .09, wh, n=20); T.cyl(x, y0, 0, .36, .09, wh, n=20)
    for i in range(70): x, y = R.uniform(-140, 140), R.uniform(8, 160); k = R.choice((-1, 1)); a = R.uniform(8, 50); T.line([(x, y), (x+k*a, y), (x+k*(a+6), y+6), (x+k*(a+6), y+30)], .3+y*.002, 0, .05, R.choice((lt, lt, wh)))
    for i in range(16): T.box(-60+i*7.7+R.uniform(-2, 2), -3.4+.62*R.choice((1, 2, 3, 4, 5)), .05, 2.2, .22, .03, CUR, b=.004, mi=1)
    T.done('traces', [M('tr', .3, .5, glow=0 if tm == 'day' else .25 if tm == 'dusk' else .9), M('pulse', .3, glow=1.0*g)])
    B = Bag(); used = []
    def free(x, y, r): 
        if any(math.hypot(x-a, (y-b)) < r+c_+.9+y*.012 for a, b, c_ in used): return False
        used.append((x, y, r)); return True
    def chip(x, y, w_, d, h, col):
        B.box(x, y, .35, w_, d, h, col, lerp(col, WHITE, .06), b=.10); n = int(w_/.62)
        for k in range(n): px = x-w_/2+.35+k*(w_-.7)/max(1, n-1); B.box(px, y-d/2-.2, 0, .24, .5, .42, C('#B9C8EE'), b=.03)
        B.box(x-w_/2+.9, y-d/2+.9, .35+h, .5, .5, .02, CUR, b=.005, mi=1); B.box(x+.2, y-d/2-.012, .35+h*.38, w_*.5, .02, h*.16, lerp(col, WHITE, .75), b=.002); B.box(x+w_*.36, y-d/2-.012, .35+h*.38, w_*.06, .02, h*.16, CUR, b=.002, mi=1)
    def cap_(x, y, r, h, col): B.cyl(x, y, 0, r*1.06, .4, INK); B.cyl(x, y, .4, r, h, col, WHITE, b=.3); B.box(x+r*.55, y-r*.84, .7, r*.34, .06, h-1.3, WHITE, b=.01)
    def sink(x, y, w_, d, h): 
        B.box(x, y, 0, w_, d, h*.18, lerp(ICE, SIG, .10)); n = int(w_/.75)
        for k in range(n): B.box(x-w_/2+.3+k*(w_-.6)/(n-1), y, h*.18, .26, d, h*.82, lerp(WHITE, ICE, .5), b=.05)
    def comb(x, y, w_, h): 
        B.box(x, y, 0, w_, 1.8, h, WHITE, b=.12); n = int(w_/1.1)
        for k in range(n): B.box(x-w_/2+.6+k*(w_-1.2)/max(1, n-1), y-.93, h*.3, .55, .06, h*.45, INK, b=.01)
    def slab(x, y, w_, h, col): 
        B.box(x, y, 0, w_, 1.3, h, col, b=.1); nx, nz = int(w_/2.2), max(1, int(h/2.6))
        for a in range(nx):
            for b in range(nz): B.box(x-w_/2+1.1+a*(w_-2.2)/max(1, nx-1), y-.75, .8+b*(h-1.6)/nz, 1.35, .3, (h-1.6)/nz*.74, INK, b=.04); 
        for a in range(nx*2): B.box(x-w_/2+.6+a*(w_-1.2)/max(1, nx*2-1), y-.66, h-.42, .16, .05, .16, CUR, b=.01, mi=1)
    tries = 0
    while tries < 1500:
        tries += 1; y = 12+250*R.random()**1.25; x = R.uniform(-1, 1)*((y+41)*.36+16); z = sm(8, 150, y); big = .62+1.25*z; k = R.random()
        if k < .40: 
            w_, d = R.uniform(5, 9)*big, R.uniform(4, 6)*big
            if free(x, y, w_*.56): chip(x, y, w_, d, R.uniform(.9, 1.5)*(1+3.2*z), R.choice((INK, INK, C('#1A2A78'))))
        elif k < .55:
            r = R.uniform(.8, 1.5)*big
            if free(x, y, r*1.2): cap_(x, y, r, R.uniform(1.6, 3.0)*(1+3.0*z), R.choice((WHITE, WHITE, SIG, CUR, ULT, C('#C9D8FF'))))
        elif k < .64:
            w_ = R.uniform(4, 7)*big
            if free(x, y, w_*.58): sink(x, y, w_, w_*.6, R.uniform(1.8, 2.8)*(1+3.6*z))
        elif k < .88:
            w_ = R.uniform(5, 9)*big
            if free(x, y, w_*.52): comb(x, y, w_, R.uniform(1.0, 1.6)*(1+2*z))
        elif y > 70:
            w_ = R.uniform(11, 17)
            if free(x, y, w_*.5): slab(x, y, w_, R.uniform(4, 5.5)*(1+1.5*z), R.choice((SIG, C('#2C4BFF'), C('#4A6AFF'))))
    B.done('parts', [M('part', .32, .35), M('led', .3, glow=1.1*g)])
else:
    """where models run: halls of machines, out in the open"""
    floor(lerp(WHITE, ICE, .6), .14, .6); P = Bag()
    for i in range(-50, 51): P.box(i*3.0, 20, 0, .05, 110, .012, C('#A9BDF5'), b=.002)
    for j in range(-4, 26): P.box(0, -34+j*3.0, 0, 320, .05, .012, C('#A9BDF5'), b=.002)
    for dy, c_ in ((-2.6, SIG), (-2.25, CUR), (2.4, SIG)): P.box(0, dy, .012, 400, .16, .05, c_, b=.01, mi=1 if c_ == CUR else 0)
    P.done('tiles', [M('tile', .3), M('run', .3, glow=.8*g)]); B = Bag()
    def rack(x, y, w_, d, h, col):
        B.box(x, y, 0, w_, d, h, col, lerp(col, WHITE, .3), b=.12); fy = y-d/2; dark = lerp(col, INK, .82) if col != INK else C('#080D2C'); B.box(x, fy-.01, .35, w_*.86, .05, h-.7, dark, b=.01); n = max(4, int((h-.9)/.62)); u = (h-1.0)/n
        for k in range(n):
            z = .5+k*u; kind = R.random(); B.box(x, fy-.07, z, w_*.78, .08, u*.72, lerp(dark, SIG, .32) if kind < .7 else lerp(dark, WHITE, .75), b=.015)
            for q in range(3): 
                if R.random() < .75: B.box(x-w_*.32+q*w_*.07, fy-.125, z+u*.24, w_*.035, .04, u*.24, R.choice((CUR, CUR, WHITE, ULT)), b=.004, mi=1)
            if kind > .5: B.box(x+w_*.14, fy-.125, z+u*.28, w_*.30, .03, u*.14, CUR if kind > .8 else lerp(SIG, WHITE, .3), b=.004, mi=1 if kind > .8 else 0)
    y = 17.0; j = 0; tone = WHITE
    while y < 300:
        z = sm(10, 160, y); w_ = 1.7*(1+1.7*z); half = (y+41)*.36+14; x = -half+R.uniform(0, 4); run = R.randint(3, 7); base = 2.4*(1+4.2*z)
        while x < half:
            if run <= 0: x += w_*R.uniform(1.2, 2.6); run = R.randint(3, 8); base = R.uniform(1.9, 3.1)*(1+4.0*z)*(1.6 if R.random() < .16 else 1); tone = R.choice((WHITE, WHITE, ICE, SIG, INK))
            else: pass
            rack(x, y, w_*.97, w_*1.1, base, tone); x += w_; run -= 1
        y += w_*3.6; j += 1
    for i in range(6): x, y = R.uniform(-90, 90), R.uniform(60, 180); B.cyl(x, y, 0, 5, R.uniform(12, 17), WHITE, ICE, b=.8, n=48); B.cyl(x, y, 3, 5.06, .8, SIG, n=48)
    B.done('racks', [M('rack', .3, .4), M('led', .3, glow=1.2*g)])
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); s.camera = co; co.location = (0, -41, 6.5); co.rotation_euler = (math.pi/2, 0, 0); c.sensor_width = 36; c.lens = 36*41/24.5; c.shift_y = -65/1440; c.clip_end = 3000
s.render.resolution_x = 1440; s.render.resolution_y = 810; s.render.resolution_percentage = pct; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = f'/home/claude/land/{which}-{tm}{"" if pct >= 100 else "-d"}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('##', which, tm, round(time.time()-t0, 1), 's', flush=True)
