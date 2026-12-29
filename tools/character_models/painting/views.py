# plain front and side view of a raw model with a measuring grid
import sys,os,numpy as np
sys.path.insert(0,os.getcwd())
from kit.sculpt import Sculpt
from kit.sculptfig import BODY
from PIL import Image,ImageDraw
out=sys.argv[1]; ims=[]; WD=1400 if os.environ.get("YAW") else 800; HW=WD//2; K=HW//70-0
for n in sys.argv[2:]:
    b=Sculpt("sources/"+n,"body",BODY[2:],lambda c,m,p,q:(c,m*0)); 
    if os.environ.get('YAW'):  # an animal painted from the side, turned to the front
        from kit.beast import face_front; face_front(b,float(os.environ['YAW']))
    P,C=b.P,b.vertex_color
    print(n,P.min(0).round(3),P.max(0).round(3),len(b.F))
    c=P[b.F].mean(1); fc=C[b.F].mean(1); nn=np.cross(P[b.F[:,1]]-P[b.F[:,0]],P[b.F[:,2]]-P[b.F[:,0]]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
    for ax,sg,dep in ((0,1,2),(2,1,0),(2,-1,0)):
        im=Image.new("RGB",(WD,800),"#dde"); d=ImageDraw.Draw(im)
        key=c[:,dep]*(1 if dep==2 else (-sg))
        for i in np.argsort(key):
            sh=.55+.45*abs(nn[i,dep]); q=P[b.F[i]]
            d.polygon([(HW+sg*v[ax]*700,760-v[1]*700) for v in q],fill=tuple((fc[i]*sh*255).clip(0,255).astype(int)))
        for k in range(-K,K+1): x=HW+k*70; d.line([(x,40),(x,770)],fill="#36c" if k else "#000"); d.text((x+2,772),f"{k/10*sg:.1f}",fill="#000")
        for k in range(11): y=760-k*70; d.line([(40,y),(WD-40,y)],fill="#c44"); d.text((4,y-6),f"{k/10:.1f}",fill="#000")
        ims.append(im)
S=Image.new("RGB",(WD*3,800*(len(ims)//3)))
for i,im in enumerate(ims): S.paste(im,(WD*(i%3),800*(i//3)))
S.save(out)
