
# ---- the companion: the logo's bars as a face, its dot as a floating light ----
BARS = {'calm': (24, 56, 36, 0), 'happy': (44, 30, 44, 8), 'wow': (54, 58, 54, 0), 'ask': (16, 30, 46, 14), 'sleep': (7, 7, 7, 0), 'talk': (48, 26, 54, -6), 'new': (10, 26, 12, 0)}
def companion(at, turn=0, s=1, mood='calm', pitch=0, arms=(-20, -20), roll=0, legs=True):
    M = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(rad(pitch), 4, 'X') @ Matrix.Rotation(rad(roll), 4, 'Y') @ Matrix.Scale(s, 4); out = []
    def part(nm, fn, sm=True, em=2.6): p = Set(); fn(p); o = p.done(nm, em, sm); o.matrix_world = M; out.append(o); return o
    def body(p):
        n = 72; prof = []
        for k in range(25): t = -math.pi/2+math.pi*k/24; q = 2.35; cs, sn = math.cos(t), math.sin(t); prof.append((.131*max(cs, 0)**(2/q), .161+.133*math.copysign(abs(sn)**(2/q), sn)))
        V_ = [(r*math.cos(2*math.pi*i/n), r*.86*math.sin(2*math.pi*i/n), z) for r, z in prof for i in range(n)]; F = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(prof)-1) for i in range(n)]; p.add(V_, F, WHITE)
    part('co_body', body)
    def visor(p):
        n, m = 28, 14; P = []; F = []
        for j in range(m+1):
            for i in range(n+1):
                u = (i/n-.5)*2; v = (j/m-.5)*2; q = (abs(u)**3.2+abs(v)**3.2)**(1/3.2); mx = max(abs(u), abs(v)) or 1; k = mx/q if q else 1; u, v = u*k, v*k; a = u*.94; zz = .172+v*.064; r = .1332-.9*max(0, zz-.215)**1.3*1.5; P.append((r*math.sin(a), r*.86*math.cos(a)+.0015, zz))
        for j in range(m): F += [(j*(n+1)+i+1, j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1) for i in range(n)]
        p.add(P, F, INK)
    part('co_visor', visor)
    def bars(p):
        hs = BARS[mood]; u = .00128
        for i in range(4):
            a = (i-1.5)*.245; H = (hs[i] if i < 3 else 11)*u; z = .172+(0 if i < 3 else hs[3]*u); r = .1335; c = V((-r*math.sin(a), r*.86*math.cos(a)+.002, z)); ang = a; p.box(c, (.0165, .006, H), WHITE if i < 3 else CUR, ang, mi=1)
    part('co_bars', bars, sm=False)
    def limbs(p):
        for sd, an in ((-1, arms[0]), (1, arms[1])):
            b = V((sd*.122, .0, .135)); d = V((sd*math.cos(rad(an)), .25, math.sin(rad(an)))).normalized(); p.tube([b-d*.01, b+d*.03, b+d*.062, b+d*.074], [.021, .024, .022, .010], SIG, 16)
            if legs: p.tube([(sd*.052, .01, .045), (sd*.052, .012, .012), (sd*.052, .018, 0)], [.026, .030, .027], SIG, 16)
        p.tube([(-.124, 0, .17), (-.140, 0, .17), (-.146, 0, .17)], [.036, .036, .026], SIG, 30); p.tube([(.124, 0, .17), (.140, 0, .17), (.146, 0, .17)], [.036, .036, .026], SIG, 30); p.tube([(.137*math.cos(t), 0, .17+.137*math.sin(t)) for t in (math.pi*k/24 for k in range(25))], .0085, SIG, 12)
    part('co_limbs', limbs); return out
