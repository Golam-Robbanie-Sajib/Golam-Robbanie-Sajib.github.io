"""Turns the rendered channels into the drawing: ink lines, screentone and blacks (manga) and flat colour, shadow, light and glow (anime)."""
import numpy as np, cv2, OpenEXR
from PIL import Image
HX = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)/255
INKC = HX('#0B1030')
def s2(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x*12.92, 1.055*np.power(x, 1/2.4)-.055).astype(np.float32)
def lin(x): return np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4).astype(np.float32)
def load(p):
    f = OpenEXR.File(p); o = {}
    for q in f.parts:
        n = q.name().split('.')[-1]; c = q.channels; o[n] = (np.stack([c[k].pixels for k in c], -1) if len(c) > 1 else next(iter(c.values())).pixels).astype(np.float32)
    return o
def blur(x, s): return cv2.GaussianBlur(x, (0, 0), s)
def nbr(a, f): 
    r = np.zeros(a.shape[:2], np.float32); d = f(a[1:], a[:-1]); r[1:] = np.maximum(r[1:], d); r[:-1] = np.maximum(r[:-1], d); d = f(a[:, 1:], a[:, :-1]); r[:, 1:] = np.maximum(r[:, 1:], d); r[:, :-1] = np.maximum(r[:, :-1], d); return r
def tidy(m, k=14):
    """a line has length: single stray pixels are not one"""
    n, l, s, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8); return (s[:, 4] >= k)[l] & m
def stroke(mask, w): d = cv2.distanceTransform((~mask).astype(np.uint8), cv2.DIST_L2, 5); return np.clip(w/2-d+.5, 0, 1)
def noise(sh, s, seed=1): r = np.random.RandomState(seed).rand(max(2, int(sh[0]/s)), max(2, int(sh[1]/s))).astype(np.float32); return cv2.resize(r, (sh[1], sh[0]), interpolation=cv2.INTER_CUBIC)
def dots(sh, lev, pitch=12., ang=45, off=(0, 0)):
    """screentone: round dots on a turned grid, each the size its tone asks for; dark tones flip to white holes"""
    y, x = np.mgrid[0:sh[0], 0:sh[1]].astype(np.float32); a = np.deg2rad(ang); u = ((x+off[0])*np.cos(a)+(y+off[1])*np.sin(a))/pitch; v = (-(x+off[0])*np.sin(a)+(y+off[1])*np.cos(a))/pitch; u -= np.floor(u)+.5; v -= np.floor(v)+.5; d = np.sqrt(u*u+v*v)*pitch
    r = np.sqrt(np.clip(lev, 0, 1)/np.pi)*pitch; m = np.clip(r-d+.5, 0, 1); m[lev <= .01] = 0; m[lev >= .985] = 1; return m
