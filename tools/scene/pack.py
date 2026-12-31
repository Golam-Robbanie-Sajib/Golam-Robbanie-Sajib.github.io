"""Turns the separate light renders of each layer into one small image: colour on top, light data below.
   top half    : colour under a plain sky, with transparency
   bottom half : R sunlight as a multiple of the sky light, G back light, B lamps"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
O = '/home/claude/scenic/out/'; D = '/home/claude/site/dist/assets/img/scene/'; os.makedirs(D, exist_ok=True)
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
enc = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-9, None)**(1/2.4)-.055)
LW = np.array([.2126, .7152, .0722])
def box(x, r, ax, wrap=False):
    p = np.take(x, np.arange(-r-1, x.shape[ax]+r), ax, mode='wrap' if wrap else 'clip').astype(np.float64); c = np.cumsum(p, ax); n = x.shape[ax]
    return ((np.take(c, np.arange(2*r+1, 2*r+1+n), ax)-np.take(c, np.arange(0, n), ax))/(2*r+1)).astype(np.float32)
def load(n):
    p = O+n+'.png'
    if not os.path.exists(p): return None
    return np.asarray(Image.open(p).convert('RGBA'), np.float32)/255
def bleed(rgb, a):
    """carry colour a little past the edges, so soft edges do not pick up black"""
    acc = rgb*a[..., None]; w = a.copy(); out = acc.copy(); ow = w.copy()
    for r in (1, 2, 4, 8, 16):
        f = lambda x: box(box(x, r, 0), r, 1)
        bw = f(w); bc = np.stack([f(acc[..., i]) for i in range(3)], -1); m = (ow < .02) & (bw > 1e-4); out[m] = bc[m]/bw[m][:, None]; ow[m] = 1
    k = a >= .02; out[k] = rgb[k]; return out
SIZES = {'full': 1.0, 'small': .5}
def pack(name, q, qa=70, blur=0, small=.5, shadow=None):
    if name == 'clouds':
        im = np.load(O+'clouds.npy'); a = im[..., 3]; pad = 6; col = np.repeat(im[..., 2:3], 3, -1); data = np.stack([im[..., 0], im[..., 1], im[..., 0]*0], -1); col = enc(bleed(col, a)); data = np.sqrt(np.clip(bleed(data, a), 0, 1))
    else:
        s = load(name+'-sky'); k = load(name+'-key'); r = load(name+'-rim'); e = load(name+'-emit'); a = s[..., 3]; S = lin(s[..., :3]); K = lin(k[..., :3]); zero = np.zeros(a.shape, np.float32)
        ls = S@LW; ratio = (K@LW)/(ls+.012); R = lin(r[..., :3])@LW if r is not None else zero; E = lin(e[..., :3])@LW if e is not None else zero
        col = enc(bleed(S, a)); data = np.sqrt(np.clip(bleed(np.stack([ratio/4, R, E], -1), a), 0, 1))
    if blur:
        f = lambda x, b: box(box(box(box(x, b, 0), b, 1, True), b, 0), b, 1, True)
        pa = f(a, blur); col = np.stack([f(col[..., i]*a, blur) for i in range(3)], -1)/np.maximum(pa, .01)[..., None]; data = np.stack([f(data[..., i]*a, blur) for i in range(3)], -1)/np.maximum(pa, .01)[..., None]; a = pa
    top = np.concatenate([np.clip(col, 0, 1), a[..., None]], -1); bot = np.concatenate([np.clip(data, 0, 1), np.ones(a.shape+(1,))], -1)
    for tag, sc in (('', 1), ('-s', small)):
        parts = [Image.fromarray((x*255+.5).astype(np.uint8), 'RGBA') for x in (top, bot)]
        if sc != 1: sz = (int(parts[0].width*sc), int(parts[0].height*sc)); parts = [x.resize(sz, Image.LANCZOS) for x in parts]
        im = Image.new('RGBA', (parts[0].width, parts[0].height*2)); im.paste(parts[0], (0, 0)); im.paste(parts[1], (0, parts[0].height))
        im.save(f'{D}{name}{tag}.avif', quality=q, subsampling='4:4:4', speed=4); print(name+tag, im.size, os.path.getsize(f'{D}{name}{tag}.avif')//1024, 'KB')
def shadow():
    a = load('carsh-sky')[..., 3]; b = load('carsh-key')[..., 3]; im = Image.fromarray((np.stack([a, b, a*0], -1)*255).astype(np.uint8), 'RGB').resize((500, 150), Image.LANCZOS); im.save(D+'shadow.avif', quality=60); print('shadow', os.path.getsize(D+'shadow.avif')//1024, 'KB')
def rig():
    """the platform, and its three loads stacked in one picture: three colour strips, then three light strips"""
    def two(n):
        S, K, R, E = [load(f'new-{n}-{p}') for p in ('sky', 'key', 'rim', 'emit')]; a = S[..., 3]; c = lin(S[..., :3]); ratio = (lin(K[..., :3])@LW)/(c@LW+.012)
        return np.concatenate([np.clip(enc(bleed(c, a)), 0, 1), a[..., None]], -1), np.concatenate([np.sqrt(np.clip(bleed(np.stack([ratio/4, lin(R[..., :3])@LW, lin(E[..., :3])@LW], -1), a), 0, 1)), np.ones(a.shape+(1,))], -1)
    img = lambda x, sc: (lambda i: i.resize((round(i.width*sc), round(i.height*sc)), Image.LANCZOS))(Image.fromarray((x*255+.5).astype(np.uint8), 'RGBA'))
    for name, parts, scs, q in (('rig', ['rig'], (1, .625), 68), ('cargo', ['speech', 'net', 'apps'], (.84, .5), 62)):
        T = [two(n) for n in parts]
        for tag, sc in zip(('', '-s'), scs):
            tiles = [img(t[k], sc) for k in (0, 1) for t in T]; im = Image.new('RGBA', (tiles[0].width, tiles[0].height*len(tiles)))
            for i, x in enumerate(tiles): im.paste(x, (0, i*x.height))
            im.save(f'{D}{name}{tag}.avif', quality=q, subsampling='4:4:4', speed=4); print(name+tag, im.size, os.path.getsize(f'{D}{name}{tag}.avif')//1024, 'KB')
    a = load('newsh-sky')[..., 3]; b = load('newsh-key')[..., 3]; im = Image.fromarray((np.stack([a, b, a*0], -1)*255).astype(np.uint8), 'RGB').resize((500, 150), Image.LANCZOS); im.save(D+'shadow.avif', quality=60)
Q = {'clouds': 45, 'far': 45, 'mid': 45, 'coast': 58, 'shore': 48, 'road': 50, 'front': 45}
todo = sys.argv[1:] or list(Q)+['rig']
for n in todo:
    if n == 'rig': rig()
    elif n == 'shadow': shadow()
    elif n == 'clouds' or os.path.exists(O+n+'-rim.png'): pack(n, Q[n], blur=5 if n == 'front' else 0, small={'car': .625, 'coast': .625}.get(n, .5))
    else: print(n, 'not rendered yet')
