import sys
for f in ('mg.py', 'sets.py'): exec(open('/home/claude/manga/'+f).read())
def relaxed(h, k=1):
    h.hang('L', 9 if k == 1 else 16); h.hang('R', 9 if k == 1 else 16)
HOOD = (.13, .22, 1.0)
T = {}                                                          # what a movement drawing changes in its scene
_co, _n = companion, [0]
def companion(at, turn=0, s=1, mood='calm', pitch=0, arms=(-20, -20), roll=0, legs=True):
    k = dict(mood=mood, pitch=pitch, arms=arms, roll=roll); i = _n[0]; _n[0] += 1
    if 'co' in T: k.update(T['co'](i, k))
    return _co(at, turn, s, legs=legs, **k)
def typing(h, ky=.40, kz=.755, lean=6):
    h.rot('C_Spine', (1, 0, 0), -lean); h.sit()
    for s_, sx in (('L', -1), ('R', 1)): o = T.get('type', {}).get(s_, (0, 0, 0)); h.reach(s_, (sx*.13+o[0], ky-.02+o[1], kz+.050+o[2]), (sx*.45, -.1, .45), (-sx*.18, 1, -.10), (0, 0, -1)); h.pose(s_, 'type')
def rooftop(P, w=9, d0=-6, d1=.35, lip=.42):
    P.box((0, (d0+d1)/2, -.1), (w, d1-d0, .2), hexc('#8EA2E6')); P.box((0, d1, lip/2), (w, .22, lip), hexc('#C4D2FB')); P.box((0, d1, lip+.03), (w+.1, .32, .06), WHITE)
    for k in range(1, 7): P.box((0, d0+(d1-d0)*k/7, .003), (w, .012, .006), hexc('#6579C9'))
    for k in range(-4, 5): P.box((k*1.05, (d0+d1)/2, .003), (.012, d1-d0, .006), hexc('#6579C9'))
def sc_cover():
    h = Hero(hood=HOOD, turn=rad(180)); relaxed(h); h.rot('C_Hips', (0, 0, 1), 12); h.rot('C_Head', (0, 0, 1), -16); h.rot('C_Head', (1, 0, 0), 4); h.rot('L_UpperLeg', (0, 1, 0), 7); h.rot('R_UpperLeg', (0, 1, 0), -7); h.expr(b_joy=.4, m_fun=.8); hd = h.head('C_Head'); h.reach('L', hd+V((.186, -.060, -.045)), hd+V((.55, -.30, -.6)), (-.10, .20, 1), (-1, .05, .1)); h.pose('L', 'ear'); h.reach('R', V((-.125, -.110, .985)), V((-.62, .25, 1.02)), (.75, .42, -.35), (.3, 1, 0)); h.pose('R', 'rest')
    hero = list(h.mesh.values())+[h.ph]; co = companion((-.50, -.30, 1.36), rad(192), 1.0, 'happy', roll=-8, arms=(50, -10), legs=True)
    P = Set(); rooftop(P, 9, -6, 1.2, .5); roof = P.done('roof'); bg = city(seed=8, near=24, lit=.5, rows=6, base=-26, cen=4); wr = [wires((-7, 2.5, 3.4), (8, 6, 2.6), 6, .8, .010, seed=4)]
    cam((-.10, -2.35, .92), (-.44, 0, 1.24), 40, roll=-3); return dict(lights={'key': [sun('k', (.42, -1, .55))], 'rim': [sun('r', (-1, .55, .35))]}, groups={'bg': bg, 'mid': [roof]+wr, 'hero': hero, 'fg': co})
