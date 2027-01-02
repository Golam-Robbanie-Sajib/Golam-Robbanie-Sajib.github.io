import json,os,sys,shutil,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from conf import SCENES
D=sys.argv[1] if len(sys.argv)>1 else 'art/'; os.makedirs(D,exist_ok=True); IA=1760/990; ONLY=sys.argv[2:]; EXT='avif'; MP=15.9e6
rd=lambda n,k: Image.open(f'hi/{n}-{k}.png')
al=lambda n: np.asarray(rd(n,'c').getchannel('A'))
def hidden(sc,l,v):
    """what the sheets in front always cover, with room to drift: never seen, so stored blank"""
    ls=sc['layers']; i=[x['n'] for x in ls].index(l['n']); m=None
    for u in ls[i+1:]:
        if u.get('cels') or u.get('sway') or u.get('bob') or (v=='p' and (u.get('tall') or l.get('tall'))): continue
        a=(al(u['n'])>250).astype(np.uint8); m=a if m is None else np.maximum(m,a)
    if m is None: return None
    d=int(m.shape[1]*.034); m=cv2.copyMakeBorder(m,d,d,d,d,cv2.BORDER_REPLICATE); m=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*d+1,2*d+1)))[d:-d,d:-d]; return m if m.any() else None
def blank(im,m,k):
    a=np.asarray(im).copy(); q=cv2.resize(m,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_NEAREST)>0
    if k=='c': keep=~q&(a[...,3]>0); a[q,:3]=(a[keep,:3].mean(0) if keep.any() else 0)
    else: a[q]=0
    return Image.fromarray(a)
def strip(sc,l):
    sx=sc['ca']/IA*.99; q=l.get('tall')
    if q: k=q['k']; a=q['c'][0]-q['at'][0]*k*sx; b=q['c'][0]+(1-q['at'][0])*k*sx
    else: f=sc.get('tall',sc['focus'])[0]; m=.5+(f-.5)*(1-sx); a,b=m-sx/2,m+sx/2
    return max(0,a-.03),min(1,b+.03)
def patch(n,ref):
    """a drawing that only changes a small part of another is stored as that part alone"""
    a,b=al(n).astype(int),al(ref).astype(int)
    if ((b-a)>50).sum()>40 or ((a-b)>50).sum()>400: return None
    d=np.abs(np.asarray(rd(n,'c')).astype(int)[...,:3]-np.asarray(rd(ref,'c')).astype(int)[...,:3]).max(-1)*(a>8)
    for k in 'it':
        x=np.abs(np.asarray(rd(n,k)).astype(int).reshape(rd(n,k).size[::-1]+(-1,))[...,0]-np.asarray(rd(ref,k)).astype(int).reshape(rd(ref,k).size[::-1]+(-1,))[...,0]).astype(np.uint8); d=np.maximum(d,cv2.resize(x,(d.shape[1],d.shape[0])))
    m=cv2.morphologyEx((d>14).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))); m=cv2.dilate(m,np.ones((25,25)))
    if not m.any() or m.sum()>.35*(b>8).sum(): return None
    return m
