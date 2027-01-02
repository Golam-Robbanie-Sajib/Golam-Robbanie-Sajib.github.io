"""One scene, many layers: renders flat colour, island ids, normals, depth and two lights for a scene, so manga and anime can be made from the same drawing."""
import bpy, bmesh, math, random, sys, os, json, time
from mathutils import Vector, Matrix, noise
V = Vector; rad = math.radians
def hexc(h): h = h.lstrip('#'); return tuple((lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2], 16)/255) for i in (0, 2, 4))
INK, SIG, CUR, ULT, WHITE, ICE = map(hexc, ('#10194A', '#1F3FFF', '#00C8F0', '#6A3BFF', '#F7FAFF', '#DCE7FF'))
R = random.Random(5); S = None; IDN = [1]
def start():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = False; S.cycles.max_bounces = 0; S.cycles.diffuse_bounces = 0; S.cycles.transparent_max_bounces = 48; S.cycles.use_adaptive_sampling = False; S.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; S.cycles.filter_width = 1.0
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; S.render.film_transparent = True; S.view_settings.view_transform = 'Raw'; S.render.threads_mode = 'AUTO'; S.render.use_persistent_data = True
    vl = S.view_layers[0]; vl.use_pass_normal = True; vl.use_pass_z = True
    for n in ('flat', 'ids', 'emit'): a = vl.aovs.add(); a.name = n; a.type = 'COLOR'
    return S
GI = False
def panels(m, f):
    """his polo: navy, sky, white, with navy arms and back"""
    nt = m.node_tree; N, L = nt.nodes, nt.links; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'rest'; sp = N.new('ShaderNodeSeparateXYZ'); L.new(at.outputs['Vector'], sp.inputs[0])
    def gt(s, v, lt=False): q = N.new('ShaderNodeMath'); q.operation = 'LESS_THAN' if lt else 'GREATER_THAN'; L.new(s, q.inputs[0]); q.inputs[1].default_value = v; return q.outputs[0]
    def mix(fac, a, b): q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; L.new(fac, q.inputs[0]); [L.new(c, q.inputs[i]) if hasattr(c, 'links') else setattr(q.inputs[i], 'default_value', (*c, 1)) for i, c in ((6, a), (7, b))]; return q.outputs[2]
    X, Y, Z_ = sp.outputs; ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(X, ab.inputs[0]); NV, SK, WH = PAN
    c = mix(gt(X, -.050), WH, SK); c = mix(gt(X, .062), c, NV); c = mix(gt(Y, .028, True), c, NV); c = mix(gt(ab.outputs[0], ARM[f]), c, NV); c = mix(gt(Z_, NECK[f]), c, NV)
    for q in N:
        if q.type == 'MIX' and q.blend_type == 'MULTIPLY': L.new(c, q.inputs[7])