def sc_room(day=False):
    P = Set(); room(P); shelf(P, -1.85, 1.22, 1.35, .9, 9, 3); shelf(P, -1.85, 1.22, 1.75, .9, 7, 8); plant(P, (-1.55, 1.2, 1.765), .7, 4); plant(P, (1.55, 1.22, .905), .8, 2)
    P.box((-1.95, 1.2, 2.25), (.5, .02, .34), SIG); P.box((-1.95, 1.187, 2.25), (.3, .005, .06), CUR, mi=1)
    rm = P.done('room'); D = Set(); desk(D, .1, .66, 1.9); monitor(D, (-.12, .80, 1.10), .86, .50, 0, seed=4); monitor(D, (.66, .72, 1.06), .46, .30, rad(-24), seed=9); keyboard(D, (0, .47, .75)); mug(D, (.42, .5, .742)); books(D, (-.78, .78, .742), 5, 5); plant(D, (.92, .86, .742), .6, 7); D.box((-.48, .5, .745), (.2, .28, .006), WHITE, .2); D.tube([(-.42, .42, .752), (-.52, .56, .752)], .005, SIG, 8); D.tube([(-.78, .55, .742), (-.78, .55, .765)], .07, INK, 20); D.tube([(-.78, .55, .76), (-.82, .6, 1.1), (-.66, .58, 1.28)], .011, INK, 8); D.tube([(-.66, .58, 1.30), (-.60, .56, 1.20)], [.03, .085], SIG, 20)
    C = Set(); chair(C, (1.02 if day else 0, -.42 if day else -.06, 0), rad(146) if day else 0); ch = C.done('chair'); dk = D.done('desk')
    if day: hero = [ch]; co = companion((.10, .42, .745), rad(152), 1.15, 'happy', arms=(-25, 62))
    else: h = Hero(hood=HOOD, at=(0, -.02, -.335)); typing(h); h.rot('C_Head', (1, 0, 0), -5+T.get('nod', 0)); hero = list(h.mesh.values())+[h.ph, ch]; co = companion((.34, .60, .745), rad(150), .86, 'new', arms=(-35, -35))
    bg = city(seed=21, near=60, lit=.12 if day else .5, rows=6, base=-31, cen=34, hmin=4, hmax=10); wr = [wires((-9, 6, 2.2), (14, 10, 3.2), 6, 1.0, .014)]
    cam((-1.55, -2.35, 1.72), (.12, .75, 1.17), 33); return dict(lights={'key': [sun('k', (.55, 1, .75))], 'rim': [sun('r', (-.2, 1, .25))]}, groups={'bg': bg+wr, 'mid': [rm], **({'desk': [dk], 'co': co} if day else {'desk': [dk]+co}), 'hero': hero})
def sc_listen():
    h = Hero(hood=HOOD, turn=rad(180)); relaxed(h); h.rot('C_Head', (0, 0, 1), 24); h.rot('C_Head', (1, 0, 0), 3); h.rot('C_Head', (0, 1, 0), 6); h.expr(b_surprised=.7, e_surprised=.45, m_o=.35); h.look(6, 2); hd = h.head('C_Head'); h.reach('R', hd+V((-.186, -.060, -.045)), hd+V((-.5, -.30, -.55)), (.10, .20, 1), (1, .05, .1)); h.pose('R', 'ear')
    hero = list(h.mesh.values())+[h.ph]; co = companion((.41, -.16, 1.40), rad(163), .82, 'talk', arms=(70, 20), roll=6); bg = city(seed=31, near=30, lit=.55, rows=5, base=-26); cam((.16, -1.05, 1.50), (.12, 0, 1.545), 40, roll=2); return dict(lights={'key': [sun('k', (.5, -1, .05))], 'rim': [sun('r', (-1, .5, .5))]}, groups={'bg': bg, 'hero': hero, 'fg': co})
