"""Skies, weather and the scene recipes: stacks every layer into the manga page and the anime frame."""
import sys, os, json
from comp import *
W, H = 1760, 990
def mixc(stops, t):
    t = np.clip(t, 0, 1); o = np.zeros(t.shape+(3,), np.float32)
    for (a, ca), (b, cb) in zip(stops, stops[1:]): m = (t >= a) & (t <= b); k = ((t-a)/(b-a))[..., None]; k = k*k*(3-2*k); o = np.where(m[..., None], HX(ca)*(1-k)+HX(cb)*k, o)
    return o
def grid(s=2): y, x = np.mgrid[0:H*s, 0:W*s].astype(np.float32)/s; return x, y
def cumulus(seed, specs, light=(-.5, -1)):
    """heaped clouds built from puffs; returns mask, lit face, soft underside"""
    x, y = grid(); r = np.random.RandomState(seed); f = np.full(x.shape, -1e3, np.float32); g = f.copy(); wn = (noise(x.shape, 90, seed)-.5)*22+(noise(x.shape, 34, seed+1)-.5)*10
    for cx, cy, w, h in specs:
        e = (1-np.sqrt(((x-cx)/(w*.50))**2+((y-cy)/(h*.46))**2))*h*.46; e = np.minimum(e, cy+8-y); f = np.maximum(f, e); g = np.maximum(g, e-h*.10)
        for k in range(int(10+w/26)):
            t = r.uniform(-1, 1); px = cx+t*w*.5; top = h*(1-abs(t)**1.7)*r.uniform(.35, 1); rad = r.uniform(.18, .42)*h*(1.15-.6*abs(t)); py = cy-max(0, top-rad); d = rad-np.sqrt((x-px)**2+((y-py)*1.08)**2); d = np.minimum(d, cy+8-y); f = np.maximum(f, d); g = np.maximum(g, rad-np.sqrt((x-px-light[0]*rad*.42)**2+((y-py-light[1]*rad*.42)*1.08)**2)-rad*.16)
    m = np.clip((f+wn*.35)*1.2+.5, 0, 1); lit = np.clip((g+wn*.35)*.5+.5, 0, 1)*m; return m, lit, f
def rings(cx, cy, r0, step, n, wd, fade=1):
    x, y = grid(); d = np.sqrt((x-cx)**2+(y-cy)**2); o = np.zeros_like(d)
    for k in range(n): o = np.maximum(o, np.clip(wd*(1-k/n*.6)-np.abs(d-r0-step*k*(1+.06*k))+.5, 0, 1)*(1-k/n)**fade)
    return o
def burst(cx, cy, n=210, seed=3, inner=330, jitter=150, wmax=7):
    """focus lines: thin wedges that stop short of the subject"""
    x, y = grid(); a = np.arctan2(y-cy, (x-cx)*.72); d = np.sqrt(((x-cx)*.72)**2+(y-cy)**2); r = np.random.RandomState(seed); o = np.zeros_like(d)
    for k in range(n):
        t = -np.pi+2*np.pi*(k+r.uniform(-.45, .45))/n; s = inner+r.uniform(0, jitter); w = r.uniform(.25, 1)*wmax; da = np.abs((a-t+np.pi) % (2*np.pi)-np.pi); o = np.maximum(o, np.clip(w*np.clip((d-s)/420, 0, 1.4)/2-da*d+.5, 0, 1)*(d > s))
    return o
def rain(seed, n=420, L=(40, 130), ang=12, wd=1.5):
    im = np.zeros((H*2, W*2), np.uint8); r = np.random.RandomState(seed); dx = np.tan(np.deg2rad(ang))
    for _ in range(n): x0, y0 = r.randint(-100, W*2+300), r.randint(-200, H*2); l = r.randint(*L)*2; cv2.line(im, (int(x0), int(y0)), (int(x0-dx*l), int(y0+l)), int(r.randint(110, 255)), max(1, int(wd*r.uniform(.6, 1.6))), cv2.LINE_AA)
    return im.astype(np.float32)/255
