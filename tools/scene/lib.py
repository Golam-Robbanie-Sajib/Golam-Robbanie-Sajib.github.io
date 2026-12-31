import bpy, json, math, random, os, sys, time
import numpy as np
from mathutils import Vector, Matrix, noise
TEX = "/home/claude/site/dist/assets/img/world/"; GEO = "/home/claude/scenic/geo/"; OUT = "/home/claude/scenic/out/"
rnd = random.Random(7)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 24
    s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.use_persistent_data = True
    w = bpy.data.worlds.new("w"); s.world = w
    return s

def srgb(h):
    h = h.lstrip('#'); v = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return [(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for c in v] + [1]

def mat(name, col=None, img=None, alpha=False, rough=.7, vary=0, sat=1, val=1, hue=.5, nrm=None, trans=0, metal=0, emit=None, coat=0, attr=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N.get('Principled BSDF') or next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04
    out = None
    if img:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); out = t.outputs['Color']
        if alpha: L.new(t.outputs['Alpha'], b.inputs['Alpha'])
    elif col:
        r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = srgb(col); out = r.outputs[0]
    if attr:
        a = N.new('ShaderNodeVertexColor'); a.layer_name = attr
        if out is None: out = a.outputs['Color']
        else:
            x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
            L.new(out, x.inputs[6]); L.new(a.outputs['Color'], x.inputs[7]); out = x.outputs[2]
    if vary or sat != 1 or val != 1 or hue != .5:
        h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; h.inputs['Hue'].default_value = hue
        L.new(out, h.inputs['Color'])
        if vary:
            o = N.new('ShaderNodeObjectInfo'); mr = N.new('ShaderNodeMapRange'); mr.inputs[3].default_value = val*(1-vary); mr.inputs[4].default_value = val*(1+vary)
            L.new(o.outputs['Random'], mr.inputs[0]); L.new(mr.outputs[0], h.inputs['Value'])
            mr2 = N.new('ShaderNodeMapRange'); mr2.inputs[3].default_value = hue-.035; mr2.inputs[4].default_value = hue+.02
            fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 7.31
            L.new(o.outputs['Random'], mu.inputs[0]); L.new(mu.outputs[0], fr.inputs[0]); L.new(fr.outputs[0], mr2.inputs[0]); L.new(mr2.outputs[0], h.inputs['Hue'])
        out = h.outputs[0]
    if out: L.new(out, b.inputs['Base Color'])
    if nrm:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(nrm, check_existing=True); t.image.colorspace_settings.name = 'Non-Color'
        n = N.new('ShaderNodeNormalMap'); L.new(t.outputs['Color'], n.inputs['Color']); L.new(n.outputs[0], b.inputs['Normal'])
    if emit:
        b.inputs['Emission Color'].default_value = srgb(emit[0]); b.inputs['Emission Strength'].default_value = emit[1]; m['emit'] = emit[1]
    if trans and out:
        tr = N.new('ShaderNodeBsdfTranslucent'); L.new(out, tr.inputs['Color']); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = trans
        o = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
        if alpha:
            tp = N.new('ShaderNodeBsdfTransparent'); ma = N.new('ShaderNodeMixShader'); at = next(n for n in N if n.type == 'TEX_IMAGE')
            L.new(at.outputs['Alpha'], ma.inputs[0]); L.new(tp.outputs[0], ma.inputs[1]); L.new(tr.outputs[0], ma.inputs[2]); tro = ma.outputs[0]
        else: tro = tr.outputs[0]
        L.new(b.outputs[0], mx.inputs[1]); L.new(tro, mx.inputs[2]); L.new(mx.outputs[0], o.inputs['Surface'])
    return m

def mesh(name, verts, faces, mats=(), uvs=None, matidx=None, smooth=True, cols=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(int(i) for i in f) for f in faces])
    if uvs is not None:
        lay = me.uv_layers.new(name='uv'); idx = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx)
        lay.data.foreach_set('uv', np.asarray(uvs, np.float32)[idx].ravel())
    if cols is not None:
        a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); c = np.asarray(cols, np.float32)
        if c.shape[1] == 3: c = np.hstack([c, np.ones((len(c), 1), np.float32)])
        a.data.foreach_set('color', c.ravel())
    for m in mats: me.materials.append(m)
    if matidx is not None: me.polygons.foreach_set('material_index', np.asarray(matidx, np.int32))
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    me.update(); return me

def put(me, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, name=None):
    o = bpy.data.objects.new(name or me.name, me); o.location = loc; o.rotation_euler = rot
    o.scale = (scale,)*3 if np.isscalar(scale) else scale
    bpy.context.scene.collection.objects.link(o); return o

