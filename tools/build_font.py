"""GRS Signal — a custom monoline display typeface, built from stroke skeletons.

Every glyph is a set of centre-line strokes with squircle corners; the strokes
are expanded to a constant weight, flat-cut at the terminals, and written out
as TrueType outlines. Run:  python3 build_font.py <out_dir>
"""
import math, sys, os
from shapely.geometry import LineString, LinearRing, Polygon, MultiPolygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

UPM, XH, CH, ASC, DESC = 1000, 520, 700, 740, -190
K = 0.64          # corner handle factor: 0.55 = circle, higher = squircle


def fillet(pts, closed, n=26):
    """Round the corners of a polyline. pts: (x, y[, r])."""
    P = [(p[0], p[1], (p[2] if len(p) > 2 else 0)) for p in pts]
    N = len(P)
    out = []
    for i, (x, y, r) in enumerate(P):
        if r <= 0 or (not closed and i in (0, N - 1)):
            out.append((x, y))
            continue
        px, py, _ = P[(i - 1) % N]
        nx, ny, _ = P[(i + 1) % N]
        l1 = math.hypot(px - x, py - y)
        l2 = math.hypot(nx - x, ny - y)
        r = min(r, l1, l2)
        t1 = (x + (px - x) / l1 * r, y + (py - y) / l1 * r)
        t2 = (x + (nx - x) / l2 * r, y + (ny - y) / l2 * r)
        c1 = (t1[0] + (x - t1[0]) * K, t1[1] + (y - t1[1]) * K)
        c2 = (t2[0] + (x - t2[0]) * K, t2[1] + (y - t2[1]) * K)
        for j in range(n + 1):
            t = j / n
            a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t * t; d = t ** 3
            out.append((a * t1[0] + b * c1[0] + c * c2[0] + d * t2[0],
                        a * t1[1] + b * c1[1] + c * c2[1] + d * t2[1]))
    # drop duplicates
    res = [out[0]]
    for p in out[1:]:
        if math.hypot(p[0] - res[-1][0], p[1] - res[-1][1]) > 0.01:
            res.append(p)
    return res


def extend(pts, e0, e1):
    pts = list(pts)
    if e0:
        (x0, y0), (x1, y1) = pts[0], pts[1]
        L = math.hypot(x1 - x0, y1 - y0)
        pts[0] = (x0 - (x1 - x0) / L * e0, y0 - (y1 - y0) / L * e0)
    if e1:
        (x0, y0), (x1, y1) = pts[-1], pts[-2]
        L = math.hypot(x1 - x0, y1 - y0)
        pts[-1] = (x0 - (x1 - x0) / L * e1, y0 - (y1 - y0) / L * e1)
    return pts