def sc_inside():
    h = Hero(hood=HOOD); relaxed(h, .8); h.rot('C_Head', (1, 0, 0), 12); h.rot('L_UpperLeg', (0, 1, 0), 6); h.rot('R_UpperLeg', (0, 1, 0), -6); hero = list(h.mesh.values())+[h.ph]; co = companion((.66, .15, .30), rad(150), 1.25, 'wow', arms=(65, 65))
    B, F = Set(), Set(); w = .5
    def ht(x, y): r = math.hypot(x, y); base = math.exp(-((y-34)/16)**2)*13*(.55+.45*math.sin(x*.16+1.2))+math.exp(-((y-16)/7)**2)*4.2*(.5+.5*math.sin(x*.31+2.5)); rip = .9*math.sin(r*.95)*math.exp(-r*.05)+.45*math.sin(x*.7+y*.35); return (base+rip)*min(1, max(0, (r-2.0)/5))
    def colr(hh, y): t = max(0, min(1, hh/10)); a, b, c = hexc('#1F3FFF'), hexc('#00C8F0'), hexc('#B79BFF'); return tuple((a[i]*(1-2*t)+b[i]*2*t) if t < .5 else (b[i]*(2-2*t)+c[i]*(2*t-1)) for i in range(3))
    for j in range(-3, 62):
        y = j*w*1.5 if j < 22 else 16.5+(j-22)*.95; s_ = w*1.5 if j < 22 else .95; n = int((9+abs(y)*1.05)/s_)
        for i in range(-n, n+1):
            x = (i+(j % 2)*.5)*s_; hh = ht(x, y); z = hh; top = (random.Random(i*977+j).random() < .10 and hh > .6); (B if y > 7 else F).box((x, y, z-4), (s_*.86, s_*.86, 8), colr(hh, y), mi=1 if top else 0)
    F.box((0, 4, -2.2), (60, 30, .1), hexc('#1226B8')); B.box((0, 30, -2.2), (160, 46, .1), hexc('#1226B8'))
    cam((-1.1, -5.2, 2.0), (.25, 3, 1.75), 30); return dict(lights={'key': [sun('k', (-.8, .35, .8))], 'rim': [sun('r', (1, .8, .35))]}, groups={'bg': [B.done('b', .8)], 'mid': [F.done('f', .8)], 'hero': hero, 'fg': co})
def sc_teach():
    P = Set(); room(P, yb=1.9, win=(-1.5, 1.5, .9, 2.4)); P.tube([(0, -.05, .0), (0, -.05, .012)], 1.35, hexc('#C9D6FF'), 64); P.tube([(0, -.05, .0), (0, -.05, .015)], 1.18, hexc('#E4ECFF'), 64)
    for k, (x, y, r) in enumerate(((-.9, .55, .3), (.15, .7, -.2), (.95, .35, .5), (-.2, -.75, .1))): P.box((x, y, .02), (.24, .32, .008), WHITE, r)
    books(P, (-1.5, .9, .0), 7, 4); plant(P, (1.7, 1.0, 0), 1.9, 6); P.box((1.25, 1.1, .2), (.5, .4, .4), hexc('#AFC2FA')); fl = P.done('floor')
    h = Hero(hood=HOOD, at=(-.62, 0, -.83), turn=rad(-90)); relaxed(h)
    for s_, q in (('L', 1), ('R', -1)): h.rot(s_+'_UpperLeg', (1, 0, 0), 78); h.rot(s_+'_UpperLeg', (0, 0, 1), q*42); h.rot(s_+'_LowerLeg', (1, 0, 0), -118 if s_ == 'L' else -112); h.rot(s_+'_LowerLeg', (0, 0, 1), -q*32)
    h.rot('C_Spine', (1, 0, 0), -6); h.rot('C_Head', (1, 0, 0), 8); h.rot('C_Head', (0, 0, 1), -26); h.expr(e_joy=0, b_joy=.8, m_joy=.35, m_fun=.4); h.look(0, -6); s0 = h.head('C_Chest'); h.reach('R', (-.04, -.16, .40), (-.5, -.5, .0), (1, .05, .02), (0, -.35, 1), bend=14); h.pose('R', 'give'); h.reach('L', (-.26, .26, .17), (-.5, .7, .4), (.9, -.1, -.1), (0, 0, -1)); h.pose('L', 'flat')
    co = companion((.60, -.02, .012), rad(90), 1.35, 'ask', arms=(55, 35)); cards = []
    for c, (x, y, z), r, col in (('ক', (.06, -.20, .84), 6, SIG), ('অ', (.30, .05, 1.06), -9, ULT), ('খ', (-.12, .18, 1.17), 12, SIG), ('ম', (.62, .10, .93), 10, hexc('#008FC4')), ('ব', (.42, .25, 1.36), -14, ULT)):
        K = Set(); K.box((0, 0, 0), (.20, .012, .25), WHITE, b=0); o = K.done('card'); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(-4), 4, 'Z') @ Matrix.Rotation(rad(r), 4, 'Y'); cards += [o, text3(c, (x, y-.010, z-.005), .17, col, rad(-4), roll=r)]
    cam((.10, -2.55, .78), (.05, 0, .66), 40); return dict(lights={'key': [sun('k', (.9, -.75, 1))], 'rim': [sun('r', (-.5, 1, .6))]}, groups={'bg': city(seed=40, near=60, lit=.5, rows=5, base=-31, hmin=4, hmax=10), 'mid': [fl], 'hero': list(h.mesh.values())+[h.ph], 'co': co, 'fg': cards})
