"""Looping result-tile animations for grsajib.dev. 900x600, 30 fps, 6 s, seamless.
Needs: pip install cairocffi fonttools, ffmpeg on PATH, and the fonts from build_font.py in tools/out.
Usage: python3 tools/anim.py preview <outdir>   (stills per scene)
       python3 tools/anim.py render <outdir>    (mp4 + webm + animated webp + poster per scene)
"""
import math, os, subprocess, sys
import cairocffi as cairo
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

W, H, FPS, DUR = 900, 600, 30, 6.0
N = int(FPS * DUR)
INK, PAPER, WHITE = (10, 16, 56), (244, 247, 253), (255, 255, 255)
SIGNAL, CURRENT, ULTRA, PERI, DIM = (31, 63, 255), (0, 200, 240), (106, 59, 255), (122, 147, 255), (38, 47, 92)

FONTS = {}
HERE = os.path.dirname(os.path.abspath(__file__))
for wname, path in (("b", os.path.join(HERE, "out", "GRSSignal-Bold.ttf")), ("r", os.path.join(HERE, "out", "GRSSignal-Regular.ttf"))):
    f = TTFont(path); gs = f.getGlyphSet(); cm = f.getBestCmap(); hm = f["hmtx"]; cache = {}
    for code, g in cm.items():
        pen = RecordingPen(); gs[g].draw(pen); cache[chr(code)] = (pen.value, hm[g][0])
    FONTS[wname] = cache


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def p(t, a, b):
    return clamp((t - a) / (b - a))


def e(x):  # ease in-out cubic
    return 4 * x * x * x if x < 0.5 else 1 - pow(-2 * x + 2, 3) / 2


def eo(x):  # ease out
    return 1 - (1 - x) ** 3


def mix(c1, c2, k):
    return tuple(c1[i] + (c2[i] - c1[i]) * k for i in range(3))


class G:
    def __init__(self, bg):
        self.s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        self.c = cairo.Context(self.s)
        self.c.set_antialias(cairo.ANTIALIAS_BEST)
        self.c.set_source_rgb(*[v / 255 for v in bg]); self.c.paint()

    def src(self, col, a=1.0):
        self.c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, clamp(a))

    def path_rr(self, x, y, w, h, r):
        c = self.c; r = max(0, min(r, w / 2, h / 2))
        if r <= 0:
            c.rectangle(x, y, w, h); return
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

    def rect(self, x, y, w, h, col, a=1.0, r=0):
        if a <= 0 or w <= 0 or h <= 0: return
        self.src(col, a); self.path_rr(x, y, w, h, r); self.c.fill()

    def outline(self, x, y, w, h, col, lw=3, a=1.0, r=0):
        if a <= 0: return
        self.src(col, a); self.c.set_line_width(lw); self.path_rr(x + lw / 2, y + lw / 2, w - lw, h - lw, max(0, r - lw / 2)); self.c.stroke()

    def circle(self, x, y, r, col, a=1.0):
        if a <= 0 or r <= 0: return
        self.src(col, a); self.c.arc(x, y, r, 0, 2 * math.pi); self.c.fill()

    def line(self, pts, col, lw=4, a=1.0, frac=1.0):
        """Polyline with square caps and mitre joins, drawn up to `frac` of its length."""
        if a <= 0 or frac <= 0: return
        segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
        left = sum(segs) * clamp(frac); c = self.c
        c.set_line_cap(cairo.LINE_CAP_BUTT); c.set_line_join(cairo.LINE_JOIN_MITER); c.set_line_width(lw); self.src(col, a)
        c.move_to(*pts[0])
        for i, L in enumerate(segs):
            if left <= 0: break
            k = min(1, left / L) if L else 1
            c.line_to(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k); left -= L
        c.stroke()

    def text_w(self, s, size, wt="b"):
        return sum(FONTS[wt][ch][1] for ch in s) * size / 1000

    def text(self, s, x, y, size, col, a=1.0, wt="b", anchor="l"):
        if a <= 0: return
        k = size / 1000; w = self.text_w(s, size, wt)
        ox = x - (w / 2 if anchor == "c" else w if anchor == "r" else 0); c = self.c
        self.src(col, a)
        for ch in s:
            ops, adv = FONTS[wt][ch]
            for op, args in ops:
                if op == "moveTo": c.move_to(ox + args[0][0] * k, y - args[0][1] * k)
                elif op == "lineTo": c.line_to(ox + args[0][0] * k, y - args[0][1] * k)
                elif op == "closePath": c.close_path()
            ox += adv * k
        c.fill()

    def bytes(self):
        return bytes(self.s.get_data())


