import sys,os
sys.path.insert(0,os.getcwd())
from kit.gltf import Glb
from portrait import cutout
from PIL import Image
n,out,span,y,*yaws=sys.argv[1:]
g=Glb(f"../../assets/models/{n}.glb"); S=Image.new("RGB",(700*len(yaws),700),"#9ab")
for i,a in enumerate(yaws):
    f=cutout(g,"idle",0.,float(a),(700,700),float(span),(0,float(y),0)); f=f if f.size==(700,700) else f.resize((700,700)); S.paste(f,(700*i,0),f if f.mode=="RGBA" else None)
S.save(out)