PAN = None; ARM = dict(male=.150, fumi=.150); NECK = dict(male=-.132, fumi=-.075)
def shade(m, col=None, tex=None, tint=(1, 1, 1), sat=1, emit=0, ids=None, cut=.5, vcol=False, gamma=1):
    """white paper for the light to fall on; the real colour, the id and any glow travel in their own channels"""
    m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; img = tex; gate = None
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); af = N.new('ShaderNodeOutputAOV'); af.aov_name = 'flat'; ai = N.new('ShaderNodeOutputAOV'); ai.aov_name = 'ids'; ae = N.new('ShaderNodeOutputAOV'); ae.aov_name = 'emit'
    if img:
        t = N.new('ShaderNodeTexImage'); t.image = img; h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; L.new(t.outputs[0], h.inputs['Color']); g = N.new('ShaderNodeGamma'); g.inputs[1].default_value = gamma; L.new(h.outputs[0], g.inputs[0]); mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; L.new(g.outputs[0], mu.inputs[6]); mu.inputs[7].default_value = (*tint, 1); src = mu.outputs[2]
        th = N.new('ShaderNodeMath'); th.operation = 'GREATER_THAN'; th.inputs[1].default_value = cut; L.new(t.outputs[1], th.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(th.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(d.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); gate = th
    elif vcol: a = N.new('ShaderNodeVertexColor'); a.layer_name = 'col'; src = a.outputs[0]; L.new(d.outputs[0], out.inputs[0])
    else: c = N.new('ShaderNodeRGB'); c.outputs[0].default_value = (*col, 1); src = c.outputs[0]; L.new(d.outputs[0], out.inputs[0])
    i = N.new('ShaderNodeVertexColor'); i.layer_name = 'isl'; isrc = i.outputs[0]
    if gate:
        def gt(a): v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; L.new(a, v.inputs[0]); L.new(gate.outputs[0], v.inputs['Scale']); return v.outputs[0]
        src = gt(src); isrc = gt(isrc)
    L.new(src, af.inputs[0]); L.new(isrc, ai.inputs[0])
    if GI:
        lp = N.new('ShaderNodeLightPath'); mc = N.new('ShaderNodeMix'); mc.data_type = 'RGBA'; L.new(lp.outputs['Is Camera Ray'], mc.inputs[0]); L.new(src, mc.inputs[6]); mc.inputs[7].default_value = (1, 1, 1, 1); L.new(mc.outputs[2], d.inputs[0])
        if emit:
            inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(lp.outputs['Is Camera Ray'], inv.inputs[1]); st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; L.new(inv.outputs[0], st.inputs[0]); st.inputs[1].default_value = emit*GLOW; em_ = N.new('ShaderNodeEmission'); L.new(src, em_.inputs[0]); L.new(st.outputs[0], em_.inputs[1]); ad = N.new('ShaderNodeAddShader'); L.new(d.outputs[0], ad.inputs[0]); L.new(em_.outputs[0], ad.inputs[1])
            if gate: L.new(ad.outputs[0], mx.inputs[2])
            else: L.new(ad.outputs[0], out.inputs[0])
            m.cycles.emission_sampling = 'NONE' if m.name.startswith('city') else 'FRONT_BACK'
    if emit: e = N.new('ShaderNodeVectorMath'); e.operation = 'SCALE'; L.new(src, e.inputs[0]); e.inputs['Scale'].default_value = emit; L.new(e.outputs[0], ae.inputs[0])
    else: ae.inputs[0].default_value = (0, 0, 0, 1)
    return m
def islands(o, merge=None):
    """every loose piece gets its own id, so a line can be drawn wherever two pieces meet"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); seen = {}; at = me.attributes.get('isl') or me.attributes.new('isl', 'FLOAT_COLOR', 'CORNER'); pos = {}
    for v in bm.verts: pos.setdefault(tuple(round(c, 5) for c in v.co), []).append(v)
    for f in bm.faces:
        if f.index in seen: continue
        IDN[0] += 1; k = IDN[0]; st = [f]; seen[f.index] = k
        while st:
            g = st.pop()
            for v in g.verts:
                for v2 in pos[tuple(round(c, 5) for c in v.co)]:
                    for h in v2.link_faces:
                        if h.index not in seen and h.material_index == g.material_index: seen[h.index] = k; st.append(h)
    bm.free()
    for p in me.polygons:
        k = merge(p) if merge else seen[p.index]; r = random.Random(k*7919); c = (r.random(), r.random(), r.random(), 1)
        for li in p.loop_indices: at.data[li].color = c
def obj(name, verts, faces, mat, cols=None, mi=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); [me.materials.append(m) for m in (mat if isinstance(mat, list) else [mat])]
    if cols: a = me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER'); [setattr(a.data[li], 'color', (*cols[p.index], 1)) for p in me.polygons for li in p.loop_indices]
    if mi: me.polygons.foreach_set('material_index', mi)
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(faces))
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); islands(o); return o
class Set:
    """boxes, tubes and plates for rooms, cities and machines, one colour per piece"""
    def __init__(self): self.v, self.f, self.c, self.m = [], [], [], []
    def add(self, vs, fs, col, mi=0): o = len(self.v); self.v += [tuple(v) for v in vs]; self.f += [tuple(i+o for i in f) for f in fs]; self.c += [col]*len(fs); self.m += [mi]*len(fs)
    def box(self, c, s, col, rot=0, mi=0, tilt=0, b=0):
        x, y, z = (v/2 for v in s); M = Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
        if b: P = [(sx*(x-(b if k != 1 else 0)), sy*(y-(b if k != 1 else 0)), zz) for k, zz in ((0, -z), (1, -z+b), (1, z-b), (0, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(3, 2, 1, 0)]+[(k*4+i, k*4+(i+1) % 4, k*4+4+(i+1) % 4, k*4+4+i) for k in range(3) for i in range(4)]+[(12, 13, 14, 15)]
        else: P = [(sx*x, sy*y, sz*z) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self.add([M @ V(p) for p in P], F, col, mi)
    def tube(self, pts, r, col, n=10, mi=0, cap=True):
        pts = [V(p) for p in pts]; rr = r if isinstance(r, (list, tuple)) else [r]*len(pts); P, F = [], []; u = None
        for k, p in enumerate(pts):
            d = ((pts[min(k+1, len(pts)-1)]-pts[max(k-1, 0)]) or V((0, 0, 1))).normalized(); u = (u-d*u.dot(d)).normalized() if u and (u-d*u.dot(d)).length > .01 else d.orthogonal().normalized(); w = d.cross(u); P += [p+(u*math.cos(a)+w*math.sin(a))*rr[k] for a in (2*math.pi*i/n for i in range(n))]
        for k in range(len(pts)-1): F += [(k*n+i, k*n+(i+1) % n, k*n+n+(i+1) % n, k*n+n+i) for i in range(n)]
        if cap: F += [tuple(range(n))[::-1], tuple((len(pts)-1)*n+i for i in range(n))]
        self.add(P, F, col, mi)
    def done(self, name, emit=3.0, smooth=False):
        return obj(name, self.v, self.f, [shade(bpy.data.materials.new(name), vcol=True), shade(bpy.data.materials.new(name+'L'), vcol=True, emit=emit)], self.c, self.m, smooth)
# ---- the hero ----
SKIN = (.70, .405, .232)
PAN = (hexc('#1C2E93'), hexc('#7DA8FF'), hexc('#F2F6FF'))
exec(open('/home/claude/manga/me.py').read())
class Hero:
    def __init__(self, f='male', hood=(1, 1, 1), at=(0, 0, 0), turn=0, phones=True):
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'/home/claude/manga/{f}.glb'); new = [o for o in bpy.data.objects if o not in before]; self.arm = next(o for o in new if o.type == 'ARMATURE'); self.mesh = {o.name.split('.')[0]: o for o in new if o.type == 'MESH'}
        bpy.data.objects.remove(self.mesh.pop('Icosphere'))
        for o in self.mesh.values():
            for m in o.data.materials:
                im = next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE').image; n = m.name; im.colorspace_settings.name = 'sRGB'
                if 'Brow' in n: im = bpy.data.images.load('/home/claude/manga/tex/me_brow.png')
                if 'Face_00' in n: im = bpy.data.images.load('/home/claude/manga/tex/me_face.png') if os.path.exists('/home/claude/manga/tex/me_face.png') else im
                if 'SKIN' in n: shade(m, tex=im, tint=SKIN, sat=.80, cut=.3)
                elif 'Mouth' in n: shade(m, tex=im, tint=(.86, .62, .52), cut=.3)
                elif 'Iris' in n: shade(m, tex=im, tint=(.34, .185, .11), sat=.2, cut=.3)
                elif 'White' in n: shade(m, tex=im, tint=(1, 1, 1), sat=.2, cut=.3)
                elif 'Highlight' in n: shade(m, tex=im, cut=.3, emit=.35)
                elif 'Extra' in n: shade(m, tex=im, tint=SKIN, cut=2)
                elif 'AccessoryNeck' in n: shade(m, tex=im, cut=2)
                elif 'Tops' in n: shade(m, tex=im, tint=(1, 1, 1), sat=.12); panels(m, f)
                elif 'HAIR' in n: shade(m, tex=im, tint=(.80, .78, 1.0), sat=.7)
                elif any(k in n for k in ('Brow', 'lash', 'line')): shade(m, tex=im, tint=(.016, .011, .016), sat=0, cut=.3)
                else: shade(m, tex=im, sat=.8, cut=.25)
            if o.name.startswith('Face'): islands(o, merge=lambda p: 10)
            elif o.name.startswith('Body'): islands(o, merge=lambda p: 20+p.material_index)
            else: islands(o)
        self.face = self.mesh['Face']; self.pb = self.arm.pose.bones; self.arm.location = at; self.arm.rotation_mode = 'XYZ'; self.arm.rotation_euler = (self.arm.rotation_euler[0], self.arm.rotation_euler[1], turn); self.turn = turn; self.up(); self.flesh(); self.resemble(f); self.learn(); globals()['LASTH'] = self
        if phones: self.phones()
    def up(self): globals()['LASTH'] = self; bpy.context.view_layer.update()
    def b(self, n): return self.pb['J_Bip_'+n]
    def head(self, n): return self.arm.matrix_world @ self.b(n).head
    def rot(self, n, axis, deg, local=True):
        """turn a bone about an axis given from the hero's own point of view: x his right, y forward, z up"""
        pb = self.b(n); Z = Matrix.Rotation(self.turn, 3, 'Z'); ax = (Z @ V(axis)) if local else V(axis); W = self.arm.matrix_world; h = W @ pb.head; M = Matrix.Translation(h) @ Matrix.Rotation(rad(deg), 4, ax) @ Matrix.Translation(-h); pb.matrix = W.inverted() @ M @ W @ pb.matrix; self.up()
    FN = ('Index', 'Middle', 'Ring', 'Little')
    def wm(self, n): return self.arm.matrix_world @ self.b(n).matrix
    def pin(self, o, bone='J_Bip_C_Head'):
        self.up(); m = o.matrix_world.copy(); o.parent = self.arm; o.parent_type = 'BONE'; o.parent_bone = bone; self.up(); o.matrix_world = m; self.up()
    def resemble(self, f):
        Z = np.array(Matrix.Rotation(self.turn, 3, 'Z')); hd = np.array(self.head('C_Head')); o = self.face; W = np.array(o.matrix_world); Wi = np.linalg.inv(W); n = len(o.data.vertices)
        def warp(get, put):
            a = np.empty(n*3); get('co', a); p = (np.c_[a.reshape(-1, 3), np.ones(n)] @ W.T)[:, :3]; q = likeness((p-hd) @ Z) @ Z.T+hd; put('co', ((np.c_[q, np.ones(n)] @ Wi.T)[:, :3]).ravel())
        bv = np.array(sorted({v for p in o.data.polygons if 'Brow' in o.data.materials[p.material_index].name for v in p.vertices}))
        def brow(get, put):                                             # thicker, straighter brows
            a = np.empty(n*3); get('co', a); p = (np.c_[a.reshape(-1, 3), np.ones(n)] @ W.T)[:, :3]; q = (p-hd) @ Z; q[bv, 2] += (.045-np.abs(q[bv, 0]))*.20+.0035; put('co', ((np.c_[q @ Z.T+hd, np.ones(n)] @ Wi.T)[:, :3]).ravel())
        for k in o.data.shape_keys.key_blocks: brow(k.data.foreach_get, k.data.foreach_set); warp(k.data.foreach_get, k.data.foreach_set)
        warp(o.data.vertices.foreach_get, o.data.vertices.foreach_set); o.data.update()
        b = self.mesh['Body']; BW = np.array(b.matrix_world); m = len(b.data.vertices); a = np.empty(m*3); b.data.vertices.foreach_get('co', a); p = ((np.c_[a.reshape(-1, 3), np.ones(m)] @ BW.T)[:, :3]-hd) @ Z; at = b.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', p.ravel())
        my_hair(self); glasses(self)
    def flesh(self, k=.0017):
        o = self.mesh['Body']; vg = {g.index: g.name for g in o.vertex_groups if any(f in g.name for f in ('Index', 'Middle', 'Ring', 'Little', 'Thumb'))}; me = o.data; nn = [v.normal.copy() for v in me.vertices]; by = {}
        for v in me.vertices:
            w = sum(g.weight for g in v.groups if g.group in vg)
            if w > .2: tip = any(vg.get(g.group, '').endswith('3') for g in v.groups); by.setdefault(tuple(round(c, 5) for c in v.co), []).append((v.index, w*(1.5 if tip else 1)))
        for L in by.values():
            n = sum((nn[i] for i, _ in L), V()); n = n.normalized() if n.length > 1e-6 else n
            for i, w in L: me.vertices[i].co += n*k*w
    def learn(self):
        """rest pose: arms out, palms down. Keep each fold axis in the joint's own space, so a finger can only ever bend the way a finger bends"""
        self.ax = {}; Z = Matrix.Rotation(self.turn, 3, 'Z')
        for s_ in 'LR':
            f = (self.head(s_+'_Middle1')-self.head(s_+'_Hand')).normalized(); pn = V((0, 0, -1)); pn = (pn-f*pn.dot(f)).normalized(); self.ax[s_, 'palm'] = self.wm(s_+'_Hand').to_3x3().inverted() @ pn; self.ax[s_, 'dir'] = self.wm(s_+'_Hand').to_3x3().inverted() @ f
            for k in self.FN:
                g = (self.head(f'{s_}_{k}2')-self.head(f'{s_}_{k}1')).normalized(); q = (pn-g*pn.dot(g)).normalized(); fold = g.cross(q).normalized()
                for j in (1, 2, 3): self.ax[s_, k, j] = self.wm(f'{s_}_{k}{j}').to_3x3().inverted() @ fold
                self.ax[s_, k, 'sp'] = self.wm(f'{s_}_{k}1').to_3x3().inverted() @ q
            side = (self.head(s_+'_Little1')-self.head(s_+'_Index1')).normalized(); t = (self.head(s_+'_Thumb3')-self.head(s_+'_Thumb1')).normalized(); opp = t.cross((side*.75+pn*.65).normalized()).normalized(); tip = t.cross((side*.95+pn*.2).normalized()).normalized()
            for j in (1, 2, 3): self.ax[s_, 'Thumb', j] = self.wm(f'{s_}_Thumb{j}').to_3x3().inverted() @ (opp if j == 1 else tip)
    def turnb(self, n, axis, deg):
        pb = self.b(n); W = self.arm.matrix_world; h = W @ pb.head; M = Matrix.Translation(h) @ Matrix.Rotation(rad(deg), 4, axis) @ Matrix.Translation(-h); pb.matrix = W.inverted() @ M @ W @ pb.matrix; self.up()
    def aim(self, n, target, child):
        pb = self.b(n); W = self.arm.matrix_world; h = W @ pb.head; c = W @ self.b(child).head; q = (c-h).normalized().rotation_difference((V(target)-h).normalized()); M = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h); pb.matrix = W.inverted() @ M @ W @ pb.matrix; self.up()
    def palm(self, s_): return (self.wm(s_+'_Hand').to_3x3() @ self.ax[s_, 'palm']).normalized()
    def reach(self, side, wrist, pole, hand=None, palm=None, bend=42):
        """two-bone arm; the forearm takes the twist like a real one, and the wrist never bends past its limit"""
        sh, el, wr = self.head(side+'_UpperArm'), self.head(side+'_LowerArm'), self.head(side+'_Hand'); a, b = (el-sh).length, (wr-el).length; w = V(wrist); d = w-sh; L = min(d.length, (a+b)*.985); d.normalize(); x = (a*a-b*b+L*L)/(2*L); r = math.sqrt(max(0, a*a-x*x)); p = V(pole)-sh; p = (p-d*p.dot(d)).normalized(); w = sh+d*L; self.aim(side+'_UpperArm', sh+d*x+p*r, side+'_LowerArm'); self.aim(side+'_LowerArm', w, side+'_Hand')
        fa = (self.head(side+'_Hand')-self.head(side+'_LowerArm')).normalized()
        if palm is not None:
            n = self.palm(side); n = (n-fa*n.dot(fa)).normalized(); t = V(palm); t = (t-fa*t.dot(fa)).normalized(); ang = math.degrees(math.atan2(fa.dot(n.cross(t)), n.dot(t))); self.turnb(side+'_LowerArm', fa, max(-85, min(85, ang))*.55); n = self.palm(side); n = (n-fa*n.dot(fa)).normalized(); ang = math.degrees(math.atan2(fa.dot(n.cross(t)), n.dot(t))); self.twist = ang; self.turnb(side+'_Hand', fa, ang)
        if hand is not None:
            cur = (self.head(side+'_Middle1')-self.head(side+'_Hand')).normalized(); t = V(hand).normalized(); g = math.degrees(cur.angle(t)); ax = cur.cross(t)
            if ax.length > 1e-4: self.turnb(side+'_Hand', ax.normalized(), min(g, bend))
    def fingers(self, side, folds, spread=0, thumb=(0, 0, 0)):
        """folds: per finger (knuckle, middle, tip) in degrees, index to little"""
        for k, f in enumerate(self.FN):
            F = folds[k] if isinstance(folds[0], (list, tuple)) else folds
            if spread: self.turnb(f'{side}_{f}1', (self.wm(f'{side}_{f}1').to_3x3() @ self.ax[side, f, 'sp']).normalized(), spread*(k-1.2)*(-1 if side == 'L' else 1)*self.SPS)
            for j in (1, 2, 3): self.turnb(f'{side}_{f}{j}', (self.wm(f'{side}_{f}{j}').to_3x3() @ self.ax[side, f, j]).normalized(), F[j-1])
        for j in (1, 2, 3):
            if thumb[j-1]: self.turnb(f'{side}_Thumb{j}', (self.wm(f'{side}_Thumb{j}').to_3x3() @ self.ax[side, 'Thumb', j]).normalized(), thumb[j-1])
    SPS = 1
    HANDS = {'give': ([(-4, 4, 3), (-2, 5, 4), (1, 7, 5), (4, 9, 6)], -2.4, (-8, 2, 4)), 'ear': ([(6, 14, 8), (7, 15, 9), (9, 16, 10), (11, 18, 10)], -3.0, (16, 8, 8)), 'rest': ([(14, 20, 10), (18, 25, 13), (22, 28, 15), (26, 30, 16)], -3.2, (12, 10, 12)), 'flat': ([(2, 5, 3), (2, 5, 3), (3, 6, 4), (5, 8, 5)], -3.6, (10, 6, 6)), 'cup': ([(16, 16, 10), (18, 18, 11), (20, 20, 12), (22, 22, 12)], -3.4, (18, 10, 10)),
             'open': ([(-4, 3, 2), (-2, 3, 2), (-3, 4, 3), (-6, 6, 4)], 3.5, (-10, -2, 0)), 'fist': ([(72, 92, 58), (76, 94, 60), (80, 94, 60), (84, 92, 58)], 0, (34, 26, 34)), 'grip': ([(46, 58, 34), (50, 60, 36), (54, 62, 36), (58, 62, 36)], 0, (30, 18, 20)), 'offer': ([(6, 10, 6), (9, 13, 8), (12, 16, 10), (16, 20, 12)], -1.5, (0, 4, 4)), 'type': ([(20, 34, 16), (18, 36, 18), (20, 36, 18), (24, 34, 16)], -1, (10, 8, 10)), 'press': ([(30, 26, 14), (32, 28, 15), (34, 30, 16), (38, 32, 16)], -2, (20, 12, 12))}
    def pose(self, side, name): f, sp, t = self.HANDS[name]; self.fingers(side, f, sp, t)
    def hang(self, side, out=9, fwd=4):
        """an arm at rest: a little away from the body, elbow soft, palm to the thigh"""
        q = -1 if side == 'L' else 1; Z = Matrix.Rotation(self.turn, 3, 'Z'); sh = self.head(side+'_UpperArm'); d = Z @ V((q*math.sin(rad(out)), math.sin(rad(fwd)), -math.cos(rad(out)))); self.reach(side, sh+d*.462, sh+Z @ V((q*.5, -.8, -.3)), Z @ V((q*.02, .14, -1)), Z @ V((-q, .12, 0))); self.pose(side, 'rest')
    def sit(self, z=.0):
        for s_ in 'LR': self.rot(s_+'_UpperLeg', (1, 0, 0), 84); self.rot(s_+'_LowerLeg', (1, 0, 0), -86)
    EX = {n: i for i, n in enumerate('fun sorrow angry joy surprised b_fun b_sorrow b_angry b_joy b_surprised e_close e_close_r e_close_l e_joy e_joy_r e_joy_l e_angry e_sorrow e_surprised m_natural m_close m_up m_down m_a m_i m_u m_e m_o m_angry m_fun m_joy m_sorrow m_surprised'.split())}
    def expr(self, **k):
        kb = self.face.data.shape_keys.key_blocks
        for q in kb: q.value = 0
        for n, v in k.items(): kb['target_%d' % self.EX[n]].value = v
        self.up()
    def look(self, yaw=0, pitch=0):
        for s_ in 'LR': self.eye(s_, yaw, pitch)
    def eye(self, s_, yaw, pitch):
        pb = self.pb[f'J_Adj_{s_}_FaceEye']; W = self.arm.matrix_world; h = W @ pb.head; Z = Matrix.Rotation(self.turn, 3, 'Z'); M = Matrix.Translation(h) @ Matrix.Rotation(rad(yaw), 4, 'Z') @ Matrix.Rotation(rad(pitch), 4, Z @ V((1, 0, 0))) @ Matrix.Translation(-h); pb.matrix = W.inverted() @ M @ W @ pb.matrix; self.up()
    def phones(self, band=SIG, cup=WHITE):
        """headphones, made for this head and fixed to it"""
        h = self.head('C_Head'); Z = Matrix.Rotation(self.turn, 3, 'Z'); c = h+V((0, 0, .062))+Z @ V((0, -.004, 0)); P = Set(); dg = bpy.context.evaluated_depsgraph_get(); hv = [self.mesh['Hair001'].matrix_world @ v.co for v in self.mesh['Hair001'].evaluated_get(dg).data.vertices]; loc = [Z.inverted() @ (v-c) for v in hv]; slab = [p for p in loc if abs(p.y) < .03 and p.z > -.01]
        def rim(t): d = V((math.cos(t), 0, math.sin(t))); near = [p.x*d.x+p.z*d.z for p in slab if (p.x*d.x+p.z*d.z) > .985*math.hypot(p.x, p.z)]; near.sort(); return near[int(len(near)*.93)] if near else .12
        ts = [rad(v) for v in range(0, 181, 6)]; rs = [max(rim(t), .098) for t in ts]
        for _ in range(4): rs = [(rs[max(i-1, 0)]+2*rs[i]+rs[min(i+1, len(rs)-1)])/4 for i in range(len(rs))]
        rs = [(rs[i]+rs[-1-i])/2+.0015 for i in range(len(rs))]; f = [min(1, abs(math.cos(t))**3*1.0) for t in ts]; rs = [r*(1-k)+.112*k if r > .112 else r for r, k in zip(rs, f)]
        P.tube([c+Z @ V((math.cos(t)*r, -.006, math.sin(t)*r)) for t, r in zip(ts, rs)], .0095, band, 12); P.tube([c+Z @ V((math.cos(t)*(r+.0065), -.006, math.sin(t)*(r+.0065))) for t, r in list(zip(ts, rs))[8:23]], [.0035+.0055*math.sin(math.pi*min(1, max(0, (i+.35)/14.7)))**.45 for i in range(15)], INK, 12)
        for s_ in (-1, 1):
            e = lambda x, r: [c+Z @ V((s_*x, -.012, -.004))]
            for x0, x1, r0, r1, col, mi in ((.078, .098, .040, .043, INK, 0), (.098, .118, .046, .042, cup, 0), (.118, .1215, .029, .027, CUR, 1)): P.tube([c+Z @ V((s_*x, -.012, -.012)) for x in (x0, (x0+x1)/2, x1)], [r0, (r0+r1)/2+.002, r1], col, 28, mi)
        o = P.done('phones', 2.2, smooth=True); m = o.matrix_world.copy(); o.parent = self.arm; o.parent_type = 'BONE'; o.parent_bone = 'J_Bip_C_Head'; self.up(); o.matrix_world = m; self.up(); self.ph = o
# ---- camera, light, render ----
def cam(loc, look, lens=50, roll=0, shift=(0, 0)):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; o.location = loc; o.rotation_euler = ((V(look)-V(loc)).to_track_quat('-Z', 'Y') @ Matrix.Rotation(rad(roll), 3, 'Z').to_quaternion()).to_euler(); c.lens = lens; c.clip_end = 4000; c.clip_start = .01; c.shift_x, c.shift_y = shift; return o
def sun(name, d, e=math.pi): l = bpy.data.lights.new(name, 'SUN'); l.energy = e; l.angle = rad(.3); o = bpy.data.objects.new(name, l); o.rotation_euler = V(d).to_track_quat('Z', 'Y').to_euler(); S.collection.objects.link(o); return o
def spot(name, p, e, size=.05): l = bpy.data.lights.new(name, 'POINT'); l.energy = e; l.shadow_soft_size = size; o = bpy.data.objects.new(name, l); o.location = p; S.collection.objects.link(o); return o
KEEP = {(a, b) for a, bs in dict(cover='bg mid', night='bg mid desk', listen='bg', inside='bg mid', teach='bg mid', ship='mid', approve='bg', dawn='bg wires mid').items() for b in bs.split()}
def shoot(tag, lights, size=(1440, 810), scale=2, groups=None, smp=8):
    """lights: {'key': [...], 'rim': [...]}; groups: {'hero': [objects], ...} renders each group alone, as its own layer"""
    S.cycles.samples = smp; S.render.resolution_x, S.render.resolution_y = size; S.render.resolution_percentage = scale*100; S.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; S.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth = '16'
    allL = [o for v in lights.values() for o in v]; objs = [o for o in S.objects if o.type == 'MESH']; t0 = time.time()
    for g, ob in (groups or {'all': objs}).items():
        if (tag, g) in KEEP and os.path.exists(f'/home/claude/manga/out/{tag}-{g}-rim.exr'): continue
        low = []
        for q in (groups or {}):
            if q == g: break
            low += groups[q]
        for o in objs: o.visible_camera = o in ob or o in low; o.is_holdout = o in low and o not in ob
        for k, (n, L) in enumerate(lights.items()):
            for o in allL: o.hide_render = o not in L
            S.render.filepath = f'/home/claude/manga/out/{tag}-{g}-{n}.exr'; bpy.ops.render.render(write_still=True)
    print('##', tag, round(time.time()-t0, 1), 's', flush=True)

GLOW = 4.0
def world(top, hor, k):
    w = S.world; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = N['Background']; g = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Generated'], sp.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.1; mr.inputs[2].default_value = .7; L.new(sp.outputs[2], mr.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*hexc(hor), 1); mx.inputs[7].default_value = (*hexc(top), 1); L.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = k
def light(tag, key, sky, sunk=1.0, suncol='#FFFFFF', size=(1760, 990), smp=72, pct=100, bounces=5):
    """path traced light: sky, sun or moon, lamps and screens, five bounces, denoised"""
    c = S.cycles; c.samples = smp; c.max_bounces = bounces; c.diffuse_bounces = bounces; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.sample_clamp_indirect = 6; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.filter_width = 1.2; world(*sky)
    for l in key: l.data.energy = math.pi*sunk; l.data.color = hexc(suncol); l.data.angle = rad(1.2)
    S.render.resolution_x, S.render.resolution_y = size; S.render.resolution_percentage = pct; S.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; S.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth = '16'; t0 = time.time(); S.render.filepath = f'/home/claude/manga/out/{tag}-gi.exr'; bpy.ops.render.render(write_still=True); print('##gi', tag, round(time.time()-t0, 1), 's', flush=True)