def sc_ship():
    h = Hero(hood=HOOD, turn=rad(180)); relaxed(h); h.expr(b_angry=.25, m_fun=.9); h.rot('C_Head', (1, 0, 0), 3); hx = h.head('C_Chest'); h.reach('L', V((.43, -.20, 1.13)), V((.5, .5, .6)), (1, -.35, .12), (0, -1, .15)); h.reach('R', V((-.43, -.20, 1.13)), V((-.5, .5, .6)), (-1, -.35, .12), (0, -1, .15)); h.pose('L', 'fist'); h.pose('R', 'fist')
    hero = list(h.mesh.values())+[h.ph]; G = []; cos = []
    def frame(c, w, hh, turn, kind, mood, seed):
        P = Set(); R3 = Matrix.Rotation(turn, 3, 'Z'); q = lambda a, b, e: V(c)+R3 @ V((a, b, e)); t = .035 if kind != 'browser' else .02
        P.box(q(0, .05, 0), (w, .01, hh), hexc('#1A33D6'), turn, mi=1)
        for a, b, x, z in ((w+t, t, 0, hh/2), (w+t, t, 0, -hh/2), (t, hh+t, w/2, 0), (t, hh+t, -w/2, 0)): P.box(q(x, 0, z), (a, .07, b), INK if kind != 'browser' else WHITE, turn)
        if kind == 'laptop': P.box(q(0, -.16, -hh/2-.035), (w*1.12, .42, .025), hexc('#AFC2FA'), turn); keyboard(P, q(0, -.16, -hh/2-.018), w*.8, turn)
        if kind == 'desktop': P.box(q(0, .08, -hh/2-.12), (.07, .04, .22), MID, turn); P.box(q(0, .05, -hh/2-.23), (.34, .2, .015), MID, turn)
        if kind == 'browser':
            P.box(q(0, -.002, hh/2+.045), (w+t, .07, .09), WHITE, turn); [P.box(q(-w/2+.05+k*.05, -.04, hh/2+.045), (.022, .006, .022), (SIG, CUR, ULT)[k], turn) for k in range(3)]; P.box(q(.09, -.04, hh/2+.045), (w*.5, .006, .03), hexc('#C9D6FF'), turn)
        if kind == 'phone': P.box(q(0, -.037, hh/2-.03), (.07, .006, .014), DARK, turn)
        G.append(P.done(kind)); k = min(1.2, hh/.36); cos.extend(companion(q(.0, -.10, -hh/2+.01), turn+math.pi, k*.9, mood, arms=(60, -20) if seed % 2 else (-20, 60)))
    frame((-1.12, .10, 1.50), .62, .44, rad(14), 'browser', 'happy', 1); frame((-.86, -.55, .88), .26, .46, rad(16), 'phone', 'talk', 2); frame((1.10, .05, 1.58), .70, .44, rad(-12), 'desktop', 'calm', 3); frame((.92, -.55, .90), .56, .36, rad(-16), 'laptop', 'wow', 4)
    L = Set(); [L.tube([V(a).lerp(V(b), t/14)-V((0, 0, .9*(t/14)*(1-t/14))) for t in range(15)], .009, CUR, 8, 1) for a, b in (((-.478, -.235, 1.15), (-.86, .1, 1.34)), ((-.478, -.235, 1.13), (-.75, -.5, .84)), ((.478, -.235, 1.15), (.78, .05, 1.42)), ((.478, -.235, 1.13), (.70, -.5, .84)))]
    cam((0, -2.55, 1.30), (0, 0, 1.20), 36); return dict(lights={'key': [sun('k', (.3, -1, .45))], 'rim': [sun('r', (-1, .6, .4))]}, groups={'mid': [L.done('cables', 1.6)], 'hero': hero, 'dev': G, 'fg': cos})
