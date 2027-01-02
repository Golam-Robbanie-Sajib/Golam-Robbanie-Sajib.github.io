from paint import *
kw=dict(RECIPE['listen'][1][1][1])
for i in range(12):
    GI_=measured('x',['hero'],'cel%02d'%i,'listen')['hero']
    L=layers(f'out/cel{i:02d}-hero-key.exr',f'out/cel{i:02d}-hero-rim.exr',gi=GI_,**kw); a=half(L['a']); pm=lambda c: half(c*L['a'][...,None])/np.maximum(a,1e-3)[...,None]
    hi('cel%02d'%i,'hero',L['ani'],L['a'],np.where(L['a']>0,L['inkm'],0),L['lev'],half(L['glow']),s=.62)

kw=dict(RECIPE['listen'][1][2][1])
for i in range(6):
    GI_=measured('x',['fg'],'sur%02d'%i,'listen')['fg']
    L=layers(f'out/sur{i:02d}-fg-key.exr',f'out/sur{i:02d}-fg-rim.exr',gi=GI_,**kw); a=half(L['a']); pm=lambda c: half(c*L['a'][...,None])/np.maximum(a,1e-3)[...,None]
    hi('sur%02d'%i,'fg',L['ani'],L['a'],np.where(L['a']>0,L['inkm'],0),L['lev'],half(L['glow']),s=.68)