# ---- Chattogram: mid-rise blocks, grilles, roof tanks, stair heads, wires, port cranes ----
WALLS = [hexc(c) for c in ('#9DB2E6', '#B9C8F2', '#8FA0D6', '#C9D6F8', '#A7B7EC', '#7F93CF', '#D7C9EE', '#9FC4E6')]; DARK = hexc('#27356F'); MID = hexc('#5268B8'); LAMP = hexc('#FFD27A'); LAMP2 = hexc('#9FE8FF')
def block(P, x, y, w, d, fl, rnd, lit=.35, det=2, h=3.1, base=0, face=(0, -1), lamp=.9):
    col = rnd.choice(WALLS); H = fl*h; P.box((x, y, base+H/2), (w, d, H), col); tr = tuple(c*.72 for c in col)
    for k in range(fl+1): P.box((x, y, base+k*h), (w+.35, d+.35, .22), tuple(min(1, c*1.12) for c in col))
    n = max(2, int(w/2.6)); cols = [x-w/2+(i+.5)*w/n for i in range(n)]; bal = rnd.randrange(n); m = max(2, int(d/2.8))
    for sy in ((-1,) if det < 2 else (-1, 1)):
        for k in range(fl):
            z = base+k*h+1.65
            for i, cx in enumerate(cols):
                on = rnd.random() < lit; c = (LAMP if rnd.random() < .72 else LAMP2) if on else DARK
                P.box((cx, y+sy*(d/2+.02), z), (1.25, .12, 1.35), c, mi=1 if on else 0)
                if det > 1: P.box((cx, y+sy*(d/2+.10), z+.76), (1.5, .34, .09), tr); P.box((cx, y+sy*(d/2+.07), z), (.05, .1, 1.35), tr); P.box((cx, y+sy*(d/2+.07), z+.1), (1.25, .1, .05), tr)
                if det > 1 and (i == bal or rnd.random() < .12):
                    P.box((cx, y+sy*(d/2+.62), z-1.45), (2.3, 1.25, .14), tr)
                    for q in range(7): P.box((cx-1.1+q*.366, y+sy*(d/2+1.2), z-.92), (.045, .045, 1.0), DARK)
                    P.box((cx, y+sy*(d/2+1.2), z-.42), (2.3, .07, .07), DARK)
                elif det > 1 and rnd.random() < .16: P.box((cx+.15, y+sy*(d/2+.28), z-1.05), (.85, .42, .55), WHITE)
    for sx in (-1, 1):
        for k in range(fl):
            for j in range(m):
                on = rnd.random() < lit*.8; P.box((x+sx*(w/2+.02), y-d/2+(j+.5)*d/m, base+k*h+1.65), (.12, 1.1, 1.25), LAMP if on else DARK, mi=1 if on else 0)
    top = base+H
    for a, b, c, e in ((x, y-d/2, w, .16), (x, y+d/2, w, .16), (x-w/2, y, .16, d), (x+w/2, y, .16, d)): P.box((a, b, top+.5), (c, e, .9), tuple(min(1, v*1.05) for v in col))
    sx, sy = x+rnd.uniform(-.25, .25)*w, y+rnd.uniform(-.2, .2)*d; P.box((sx, sy, top+1.35), (w*.32, d*.34, 2.7), tr); P.box((sx, sy, top+2.75), (w*.38, d*.4, .2), col)
    for q in range(rnd.choice((1, 2, 2, 3))): tx, ty = x+rnd.uniform(-.38, .38)*w, y+rnd.uniform(-.38, .38)*d; r = rnd.uniform(.55, .85); P.box((tx, ty, top+.9), (r*1.5, r*1.5, .2), tr); [P.box((tx+a*r*.6, ty+b*r*.6, top+.45), (.1, .1, .9), DARK) for a in (-1, 1) for b in (-1, 1)]; P.tube([(tx, ty, top+1.0), (tx, ty, top+1.0+r*1.9), (tx, ty, top+1.0+r*2.25), (tx, ty, top+1.0+r*2.35)], [r, r, r*.5, r*.28], rnd.choice((INK, SIG, hexc('#31407F'))), 16)
    if rnd.random() < .6: ax, ay = x+rnd.uniform(-.3, .3)*w, y; P.tube([(ax, ay, top), (ax, ay, top+rnd.uniform(3, 6))], .05, DARK, 5); P.box((ax, ay, top+2.9), (1.1, .04, .05), DARK); P.box((ax, ay, top+2.5), (.8, .04, .05), DARK)
    if rnd.random() < .5: P.tube([(x-w*.4, y-d*.3, top+1.7), (x, y-d*.3, top+1.5), (x+w*.4, y-d*.3, top+1.7)], .02, DARK, 4); [P.box((x-w*.3+q*w*.13, y-d*.3, top+1.15), (w*.08, .03, .75), rnd.choice((WHITE, CUR, ULT, SIG, hexc('#FFB3C7')))) for q in range(5)]
    return top
