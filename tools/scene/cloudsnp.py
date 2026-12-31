import numpy as np
from PIL import Image
rng = np.random.default_rng(11); X, Z, Y = 2048, 360, 72
def band(freq, seed):
    """smooth noise around one frequency, tileable along x"""
    r = np.random.default_rng(seed); nx, nz, ny = [max(2, int(round(n*freq))) for n in (X, Z, Y)]; g = r.standard_normal((nx, nz+3, ny+3)).astype(np.float32)
    def up(a, n, ax, wrap):
        m = a.shape[ax]; t = np.arange(n)*((m if wrap else m-3)/n)+(0 if wrap else 1); i = np.floor(t).astype(int); f = (t-i).astype(np.float32); sh = [1]*3; sh[ax] = n; f = f.reshape(sh); q = lambda k: np.take(a, (i+k) % m if wrap else np.clip(i+k, 0, m-1), ax)
        w0 = (1-f)**3/6; w1 = (3*f**3-6*f**2+4)/6; w2 = (-3*f**3+3*f**2+3*f+1)/6; w3 = f**3/6; return q(-1)*w0+q(0)*w1+q(1)*w2+q(2)*w3
    return up(up(up(g, Z, 1, False), Y, 2, False), X, 0, True)
bil = np.zeros((X, Z, Y), np.float32); amp = 1; tot = 0
for k, f in enumerate((1/62, 1/31, 1/15, 1/7.5, 1/4)): bil += amp*(1-1.9*np.abs(band(f, 20+k))); tot += amp; amp *= .56
bil /= tot
x = np.arange(X, dtype=np.float32)[:, None, None]; z = np.arange(Z, dtype=np.float32)[None, :, None]; y = (np.arange(Y, dtype=np.float32)-Y/2)[None, None, :]
base = np.full((X, Z, Y), -9, np.float32)
for cx, cz, w, h in ((170, 60, 175, 118), (450, 205, 120, 52), (700, 40, 150, 84), (985, 130, 205, 128), (1290, 232, 130, 46), (1500, 66, 165, 104), (1765, 190, 135, 60), (1960, 40, 110, 66)):
    n = int(10+w/9)
    for k in range(n):
        u = np.clip(rng.normal(0, .48), -1, 1); hump = (1-abs(u)**1.6)*(.62+.38*np.cos(u*6+cx)); R = (.20+.30*hump*rng.uniform(.6, 1.1))*h*.95+7; px = cx+u*w; pz = cz+R*.25+hump*h*.72*rng.uniform(0, 1)**.7; py = rng.uniform(-.5, .5)*Y*.36; Ry = min(R, Y*.27)
        i0 = np.arange(int(px-R*2.8), int(px+R*2.8)) % X; k0, k1 = max(0, int(pz-R*2.8)), min(Z, int(pz+R*2.8)); xs = (np.arange(int(px-R*2.8), int(px+R*2.8))-px)[:, None, None]; zs = z[:, k0:k1]-pz
        v = 1-np.sqrt((xs/R)**2+(zs/R)**2+((y-py)/Ry)**2); v = v*min(1.5, R/26); v = np.minimum(v, (z[:, k0:k1]-cz+4)*.05); sub_ = base[i0, k0:k1]; base[i0, k0:k1] = np.maximum(sub_, v.astype(np.float32))
d = np.clip((base*1.0+bil*1.55-.36)*1.5, 0, 1).astype(np.float32); del bil, base
sig = .13
def light(dirv, soft=(1, .28, .08), w=(.62, .28, .16)):
    """march toward the light in whole-slab steps along its main axis, shifting the slab as it goes"""
    dx, dz, dy = dirv; ax = int(np.argmax(np.abs((dx*0, dz, dy)))); tau = np.zeros_like(d); n = d.shape[ax]; s = 1 if dirv[ax] > 0 else -1; sx = dirv[0]/abs(dirv[ax]); o = 3-ax; so = dirv[o]/abs(dirv[ax]); acc = np.zeros(np.take(d, 0, ax).shape, np.float32); ln = np.sqrt(1+sx*sx+so*so)
    def shift(a, sxv, sov):
        ix = int(np.floor(sxv)); f = sxv-ix; a = (1-f)*np.roll(a, -ix, 0)+f*np.roll(a, -ix-1, 0); i2 = int(np.floor(sov)); f = sov-i2
        def sh(a, k):
            r = np.zeros_like(a)
            if k == 0: return a
            if k > 0: r[:, :-k] = a[:, k:]
            else: r[:, -k:] = a[:, :k]
            return r
        return (1-f)*sh(a, i2)+f*sh(a, i2+1)
    order = range(n-1, -1, -1) if s > 0 else range(n)
    for i in order:
        sl = [slice(None)]*3; sl[ax] = i; acc = shift(acc, sx, so); tau[tuple(sl)] = acc; acc = acc+d[tuple(sl)]*sig*ln
    return sum(wi*np.exp(-tau*si) for si, wi in zip(soft, w))
def view(L):
    T = np.exp(-np.cumsum(d, 2)*sig*1.7); T0 = np.concatenate([np.ones((X, Z, 1), np.float32), T[:, :, :-1]], 2); a = T0-T; return (a*L).sum(2), a.sum(2)
def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)
res = {}
for n, v in (('key', (-.62, .66, -.42)), ('rim', (.45, .30, .84)), ('up', (0, 1, .02)), ('down', (0, -1, .02))): res[n], A = view(light(unit(v))); print(n, res[n].max())
al = np.clip(A, 0, 1)
out = np.stack([res['key'], res['rim'], .72*res['up']+.28*res['down']], -1)/np.maximum(al, .02)[..., None]; out = np.clip(out, 0, 1); out[al < .004] = 0
im = np.concatenate([out, al[..., None]], -1).transpose(1, 0, 2)[::-1]; np.save('/home/claude/scenic/out/clouds.npy', im.astype(np.float32))
sky = np.array([.36, .60, .90]); v = im[..., :1]*np.array([1, .97, .9])*.95+im[..., 2:3]*np.array([.36, .44, .6])*.9; day = sky*(1-im[..., 3:])+v*im[..., 3:]
s2 = np.array([.75, .42, .42]); v = im[..., 1:2]*np.array([1.3, .7, .42])+im[..., 2:3]*np.array([.36, .26, .42]); dusk = s2*(1-im[..., 3:])+v*im[..., 3:]
Image.fromarray((np.clip(np.vstack([day, dusk]), 0, 1)*255).astype(np.uint8)).save('/tmp/v.png')