# ------------------------------------------------------------------ scenes
def platforms(t):
    g = G(INK)
    names = ["Android", "Desktop", "Browser", "Web"]
    cw, gap = 178, 20
    pulse = e(p(t, 0.7, 1.5)); fade = 1 - e(p(t, 2.6, 3.2))
    a_box = e(p(t, 1.45, 1.8)) * fade
    arrivals = 0.0
    for i in range(4):
        x = 64 + i * (cw + gap); cx = x + cw / 2
        g.rect(cx - 7, 116, 14, 124, DIM)
        g.rect(cx - 7, 116, 14, 124 * pulse, CURRENT, fade)
        st = 3.3 + i * 0.45; q = p(t, st, st + 0.7)
        if 0 < q < 1:
            yy = 240 - 22 - (124 - 22) * e(q)
            g.rect(cx - 7, yy, 14, 22, WHITE)
        arrivals = max(arrivals, 1 - p(t, st + 0.7, st + 1.0) if t >= st + 0.7 else 0)
        g.rect(x, 240, cw, 60, CURRENT, a_box, r=16)
        g.outline(x, 240, cw, 60, PAPER, 3, 1 - a_box, r=16)
        g.text(names[i], cx, 279, 23, PAPER, 1 - a_box, "r", "c")
        g.text(names[i], cx, 279, 23, INK, a_box, "r", "c")
    g.rect(64, 56, 772, 60, PAPER, r=16)
    blink = max(1 - p(t, 0.6, 1.2) if t >= 0.6 else 0, arrivals)
    g.rect(88, 77, 18, 18, mix(INK, CURRENT, 0.25 + 0.75 * blink))
    g.text("One API", 450, 96, 28, INK, 1, "b", "c")
    return g


ROWS = [[70, 44, 90], [52, 110, 40], [86, 60, 48], [40, 96, 56]]
CITED = {(1, 1), (3, 1)}


def person(g, cx, top, k=1.0, col=INK):
    """A reviewer: head and flat-cut shoulders, 88 wide and 92 tall at k=1, centred on cx."""
    c = g.c; g.src(col)
    r = 25 * k
    c.arc(cx, top + r, r, 0, 2 * math.pi); c.fill()
    w, h, rr, y0 = 88 * k, 36 * k, 26 * k, top + 56 * k
    c.new_sub_path()
    c.move_to(cx - w / 2, y0 + h); c.line_to(cx - w / 2, y0 + rr)
    c.arc(cx - w / 2 + rr, y0 + rr, rr, math.pi, 1.5 * math.pi)
    c.arc(cx + w / 2 - rr, y0 + rr, rr, 1.5 * math.pi, 2 * math.pi)
    c.line_to(cx + w / 2, y0 + h); c.close_path(); c.fill()


def human(t):
    g = G(CURRENT)
    cy, ch, cwid = 140, 152, 300
    g.outline(536, cy, cwid, ch, INK, 3, 0.32, r=22)              # where approved work goes
    bump = math.sin(math.pi * p(t, 1.5, 2.1)) if 1.5 < t < 2.1 else 0
    slide = e(p(t, 3.5, 4.5))
    out = e(p(t, 4.8, 5.3))
    cx = 64 + 30 * bump + 472 * slide
    if out < 1:                                                    # the drafted message
        g.rect(cx, cy, cwid, ch, WHITE, 1 - out, r=22)
        k = 0
        for ri, row in enumerate(ROWS):
            x = cx + 28
            for ti, wd in enumerate(row):
                grow = eo(p(t, 0.12 + k * 0.11, 0.12 + k * 0.11 + 0.14))
                g.rect(x, cy + 27 + ri * 28, wd * grow, 16, SIGNAL if (ri, ti) in CITED else INK, 1 - out)
                x += wd + 10; k += 1
    g.rect(64, cy, cwid, ch, WHITE, e(p(t, 5.35, 5.9)), r=22)      # a fresh sheet for the next loop
    opened = e(p(t, 3.0, 3.4)) * (1 - e(p(t, 5.0, 5.5)))
    g.rect(443, 122, 14, (cy + ch - 122) * (1 - opened), mix(INK, WHITE, bump))   # the gate
    person(g, 450, 26 - 4 * bump, 1.0)                             # the person who decides
    pop = eo(p(t, 2.45, 2.8)); gone = 1 - e(p(t, 5.0, 5.4))
    if pop > 0 and gone > 0:                                       # their approval
        g.circle(512, 50, 21 * (0.6 + 0.4 * pop), WHITE, pop * gone)
        g.line([(502, 51), (509, 58), (523, 42)], INK, 6, pop * gone, e(p(t, 2.6, 2.95)))
    return g