def crane(P, x, y, h, turn=0, col=SIG, z0=0):
    c, s_ = math.cos(turn), math.sin(turn); q = lambda a, b, z: (x+a*c-b*s_, y+a*s_+b*c, z+z0)
    for a in (-9, 9):
        for b in (-6, 6): P.tube([q(a, b, 0), q(a*.9, b, h*.62)], .9, col, 6)
        P.tube([q(a, -6, h*.33), q(a, 6, h*.33)], .6, col, 6)
    for b in (-5, 5): P.tube([q(-26, b, h*.62), q(44, b, h*.62)], .9, col, 6); P.tube([q(-4, b, h*.62), q(0, b, h)], .7, col, 6); P.tube([q(0, b, h), q(42, b, h*.63)], .3, col, 5); P.tube([q(0, b, h), q(-24, b, h*.63)], .3, col, 5)
    for a in range(-24, 44, 6): P.tube([q(a, -5, h*.62), q(a+3, 5, h*.62)], .25, col, 4)
    P.box(q(20, 0, h*.58), (4, 4, 3), WHITE, turn)
def city(seed=3, near=26, rows=7, lit=.35, width=190, base=-22, gap=15, name='city', far=True, cen=0, hmin=4, hmax=11, hole=None):
    rnd = random.Random(seed); P = Set()
    for r in range(rows):
        y = near+r*gap*(1+.12*r); x = -width*(.45+.11*r)+cen; lim = width*(.45+.11*r)+cen
        while x < lim:
            w = rnd.uniform(8, 15); fl = rnd.randint(hmin, hmax)+r//2
            if not (hole and hole(x+w/2, y)): block(P, x+w/2, y+rnd.uniform(-3, 3), w, rnd.uniform(8, 12), fl, rnd, lit, 2 if r < 3 else 1, base=base)
            x += w+rnd.uniform(1.0, 5.5)
    o = [P.done(name, 1.3)]
    if far:
        Q = Set(); [crane(Q, -190+cen+k*74, 470, rnd.uniform(66, 80), rad(rnd.choice((-12, 8, 168, 190))), z0=base) for k in range(6)]; o.append(Q.done(name+'_cranes'))
    return o
def wires(a, b, n=6, sag=1.4, r=.02, name='wires', seed=1):
    rnd = random.Random(seed); P = Set()
    for k in range(n):
        d = V((rnd.uniform(-.25, .25), rnd.uniform(-.3, .3), rnd.uniform(-.5, .4))); A, B_ = V(a)+d, V(b)+d*1.2; sg = sag*rnd.uniform(.6, 1.5); P.tube([A.lerp(B_, t/18)-V((0, 0, sg*4*(t/18)*(1-t/18))) for t in range(19)], r*rnd.uniform(.7, 1.3), INK, 5)
    return P.done(name)