def layers(pk, pr=None, wid=1.0, tone=(.0, .11, .30, .46), dark=.24, pitch=12., shadow=('#8FA2E8', .0), lit='#FFFFFF', rim='#BFE9FF', rimk=.9, black=.05, soft=1.2, far=None, crease=.55, seed=1, cut=.5, aline=.92, haze=None, glow=1.0, sat=1.0, fill=0.0, gi=None):
    K = load(pk); a = np.clip(K['Combined'][..., 3], 0, 1); inv = 1/np.maximum(a, 1e-3)[..., None]; flat = np.clip(K['flat'][..., :3]*inv, 0, 4); ids = K['ids'][..., :3]*inv; em = K['emit'][..., :3]*inv*a[..., None]; n = K['Normal'][..., :3]; z = K['Depth'] if K['Depth'].ndim == 2 else K['Depth'][..., 0]; z = np.minimum(np.where(a > .5, z, 1e4), 1e4)
    key = K['Combined'][..., 0]*inv[..., 0]; H, W = a.shape; on = a > .5
    # lines
    iz = 1/z; lz = np.abs(cv2.Laplacian(iz, cv2.CV_32F, ksize=1))/np.maximum(iz, 1e-4); jump = nbr(iz, lambda p, q: np.abs(p-q)/np.maximum(np.maximum(p, q), 1e-5)); sil = ((jump > .035) & (lz > .03)) | (nbr(a, lambda p, q: np.abs(p-q)) > .35)
    idd = nbr(ids, lambda p, q: np.abs(p-q).max(-1)) > .07; idd &= cv2.erode(on.astype(np.uint8), np.ones((3, 3))).astype(bool) | on
    nn = n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-4); cr = nbr(nn, lambda p, q: 1-(p*q).sum(-1)) > crease; cr &= on
    if far is None: sil, idd, cr = (tidy(q) for q in (sil, idd, cr))
    sh = blur(np.clip(1-key, 0, 1), 9); wob = .82+.36*noise((H, W), 46, seed); fd = np.clip(1.25-np.log2(np.maximum(z, .01)/(far or 1e9))*.0, .5, 1.3) if far is None else np.clip((far/np.maximum(z, 1e-3))**.45, .32, 1.15)
    ln = np.maximum.reduce([stroke(sil, (3.4+3.0*sh)*wob*wid*fd), stroke(idd, (1.9+1.5*sh)*wob*wid*fd), stroke(cr, 1.7*wob*wid*fd)])
    fs = s2(flat); lum = (fs @ np.array([.3, .59, .11], np.float32)); det = np.clip((blur(lum, 5)-lum-.045)*6.5, 0, 1)*on*(lum < .72)
    blk = np.clip((black*3.2+.045-lum)*26, 0, 1)*on
    ink = np.clip(np.maximum(ln, det*.95), 0, 1)
    # cel light, cut clean then softened by a hair
    k2 = np.clip((blur(key, soft)-cut)*7+.5, 0, 1)*on; rr = 0
    if pr: R_ = load(pr); rr = np.clip((blur(R_['Combined'][..., 0]*inv[..., 0], soft)-.42)*7+.5, 0, 1)*on
    lev = np.zeros((H, W), np.float32); lev = np.where((lum < .62) & on, tone[0], lev); lev = np.where((lum < .48) & on, tone[1], lev); lev = np.where((k2 < .5) & on, tone[2]*.72, lev); lev = np.where((k2 < .5) & on & (lum < .48), tone[3], lev); lev = np.where((lum < dark) & on, tone[3]*1.25, lev)
    if gi is not None: nq = blur(gi @ np.array([.3, .59, .11], np.float32), 2.2); dk = (k2 < .5) & on; lev = np.where(dk & (nq < .58), lev+.12, lev); lev = np.where(dk & (nq > 1.7), lev*.55, lev); lev = np.where((~dk) & on & (nq < .42), np.maximum(lev, .13), lev)
    lev = np.where(em.max(-1) > .05, 0, lev); lev *= (1-blk)
    tn = dots((H, W), lev, pitch); hi = rr*(lum < .30)*on  # rim cuts white into the blacks
    paper = np.ones((H, W, 3), np.float32)*HX('#FBFCFF'); inkm = np.clip(np.maximum(ink, blk*(1-.95*hi)), 0, 1); inkm = np.where(em.max(-1) > .05, ink*.9, inkm)
    man = paper*(1-np.maximum(inkm, tn*.92)[..., None])+INKC*np.maximum(inkm, tn*.92)[..., None]
    sc, amb = HX(shadow[0]), shadow[1]; shd = lin(sc); col = flat*(shd*(1-k2[..., None])+lin(HX(lit))*k2[..., None]); col = col+(lin(HX(rim))*rimk*(rr if pr else 0)[..., None]*(.18+.82*np.sqrt(np.maximum(flat, 0)))*(1-.35*k2[..., None]) if pr else 0); col += em
    if gi is not None:
        # measured light: how much really arrives here from sky, bounces, lamps and screens, against the scene's usual shade
        nl = gi @ np.array([.3, .59, .11], np.float32); amb = shd*(.22+.78*np.clip(gi, 0, 2.6)); occ = np.clip(nl/.9, 0, 1); K2 = k2[..., None]
        col = flat*(amb*(1-K2)+lin(HX(lit))*K2*(.80+.20*occ[..., None])+np.clip(gi-1.2, 0, 2)*shd*K2*.4); col = col+(lin(HX(rim))*rimk*(rr if pr else 0)[..., None]*(.18+.82*np.sqrt(np.maximum(flat, 0)))*(1-.35*K2) if pr else 0); col += em
    if fill: col = col+flat*lin(HX('#8FB4FF'))*fill*(1-k2[..., None])
    if haze: hz = np.clip((z-haze[1])/(haze[2]-haze[1]), 0, 1)*haze[3]*on; hz = hz*(1-.75*np.clip(em.max(-1), 0, 1)); col = col*(1-hz[..., None])+lin(HX(haze[0]))*hz[..., None]; aline = aline*(1-hz)
    g = (blur(em, 26)*.55+blur(em, 9)*.35)*glow
    lc = np.clip(s2(flat)*.34, 0, 1)*.55+INKC*.45
    al = (np.clip(ink, 0, 1)*aline)[..., None]; ani = s2(col)*(1-al)+lc*al
    return dict(a=a, ink=ink, blk=blk, tone=tn, man=man, ani=ani, glow=g, flat=s2(flat), k=k2, rim=rr, z=z, lev=lev, inkm=inkm, em=em)
def rgba(c, a): return np.dstack([np.clip(c, 0, 1), np.clip(a, 0, 1)])
def half(x, f=2): return cv2.resize(x, (x.shape[1]//f, x.shape[0]//f), interpolation=cv2.INTER_AREA)
def save(x, p, **k): Image.fromarray((np.clip(x, 0, 1)*255+.5).astype(np.uint8)).save(p, **k)