def sc_tech():
    h = Hero(hood=HOOD, turn=rad(180)); a = T.get('arm', 1); h.rot('C_Spine', (1, 0, 0), -14*a+3*(1-a)); h.rot('C_Chest', (0, 0, 1), 20*a-12*(1-a)); h.rot('C_Head', (0, 0, 1), -20*a+10*(1-a)); h.rot('C_Head', (1, 0, 0), 8); h.expr(b_angry=.7, e_angry=.3, m_a=.5); sh = h.head('L_UpperArm'); h.reach('R', V((-.155, -.20, 1.16)).lerp(V((-.20, -.60, 1.37)), a), V((-.7, -.1, 1.0)), V((.35, -.35, .8)).lerp(V((.06, .02, 1)), min(1, a)), (.1, 0, -1), bend=40+36*min(1, a)); h.pose('R', 'open' if a > .55 else 'rest'); h.reach('L', V((.40, .14, 1.02)), V((.7, .45, 1.2)), (.1, -.75, -.6), (-1, -.1, 0)); h.pose('L', 'grip')
    for s_, q in (('L', 1), ('R', -1)): h.rot(s_+'_UpperLeg', (0, 1, 0), q*22)
    h.rot('R_UpperLeg', (1, 0, 0), 24); h.rot('L_UpperLeg', (1, 0, 0), -14); hero = list(h.mesh.values())+[h.ph]; co = companion((.56, -.10, 1.36), rad(168), 1.1, 'wow', pitch=-10, arms=(70, 50), roll=10); cam((-.10, -1.28, 1.14), (.12, 0, 1.345), 23, roll=8); return dict(lights={'key': [sun('k', (.35, -1, .7))], 'rim': [sun('r', (-1, .5, .3))]}, groups={'hero': hero, 'fg': co})
def sc_approve():
    P = Set(); P.box((0, -.28, -.02), (3.4, 1.5, .04), hexc('#9FB2F5'))
    P.box((-.05, .0, .004), (.34, .46, .006), WHITE, rad(-8)); R3 = Matrix.Rotation(rad(-8), 3, 'Z')
    for k in range(9): P.box(V((-.05, 0, .008))+R3 @ V((-.02-(.02 if k % 3 == 2 else 0), .17-k*.03, 0)), (.24-(.06 if k % 3 == 2 else 0), .008, .002), hexc('#7F93CF'), rad(-8))
    P.box((-.06, .03, .001), (.36, .47, .004), hexc('#DCE5FF'), rad(-14)); P.box((.42, .1, .015), (.13, .09, .03), INK, rad(12)); P.box((.42, .1, .031), (.11, .07, .004), SIG, rad(12)); mug(P, (-.52, .32, 0), SIG); plant(P, (.80, .30, 0), .9, 5); books(P, (-1.0, .30, 0), 7, 6); base = P.done('desk')
    h = Hero(hood=HOOD, at=(.10, .66, -.80), turn=rad(180)); h.rot('C_Hips', (1, 0, 0), -16); h.rot('C_Spine', (1, 0, 0), -14); relaxed(h); h.expr(m_fun=.5); h.rot('C_Head', (1, 0, 0), 8); h.rot('C_Head', (0, 0, 1), 8); h.look(0, -9); u = T.get('stamp', 0); wp = V((.055+.03*max(u, 0), .045+.10*max(u, 0), .235+.17*u)); h.rot('C_Spine', (1, 0, 0), 5*u); h.rot('C_Head', (1, 0, 0), -4*u); h.reach('L', wp, V((.75, .40, .45)), (-.30, -.55, -.60), (-.45, -.10, -.9)); h.pose('L', 'grip'); h.reach('R', V((-.20, .35, .028)), V((-.7, .6, .35)), (.25, -.95, -.02), (0, 0, -1)); h.pose('R', 'flat')
    f = (h.head('L_Middle1')+h.head('L_Middle2')+h.head('L_Middle3')*1.4+h.head('L_Ring3')*.6+h.head('L_Thumb3')*.6)/4.6; St = Set(); c = V((f.x, f.y, 0)); z0 = f.z; St.tube([c+V((0, 0, z0+.035)), c+V((0, 0, z0+.02)), c+V((0, 0, z0-.005)), c+V((0, 0, z0-.05)), c+V((0, 0, z0-.065))], [.012, .024, .019, .015, .034], ULT, 24); St.tube([c+V((0, 0, z0-.065)), c+V((0, 0, z0-.095))], [.050, .050], INK, 30); St.tube([c+V((0, 0, z0-.095)), c+V((0, 0, z0-.101))], [.046, .046], CUR, 30); st = St.done('stamp', smooth=False)
    co = companion((-.34, .0, 0), rad(238), .62, 'ask', pitch=10, arms=(-10, 20)); cam((-.22, -1.10, .42), (.03, .25, .345), 31); return dict(lights={'key': [sun('k', (-.45, -1, .35))], 'rim': [sun('r', (.8, .8, .5))]}, groups={'bg': [base], 'hero': list(h.mesh.values())+[h.ph, st], 'co': co})