Q=dict(c=70,i=62,t=58,g=60)
def main(v):
    MAP={}; tot={}; jobs=[]
    old={} if not ONLY or not os.path.exists(D+f'map-{v}.json') else json.load(open(D+f'map-{v}.json')); MAP.update(old)
    for s,sc in SCENES.items():
        if ONLY and s not in ONLY: continue
        prim=[(l['n'],l,None) for l in sc['layers']]; ex=[]
        for l in sc['layers']:
            C=[l['n']]+l.get('cels',[])
            for n in l.get('cels',[]):
                ref=None; m=None
                for q in C:
                    if q!=n and (s!='voice' or q in('cel09-hero',)) and not any(e[0]==q and e[2] is not None for e in ex):
                        m=patch(n,q)
                        if m is not None: ref=q; break
                ex.append((n,l,(ref,m) if ref else None))
        for tag,grp in (('a',prim),('x',ex)):
            R={}; hid={}
            for n,l,pt in grp:
                a=al(n); h,w=a.shape; a=a*(pt[1]>0) if pt else a; ys,xs=np.where(a>3); b=[0,0,1,1] if l.get('sky') else [max(0,xs.min()/w-.005),max(0,ys.min()/h-.008),min(1,xs.max()/w+.005),min(1,ys.max()/h+.008)]
                if v=='p': x0,x1=strip(sc,l); b[0],b[2]=max(b[0],x0),min(b[2],x1)
                if b[2]-b[0]<.004: b[2]=b[0]+.004
                R[n]=b; hid[n]=hidden(sc,l,v) if tag=='a' else None
            for k in 'citg':
                ims=[]
                for n,l,pt in grp:
                    if not os.path.exists(f'hi/{n}-{k}.png') or (pt and k=='g') or (l.get('sky') and k=='g'): continue
                    m=rd(n,k); m=blank(m,hid[n],k) if hid[n] is not None else m; w,h=m.size
                    if pt and k=='c': a=np.asarray(m).copy(); a[...,3]=a[...,3]*(cv2.GaussianBlur((pt[1]>0).astype(np.float32),(0,0),3)>.5); m=Image.fromarray(a)
                    b=R[n]; bx=[int(b[0]*w),int(b[1]*h),int(np.ceil(b[2]*w)),int(np.ceil(b[3]*h))]; m=m.crop(bx)
                    if v=='p' and tag=='x' and k!='g': m=m.resize((max(2,round(m.width*.78)),max(2,round(m.height*.78))),3)
                    if l.get('sky') and k=='c': m=m.convert('RGB').resize((m.width*2//3,m.height*2//3),3)
                    if k=='g' and np.asarray(m).max()<6: continue
                    ims.append((n,m,[round(bx[0]/w,5),round(bx[1]/h,5),round(bx[2]/w,5),round(bx[3]/h,5)],pt[0] if pt else None))
                # shelves, tallest first, several sheets if one would be too large to unpack comfortably
                ims.sort(key=lambda q:-q[1].height); part=0
                while ims:
                    lim=max(5000 if k!='g' else 2000,max(m.width for _,m,_,_ in ims)); x=y=rh=W=0; pos=[]; take=0
                    for n,m,b,r in ims:
                        nx,ny,nr=(0,y+rh+2,0) if x and x+m.width>lim else (x,y,rh)
                        if take and max(W,nx+m.width)*(ny+max(nr,m.height))>MP: break
                        x,y,rh=nx,ny,nr; pos.append((x,y)); x+=m.width+2; rh=max(rh,m.height); W=max(W,x); take+=1
                    o=Image.new('RGBA' if k=='c' else 'RGB' if k=='g' else 'L',(W,y+rh)); f=f'{v}-{s}-{tag}{k}{part or ""}.{EXT}'
                    for (n,m,b,r),(px,py) in zip(ims[:take],pos):
                        o.paste(m.convert(o.mode),(px,py)); MAP[f'{n}-{k}']=[f,px,py,m.width,m.height]+b+([r] if r else [])
                    jobs.append((o,f,k,s)); ims=ims[take:]; part+=1
    def save(j):
        o,f,k,s=j; o.save(D+f,quality=Q[k],speed=6,**({'subsampling':'4:4:4'} if k=='c' else {})); return s,f,os.path.getsize(D+f)
    with ThreadPoolExecutor(2) as ex_:
        for s,f,z in ex_.map(save,jobs): tot[s]=tot.get(s,0)+z
    json.dump(MAP,open(D+f'map-{v}.json','w'),separators=(',',':')); print(v,round(sum(tot.values())/1e6,2),'MB',{a:round(b/1e6,2) for a,b in tot.items()},flush=True)
if __name__=='__main__':
    for v in 'dp': main(v)
