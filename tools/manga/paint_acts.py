from paint import *
import sys,re
# which extra drawings each layer has; the light of the scene itself is reused unless the pose is far from it
A=dict(cover=dict(hero=2,fg=2),night=dict(hero=3),inside=dict(fg=2),teach=dict(hero=3,co=2),ship=dict(hero=2,fg=2),tech=dict(hero=5,fg=1),approve=dict(hero=4,co=2),dawn=dict(hero=4,fg=2),morning=dict(co=4))
for n in sys.argv[1:] or A:
    sk,grp=RECIPE[n]; K=dict(grp); gs=[g for g,_ in grp]; base=measured(n,gs)
    for g,c in A[n].items():
        for k in range(1,c+1):
            if n=='morning' and k==1: continue
            t=f'{n}{k}'; f=f'out/{t}-{g}-key.exr'
            if not os.path.exists(f): print('missing',f); continue
            gi=measured('x',[g],t,n)[g] if os.path.exists(f'out/{t}-gi.exr') else base[g]
            L=layers(f,f.replace('-key','-rim'),gi=gi,**K[g]); hi(t,g,L['ani'],L['a'],np.where(L['a']>0,L['inkm'],0),L['lev'],half(L['glow'])); print('painted',t,g,flush=True)