def sc_dawn():
    P = Set(); rooftop(P, 12, -6, .28, .46); rf = P.done('roof'); h = Hero(hood=HOOD, at=(-.18, .16, -.32)); h.sit(); relaxed(h, .92); h.rot('C_Head', (0, 0, 1), T.get('yaw', -18)); h.rot('C_Head', (1, 0, 0), 6); h.reach('R', (.24, .10, .545), (.5, -.5, .8), (.35, .9, -.05), (0, 0, -1)); h.pose('R', 'flat'); h.reach('L', (-.58, .10, .545), (-.9, -.5, .8), (-.35, .9, -.05), (0, 0, -1)); h.pose('L', 'flat'); hero = list(h.mesh.values())+[h.ph]; co = companion((.50, .22, .50), rad(104), 1.15, 'happy', arms=(70, 40), legs=False)
    bg = city(seed=14, near=34, lit=.42, rows=8, base=-37, cen=10, hmin=4, hmax=9); wr = [wires((-10, 7, 3.4), (12, 9, 2.0), 7, 1.0, .013, seed=7)]; cam((.95, -3.3, 1.62), (.12, 1, 1.02), 34); return dict(lights={'key': [sun('k', (.35, 1, .30))], 'rim': [sun('r', (.55, 1, .12))]}, groups={'bg': bg, 'wires': wr, 'mid': [rf], 'hero': hero, 'fg': co})
SC = dict(cover=sc_cover, night=lambda: sc_room(False), listen=sc_listen, inside=sc_inside, teach=sc_teach, ship=sc_ship, tech=sc_tech, approve=sc_approve, dawn=sc_dawn, morning=lambda: sc_room(True))
# sky colour above, sky colour at the horizon, strength; then sun or moon strength and colour
LT = dict(cover=('#2A48E8', '#9FD4FF', .55, .9, '#FFFFFF'), night=('#1B2A9C', '#4C78E8', .40, .35, '#9DB8FF'), listen=('#2238C8', '#6FA4FF', .45, .8, '#E8F0FF'), inside=('#5A34E8', '#7FD4FF', .55, .7, '#E6DCFF'), teach=('#2A3CB8', '#6C96F4', .45, .8, '#FFF0DC'), ship=('#3C62FF', '#8FD8FF', .55, .9, '#FFFFFF'), tech=('#3C50FF', '#8FE4FF', .55, .9, '#FFFFFF'), approve=('#7FB4FF', '#D8F2FF', .65, .9, '#FFFFFF'), dawn=('#6A48F0', '#FFB48C', .75, .9, '#FFC89A'), morning=('#6FB4FF', '#F2FBFF', .85, 1.3, '#FFF4DC'))
def listen_cel(t, blink=0, talk=0):
    e = lambda a, b: (lambda q: q*q*(3-2*q))(max(0, min(1, (t-a)/(b-a))))
    h = Hero(hood=HOOD, turn=rad(180)); relaxed(h); k = e(.25, .85); lag = e(.40, 1.0)
    h.rot('C_Head', (0, 0, 1), -16+40*k); h.rot('C_Head', (1, 0, 0), -7+10*k); h.rot('C_Head', (0, 1, 0), 6*k); hd = h.head('C_Head')
    for b in h.pb:
        if b.name.startswith('HairJoint') : b.rotation_mode = 'XYZ'; b.rotation_euler = (b.rotation_euler[0], b.rotation_euler[1], b.rotation_euler[2]+rad(7)*(k-lag)); 
    h.up(); h.expr(b_surprised=.7*k, e_surprised=.45*k*(1-blink), m_o=.35*k, e_close=blink, b_joy=.2*(1-k), m_fun=.3*(1-k)); h.look(-10+16*e(.15, .5), -5+7*k)
    u = e(.0, .7); a, b = V((-.30, -.20, -.52)), V((-.186, -.060, -.045)); h.reach('R', hd+a.lerp(b, u)+V((-.06, -.06, 0))*math.sin(math.pi*u), hd+V((-.5, -.30, -.55)), V((.1, -.1, .5)).lerp(V((.10, .20, 1)), u), (1, .05, .1)); h.pose('R', 'ear')
    return list(h.mesh.values())+[h.ph]