def latency(t):
    g = G(SIGNAL)
    g.text("you", 64, 128, 25, WHITE, 1, "r")
    g.text("agent", 64, 240, 25, WHITE, 1, "r")
    x0, pitch, slots = 176, 18, 37
    sweep = t / 5.0 * slots
    vis = 1 - e(p(t, 5.0, 5.55))
    turns = [(1, 8, 0, 0.3), (9, 17, 1, 1.1), (21, 25, 0, 2.2), (26, 34, 1, 0.7)]
    for a, b, who, ph in turns:
        for k in range(a, b + 1):
            born = sweep - k
            if born <= 0: continue
            n = b - a + 1; win = math.sin(math.pi * (k - a + 0.5) / n) ** 0.7
            hgt = 14 + 78 * win * (0.45 + 0.55 * abs(math.sin(k * 1.37 + ph)))
            hgt *= eo(clamp(born / 1.2)) * (1 + 0.10 * math.sin(t * 9 + k) * clamp(1 - born / 6))
            yc = 118 if who == 0 else 230
            g.rect(x0 + k * pitch, yc - hgt / 2, 10, hgt, WHITE if who == 0 else CURRENT, vis)
    for j in (8, 25):                                         # the hand-off: no pause between turns
        born = sweep - (j + 0.6)
        if born > 0:
            xx = x0 + j * pitch + 14
            ring = clamp(born / 3)
            g.outline(xx - 5 - 16 * ring, 174 - 5 - 16 * ring, 10 + 32 * ring, 10 + 32 * ring, WHITE, 3, (1 - ring) * vis)
            g.rect(xx - 5, 169, 10, 10, WHITE, eo(clamp(born / 1.0)) * vis)
    hx = x0 + min(sweep, slots) * pitch
    g.rect(hx, 62, 3, 232, WHITE, 0.55 * vis * e(p(t, 0.0, 0.3)))
    return g


def languages(t):
    g = G(INK)
    v = 72.0
    lanes = [(120, CURRENT, [30, 58, 84, 46, 70, 96, 40, 64, 88, 52, 34, 76], "Arabic"),
             (232, PERI, [44, 72, 36, 90, 56, 28, 80, 60, 94, 38, 66, 50], "English")]
    widths = [44, 70, 30, 56, 84, 38]; gap = (432 - sum(widths)) / 6
    for yc, col, hs, name in lanes:
        for k, hgt in enumerate(hs):
            x = 64 - 36 + (k * 36 + v * t) % 432
            g.rect(x, yc - hgt / 2, 14, hgt, col, clamp((x - 50) / 50))
        pos = 0
        for wd in widths:
            x = 520 - 90 + (pos + v * t) % 432
            g.rect(x, yc - 10, wd, 20, col, clamp((836 - (x + wd)) / 50 + 1) if x + wd > 836 - 50 else 1)
            pos += wd + gap
        g.rect(836, yc - 60, 64, 120, INK)                    # clean right edge
    g.rect(380, 64, 140, 224, PAPER, r=30)
    beat = 0.5 + 0.5 * math.sin(2 * math.pi * t / 1.5)
    g.rect(441, 160, 18, 18, mix(INK, CURRENT, beat))
    g.text("model", 450, 214, 24, INK, 1, "b", "c")
    for yc, col, hs, name in lanes:
        g.text(name, 548, yc - 30, 22, col, 1, "r")
    return g