class Face:
    def __init__(self, S):
        self.S = S
        self.glyphs = {}     # name -> (advance, geometry)
        self.cmap = {}

    # ---- stroke helpers -------------------------------------------------
    def stroke(self, pts, closed=False, ext=(0, 0)):
        S = self.S
        line = fillet(pts, closed)
        if closed:
            return LinearRing(line).buffer(S / 2, join_style="mitre", mitre_limit=6)
        if isinstance(ext, (int, float)):
            ext = (ext, ext)
        line = extend(line, ext[0], ext[1])
        return LineString(line).buffer(S / 2, cap_style="flat", join_style="mitre", mitre_limit=6)

    def add(self, name, char, parts, y=(0, CH), xclip=None, lsb=50, rsb=50, adv=None):
        geom = unary_union(parts)
        S = self.S
        x0, x1 = (-1e4, 1e4)
        if xclip is not None:
            x0, x1 = xclip[0] - S / 2, xclip[1] + S / 2
        geom = geom.intersection(box(x0, y[0], x1, y[1]))
        minx, _, maxx, _ = geom.bounds
        geom = affinity.translate(geom, xoff=lsb - minx)
        advance = (maxx - minx) + lsb + rsb if adv is None else adv
        if adv is not None:   # centre in a fixed advance
            geom = affinity.translate(geom, xoff=(adv - (maxx - minx)) / 2 - lsb)
        self.glyphs[name] = (round(advance), geom)
        if char:
            self.cmap[ord(char)] = name

    # ---- the alphabet ---------------------------------------------------
    def build(self):
        S = self.S
        B, X, C, A, D = S / 2, XH - S / 2, CH - S / 2, ASC - S / 2, DESC + S / 2
        h, hx = C - B, X - B
        M, m = (B + C) / 2, (B + X) / 2
        E = S                       # extension used before clipping
        st, rd, dg, op = 66, 50, 22, 34      # side bearings: straight, round, diagonal, open
        s, add = self.stroke, self.add
        cap, xh, asc, dsc = (0, CH), (0, XH), (0, ASC), (DESC, XH)

        def W(outer):
            return outer - S

        def rr(w, hh, f=0.45):
            return min(w, hh) * f

        # ---------- capitals ----------
        w = W(610); ya = B + 0.27 * h; xl = (ya - B) / (C + 0.3 * S - B) * (w / 2)
        add("A", "A", [s([(0, B), (w / 2, C + 0.3 * S), (w, B)], ext=E), s([(xl, ya), (w - xl, ya)])], cap, lsb=dg, rsb=dg)

        w = W(520); r = (C - M) / 2; wu = w - 0.07 * w
        add("B", "B", [s([(0, 0), (0, CH)]), s([(0, C), (wu, C, r), (wu, M, r), (0, M)]),
                        s([(0, M), (w, M, r), (w, B, r), (0, B)])], cap, lsb=st, rsb=rd)

        w = W(530); r = rr(w, h); rt = r * 0.72; e = 10
        add("C", "C", [s([(w, C - rt - e), (w, C, rt), (0, C, r), (0, B, r), (w, B, rt), (w, B + rt + e)])], cap, lsb=rd, rsb=op)

        w = W(555); r = rr(w, h, 0.47)
        add("D", "D", [s([(0, B), (0, C), (w, C, r), (w, B, r)], closed=True)], cap, lsb=st, rsb=rd)

        w = W(470)
        add("E", "E", [s([(w + S / 2, C), (0, C), (0, B), (w + S / 2, B)]), s([(0, M), (0.84 * w + S / 2, M)])], cap, lsb=st, rsb=op)
        w = W(450)
        add("F", "F", [s([(w + S / 2, C), (0, C), (0, 0)]), s([(0, M), (0.84 * w + S / 2, M)])], cap, lsb=st, rsb=dg)

        w = W(555); r = rr(w, h); rt = r * 0.72
        add("G", "G", [s([(w, C - rt - e), (w, C, rt), (0, C, r), (0, B, r), (w, B, r), (w, M - 0.02 * h), (0.5 * w, M - 0.02 * h)])], cap, lsb=rd, rsb=st - 8)

        w = W(555)
        add("H", "H", [s([(0, 0), (0, CH)]), s([(w, 0), (w, CH)]), s([(0, M), (w, M)])], cap, lsb=st, rsb=st)
        add("I", "I", [s([(0, 0), (0, CH)])], cap, lsb=st + 6, rsb=st + 6)

        w = W(405); r = w / 1.78
        add("J", "J", [s([(w, CH), (w, B, r), (0, B, r * 0.72), (0, B + r * 0.72 + e)])], cap, lsb=op, rsb=st)

        w = W(540); kx = S * 0.55
        add("K", "K", [s([(0, 0), (0, CH)]), s([(w, C + 0.2 * S), (kx, M + 0.03 * h), (w, B - 0.2 * S)], ext=E)], cap, lsb=st, rsb=dg)

        w = W(430)
        add("L", "L", [s([(0, CH), (0, B), (w + S / 2, B)])], cap, lsb=st, rsb=dg)

        w = W(690)
        add("M", "M", [s([(0, 0), (0, CH)]), s([(w, 0), (w, CH)]),
                        s([(0, C + 0.2 * S), (w / 2, B + 0.2 * h), (w, C + 0.2 * S)], ext=E)], cap, xclip=(0, w), lsb=st, rsb=st)

        w = W(575)
        add("N", "N", [s([(0, 0), (0, CH)]), s([(w, 0), (w, CH)]), s([(0, C), (w, B)], ext=E)], cap, xclip=(0, w), lsb=st, rsb=st)

        w = W(565); r = rr(w, h)
        O = lambda w, r, b=B, t=C: s([(0, b, r), (0, t, r), (w, t, r), (w, b, r)], closed=True)
        add("O", "O", [O(w, r)], cap, lsb=rd, rsb=rd)

        w = W(505); M2 = B + 0.42 * h; r = (C - M2) / 2
        add("P", "P", [s([(0, 0), (0, CH)]), s([(0, C), (w, C, r), (w, M2, r), (0, M2)])], cap, lsb=st, rsb=rd - 6)

        w = W(565); r = rr(w, h)
        add("Q", "Q", [O(w, r), s([(0.56 * w, B + 0.24 * h), (w + 0.04 * w, B - 0.1 * h)])], (-S * 0.62, CH), lsb=rd, rsb=rd - 10)

        w = W(525); r = (C - M2) / 2
        add("R", "R", [s([(0, 0), (0, CH)]), s([(0, C), (w, C, r), (w, M2, r), (0, M2)]),
                        s([(0.42 * w, M2), (w + 0.02 * w, B)], ext=(0, E))], cap, lsb=st, rsb=dg + 6)

        w = W(505); r = (C - M) / 2; rt = r * 0.82; e = 8
        add("S", "S", [s([(w, C - rt - e), (w, C, rt), (0, C, r), (0, M, r), (w, M, r), (w, B, r), (0, B, rt), (0, B + rt + e)])], cap, lsb=rd, rsb=rd)

        w = W(510)
        add("T", "T", [s([(-S / 2, C), (w + S / 2, C)]), s([(w / 2, 0), (w / 2, C)])], cap, lsb=dg + 8, rsb=dg + 8)

        w = W(545); r = rr(w, h)
        add("U", "U", [s([(0, CH), (0, B, r), (w, B, r), (w, CH)])], cap, lsb=st - 4, rsb=st - 4)

        w = W(590)
        add("V", "V", [s([(0, C), (w / 2, B - 0.3 * S), (w, C)], ext=E)], cap, lsb=dg, rsb=dg)
        w = W(850)
        add("W", "W", [s([(0, C), (0.26 * w, B - 0.3 * S), (0.5 * w, C + 0.3 * S), (0.74 * w, B - 0.3 * S), (w, C)], ext=E)], cap, lsb=dg, rsb=dg)
        w = W(560)
        add("X", "X", [s([(0, C), (w, B)], ext=E), s([(0, B), (w, C)], ext=E)], cap, lsb=dg, rsb=dg)
        w = W(570); my = B + 0.44 * h
        add("Y", "Y", [s([(0, C), (w / 2, my), (w / 2, 0)], ext=(E, 0)), s([(w, C), (w / 2, my), (w / 2, 0)], ext=(E, 0))], cap, lsb=dg, rsb=dg)
        w = W(505)
        add("Z", "Z", [s([(-S / 2, C), (w + S / 2, C)]), s([(-S / 2, B), (w + S / 2, B)]), s([(w, C), (0, B)], ext=E)], cap, xclip=(0, w), lsb=op, rsb=op)

        # ---------- lowercase ----------
        w = W(455); r = rr(w, hx, 0.46); rt = r * 0.72; e = 8; y1 = B + 0.56 * hx; rb = (y1 - B) / 2
        add("a", "a", [s([(0.04 * w, X - rt - e), (0.04 * w, X, rt), (w, X, r), (w, 0)]),
                        s([(w, y1), (0, y1, rb), (0, B, rb), (w, B)])], xh, lsb=rd, rsb=st)

        w = W(485); r = rr(w, hx, 0.46)
        bowlR = lambda w, r: s([(0, B), (0, X), (w, X, r), (w, B, r)], closed=True)   # stem at left
        bowlL = lambda w, r: s([(w, B), (w, X), (0, X, r), (0, B, r)], closed=True)   # stem at right
        add("b", "b", [s([(0, 0), (0, ASC)]), bowlR(w, r)], asc, lsb=st, rsb=rd)

        w = W(435); r = rr(w, hx, 0.46); rt = r * 0.72
        add("c", "c", [s([(w, X - rt - e), (w, X, rt), (0, X, r), (0, B, r), (w, B, rt), (w, B + rt + e)])], xh, lsb=rd, rsb=op)

        w = W(485); r = rr(w, hx, 0.46)
        add("d", "d", [s([(w, 0), (w, ASC)]), bowlL(w, r)], asc, lsb=rd, rsb=st)

        w = W(465); r = rr(w, hx, 0.46); rt = r * 0.72
        add("e", "e", [s([(0, m), (w, m), (w, X, r), (0, X, r), (0, B, r), (w, B, rt), (w, B + rt + e)])], xh, lsb=rd, rsb=rd)

        w = W(330); sx = 0.36 * w; rf = (w - sx) * 0.95
        add("f", "f", [s([(sx, 0), (sx, A, rf), (w + S / 2, A)]), s([(-S / 2, X), (w + S / 2, X)])], asc, lsb=dg + 6, rsb=dg)

        w = W(485); r = rr(w, hx, 0.46); rt = r * 0.72
        add("g", "g", [bowlL(w, r), s([(w, X), (w, D, r), (0.04 * w, D, rt), (0.04 * w, D + rt + e)])], dsc, lsb=rd, rsb=st)

        w = W(465); r = rr(w, hx, 0.5)
        add("h", "h", [s([(0, 0), (0, ASC)]), s([(0, X), (w, X, r), (w, 0)])], asc, lsb=st, rsb=st)

        dot = lambda x: s([(x, XH + 92), (x, XH + 92 + S)])
        add("i", "i", [s([(0, 0), (0, XH)]), dot(0)], asc, lsb=st + 4, rsb=st + 4)

        w = W(250); r = w * 0.95
        add("j", "j", [s([(w, XH), (w, D, r), (-S / 2, D)]), dot(w)], (DESC, ASC), lsb=-10, rsb=st + 4)

        w = W(445); kx = S * 0.55
        add("k", "k", [s([(0, 0), (0, ASC)]), s([(w, X + 0.2 * S), (kx, m + 0.02 * hx), (w, B - 0.2 * S)], ext=E)], asc, lsb=st, rsb=dg)

        w = W(215); r = w * 0.9
        add("l", "l", [s([(0, ASC), (0, B, r), (w + S / 2, B)])], asc, lsb=st, rsb=dg + 4)

        w = W(735); r = rr(w / 2, hx, 0.5)
        add("m", "m", [s([(0, 0), (0, XH)]), s([(0, X), (w / 2, X, r), (w / 2, 0)]), s([(w / 2, X), (w, X, r), (w, 0)])], xh, lsb=st, rsb=st)

        w = W(465); r = rr(w, hx, 0.5)
        add("n", "n", [s([(0, 0), (0, XH)]), s([(0, X), (w, X, r), (w, 0)])], xh, lsb=st, rsb=st)

        w = W(490); r = rr(w, hx, 0.46)
        add("o", "o", [O(w, r, B, X)], xh, lsb=rd, rsb=rd)

        w = W(485); r = rr(w, hx, 0.46)
        add("p", "p", [s([(0, DESC), (0, X + S / 2)]), bowlR(w, r)], dsc, lsb=st, rsb=rd)
        add("q", "q", [s([(w, DESC), (w, X + S / 2)]), bowlL(w, r)], dsc, lsb=rd, rsb=st)

        w = W(310); rt = w * 0.62
        add("r", "r", [s([(0, 0), (0, XH)]), s([(0, X), (w, X, rt), (w, X - rt - e)])], xh, lsb=st, rsb=dg + 2)

        w = W(425); r = (X - m) / 2; rt = r * 0.86; e = 6
        add("s", "s", [s([(w, X - rt - e), (w, X, rt), (0, X, r), (0, m, r), (w, m, r), (w, B, r), (0, B, rt), (0, B + rt + e)])], xh, lsb=rd, rsb=rd)

        w = W(325); sx = 0.34 * w; r = (w - sx) * 0.9
        add("t", "t", [s([(sx, XH + 168), (sx, B, r), (w + S / 2, B)]), s([(-S / 2, X), (w + S / 2, X)])], asc, lsb=dg + 6, rsb=dg + 6)

        w = W(465); r = rr(w, hx, 0.5)
        add("u", "u", [s([(0, XH), (0, B, r), (w, B)]), s([(w, 0), (w, XH)])], xh, lsb=st, rsb=st)

        w = W(470)
        add("v", "v", [s([(0, X), (w / 2, B - 0.3 * S), (w, X)], ext=E)], xh, lsb=dg, rsb=dg)
        w = W(700)
        add("w", "w", [s([(0, X), (0.26 * w, B - 0.3 * S), (0.5 * w, X + 0.3 * S), (0.74 * w, B - 0.3 * S), (w, X)], ext=E)], xh, lsb=dg, rsb=dg)
        w = W(455)
        add("x", "x", [s([(0, X), (w, B)], ext=E), s([(0, B), (w, X)], ext=E)], xh, lsb=dg, rsb=dg)
        w = W(470); xd = w - (X - D) * (w / 2) / (X - B)
        add("y", "y", [s([(w, X), (xd, D)], ext=E), s([(0, X), (w / 2, B)], ext=(E, 0))], dsc, lsb=dg, rsb=dg)
        w = W(425)
        add("z", "z", [s([(-S / 2, X), (w + S / 2, X)]), s([(-S / 2, B), (w + S / 2, B)]), s([(w, X), (0, B)], ext=E)], xh, xclip=(0, w), lsb=op, rsb=op)

        # ---------- figures (lining, on a shared advance) ----------
        FA = 560
        w = W(480); r = rr(w, h, 0.47)
        add("zero", "0", [O(w, r)], cap, adv=FA)
        w = W(260)
        add("one", "1", [s([(w, 0), (w, CH)]), s([(0, C - 0.2 * h), (w, C + 0.12 * h)], ext=(0, E))], cap, xclip=(-40, w), adv=FA)
        w = W(470); r = (C - M) / 2; rt = r * 0.82; e = 8
        add("two", "2", [s([(0, C - rt - e), (0, C, rt), (w, C, r), (w, M, r), (0, M, r), (0, B), (w + S / 2, B)])], cap, adv=FA)
        add("three", "3", [s([(0, C - rt - e), (0, C, rt), (w, C, r), (w, M, r), (0.3 * w, M)]),
                            s([(0.3 * w, M), (w, M, r), (w, B, r), (0, B, rt), (0, B + rt + e)])], cap, adv=FA)
        w = W(500); yb = B + 0.3 * h; sx = 0.74 * w
        add("four", "4", [s([(sx, 0), (sx, CH)]), s([(-S / 2, yb), (w + S / 2, yb)]), s([(sx, C), (0, yb)], ext=E)], cap, xclip=(0, w), adv=FA)
        w = W(470); y5 = B + 0.56 * h; r5 = (y5 - B) / 2
        add("five", "5", [s([(0.92 * w + S / 2, C), (0, C), (0, y5), (w, y5, r5), (w, B, r5), (0, B, rt), (0, B + rt + e)])], cap, adv=FA)
        r = rr(w, h, 0.47); y6 = B + 0.58 * h; r6 = (y6 - B) / 2
        add("six", "6", [s([(w, C - rt - e), (w, C, rt), (0, C, r), (0, B, r6), (w, B, r6), (w, y6, r6), (0, y6)])], cap, adv=FA)
        add("seven", "7", [s([(-S / 2, C), (w + S / 2, C)]), s([(w, C), (0.24 * w, B)], ext=E)], cap, xclip=(0, w), adv=FA)
        r8 = (C - M) / 2; i8 = 0.045 * w
        add("eight", "8", [s([(i8, M, r8), (i8, C, r8), (w - i8, C, r8), (w - i8, M, r8)], closed=True),
                            s([(0, B, r8), (0, M, r8), (w, M, r8), (w, B, r8)], closed=True)], cap, adv=FA)
        y9 = C - 0.58 * h; r9 = (C - y9) / 2
        add("nine", "9", [s([(0, B + rt + e), (0, B, rt), (w, B, r), (w, C, r9), (0, C, r9), (0, y9, r9), (w, y9)])], cap, adv=FA)

        # ---------- punctuation and signs ----------
        pd = lambda x, y0: s([(x, y0), (x, y0 + S)])
        add("space", " ", [], cap, adv=250) if False else None
        add("period", ".", [pd(0, 0)], cap, lsb=op + 8, rsb=op + 8)
        add("comma", ",", [pd(0, 0), s([(S * 0.1, S * 0.5), (-S * 0.42, -S * 1.1)])], (-150, CH), lsb=op, rsb=op + 8)
        add("colon", ":", [pd(0, 0), pd(0, XH - S)], cap, lsb=op + 8, rsb=op + 8)
        add("semicolon", ";", [pd(0, 0), s([(S * 0.1, S * 0.5), (-S * 0.42, -S * 1.1)]), pd(0, XH - S)], (-150, CH), lsb=op, rsb=op + 8)
        add("exclam", "!", [pd(0, 0), s([(0, S * 1.8), (0, C + S / 2)])], cap, lsb=st, rsb=st)
        w = W(410); r = min(w * 0.44, 0.24 * h); rt = r * 0.8; yq = B + 0.47 * h; r2 = w / 4 - 1
        add("question", "?", [s([(0, C - rt - 8), (0, C, rt), (w, C, r), (w, yq, r2), (w / 2, yq, r2), (w / 2, S * 1.85)]), pd(w / 2, 0)], cap, lsb=op, rsb=rd)
        add("quotesingle", "'", [s([(0, CH - 230), (0, CH)])], cap, lsb=op, rsb=op)
        add("quotedbl", '"', [s([(0, CH - 230), (0, CH)]), s([(S * 1.7, CH - 230), (S * 1.7, CH)])], cap, lsb=op, rsb=op)
        add("quoteright", "\u2019", [s([(S * 0.2, CH - 40), (-S * 0.35, CH - 250)]), pd(0, CH - S)], cap, lsb=op, rsb=op)
        add("hyphen", "-", [s([(0, m), (230, m)])], cap, lsb=op + 6, rsb=op + 6)
        add("endash", "\u2013", [s([(0, m), (400, m)])], cap, lsb=op, rsb=op)
        add("emdash", "\u2014", [s([(0, m), (720, m)])], cap, lsb=op, rsb=op)
        add("underscore", "_", [s([(0, -S), (480, -S)])], (-200, CH), lsb=0, rsb=0)
        add("slash", "/", [s([(0, D + 60), (300, A)], ext=E)], (DESC + 60, ASC), lsb=dg, rsb=dg)
        w = 150
        add("parenleft", "(", [s([(w, ASC), (0, ASC, w * 1.5), (0, DESC + 40, w * 1.5), (w, DESC + 40)])], (DESC + 40 - S, ASC + S), xclip=(0, w - S / 2), lsb=op + 10, rsb=op)
        add("parenright", ")", [s([(0, ASC), (w, ASC, w * 1.5), (w, DESC + 40, w * 1.5), (0, DESC + 40)])], (DESC + 40 - S, ASC + S), xclip=(S / 2, w), lsb=op, rsb=op + 10)
        add("plus", "+", [s([(0, M), (380, M)]), s([(190, M - 190), (190, M + 190)])], cap, lsb=op + 10, rsb=op + 10)
        add("equal", "=", [s([(0, M - 95), (380, M - 95)]), s([(0, M + 95), (380, M + 95)])], cap, lsb=op + 10, rsb=op + 10)
        add("less", "<", [s([(360, M + 220), (0, M), (360, M - 220)], ext=0)], cap, lsb=op, rsb=op)
        add("greater", ">", [s([(0, M + 220), (360, M), (0, M - 220)], ext=0)], cap, lsb=op, rsb=op)
        ro = 62 if S > 90 else 70
        ring = lambda cx, cy: s([(cx - ro, cy - 90, 60), (cx - ro, cy + 90, 60), (cx + ro, cy + 90, 60), (cx + ro, cy - 90, 60)], closed=True)
        add("percent", "%", [ring(ro, C - 90), ring(560 - ro, B + 90), s([(110, B), (450, C)], ext=E)], cap, lsb=op, rsb=op)
        w = W(590); r1 = min(0.145 * h, 0.25 * w); r2 = 0.17 * h
        add("ampersand", "&", [s([(w, B - 0.1 * S), (0.15 * w, B + 0.70 * h, r1), (0.15 * w, C, r1), (0.66 * w, C, r1), (0.66 * w, B + 0.66 * h, r1),
                                  (0, B + 0.36 * h, r2), (0, B, r2), (0.64 * w, B, r2), (w, B + 0.42 * h)], ext=(E, 0))], cap, lsb=rd, rsb=dg + 4)
        add("quotedblleft", "\u201c", [s([(-S * 0.2, CH - 40), (S * 0.35, CH - 250)]), s([(S * 1.5, CH - 40), (S * 2.05, CH - 250)])], cap, lsb=op, rsb=op)
        add("quotedblright", "\u201d", [s([(S * 0.2, CH - 40), (-S * 0.35, CH - 250)]), s([(S * 1.9, CH - 40), (S * 1.35, CH - 250)])], cap, lsb=op, rsb=op)
        add("bar", "|", [s([(0, DESC + 40), (0, ASC)])], (DESC, ASC), lsb=st + 10, rsb=st + 10)
        add("numbersign", "#", [s([(150, B), (230, C)], ext=E), s([(370, B), (450, C)], ext=E), s([(20, M - 100), (540, M - 100)]), s([(50, M + 100), (570, M + 100)])], cap, lsb=op, rsb=op)
        add("periodcentered", "\u00b7", [pd(0, m - S / 2)], cap, lsb=op + 30, rsb=op + 30)
        add("multiply", "\u00d7", [s([(0, M - 170), (340, M + 170)]), s([(0, M + 170), (340, M - 170)])], cap, lsb=op + 10, rsb=op + 10)
        add("arrowright", "\u2192", [s([(0, M), (560, M)]), s([(340, M + 220), (560, M), (340, M - 220)])], cap, lsb=op + 10, rsb=op + 10)
        self.glyphs["space"] = (255, Polygon())
        self.cmap[0x20] = "space"
        self.cmap[0xA0] = "space"
        self.glyphs[".notdef"] = (500, box(60, 0, 440, CH).difference(box(60 + S * 0.6, S * 0.6, 440 - S * 0.6, CH - S * 0.6)))


