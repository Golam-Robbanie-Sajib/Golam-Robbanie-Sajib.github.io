"""Packs the signal elements (sound, pieces, model, apps) into one picture for the page: colour on top, light data below.
   Also writes signal.json: where every bar, tile and screen sits in that picture and in its own element."""
import json, sys, os
sys.argv = ['x', 'none']; exec(open('/home/claude/scenic/pack.py').read().split("Q = {")[0])
from scipy import ndimage as nd
from PIL import ImageDraw
def two(n):
    S, K, R, E_ = [load(f'{n}-{p}') for p in ('sky', 'key', 'rim', 'emit')]; a = S[..., 3]; c = lin(S[..., :3]); ratio = (lin(K[..., :3])@LW)/(c@LW+.012)
    col = np.clip(enc(bleed(c, a)), 0, 1)
    if n == 'apps': col = crisp(col)
    data = np.sqrt(np.clip(bleed(np.stack([ratio/4, lin(R[..., :3])@LW, lin(E_[..., :3])@LW], -1), a), 0, 1))
    return col, data, a
def crisp(r):
    """small text on the two white screens: push it away from the white behind it"""
    h, w = r.shape[:2]; s = w/1200; m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    for q in ([(528, 196), (792, 196), (792, 440), (528, 440)], [(886, 240), (1132, 254), (1122, 478), (884, 462)]): d.polygon([(x*s, y*s) for x, y in q], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(1)))/255.; r = r.copy()
    for x0, x1 in ((528, 792), (884, 1132)):
        z = np.zeros_like(m); z[:, int(x0*s):int(x1*s)] = m[:, int(x0*s):int(x1*s)]; L = r.mean(-1); wp = np.percentile(L[z > .9], 80); z = z*np.clip(1.5-(r.max(-1)-r.min(-1))*3.6, 0, 1)
        o = np.where(r < wp, wp-(wp-r)*2.6, r); o = np.maximum(o, np.minimum(r, wp*.16)); r = r*(1-z[..., None])+o*z[..., None]
    return np.clip(r, 0, 1)
W, H = 1912, 928; top = np.zeros((H, W, 4), np.float32); bot = np.zeros((H, W, 4), np.float32); bot[..., 3] = 1; out = {}
def place(src, box, at, scale=1.0, mask=None):
    """copy box (in 1200-wide element pixels) to a spot in the sheet; returns [u, v, w, h | x, y, w, h] as fractions"""
    col, data, a = src; s = a.shape[1]/1200; x0, y0, x1, y1 = [round(v*s) for v in box]; w, h = x1-x0, y1-y0; X, Y = at; assert X+w <= W and Y+h <= H, (at, w, h)
    al = a[y0:y1, x0:x1] if mask is None else a[y0:y1, x0:x1]*mask[y0:y1, x0:x1]
    top[Y:Y+h, X:X+w, :3] = col[y0:y1, x0:x1]; top[Y:Y+h, X:X+w, 3] = al; bot[Y:Y+h, X:X+w, :3] = data[y0:y1, x0:x1]
    return [round(v, 5) for v in (X/W, Y/H/2, w/W, h/H/2, x0/s/1200, y0/s/1200, w/s/1200, h/s/1200)]
ap = two('apps'); out['apps'] = place(ap, (105, 124, 1155, 521), (4, 4))
snd = two('sound'); bars = json.load(open('/home/claude/sigroad/bars.json')); g0 = place(snd, (70, 118, 1130, 472), (4, 542)); out['sound'] = []
for a, b, t, e in bars: x0, x1, y0, y1 = a-6, b+6, 118, 472; out['sound'].append([round(v, 5) for v in ((4+x0-70)/W, 542/H/2, (x1-x0)/W, 354/H/2, x0/1200, y0/1200, (x1-x0)/1200, 354/1200)]+[1 if e-t > 40 else 0])
out['model'] = place(two('model'), (196, 108, 1030, 488), (1072, 542))
P = two('pieces'); lab, k = nd.label(P[2] > .16); info = json.load(open('/home/claude/sigroad/img/pieces.json')); out['pieces'] = []; x = 1412; y = 4; rowh = 0
for p in sorted(info, key=lambda p: -p['w']):
    box = (p['x'], p['y'], p['x']+p['w'], p['y']+p['h']); c = lab[p['y']:p['y']+p['h'], p['x']:p['x']+p['w']]; ids = np.bincount(c[c > 0]); m = nd.binary_dilation(lab == ids.argmax(), iterations=2).astype(np.float32)
    if x+p['w'] > W-4: x = 1412; y += rowh+6; rowh = 0
    out['pieces'].append(place(P, box, (x, y), mask=m)); x += p['w']+6; rowh = max(rowh, p['h'])
def save(sc, tag, q):
    parts = [Image.fromarray((np.clip(t, 0, 1)*255+.5).astype(np.uint8), 'RGBA') for t in (top, bot)]
    if sc != 1: parts = [i.resize((round(W*sc), round(H*sc)), Image.LANCZOS) for i in parts]
    im = Image.new('RGBA', (parts[0].width, parts[0].height*2)); im.paste(parts[0], (0, 0)); im.paste(parts[1], (0, parts[0].height)); im.save(f'{D}signal{tag}.avif', quality=q, subsampling='4:4:4', speed=4); print('signal'+tag, im.size, os.path.getsize(f'{D}signal{tag}.avif')//1024, 'KB')
save(1, '', 66); save(.5, '-s', 66)
sm = lambda q: q*q*(3-2*q); T = []
for n in ('sound', 'pieces', 'model', 'apps'):
    a, b = [load(f'{n}-sh-{p}')[..., 3] for p in ('sky', 'key')]; h, w = a.shape; X, Y = np.arange(w)*1200/w, np.arange(h)*1200/w; e = (sm(np.clip(X/110, 0, 1))*sm(np.clip((1200-X)/150, 0, 1)))[None]*sm(np.clip((600-Y)/70, 0, 1))[:, None]
    T.append(np.asarray(Image.fromarray((np.stack([a*e, b*e, a*0], -1)*255).astype(np.uint8), 'RGB').resize((400, 200), Image.LANCZOS)))
Image.fromarray(np.concatenate(T)).save(D+'ground.avif', quality=55); print('ground', os.path.getsize(D+'ground.avif')//1024, 'KB')
json.dump(out, open('/home/claude/site/scene/signal.json', 'w')); print({k: len(v) for k, v in out.items()})