LEAF = {'pine': dict(sat=.85, val=.8), 'oak': dict(sat=.95, val=.95), 'ash': dict(sat=.95, val=.95), 'aspen': dict(sat=.95, val=.95)}
def tree(name, height, leaf=None, grow=1.0, tint=.5):
    """Generated tree as one mesh, metres tall, standing on z=0 (z up)."""
    d = json.load(open(GEO+name+'.json')); P = []; U = []; F = []; M = []; off = 0
    for k, part in enumerate(('b', 'l')):
        p = np.array(d[part]['p'], np.float32).reshape(-1, 3); u = np.array(d[part]['u'], np.float32).reshape(-1, 2); i = np.array(d[part]['i']).reshape(-1, 3)
        if part == 'l' and grow != 1:
            q = p.reshape(-1, 4, 3); c = q.mean(1, keepdims=True); p = (c+(q-c)*grow).reshape(-1, 3)
        P.append(p); U.append(u); F.append(i+off); M += [k]*len(i); off += len(p)
    P = np.vstack(P); P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1); P[:, 2] -= P[:, 2].min(); P *= height/P[:, 2].max()
    lf = leaf or d['leaf']; tex = {'pine': 'pine', 'oak': 'oak'}.get(lf, 'ash'); bark = 'pine' if d['bark'] == 'pine' else 'oak'
    mb = bpy.data.materials.get('bark-'+bark) or mat('bark-'+bark, img=TEX+f'bark-{bark}.jpg', nrm=TEX+f'bark-{bark}-normal.jpg', rough=.9)
    ml = bpy.data.materials.get('leaf-'+tex) or mat('leaf-'+tex, img=TEX+f'leaves-{tex}.png', alpha=True, rough=.55, vary=.28, trans=.3, hue=tint, **LEAF[lf])
    return mesh(name, P, np.vstack(F), [mb, ml], np.vstack(U), M)

def palm(name, height, seed, fronds=24):
    """Coconut palm: leaning ringed trunk, arching fronds made of real leaflets, nuts."""
    r = random.Random(seed); V = []; F = []; M = []; lean = r.uniform(.08, .26)*height; la = r.uniform(0, 6.28)
    def cen(t): return Vector((math.cos(la)*lean*t**1.8, math.sin(la)*lean*t**1.8, height*t))
    n, seg = 26, 10
    for i in range(n+1):
        t = i/n; rad = .17*(1-.42*t)+(.16*max(0, 1-t*9))+(.012 if i % 2 else 0); c = cen(t)
        for k in range(seg): a = k/seg*2*math.pi; V.append(c+Vector((math.cos(a)*rad, math.sin(a)*rad, 0)))
    for i in range(n):
        for k in range(seg): a = i*seg+k; b = i*seg+(k+1) % seg; F.append((a, b, b+seg, a+seg)); M.append(0)
    top = cen(1)
    for f in range(fronds):
        az = f*2.399+r.uniform(-.2, .2); age = f/fronds; el = math.radians(78-112*age+r.uniform(-8, 8)); Ln = r.uniform(3.6, 4.6)*(.8+.2*math.sin(age*3.1))*(height/11)**.4
        p = Vector(top); d = Vector((math.cos(az)*math.cos(el), math.sin(az)*math.cos(el), math.sin(el))); side = Vector((-math.sin(az), math.cos(az), 0)); steps = 34; roll = r.uniform(-.35, .35)
        for s in range(steps):
            t = s/steps; q = p+d*(Ln/steps); d = (d+Vector((0, 0, -1))*(.035+.05*t)*(1.15-.3*age)).normalized(); up = side.cross(d).normalized()
            if up.z < 0: up = -up
            w = .035*(1-t)+.006; b = len(V); V += [p-side*w, p+side*w, q+side*w, q-side*w]; F.append((b, b+1, b+2, b+3)); M.append(1)
            if s > 3:
                ll = .95*math.sin(min(1, t*1.15+.12)*math.pi)**.6*(height/11)**.4+.12
                for sg in (-1, 1):
                    for h in (0, .5):
                        o = p.lerp(q, h); dr = (side*sg*(1+roll*sg*.3)+d*(.45+.7*t)+up*(.16-.1*t)).normalized(); wd = d*.026
                        m1 = o+dr*ll*.55+Vector((0, 0, -.07*ll)); e = o+dr*ll*r.uniform(.9, 1.05)+Vector((0, 0, -.38*ll)); b = len(V)
                        V += [o-wd, o+wd, m1+wd*1.2, m1-wd*1.2, e]; F += [(b, b+1, b+2, b+3), (b+3, b+2, b+4)]; M += [1, 1]
            p = q
    for k in range(9):
        a = r.uniform(0, 6.28); c = top+Vector((math.cos(a)*.3, math.sin(a)*.3, -.25-r.uniform(0, .25))); b = len(V)
        for i in range(5):
            for j in range(8): ph = i/4*math.pi; th = j/8*2*math.pi; V.append(c+Vector((math.sin(ph)*math.cos(th), math.sin(ph)*math.sin(th), math.cos(ph)*1.2))*.14)
        for i in range(4):
            for j in range(8): F.append((b+i*8+j, b+i*8+(j+1) % 8, b+(i+1)*8+(j+1) % 8, b+(i+1)*8+j)); M.append(2)
    mt = bpy.data.materials.get('palm-trunk') or mat('palm-trunk', '#8d7f6d', rough=.9)
    mf = bpy.data.materials.get('palm-frond') or mat('palm-frond', '#5f8a2c', rough=.42, vary=.2, trans=.28)
    mn = bpy.data.materials.get('palm-nut') or mat('palm-nut', '#7a7a2e', rough=.5)
    return mesh(name, V, F, [mt, mf, mn], matidx=M)