KERN = """
languagesystem DFLT dflt; languagesystem latn dflt;
@round_l = [o c d e g q a O C G Q zero];
@low = [a c d e g o q s];
feature kern {
  pos A [V W Y T v w y] -46; pos [V W Y] A -46; pos T A -40; pos A T -40;
  pos [T Y] @low -52; pos [V W] @low -30; pos [T V W Y] [period comma] -70;
  pos [F P] [period comma] -80; pos [F P] A -34; pos L [T V W Y] -56; pos L [v w y] -30;
  pos K [O C G Q o e c v w y] -20; pos k [o e c] -14; pos R [T V W Y] -14;
  pos r [period comma] -60; pos r [a o e c d g q] -8; pos [v w y] [period comma] -50;
  pos [v w y] [a o e c] -10; pos f [period comma] -30; pos [o e b p] [v w y x] -8;
  pos t [o e c] -6; pos slash slash -90; pos [f t] f -4; pos seven [period comma four] -50;
} kern;
"""


def to_glyph(geom):
    pen = TTGlyphPen(None)
    if geom.is_empty:
        return pen.glyph()
    polys = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    for poly in polys:
        if poly.is_empty or poly.area < 4:
            continue
        poly = poly.simplify(0.18, preserve_topology=True)
        poly = orient(poly, sign=-1.0)          # exterior clockwise, holes counter-clockwise
        for ring in [poly.exterior] + list(poly.interiors):
            pts = [(round(x), round(y)) for x, y in list(ring.coords)[:-1]]
            ded = [pts[0]]
            for p in pts[1:]:
                if p != ded[-1]:
                    ded.append(p)
            if len(ded) > 1 and ded[0] == ded[-1]:
                ded.pop()
            if len(ded) < 3:
                continue
            pen.moveTo(ded[0])
            for p in ded[1:]:
                pen.lineTo(p)
            pen.closePath()
    return pen.glyph()