SKL = {}
def sky(kind, notone=False):
    """returns manga sky and anime sky, both opaque, at double size"""
    x, y = grid(); u, v = x/W, y/H; sh = x.shape; P = HX('#FBFCFF'); man = np.ones(sh+(3,), np.float32)*P; g = 0
    def tone(l, pitch=9): SKL['l'] = l.astype(np.float32); return np.zeros(sh, np.float32) if notone else dots(sh, l.astype(np.float32), pitch)
    def put(img, col, a): return img*(1-a[..., None])+HX(col)*a[..., None]
    def outline(m, w=2.4): e = nbr(m, lambda p, q: np.abs(p-q)) > .2; return stroke(e, w)*(.7+.5*noise(sh, 60, 5))
    if kind in ('night', 'cover'):
        ani = mixc([(0, '#0B1457'), (.42, '#1B2FA6'), (.72, '#3F5BE8'), (1, '#7FC4FF')] if kind == 'night' else [(0, '#101A78'), (.36, '#2340DE'), (.66, '#3E8BFF'), (.86, '#7BD8FF'), (1, '#C9F2FF')], v+.05*(noise(sh, 300, 2)-.5)); sp = [(330, 560, 620, 190), (1180, 640, 900, 300), (1700, 480, 520, 200), (40, 700, 560, 210)] if kind == 'cover' else [(300, 430, 620, 190), (1000, 360, 620, 180), (1560, 520, 700, 260)]
        mx, my, mr = (1180, 190, 92) if kind == 'night' else (250, 210, 120); d = np.sqrt((x-mx)**2+(y-my)**2); r = np.random.RandomState(4); st = np.zeros(sh, np.float32)
        for _ in range(230): sx, sy = r.randint(6, W*2-6), int(r.beta(1, 1.9)*H*1.3); cv2.circle(st, (sx, sy), r.choice((1, 1, 2, 3)), float(r.uniform(.4, 1)), -1, cv2.LINE_AA)
        ani = ani+st[..., None]*.9*(1-v[..., None]); ani = ani+np.exp(-np.maximum(d-mr, 0)/120)[..., None]*HX('#6FB6FF')*.42; moon = np.clip(mr-d+.5, 0, 1); cr = np.clip(noise(sh, 46, 9)*1.5-.75, 0, .5); ani = put(ani, '#F2FBFF', moon); ani = put(ani, '#BFE2FF', moon*cr)
        m, lit, f = cumulus(11, sp); c1, c2, c3 = ('#2B46C9', '#4A74F5', '#9CCBFF') if kind == 'night' else ('#4B86FF', '#9CD6FF', '#F3FBFF'); edge = np.clip(lit*1.4-.55, 0, 1); ani = put(ani, c1, m*.92); ani = put(ani, c2, lit*.85); ani = put(ani, c3, edge*(.45 if kind == 'night' else .95))
        lv = np.clip(.40-.5*v, 0, .6) if kind == 'night' else np.clip(.20-.34*v, 0, .5); lv = np.where(d < mr+9, 0, lv); lv = np.where(m > .5, np.where(lit > .5, 0, .10), lv); stc = (st > .3) & (m < .5); t = tone(lv); ink = np.maximum(t*(~stc), np.maximum(outline(m), stroke(nbr(moon, lambda p, q: np.abs(p-q)) > .2, 2.6))); man = put(man, '#0B1030', ink)
    elif kind == 'dawn':
        sx, sy = 1015, 262; d = np.sqrt((x-sx)**2+(y-sy)**2); a = np.arctan2(y-sy, x-sx); ani = mixc([(0, '#3A35D6'), (.10, '#7A45FF'), (.20, '#E070EA'), (.29, '#FFA3B4'), (.37, '#FFE0A8'), (1, '#FFF3D0')], v+.04*(noise(sh, 260, 2)-.5)); ray = np.clip(np.sin(a*19+np.sin(a*7)*1.3)*3-1.1, 0, 1)*np.exp(-d/900); ani = ani+ray[..., None]*HX('#FFD9A0')*.20+np.exp(-d/250)[..., None]*HX('#FFC46B')*.75; sun = np.clip(82-d+.5, 0, 1); ani = put(ani, '#FFFDF2', sun)
        m, lit, f = cumulus(23, [(200, 330, 720, 230), (1600, 330, 700, 250), (700, 120, 420, 70), (1340, 140, 340, 56)], light=(.3, .55)); ani = put(ani, '#7A4BE6', m*.88); ani = put(ani, '#FF8FC0', lit*.80); ani = put(ani, '#FFE9C0', np.clip(lit*1.5-.75, 0, 1)*.95)
        lv = np.clip(.46-1.0*v, 0, .5)*(1-np.clip(ray*1.6, 0, 1)); lv = np.where(d < 92, 0, lv); lv = np.where(m > .5, np.where(lit > .5, 0, .13), lv); ry = stroke(nbr((ray > .25).astype(np.float32), lambda p, q: np.abs(p-q)) > .5, 1.2)*(d > 120)*(m < .5)*.0; man = put(man, '#0B1030', np.maximum.reduce([tone(lv), outline(m), stroke(nbr(sun, lambda p, q: np.abs(p-q)) > .2, 2.8), ry]))
    elif kind == 'day':
        ani = mixc([(0, '#1F6BFF'), (.40, '#35B4FF'), (.75, '#A9EBFF'), (1, '#EAFBFF')], v); m, lit, f = cumulus(31, [(560, 430, 760, 330), (1150, 380, 760, 300), (160, 300, 420, 170)]); ani = put(ani, '#A8D4FF', m*.96); ani = put(ani, '#FFFFFF', lit*.97); lv = np.where(m > .5, np.where(lit > .5, 0, .10), np.clip(.20-.35*v, 0, .3)); man = put(man, '#0B1030', np.maximum(tone(lv), outline(m)))
    elif kind == 'void':
        ani = mixc([(0, '#1A0F6E'), (.30, '#4322D6'), (.62, '#2F7BFF'), (1, '#9BF1FF')], v*1.25); q = rings(1180, 420, 60, 62, 15, 5, .7); ani = ani+q[..., None]*HX('#9FE8FF')*.55+np.exp(-np.sqrt((x-1180)**2+(y-420)**2)/260)[..., None]*HX('#9FE8FF')*.8; lv = np.clip(.44-.72*v, 0, .5); lv = np.where(q > .25, 0, lv); man = put(man, '#0B1030', np.maximum(tone(lv), stroke(nbr((q > .25).astype(np.float32), lambda p, r_: np.abs(p-r_)) > .5, 1.6)))
    elif kind == 'burst':
        b = burst(720, 430, 250, 3, 300, 190, 9); b2 = burst(720, 430, 120, 9, 380, 240, 16); d = np.sqrt(((x-720)*.8)**2+(y-430)**2); ani = mixc([(0, '#DFFBFF'), (.28, '#4FD8FF'), (.60, '#1F4BFF'), (1, '#3A12B8')], d/1050); ani = put(ani, '#FFFFFF', b*.62); ani = put(ani, '#7A3BFF', b2*.55); man = put(man, '#0B1030', np.maximum(b2, b*.95))
    elif kind == 'stage':
        d = np.sqrt((x-880)**2+(y-400)**2); ani = mixc([(0, '#52C8FF'), (.35, '#2E5BFF'), (1, '#1B1696')], d/1150); q = rings(880, 470, 250, 84, 11, 5, .5); ani = ani+q[..., None]*HX('#8FE8FF')*.28; man = put(man, '#0B1030', np.maximum(tone(np.clip((d-420)/1700, 0, .34)), stroke(nbr((q > .25).astype(np.float32), lambda p, r_: np.abs(p-r_)) > .5, 1.3)))
    elif kind == 'calm':
        d = np.sqrt((x-1000)**2+(y-260)**2); ani = mixc([(0, '#CFF6FF'), (.4, '#58B7FF'), (1, '#2A39D8')], d/1250); man = put(man, '#0B1030', tone(np.clip((d-330)/2600, 0, .26)))
    return np.clip(man, 0, 1), np.clip(ani, 0, 1)
