import sys,os
sys.path.insert(0,os.getcwd())
from kit.gltf import Glb
from kit.render import shot, sheet
out,path,yaws,span,size,*ks=sys.argv[1:]
g=Glb(path); n=int(size); im=[]
for y in yaws.split(","):
    for k in ks:
        a,t=k.split("@"); im.append(shot(g,a,float(t),float(y),8,size=(n,n),span=float(span),ss=1))
sheet(im,len(ks)).save(out)