def make(S, style, weight, out_dir):
    f = Face(S); f.build()
    order = [".notdef", "space"] + [g for g in f.glyphs if g not in (".notdef", "space")]
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(f.cmap)
    glyphs = {n: to_glyph(f.glyphs[n][1]) for n in order}
    fb.setupGlyf(glyphs)
    metrics = {}
    for n in order:
        adv, geom = f.glyphs[n]
        metrics[n] = (adv, round(geom.bounds[0]) if not geom.is_empty else 0)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-260, lineGap=0)
    fam = "GRS Signal"
    fb.setupNameTable({"familyName": fam, "styleName": style,
                       "uniqueFontIdentifier": f"GRS Signal {style} 1.000",
                       "fullName": f"{fam} {style}", "psName": f"GRSSignal-{style}",
                       "version": "Version 1.000",
                       "designer": "Drawn for Golam Robbanie Sajib",
                       "licenseDescription": "Custom typeface made for grsajib.dev. All rights reserved by Golam Robbanie Sajib."})
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=900, usWinDescent=260,
                sxHeight=XH, sCapHeight=CH, usWeightClass=weight, fsSelection=0x40 if weight < 600 else 0x20,
                achVendID="GRS ")
    fb.setupPost(underlinePosition=-110, underlineThickness=S // 2)
    font = fb.font
    font["head"].macStyle = 0 if weight < 600 else 1
    from fontTools.ttLib import newTable
    gasp = newTable("gasp"); gasp.gaspRange = {0xFFFF: 0x000F}; font["gasp"] = gasp
    addOpenTypeFeaturesFromString(font, KERN)
    ttf = os.path.join(out_dir, f"GRSSignal-{style}.ttf")
    font.save(ttf)
    font.flavor = "woff2"
    font.save(os.path.join(out_dir, f"GRSSignal-{style}.woff2"))
    npts = sum(len(g.coordinates) for g in glyphs.values() if hasattr(g, "coordinates"))
    print(style, "S=%d" % S, len(order), "glyphs", npts, "points", os.path.getsize(ttf), "bytes ttf",
          os.path.getsize(ttf.replace(".ttf", ".woff2")), "bytes woff2")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    make(72, "Regular", 400, out)
    make(108, "Bold", 700, out)