# ---- his desk ----
def desk(P, x=0, y=.62, w=1.7, d=.75, z=.72):
    P.box((x, y, z), (w, d, .04), hexc('#C9D7FF'), b=.006)
    for sx in (-1, 1): P.box((x+sx*(w/2-.06), y, z/2), (.05, d*.86, z), MID); P.box((x+sx*(w/2-.06), y, .02), (.07, d, .04), DARK)
    P.box((x-.5, y+.05, z-.13), (.44, d*.7, .2), hexc('#AFC2FA')); P.box((x-.5, y-.24, z-.13), (.12, .02, .02), DARK)
def monitor(P, c, w=.74, h=.43, turn=0, col=CUR, lines=True, back=False, seed=1, stand=True, tilt=0):
    """screen faces -y (towards the person sitting at y = 0) before turning"""
    M = lambda a, b, e: V(c)+Matrix.Rotation(turn, 3, 'Z') @ V((a, b, e)); rnd = random.Random(seed)
    P.box(M(0, 0, 0), (w, .035, h), INK, turn, b=0); P.box(M(0, -.019, .0), (w-.03, .004, h-.03), hexc('#0E1C6B'), turn, mi=1)
    if lines:
        for k in range(11):
            x = -w/2+.05+rnd.choice((0, .03, .03, .06)); ln = rnd.uniform(.08, w*.42); P.box(M(x+ln/2, -.0225, h/2-.055-k*(h-.1)/11), (ln, .002, .011), rnd.choice((CUR, WHITE, hexc('#8FA6FF'), hexc('#B79BFF'))), turn, mi=1)
        for k in range(15): hh = .02+.15*abs(math.sin(k*.7+seed))*rnd.uniform(.5, 1); P.box(M(w*.10+k*.018, -.0225, -.01), (.0095, .002, hh), CUR, turn, mi=1)
    if stand: P.box(M(0, .05, -h/2-.06), (.05, .03, .2), MID, turn); P.box(M(0, .04, -h/2-.15), (.26, .18, .012), MID, turn)
def keyboard(P, c, w=.42, turn=0):
    P.box(c, (w, .135, .018), WHITE, turn); R3 = Matrix.Rotation(turn, 3, 'Z')
    for r in range(4):
        for k in range(13): q = V(c)+R3 @ V((-w/2+.026+k*(w-.05)/12, -.047+r*.031, .014)); P.box(q, (.024, .023, .012), (SIG if (r, k) in ((3, 0), (0, 12)) else hexc('#DCE5FF')), turn)
def chair(P, at, turn=0):
    M = lambda a, b, e: V(at)+Matrix.Rotation(turn, 3, 'Z') @ V((a, b, e)); P.box(M(0, .02, .43), (.48, .48, .08), MID, turn, b=.02); P.box(M(0, -.26, .80), (.44, .06, .58), MID, turn, b=.02); P.box(M(0, -.25, .47), (.08, .04, .2), DARK, turn); P.tube([M(0, 0, .1), M(0, 0, .42)], .028, DARK, 12)
    for k in range(5): a = 2*math.pi*k/5; P.tube([M(0, 0, .09), M(.28*math.cos(a), .28*math.sin(a), .05)], .018, DARK, 8); P.tube([M(.28*math.cos(a)-.015, .28*math.sin(a), .03), M(.28*math.cos(a)+.015, .28*math.sin(a), .03)], .028, INK, 10)
    for sx in (-1, 1): P.box(M(sx*.27, .0, .66), (.06, .28, .03), DARK, turn); P.box(M(sx*.27, -.02, .55), (.03, .04, .2), DARK, turn)