def dialects(t):
    g = G(ULTRA)
    names = ["Chittagonian", "Sylheti", "Noakhailla"]
    ys = [84, 176, 268]
    order = [0, 2, 1]
    seg = int(t // 2) % 3; u = t - 2 * int(t // 2)
    cur, prev = order[seg], order[(seg - 1) % 3]
    act = e(p(u, 0.3, 0.6)) * (1 - e(p(u, 1.7, 2.0)))
    hs = [34, 70, 48, 96, 58, 82]
    for k in range(12):
        x = 64 - 26 + (k * 26 + 78 * t) % 312
        hgt = hs[k % 6]
        a = clamp((x - 52) / 40) * clamp((338 - x) / 40)
        g.rect(x, 176 - hgt / 2, 12, hgt, WHITE, a)
    for i in range(3):
        on = act if i == cur else 0
        pts = [(398, 176), (438, 176), (438, ys[i]), (478, ys[i])]
        g.line(pts, WHITE, 4, 0.35)
        g.line(pts, CURRENT, 8, 1, on)
        g.rect(692, ys[i] - 4, 44, 8, WHITE, 0.35)
        g.rect(692, ys[i] - 5, 44 * on, 10, CURRENT)
        g.rect(478, ys[i] - 30, 214, 60, CURRENT, on, r=16)
        g.outline(478, ys[i] - 30, 214, 60, WHITE, 3, 1 - on, r=16)
        g.text(names[i], 585, ys[i] + 8, 21, WHITE, 1 - on, "r", "c")
        g.text(names[i], 585, ys[i] + 8, 21, INK, on, "r", "c")
    g.rect(736, 54, 100, 244, WHITE, r=22)
    g.rect(777, 150, 18, 18, mix(ULTRA, CURRENT, act))
    g.text("model", 786, 204, 21, INK, 1, "b", "c")
    turn = e(p(u, 0.0, 0.4))
    ang_from = math.atan2(ys[prev] - 176, 66); ang_to = math.atan2(ys[cur] - 176, 66)
    ang = ang_from + (ang_to - ang_from) * turn
    g.circle(372, 176, 28, WHITE)
    g.line([(372 - 14 * math.cos(ang), 176 - 14 * math.sin(ang)), (372 + 18 * math.cos(ang), 176 + 18 * math.sin(ang))], INK, 7)
    return g


SCENES = {"four-platforms": (platforms, 1.9, [1.2, 1.9, 4.2]), "human-in-the-loop": (human, 3.2, [1.2, 1.8, 3.2, 4.1]),
          "under-500-ms": (latency, 4.6, [1.3, 2.6, 4.7]), "two-languages": (languages, 1.0, [0.0, 2.0, 4.1]),
          "dialect-routing": (dialects, 1.0, [1.0, 3.0, 5.0])}


def still(fn, t, path):
    fn(t).s.write_to_png(path)


def render(name, fn, poster_t, out):
    tmp = os.path.join(out, f"{name}.part.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "slow",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", "-an", tmp,
           "-vf", "scale=720:480:flags=lanczos", "-c:v", "libwebp_anim", "-loop", "0", "-quality", "78", "-compression_level", "4", os.path.join(out, f"{name}.webp"),
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libvpx-vp9", "-crf", "34", "-b:v", "0", "-row-mt", "1", "-an", os.path.join(out, f"{name}.webm")]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        pr.stdin.write(fn(i / FPS).bytes())
    pr.stdin.close()
    if pr.wait() != 0:
        raise SystemExit(f"ffmpeg failed for {name}")
    os.replace(tmp, os.path.join(out, f"{name}.mp4"))
    still(fn, poster_t, os.path.join(out, f"{name}-poster.png"))
    print(name, {x: os.path.getsize(os.path.join(out, f"{name}.{x}")) // 1024 for x in ("mp4", "webm", "webp")}, "KB")


if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    only = sys.argv[3:] or list(SCENES)
    for name in only:
        fn, poster_t, keys = SCENES[name]
        if mode == "preview":
            for j, t in enumerate(keys):
                still(fn, t, os.path.join(out, f"{name}-{j}.png"))
        else:
            render(name, fn, poster_t, out)