NIGHT = dict(shadow=('#3E4CB4', 0), lit='#A9BCFF', rim='#7FF0FF', rimk=1.0)
def R(**k): d = dict(wid=1.15); d.update(k); return d
HN = R(shadow=('#6C74D6', 0), lit='#E4ECFF', rim='#8FF2FF', rimk=1.1, wid=1.3)
CITYN = R(wid=.72, far=26, pitch=9, aline=.62, shadow=('#3C4BC0', 0), lit='#8EA6FF', rim='#9FE4FF', rimk=.7, haze=('#4E86F2', 30, 240, .62), dark=.26, black=.06)
ROOMN = R(wid=.95, pitch=10, aline=.75, shadow=('#33409F', 0), lit='#8CA4FF', rim='#7FD8FF', rimk=.35)
RECIPE = {
 'cover': ('cover', [('bg', dict(CITYN, shadow=('#5B78EE', 0), lit='#DDE8FF', haze=('#8FD6FF', 26, 200, .55))), ('mid', dict(ROOMN, shadow=('#6C88F2', 0), lit='#E8F0FF')), ('hero', R(shadow=('#A6A2F0', 0), lit='#FFFFFF', wid=1.35, fill=.16)), ('fg', R(shadow=('#8FA2F2', 0), wid=1.3))]),
 'night': ('night', [('bg', CITYN), ('mid', dict(ROOMN, shadow=('#8287B4', 0), lit='#B4C0EC', tone=(.0, .07, .17, .34))), ('desk', dict(ROOMN, wid=1.1, shadow=('#8288BC', 0), lit='#D2DCFA')), ('hero', dict(HN, shadow=('#7C86F0', 0), lit='#D5DEFF'))]),
 'listen': ('night', [('bg', dict(CITYN, wid=.8)), ('hero', dict(HN, wid=1.55, shadow=('#7A78DA', 0), lit='#F2F6FF')), ('fg', dict(HN, wid=1.5, shadow=('#7C8DE8', 0), lit='#FFFFFF'))]),
 'inside': ('void', [('bg', R(wid=.8, far=14, pitch=9, aline=.55, shadow=('#4A55E0', 0), lit='#FFFFFF', rim='#C7B5FF', rimk=.8, haze=('#8FD0FF', 14, 62, .55), glow=.6)), ('mid', R(wid=.95, far=9, pitch=10, aline=.7, shadow=('#4A55E0', 0), lit='#FFFFFF', rim='#C7B5FF', rimk=.7, glow=.6)), ('hero', dict(HN, wid=1.2)), ('fg', dict(HN, wid=1.1, lit='#FFFFFF'))]),
 'teach': ('night', [('bg', CITYN), ('mid', dict(ROOMN, shadow=('#8C93C4', 0), lit='#D0DAFA', tone=(.0, .07, .17, .34))), ('hero', dict(HN, shadow=('#9A98E6', 0), lit='#FFF2E4', fill=.10)), ('co', dict(HN, shadow=('#8492EC', 0), lit='#FFF8EE')), ('fg', dict(HN, lit='#FFFFFF', shadow=('#C9D4FF', 0), glow=.7))]),
 'ship': ('stage', [('mid', R(glow=1.6, lit='#FFFFFF')), ('hero', R(shadow=('#A09EF0', 0), lit='#FFFFFF', wid=1.35, fill=.12)), ('dev', R(shadow=('#6F80E6', 0), glow=.8)), ('fg', R(shadow=('#93A4F4', 0), wid=1.25))]),
 'tech': ('burst', [('hero', R(shadow=('#8E88EA', 0), lit='#FFFFFF', rim='#9FF6FF', rimk=1.3, wid=1.7, fill=.10)), ('fg', R(shadow=('#8C98F2', 0), wid=1.5))]),
 'approve': ('calm', [('bg', R(shadow=('#7F95F2', 0), lit='#F2F7FF', aline=.8)), ('hero', R(shadow=('#8A8CE8', 0), lit='#FFFFFF', wid=1.35, fill=.10)), ('co', R(shadow=('#93A4F4', 0), wid=1.25))]),
 'dawn': ('dawn', [('bg', dict(CITYN, shadow=('#9C7BF0', 0), lit='#FFD0B4', rim='#FFE2A0', rimk=1.2, haze=('#FFC0B0', 30, 210, .80))), ('wires', R(wid=.6, aline=.3, shadow=('#6A4BD0', 0))), ('mid', R(wid=1, pitch=10, aline=.75, shadow=('#B49AF6', 0), lit='#FFE2C8', rim='#FFE9B0', rimk=.8)), ('hero', R(wid=1.3, shadow=('#B9A2FF', 0), lit='#FFDCC0', rim='#FFE6A0', rimk=2.2)), ('fg', R(wid=1.2, shadow=('#C9B8FF', 0), lit='#FFF0DF', rim='#FFE6A0', rimk=1.6))]),
 'morning': ('day', [('bg', dict(CITYN, shadow=('#8FB2F8', 0), lit='#FFFFFF', haze=('#C2ECFF', 40, 260, .7))), ('mid', dict(ROOMN, shadow=('#E3E9F6', 0), lit='#FFFFFF', rimk=.2, tone=(.0, .05, .10, .26))), ('desk', dict(ROOMN, wid=1.1, shadow=('#D3DCF4', 0), lit='#FFFFFF', tone=(.0, .07, .20, .36))), ('co', R(shadow=('#A9B8F2', 0), wid=1.15)), ('hero', R(shadow=('#BFCBF2', 0), lit='#FFFFFF'))]),
}
def over(b, c, a): return b*(1-a[..., None])+c*a[..., None]
def webp(x, p, q=82):
    im = (np.clip(x, 0, 1)*255+.5).astype(np.uint8); Image.fromarray(im).save(p, quality=q, method=5, **({'alpha_quality': 88} if im.ndim == 3 and im.shape[2] == 4 else {}))