def grass(name, seed, blades=70, h=.55, spread=.45, col='#6d8f34'):
    r = random.Random(seed); V = []; F = []
    for _ in range(blades):
        a = r.uniform(0, 6.28); d = spread*math.sqrt(r.random()); o = Vector((math.cos(a)*d, math.sin(a)*d, 0)); hh = h*r.uniform(.5, 1.15); b = r.uniform(0, 6.28); ln = Vector((math.cos(b), math.sin(b), 0)); sd = Vector((-ln.y, ln.x, 0))*.011*r.uniform(.8, 1.7); k = r.uniform(.1, .6)*hh; i = len(V)
        for t in (0, .4, .75): V += [o+ln*k*t*t-sd*(1-t*.6)+Vector((0, 0, hh*t)), o+ln*k*t*t+sd*(1-t*.6)+Vector((0, 0, hh*t))]
        V.append(o+ln*k+Vector((0, 0, hh*.95))); F += [(i, i+1, i+3, i+2), (i+2, i+3, i+5, i+4), (i+4, i+5, i+6)]
    m = bpy.data.materials.get('grass'+col) or mat('grass'+col, col, rough=.5, vary=.3, trans=.35)
    return mesh(name, V, F, [m])

def fbm(x, y, z=0, o=6, H=.9, lac=2.0): return noise.fractal(Vector((x, y, z)), H, lac, o)

def cam_ortho(width, cx, cz, tilt_deg, dist=400, W=2048, H=400, yaw=0):
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.clip_end = 5000; c.ortho_scale = max(width, width*H/W)
    o = bpy.data.objects.new('c', c); s.collection.objects.link(o); t = math.radians(tilt_deg)
    o.location = (cx, -dist*math.cos(t), cz+dist*math.sin(t)); o.rotation_euler = (math.pi/2-t, 0, 0)
    s.camera = o; s.render.resolution_x = W; s.render.resolution_y = H; return o

SUNS = {}
def lights(key=(-50, 38), back=(35, 16)):
    """key: sun azimuth from the camera side (deg, + right), elevation; back: low sun behind the scene."""
    for n, (az, el), front in (('key', key, -1), ('rim', back, 1)):
        l = bpy.data.lights.new(n, 'SUN'); l.energy = math.pi; l.angle = math.radians(1.2 if n == 'key' else 3); o = bpy.data.objects.new(n, l)
        a = math.radians(az); e = math.radians(el); d = Vector((math.sin(a)*math.cos(e), front*math.cos(a)*math.cos(e), math.sin(e)))
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); SUNS[n] = o

def shoot(name, samples=48, passes=('sky', 'key', 'rim', 'emit'), pct=100):
    s = bpy.context.scene; s.render.resolution_percentage = pct; s.cycles.samples = samples; bg = s.world; bg.use_nodes = True
    B = next(n for n in bg.node_tree.nodes if n.type == 'BACKGROUND')
    ems = [(m, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')) for m in bpy.data.materials if m.get('emit')]
    pts = [o for o in s.objects if o.type == 'LIGHT' and o.name not in ('key', 'rim')]
    for p in passes:
        B.inputs[0].default_value = (1, 1, 1, 1); B.inputs[1].default_value = 1 if p == 'sky' else 0
        for n in ('key', 'rim'): SUNS[n].hide_render = p != n
        for m, b in ems: b.inputs['Emission Strength'].default_value = m['emit'] if p == 'emit' else 0
        for o in pts: o.hide_render = p != 'emit'
        s.render.filepath = f'{OUT}{name}-{p}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print('##', name, p, round(time.time()-t, 1), 's', flush=True)
