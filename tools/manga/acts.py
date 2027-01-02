import sys; sys.argv = [sys.argv[0], '-']+sys.argv[1:]
exec(open('/home/claude/manga/scenes.py').read().split("if __name__ == '__main__'")[0])
import numpy as np, json
BARS.update(a1=(26, 54, 34, 0), a2=(54, 30, 18, 0), a3=(20, 34, 50, 8), lo=(12, 12, 12, 0), hi=(58, 58, 58, 12))
B = lambda m, **k: (lambda i, q: dict(mood=m, **k))
M4 = [('a1', 'a2', 'calm', 'a3'), ('a3', 'calm', 'a1', 'a2')]
blink = [dict(face=dict(e_close=.55)), dict(face=dict(e_close=1))]
ACT = {
 ('cover', 'hero'): blink, ('cover', 'fg'): [dict(co=B('a1', arms=(64, 6))), dict(co=B('a3', arms=(74, 22)))],
 ('night', 'hero'): [dict(type=dict(L=(0, 0, .022), R=(.02, 0, 0))), dict(type=dict(L=(-.02, .01, 0), R=(0, .01, .024)), nod=-2), dict(type=dict(L=(.018, 0, .010), R=(-.03, .012, .014)), nod=-3)],
 ('inside', 'fg'): [dict(co=B('hi', arms=(50, 78))), dict(co=B('a1', arms=(78, 50)))],
 ('teach', 'hero'): blink+[dict(face=dict(m_a=.55))], ('teach', 'co'): [dict(co=B('new', arms=(10, -5))), dict(co=B('calm', arms=(70, 60)))],
 ('ship', 'hero'): blink, ('ship', 'fg'): [dict(co=lambda i, q, M=M: dict(mood=M[i % 4], arms=(q['arms'][1], q['arms'][0]) if i % 2 == k else q['arms'])) for k, M in enumerate(M4)],
 ('tech', 'hero'): [dict(arm=0), dict(arm=.22), dict(arm=.62), dict(arm=1.07), dict(face=dict(e_close=1))], ('tech', 'fg'): [dict(co=B('lo', arms=(-20, -10), pitch=2, roll=-4))],
 ('approve', 'hero'): [dict(stamp=1), dict(stamp=.55), dict(stamp=-.44), dict(face=dict(e_close=1))], ('approve', 'co'): [dict(co=B('calm', arms=(-20, -20))), dict(co=B('happy', arms=(62, 62), pitch=2))],
 ('dawn', 'hero'): [dict(yaw=10), dict(yaw=2), dict(yaw=-8), dict(yaw=-36)], ('dawn', 'fg'): [dict(co=B('calm', arms=(20, 0))), dict(co=B('a3', arms=(80, 64), roll=5))],
 ('morning', 'co'): [dict(co=B('happy', arms=(58, -8))), dict(co=B('happy', arms=(84, -8), roll=2)), dict(co=B('calm', arms=(40, -14))), dict(co=B('a1', arms=(70, -4), roll=1))], ('morning', 'desk'): [dict()],
}
def build(n, t, gi=False):
    global GI
    start(); IDN[0] = 1; T.clear(); T.update(t); _n[0] = 0; d = SC[n]()
    if 'face' in t: kb = LASTH.face.data.shape_keys.key_blocks; [setattr(kb['target_%d' % LASTH.EX[k]], 'value', v) for k, v in t['face'].items()]; LASTH.up()
    return d
def one(n, g, k, t, bx, scale=2):
    d = build(n, t); gr = d['groups']; S.render.resolution_x, S.render.resolution_y = 1760, 990; S.cycles.samples = 8; S.render.resolution_percentage = scale*100; S.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; S.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth = '16'
    S.render.use_border = True; S.render.use_crop_to_border = False; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = bx
    low = []; [low.extend(gr[q]) for q in list(gr)[:list(gr).index(g)]]; ob = gr[g]; allL = [o for v in d['lights'].values() for o in v]; t0 = time.time(); tag = n if (n, g) == ('morning', 'desk') or (n == 'morning' and k == 0) else f'{n}{k+1}'
    for o in [o for o in S.objects if o.type == 'MESH']: o.visible_camera = o in ob or o in low; o.is_holdout = o in low and o not in ob
    for q, L in d['lights'].items():
        for o in allL: o.hide_render = o not in L
        S.render.filepath = f'/home/claude/manga/out/{tag}-{g}-{q}{"d" if scale == 1 else ""}.exr'; bpy.ops.render.render(write_still=True)
    print('##act', tag, g, round(time.time()-t0, 1), flush=True)
BX = json.load(open('/home/claude/manga/boxes.json')) if os.path.exists('/home/claude/manga/boxes.json') else {}
if __name__ == '__main__':
    q = sys.argv[2]; names = sys.argv[3:]
    for (n, g), L in ACT.items():
        if names and n not in names and f'{n}-{g}' not in names: continue
        if q == 'gi' and (n, g) not in (('tech', 'hero'), ('approve', 'hero')): continue
        for k, t in enumerate(L):
            if q == 'gi':
                if 'face' in t: continue
                GI = True; d = build(n, t); a, b, kk, sk, sc_ = LT[n]
                for o in d['lights']['rim']: o.hide_render = True
                x = BX[n+'-'+g]; S.render.use_border = True; S.render.use_crop_to_border = False; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = x
                light(f'{n}{k+1}', d['lights']['key'], (a, b, kk), sk, sc_, smp=48)
            else: one(n, g, k, t, BX[n+'-'+g], 1 if q == 'draft' else 2)
