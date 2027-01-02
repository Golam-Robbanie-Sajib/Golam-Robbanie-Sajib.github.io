import numpy as np, cv2
from PIL import Image
M=np.load('tex/uvpos.npy'); im=np.asarray(Image.open('tex/male_M00_000_00_Face_00.png').convert('RGBA')).astype(np.float32)/255; x,y,z=[np.nan_to_num(M[...,i],nan=9) for i in range(3)]; ok=np.isfinite(M[...,0]); r=np.random.RandomState(3); c=im[...,:3].copy()
ss=lambda a,b,v: (lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
# hair strokes: short, falling outwards
U=(x*1.0)*2600; V=(z)*2600; n=r.rand(260,260).astype(np.float32); ang=np.sign(x)*np.where(np.abs(x)<.006,.15,.50)
u=U*np.cos(ang)+V*np.sin(ang); v=-U*np.sin(ang)+V*np.cos(ang); st=cv2.remap(cv2.GaussianBlur(n,(0,0),.7),((u*.95)%258).astype(np.float32),((v*.10)%258).astype(np.float32),cv2.INTER_LINEAR); st=np.clip((st-.36)*5,0,1)
ax=np.abs(x); f=ss(.05,.075,y)
zc=.0030-.0024*(ax/.029)**2; q=np.clip(1-(ax/.0285)**2,0,1); th=.0016+.0050*q**.7; mo=np.exp(-((z-zc)/np.maximum(th,1e-4))**4)*ss(0,.35,q)*(.45+.55*ss(.0005,.0045,ax))*f
so=np.exp(-((ax/.0105)**4+((z+.0250)/.0062)**4))*f; go=(np.exp(-((ax/.030)**4+((z+.052)/.016)**4))*.8+np.exp(-(((ax-.034)/.012)**2+((z+.030)/.016)**2))*.35)*f
d=np.clip(mo*(.50+.44*st)+so*(.38+.36*st)+go*(.13+.12*st),0,.96)[...,None]
c=c*(1-.18*np.exp(-((ax/.017)**4+((z+.0095)/.0075)**4))*f)[...,None]*1.0+0; lip=(np.exp(-((ax/.016)**4+((z+.0100)/.0055)**4))*f)[...,None]; c=c*(1-lip*.5)+c*np.array((1.02,.74,.72))*lip*.5
c=c*(1-d)+np.array((.17,.115,.11))*d; out=np.dstack([np.where(ok[...,None],c,im[...,:3]),im[...,3]]); Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save('tex/me_face.png')