def mug(P, c, col=ULT): P.tube([c, V(c)+V((0, 0, .004)), V(c)+V((0, 0, .095))], [.034, .038, .04], col, 22); P.tube([V(c)+V((.04*math.cos(.0)+.028*math.sin(a)*1.0, 0, .05+.028*math.cos(a))) for a in (math.pi*k/8 for k in range(9))], .006, col, 8)
def plant(P, c, s=1, seed=2, pot=WHITE):
    rnd = random.Random(seed); c = V(c); P.tube([c, c+V((0, 0, .10*s))], [.05*s, .066*s], pot, 20)
    for k in range(13):
        a = rnd.uniform(0, 6.28); L = rnd.uniform(.16, .30)*s; up = rnd.uniform(.5, 1.3); d = V((math.cos(a), math.sin(a), up)).normalized(); w = d.cross(V((0, 0, 1))).normalized(); b = c+V((0, 0, .10*s)); pts = [b+d*L*t-V((0, 0, .22*L*t*t*2)) for t in (0, .35, .7, 1)]; ww = [.006, .028*s, .022*s, .001]; P.add([p+w*q*e for p, q in zip(pts, ww) for e in (-1, 1)], [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], rnd.choice((hexc('#1FA7C9'), hexc('#2C7BE0'), hexc('#36C6C6'))))
def books(P, c, n=6, seed=1, ax='x'):
    rnd = random.Random(seed); x = 0
    for k in range(n): t = rnd.uniform(.02, .042); h = rnd.uniform(.17, .25); q = V(c)+(V((x+t/2, 0, h/2)) if ax == 'x' else V((0, x+t/2, h/2))); P.box(q, (t, .16, h) if ax == 'x' else (.16, t, h), rnd.choice((SIG, CUR, ULT, WHITE, INK, hexc('#8FA6FF')))); x += t+.002

def room(P, x0=-3.4, x1=5.0, yb=1.35, yf=-3.2, H=2.7, win=(-1.25, 1.75, .92, 2.35)):
    wl, fl = hexc('#8FA4EA'), hexc('#5B70C9'); a, b, c, d = win
    P.box(((x0+x1)/2, (yb+yf)/2, -.05), (x1-x0, yb-yf, .1), fl)
    for k in range(1, 9): P.box(((x0+x1)/2, yf+(yb-yf)*k/9, .002), (x1-x0, .008, .004), hexc('#4456A8'))
    P.box(((x0+a)/2, yb+.08, H/2), (a-x0, .16, H), wl); P.box(((b+x1)/2, yb+.08, H/2), (x1-b, .16, H), wl); P.box(((a+b)/2, yb+.08, c/2), (b-a, .16, c), wl); P.box(((a+b)/2, yb+.08, (d+H)/2), (b-a, .16, H-d), wl)
    fr = WHITE
    for x in (a, (2*a+b)/3, (a+2*b)/3, b): P.box((x, yb-.01, (c+d)/2), (.055, .07, d-c), fr)
    for z in (c, d): P.box(((a+b)/2, yb-.01, z), (b-a+.05, .09, .055), fr)
    P.box(((a+b)/2, yb-.06, c-.05), (b-a+.16, .2, .035), fr)
    for k in range(1, 19): P.box((a+(b-a)*k/19, yb+.15, (c+d)/2), (.012, .012, d-c), DARK)
    for z in (c+(d-c)*.33, c+(d-c)*.66): P.box(((a+b)/2, yb+.15, z), (b-a, .016, .016), DARK)
def shelf(P, x, y, z, w=.9, n=8, seed=3, turn=0): P.box((x, y, z), (w, .22, .03), WHITE); books(P, (x-w/2+.05, y, z+.015), n, seed)
def text3(s_, at, size, col, turn=0, font='baloo-da-2-bengali-800-normal.ttf', tilt=90, depth=.004, emit=0, roll=0):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s_; c.font = bpy.data.fonts.load('/home/claude/manga/fonts/'+font); c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = depth; o = bpy.data.objects.new('t', c); S.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q = bpy.data.objects.new('txt', me); S.collection.objects.link(q); q.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(rad(roll), 4, 'Y') @ Matrix.Rotation(rad(tilt), 4, 'X'); me.materials.clear(); me.materials.append(shade(bpy.data.materials.new('t'), col=col, emit=emit)); islands(q); return q
