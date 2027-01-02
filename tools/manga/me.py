# ---- Sajib himself: shape, hair, glasses and clothes, drawn from his photos ----
import numpy as np
def sstep(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def gs(d, r): return np.exp(-(d/r)**2)
def likeness(P):
    """P: points round the head bone, x his right, y forward, z up. Leaner and longer, firm jaw, real nose, eyes a little smaller"""
    P = P.copy(); x, y, z = P[:, 0].copy(), P[:, 1].copy(), P[:, 2].copy(); front = sstep(.015, .06, y)
    for s in (-1, 1):                                                   # eyes
        cx, cz = s*.0425, .0555; g = np.exp(-(((x-cx)/.040)**4+((z-cz)/.030)**4))*front; P[:, 0] += (cx-x)*.07*g; P[:, 2] += (cz-.0015-z)*.16*g
    low = sstep(.015, -.045, z); P[:, 2] -= .0085*low                     # longer chin
    jaw = sstep(.02, -.012, z)*sstep(-.056, -.030, z); P[:, 0] *= 1+.085*jaw   # squarer jaw
    P[:, 0] *= 1+.38*sstep(-.022, -.050, z)*front                          # a broad chin
    ck = np.exp(-((z-.022)/.022)**2)*sstep(.0, .05, y)*sstep(.03, .07, np.abs(x)); P[:, 0] *= 1-.035*ck   # leaner cheek
    P[:, 1] += .004*low*front
    n = np.exp(-((x/.015)**2+((z-.016)/.014)**2))*front; P[:, 1] -= .0035*n; P[:, 2] -= .0030*n; P[:, 0] *= 1+.42*n   # rounder, lower nose tip, wider wings
    br = np.exp(-((x/.011)**2+((z-.043)/.018)**2))*front; P[:, 1] += .0078*br     # a straight bridge
    return P
C0 = np.array((0., -.014, .104))
def skull(p, off=0.):
    """nearest point on his skull, lifted by off"""
    x, y, z = p; rf, rb, rx, rz = .113, .116, .1000, .112
    if z >= C0[2]: v = np.array((x, y-C0[1], z-C0[2])); r = np.array((rx, rf if v[1] > 0 else rb, rz)); s = 1/max(1e-6, np.sqrt(((v/r)**2).sum())); q = C0+v*s; n = v*s/r**2
    else:
        t = float(sstep(.100, -.050, z)); R = np.array((rx*(1-.42*t), (rf if y-C0[1] > 0 else rb*(1-.50*t)))); v = np.array((x, y-C0[1])); s = 1/max(1e-6, np.sqrt(((v/R)**2).sum())); q = np.array((v[0]*s, C0[1]+v[1]*s, z)); n = np.array((v[0]*s/R[0]**2, v[1]*s/R[1]**2, -3.5*t))
    n = n/np.linalg.norm(n); return q+n*off, n
EDGE = [(-180, -.034), (-150, -.030), (-128, -.006), (-112, .060), (-100, .092), (-90, .094), (-80, .070), (-72, .044), (-66, .060), (-58, .086), (-44, .102), (-30, .108), (-16, .106), (-4, .101), (10, .095), (26, .089), (42, .085), (54, .080), (62, .068), (72, .044), (80, .070), (90, .094), (100, .092), (112, .060), (128, -.006), (150, -.030), (180, -.034)]
def edge(a): return float(np.interp(math.degrees(a), [e[0] for e in EDGE], [e[1] for e in EDGE]))
def my_hair(hero):
    """short, thick, straight: parted on his left, swept across the forehead to his right, clipped close at the back and sides"""
    r = np.random.RandomState(12); verts, faces, cols, shine, own = [], [], [], [], []; DK, SH = (.0085, .0078, .0125), (.060, .095, .26); part = -.036
    def flow(p):
        x, y, z = p; top = float(sstep(.135, .19, z)); f = float(sstep(-.02, .06, y)); dn = float(sstep(.045, .088, y)); a = np.array((.95-.18*dn, .34, -.50-.55*dn)) if x > part else np.array((-.75, .45, -.80-.5*dn)); u = np.array((x*6, (y+.045)*6, -.35)); b = u/np.linalg.norm(u); d = a*f+b*(1-f); side = float(sstep(.070, .092, abs(x))); return d*(1-side*(1-top))+np.array((0, .16, -1.))*side*(1-top)
    def lock(root, wid, th, l0, l1, seed, L=.060, stop=0., tip=3.2):
        q = np.random.RandomState(seed); p = np.array(root, float); path = []; curl = q.normal(0, .06, 3)
        for n in range(int(L/.004)):
            s, nn = skull(p); path.append((s, nn)); d = flow(s)+curl; d -= nn*d.dot(nn); d /= max(np.linalg.norm(d), 1e-6); p = s+d*.004; az = math.atan2(s[0], s[1]-C0[1])
            if s[2] < edge(az)+stop: break
        m = len(path)
        if m < 4: return
        o = len(verts); N = 8; K = max(7, min(16, m)); ks = np.linspace(0, m-1, K).round().astype(int); j0 = q.uniform(-.006, .006)
        for j, k in enumerate(ks):
            s, nn = path[k]; t = j/(K-1); a = path[max(k-1, 0)][0]; b = path[min(k+1, m-1)][0]; tg = (b-a)/max(np.linalg.norm(b-a), 1e-6); sd = np.cross(tg, nn); sd /= max(np.linalg.norm(sd), 1e-6); hi = float(sstep(.09, .19, s[2])); up = (l0+(l1-l0)*t**.8)*(.45+.55*hi)+.0125*hi; w = wid*(.62+.38*min(1, t*3))*max(0, 1-t**tip)**(.75 if tip > 3 else 1)+.0005; h = th*max(0, 1-t**4)+.0005; c = s+nn*up
            for a_ in range(N): an = 2*math.pi*a_/N; u = math.cos(an); verts.append(tuple(c+sd*u*w+nn*math.sin(an)*h)); shine.append((1-abs(u))*.75+.25-abs(s[2]-.176-j0-.010*math.sin(math.atan2(s[0], s[1]+.01)*2))/(.0105+.006*(seed % 3)) if math.sin(an) > -.2 else -1)
        for j in range(K-1):
            for a_ in range(N): faces.append((o+j*N+a_, o+j*N+(a_+1) % N, o+(j+1)*N+(a_+1) % N, o+(j+1)*N+a_))
        faces.append(tuple(range(o, o+N))[::-1]); faces.append(tuple(range(o+(K-1)*N, o+K*N))); own.append((seed, len(faces)))
    sd = 0
    for k, th in enumerate(range(126, 6, -20)):                             # shingled rows, from the neck up
        t = math.radians(th); n = max(7, int(round(2*math.pi*math.sin(t)*.108/.0094)))
        for i in range(n):
            a = 2*math.pi*(i+.5*(k % 2)+r.uniform(-.4, .4))/n-math.pi; s, _ = skull(C0+np.array((math.sin(a)*math.sin(t)*.1, math.cos(a)*math.sin(t)*.11-.02*math.cos(t), math.cos(t)*.116))); s, _ = skull(s+np.array((0, 0, r.uniform(-.014, .014)))); az = math.atan2(s[0], s[1]-C0[1])
            if s[2] < edge(az)+.014: continue
            sd += 1; lock(s, r.uniform(.0052, .0082), .0022, .0012, r.uniform(.0035, .0062), sd, r.uniform(.060, .105), r.uniform(-.007, .004))
    for i in range(26):                                                     # the fringe, drawn across from the part
        t = i/25; s, _ = skull(np.array((part+.004+.105*t, .050+.028*math.sin(t*2.6)-.05*t*t, .205-.030*t*t))); sd += 1; lock(s, r.uniform(.0060, .0088), .0026, .004+.0015*(i % 2), .0105, sd, .190, -.029-.012*t+r.uniform(-.009, .004), 1.9)
    for i in range(7): s, _ = skull(np.array((part-.004-.008*i, .056-.005*i, .202-.003*i))); sd += 1; lock(s, .0098, .0028, .004, .0110, sd, .16, -.024+r.uniform(-.006, .004), 1.9)
    for sg in (-1, 1):                                                      # sideburns
        for k in range(4): s, _ = skull(np.array((sg*.1, .022+.0055*k, .100))); sd += 1; lock(s, .0056, .0022, .0015, .0030, sd, .07, .003*abs(k-1.5))
    o = len(verts); nA, nZ = 72, 30                                         # the cap under it all
    for j in range(nZ+1):
        for i in range(nA):
            a = 2*math.pi*i/nA-math.pi; ze = edge(a)+.009; z = ze+(.2155-ze)*(j/nZ)**.8
            if z >= C0[2]: k = math.sqrt(max(0, 1-((z-C0[2])/.112)**2)); p = np.array((math.sin(a)*.1*k+1e-5, C0[1]+math.cos(a)*.115*k, z))
            else: p = np.array((math.sin(a)*.1, C0[1]+math.cos(a)*.115, z))
            s, n = skull(p); verts.append(tuple(s+n*(.0015+.0125*float(sstep(.09, .19, z))))); shine.append(-1)
    for j in range(nZ):
        for i in range(nA): faces.append((o+j*nA+i, o+j*nA+(i+1) % nA, o+(j+1)*nA+(i+1) % nA, o+(j+1)*nA+i))
    Z = Matrix.Rotation(hero.turn, 3, 'Z'); hd = hero.head('C_Head'); W = [tuple(hd+Z @ V(v)) for v in verts]; m = shade(bpy.data.materials.new('myhair'), vcol=True); ob = obj('myhair', W, faces, m, [DK]*len(faces), None, True)
    il = ob.data.attributes['isl']; me_ = ob.data; f0 = 0; base = tuple(il.data[me_.polygons[len(faces)-1].loop_indices[0]].color)   # one drawn mass, with a strand line here and there
    for sd_, f1 in own:
        if sd_ % 5:
            for p_ in range(f0, f1): [setattr(il.data[l], 'color', base) for l in me_.polygons[p_].loop_indices]
        f0 = f1
    at = ob.data.attributes.new('shine', 'FLOAT', 'POINT'); at.data.foreach_set('value', shine); nt = m.node_tree; vc = next(n for n in nt.nodes if n.type == 'VERTEX_COLOR' and n.layer_name == 'col'); a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'shine'; g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; nt.links.new(a.outputs['Fac'], g.inputs[0]); g.inputs[1].default_value = 0; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; to = [l.to_socket for l in vc.outputs[0].links]; nt.links.new(g.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*DK, 1); mx.inputs[7].default_value = (*SH, 1); [nt.links.new(mx.outputs[2], t) for t in to]
    old = hero.mesh.pop('Hair001'); bpy.data.objects.remove(old); hero.mesh['Hair001'] = ob; hero.pin(ob); return ob
FR = hexc('#0B0E1E')
def glasses(hero):
    """his rectangular black frames"""
    P = Set(); Z = Matrix.Rotation(hero.turn, 3, 'Z'); hd = hero.head('C_Head'); Y = lambda x: .1215-5.6*x*x; W = lambda x, z, d=0: hd+Z @ V((x, Y(x)+d, z))
    for s in (-1, 1):
        cx, cz, w, h = s*.0425, .0530, .0315, .0232; pts = []
        for k in range(49):
            a = 2*math.pi*k/48; c, q = math.cos(a), math.sin(a); e = 2/3.9; x = math.copysign(abs(c)**e, c)*w*(1-.085*(1-q)); z = math.copysign(abs(q)**e, q)*h; pts.append(W(cx+x, cz+z+.0016*(x*s/w)))
        P.tube(pts, .00125, FR, 10, cap=False); top = [W(cx+w*t*.97, cz+h*(1-.06*abs(t)**6)+.0016*(t*s), .0004) for t in np.linspace(-1, 1, 15)]; P.tube(top, .0018, FR, 10)
        ox = cx+s*w; P.tube([W(ox-s*.002, cz+h*.62), W(ox+s*.0035, cz+h*.60, -.004), hd+Z @ V((s*.0905, .060, .0665)), hd+Z @ V((s*.1015, .020, .0690)), hd+Z @ V((s*.1045, -.006, .0655)), hd+Z @ V((s*.1010, -.022, .050))], [.0017, .0020, .0020, .0018, .0018, .0014], FR, 10)
        for o, t in ((.0, .0030), (.0068, .0011)):                          # light on the lens
            a = .0125-o; q = [(cx+a+t+.0070, cz+h*.84), (cx+a-t+.0070, cz+h*.84), (cx+a-t, cz+h*.36), (cx+a+t, cz+h*.36)]; vs = [W(x, z, .0004) for x, z in q]; P.add(vs, [(0, 1, 2, 3)], WHITE, 1)
    P.tube([W(x, .0585+.0035*math.cos(x/.0112*math.pi/2), .0008) for x in np.linspace(-.0112, .0112, 9)], .0016, FR, 10)
    o = P.done('glasses', .25, True); hero.pin(o); hero.gl = o; hero.mesh['glasses'] = o; return o
def watch(hero, side='L'):
    """the navy watch on his left wrist"""
    P = Set(); h = hero.head(side+'_Hand'); e = hero.head(side+'_LowerArm'); f = (h-e).normalized(); n = -hero.palm(side); n = (n-f*n.dot(f)).normalized(); s = f.cross(n); c = h-f*.016
    P.tube([c+(n*math.cos(a)*.0225+s*math.sin(a)*.0275) for a in (2*math.pi*k/28 for k in range(29))], .0062, hexc('#1B2F8F'), 8, cap=False); M = Matrix((s, f, n)).transposed().to_4x4(); M.translation = c+n*.0265; Q = Set(); Q.box((0, 0, 0), (.031, .035, .0085), hexc('#16256B'), b=.003); Q.box((0, 0, .0047), (.025, .029, .0012), hexc('#0A1038')); Q.box((-.004, .003, .0056), (.010, .0022, .0006), CUR, mi=1); Q.box((-.002, -.003, .0056), (.014, .0022, .0006), WHITE, mi=1)
    o = P.done('strap', 1, True); q = Q.done('watch', 1.5); q.matrix_world = M; hero.pin(o, 'J_Bip_'+side+'_LowerArm'); hero.pin(q, 'J_Bip_'+side+'_LowerArm'); return [o, q]
'''
'''
