from comfy import *
from to3d import model
ready()
for w in ("w_torch","w_fclub"):
    g={"bl":N("LoadBackgroundRemovalModel",bg_removal_name="birefnet.safetensors"),"i":N("LoadImage",image=w+".png")}
    g["b"]=N("RemoveBackground",bg_removal_model=["bl",0],image=["i",0]); g["m"]=N("MaskToImage",mask=["b",0]); g["s"]=N("SaveImage",images=["m",0],filename_prefix=w+"_mask"); submit(g)
for n,f in (("jvul",8600),("torch",5200),("subahu",12500)): print(n,submit(model(f"m_{n}.png","t_"+n,faces=f)))
