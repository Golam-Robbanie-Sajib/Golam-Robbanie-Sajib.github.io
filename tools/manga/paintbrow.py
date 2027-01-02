import numpy as np, cv2
from PIL import Image
W,H=2048,512; r=np.random.RandomState(4); a=np.zeros((H,W),np.float32)
def side(flip):
    for k in range(520):
        t=r.rand()**.9; u=.415-.335*t; cen=.50+.05*np.sin(t*2.4)-.16*max(0,t-.62)**1.3*2; th=(.088*(1-t**3.2)+.008)*min(1,.55+t*5); v=cen+r.uniform(-1,1)*th; L=.030+.022*r.rand(); an=.9*(1-min(1,t*3.2))+.16-.34*t; x0,y0=u,v; x1=u-L*np.cos(an); y1=v+L*np.sin(an)*2.2*(.5 if t>.25 else 1)
        if abs(y1-cen)>th*1.25: y1=cen+np.sign(y1-cen)*th*1.2
        f=(lambda x:1-x) if flip else (lambda x:x); cv2.line(a,(int(f(x0)*W),int((1-y0)*H)),(int(f(x1)*W),int((1-y1)*H)),1.,r.randint(3,6),cv2.LINE_AA)
side(0); side(1); a=cv2.GaussianBlur(a,(0,0),1.0); im=np.zeros((H,W,4),np.uint8); im[...,:3]=255; im[...,3]=np.clip(a*255,0,255); Image.fromarray(im).save('tex/me_brow.png')