if __name__ == '__main__' and sys.argv[1] == 'gi':
    GI = True
    for n in sys.argv[2:] or list(SC):
        start(); IDN[0] = 1; d = SC[n](); a, b, k, sk, sc_ = LT[n]
        for o in d['lights']['rim']: o.hide_render = True
        light(n, d['lights']['key'], (a, b, k), sk, sc_)
elif __name__ == '__main__' and sys.argv[1] == 'gicels':
    GI = True; a, b, k, sk, sc_ = LT['listen']; L = [(i/9, 1 if i in (3,) else .5 if i in (2, 4) else 0) for i in range(10)]+[(1, .6), (1, 1)]
    for i in range(18):
        start(); IDN[0] = 1
        if i < 12: listen_cel(*L[i])
        else: BARS['x'] = ((48, 26, 54, -6), (26, 54, 34, 0), (56, 40, 20, 0), (20, 34, 50, 6), (24, 56, 36, 0), (12, 12, 12, 0))[i-12]; companion((.41, -.16, 1.40), rad(163), .82, 'x', arms=(70, 20) if i-12 < 4 else (20, -10), roll=6)
        P = Set(); P.box((0, 30, 0), (90, .2, 60), hexc('#8EA6EC')); P.box((0, 15, -26), (90, 40, .2), hexc('#7F93CF')); P.done('back'); cam((.16, -1.05, 1.50), (.12, 0, 1.545), 40, roll=2); light('cel%02d' % i if i < 12 else 'sur%02d' % (i-12), [sun('k', (.5, -1, .05))], (a, b, k), sk, sc_, smp=48, pct=50, bounces=4)
elif __name__ == '__main__' and sys.argv[1] == 'cels':
    L = [(i/9, 1 if i in (3,) else .5 if i in (2, 4) else 0) for i in range(10)]+[(1, .6), (1, 1)]
    for i, (t, bl) in enumerate(L):
        start(); IDN[0] = 1; o = listen_cel(t, bl); cam((.16, -1.05, 1.50), (.12, 0, 1.545), 40, roll=2); shoot('cel%02d' % i, {'key': [sun('k', (.5, -1, .05))], 'rim': [sun('r', (-1, .5, .5))]}, (1760, 990), 2, {'hero': o}, 6)
elif __name__ == '__main__' and sys.argv[1] == 'sur':
    for i, b in enumerate(((48, 26, 54, -6), (26, 54, 34, 0), (56, 40, 20, 0), (20, 34, 50, 6), (24, 56, 36, 0), (12, 12, 12, 0))):
        start(); IDN[0] = 1; BARS['x'] = b; o = companion((.41, -.16, 1.40), rad(163), .82, 'x', arms=(70, 20) if i < 4 else (20, -10), roll=6); cam((.16, -1.05, 1.50), (.12, 0, 1.545), 40, roll=2); shoot('sur%02d' % i, {'key': [sun('k', (.5, -1, .05))], 'rim': [sun('r', (-1, .5, .5))]}, (1760, 990), 2, {'fg': o}, 6)
elif __name__ == '__main__':
    q = sys.argv[1]; names = sys.argv[2:] or list(SC)
    for n in names:
        start(); IDN[0] = 1; d = SC[n]()
        if q == 'draft':
            S.render.resolution_x, S.render.resolution_y = 1760, 990; S.render.resolution_percentage = 100
            from bpy_extras.object_utils import world_to_camera_view as w2c
            H_ = globals().get('LASTH'); 
            if 0: print('@@', n, [tuple(round(v, 3) for v in w2c(S, S.camera, (H_.head(s_+'_Middle1')))) for s_ in 'LR'])
            shoot('d_'+n, d['lights'], (1760, 990), 1, None, 4)
        else: shoot(n, d['lights'], (1760, 990), 2, d['groups'], 8)