HI = .75
def hi(n, g, ani2, a2, ink2, lev, glow, out='hi', s=HI):
    """lossless sheets, taken straight from the double-size drawing"""
    os.makedirs(out, exist_ok=True); w, h = int(W*2*s), int(H*2*s); f = lambda x: cv2.resize(x.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); a = f(a2); c = f(ani2*a2[..., None]); k = np.maximum(a, 1e-3)[..., None]; c = c/k; m = (a > .02).astype(np.float32); b = cv2.GaussianBlur(c*m[..., None], (0, 0), 6); bk = cv2.GaussianBlur(m, (0, 0), 6); c = np.where(m[..., None] > 0, c, b/np.maximum(bk, 1e-3)[..., None])
    save(np.dstack([c, a]), f'{out}/{n}-{g}-c.png', compress_level=1); save(f(ink2), f'{out}/{n}-{g}-i.png', compress_level=1); save(cv2.resize(lev.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA), f'{out}/{n}-{g}-t.png', compress_level=1)
    if glow is not None: save(cv2.resize(np.clip(s2(glow)*.55, 0, 1), (W//2, H//2), interpolation=cv2.INTER_AREA), f'{out}/{n}-{g}-g.png', compress_level=1)
def web(n, g, ani, a, ink, lev, out='web', s=1.0, glow=None):
    os.makedirs(out, exist_ok=True); f = lambda x, k: cv2.resize(x, (int(W*k), int(H*k)), interpolation=cv2.INTER_AREA) if k != 1 else x
    if glow is not None: webp(np.clip(cv2.resize(np.clip(s2(glow)*.55, 0, 1), (W//4, H//4), interpolation=cv2.INTER_AREA), 0, 1), f'{out}/{n}-{g}-g.webp', 80)
    ani = np.clip(ani, 0, 1); k = (a > .02).astype(np.float32); pad = ani.copy()
    b = cv2.GaussianBlur(ani*k[..., None], (0, 0), 6); bk = cv2.GaussianBlur(k, (0, 0), 6); pad = np.where(k[..., None] > 0, ani, b/np.maximum(bk, 1e-3)[..., None])
    webp(f(np.dstack([pad, a]) if g != 'sky' else ani, s), f'{out}/{n}-{g}-c.webp'); webp(f(ink, s), f'{out}/{n}-{g}-i.webp', 78); webp(f(lev, .5*s), f'{out}/{n}-{g}-t.webp', 80)
LTS = dict(cover=(.9, '#FFFFFF'), night=(.35, '#9DB8FF'), listen=(.8, '#E8F0FF'), inside=(.7, '#E6DCFF'), teach=(.8, '#FFF0DC'), ship=(.9, '#FFFFFF'), tech=(.9, '#FFFFFF'), approve=(.9, '#FFFFFF'), dawn=(.9, '#FFC89A'), morning=(1.3, '#FFF4DC'))
def fillin(x, m):
    """push light outward from where it was measured; the wide steps run small, so this stays quick"""
    o = x*m[..., None]; r = np.where(m[..., None] > .5, x, 0).astype(np.float32); done = m > .5
    for s, d in ((3, 1), (9, 2), (27, 8), (81, 16), (240, 32)):
        q = lambda v: cv2.resize(cv2.GaussianBlur(cv2.resize(v, (W//d, H//d), interpolation=cv2.INTER_AREA), (0, 0), s/d), (W, H), interpolation=cv2.INTER_LINEAR)
        bw = q(m); bo = q(o); k = (~done) & (bw > .004); r = np.where(k[..., None], bo/np.maximum(bw, 1e-4)[..., None], r); done |= k
    return r
def measured(n, gs, tag=None, sc=None):
    """take the sun's own share out of the traced light, give every sheet the light that fell on it, and fill what was hidden behind other sheets"""
    G_ = load(f'out/{tag or n}-gi.exr')['Combined']; ga = G_[..., 3]; E = G_[..., :3]/np.maximum(ga, 1e-3)[..., None]; E = cv2.resize(E, (W, H), interpolation=cv2.INTER_LINEAR); sk, sc_ = LTS[sc or n]; A_, K_ = {}, {}
    for g in gs: c = load(f'out/{tag+"-"+g if tag else n+"-"+g}-key.exr')['Combined']; A_[g] = half(np.clip(c[..., 3], 0, 1)); K_[g] = half(c[..., 0])/np.maximum(A_[g], 1e-3)
    o = {}; cov = np.zeros((H, W), np.float32); ref = []
    for g in reversed(gs):
        vis = ((A_[g] > .97) & (cov < .02)).astype(np.float32); vis = cv2.erode(vis, np.ones((3, 3))); ind = np.maximum(E-blur(np.clip(K_[g], 0, 1), .7)[..., None]*sk*lin(HX(sc_)), 0); o[g] = fillin(ind, vis); cov = np.maximum(cov, A_[g]); l = ind @ np.array([.3, .59, .11], np.float32); ref.append(l[(vis > .5) & (K_[g] < .5)][::7])
    for g in gs:
        r = [x for x, y in zip(ref, reversed(gs)) if y == g][0]; allr = np.concatenate(ref); base = .5*np.median(allr)+.5*(np.median(r) if len(r) > 50 else np.median(allr)); ch = o[g]/max(base, 1e-3); hue = np.median(np.concatenate([o[q].reshape(-1, 3)[::97] for q in gs]), 0); hue = hue/max(hue @ np.array([.3, .59, .11]), 1e-4); ch = ch/(hue*.75+.25); ly = (ch @ np.array([.3, .59, .11], np.float32))[..., None]; ch = ly+(ch-ly)*.30; m_ = np.mean((ch @ np.array([.3, .59, .11], np.float32))[A_[g] > .9]) if (A_[g] > .9).any() else 1; ch = ch*(.5+.5*.95/max(m_, .2)) if m_ > .95 else ch; o[g] = cv2.resize(ch.astype(np.float32), (W*2, H*2), interpolation=cv2.INTER_LINEAR)
    return o
def scene(n, out='lay'):
    os.makedirs(out, exist_ok=True); sk, grp = RECIPE[n]; ms, as_ = sky(sk); lv0 = half(SKL['l']) if sk != 'burst' else np.zeros((H, W), np.float32); mi, _ = sky(sk, True); hi(n, 'sky', as_, np.ones((H*2, W*2), np.float32), 1-(mi[..., 0]-INKC[0])/(HX('#FBFCFF')[0]-INKC[0]), SKL['l'] if sk != 'burst' else np.zeros((H*2, W*2), np.float32), None); web(n, 'sky', half(as_), np.ones((H, W), np.float32), half(1-(mi[..., 0]-INKC[0])/(HX('#FBFCFF')[0]-INKC[0])), lv0); M, A = half(ms), half(as_); save(M, f'{out}/{n}-sky-m.png'); save(A, f'{out}/{n}-sky-a.png'); G = np.zeros_like(M); names = ['sky']; LI, TN, FL, SD = (np.zeros((H, W), np.float32) for _ in range(4)); FC = A.copy(); DP = np.ones((H, W), np.float32)
    GIS = measured(n, [g for g, _ in grp]) if os.path.exists(f'out/{n}-gi.exr') else {}
    for g, kw in grp:
        L = layers(f'out/{n}-{g}-key.exr', f'out/{n}-{g}-rim.exr', gi=GIS.get(g), **kw); a = half(L['a']); pm = lambda c: half(c*L['a'][..., None])/np.maximum(a, 1e-3)[..., None]; m_, an_, gl = pm(L['man']), pm(L['ani']), half(L['glow']); hi(n, g, L['ani'], L['a'], np.where(L['a'] > 0, L['inkm'], 0), L['lev'], gl); web(n, g, an_, a, half(np.where(L['a'] > 0, L['inkm'], 0)), half(L['lev']), glow=gl)
        save(rgba(m_, a), f'{out}/{n}-{g}-m.png'); save(rgba(an_, a), f'{out}/{n}-{g}-a.png'); M = over(M, m_, a); A = over(A, an_, a); G = G*(1-a[..., None])+gl; gg = np.clip(s2(gl), 0, 1); save(rgba(gg/np.maximum(gg.max(-1, keepdims=True), 1e-3), gg.max(-1)), f'{out}/{n}-{g}-g.png'); names.append(g)
        LI = LI*(1-a)+half(np.maximum(L['ink'], L['blk'])); TN = TN*(1-a)+half(L['tone']); FC = over(FC, pm(L['flat']), a); SD = SD*(1-a)+half((1-L['k'])*L['a'])
    A = 1-(1-np.clip(A, 0, 1))*(1-np.clip(s2(G)*.55, 0, 1)); P = HX('#FBFCFF'); webp(np.clip(cv2.resize(np.clip(s2(G)*.55, 0, 1), (W//4, H//4), interpolation=cv2.INTER_AREA), 0, 1), f'web/{n}-glow.webp', 80); save(M, f'{out}/{n}-man.png'); save(A, f'{out}/{n}-ani.png'); save(P*(1-np.clip(LI, 0, 1))[..., None]+INKC*np.clip(LI, 0, 1)[..., None], f'{out}/{n}-ink.png'); save(P*(1-np.clip(TN, 0, 1))[..., None]+INKC*np.clip(TN, 0, 1)[..., None], f'{out}/{n}-tone.png'); save(FC, f'{out}/{n}-flat.png'); json.dump(names, open(f'{out}/{n}.json', 'w')); print(n, names, flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or list(RECIPE): scene(n)
