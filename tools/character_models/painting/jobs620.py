"""Bodies and weapon masks for the first eight bosses, ahead of the scenery."""
from comfy import *
from to3d import model
import json,shutil,urllib.request
def front(g): urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8199/prompt",json.dumps({"prompt":g,"front":True}).encode(),{"Content-Type":"application/json"}))
o=lambda n:f"cout/d_{n}_00001_.png"
B=dict(maricha="maricha_1",kabandha="kabandha3_3",dundubhi="dundubhi_2",mayavi="mayavi_2",vali="vali_1",kumbha="kumbhakarna_1",indrajit="indrajit_2",ravana="ravbody_2")
for n,f in B.items(): shutil.copy(o(f),f"cin/m_{n}.png")
shutil.copy("cin/m_vali_notail.png","cin/m_vali.png")
shutil.copy("cout/d_ravhead_1_00001_.png","cin/m_ravhead.png")
J=[model("m_ravhead.png","t_ravhead",faces=900,tex=1024)]+[model(f"m_{n}.png","t_"+n,faces=7600 if n=="ravana" else 12300) for n in ("ravana","indrajit","kumbha","vali","mayavi","dundubhi","kabandha","maricha")]
for g in J: front(g)  # the last one queued runs first
for w in ("w_mclub_1","w_kbclub_2","w_isword_1","w_rsword_2"):
    n=w[:-2]; shutil.copy(f"cout/{w}_00001_.png",f"cin/{n}.png")
    g={"bl":N("LoadBackgroundRemovalModel",bg_removal_name="birefnet.safetensors"),"i":N("LoadImage",image=n+".png")}
    g["b"]=N("RemoveBackground",bg_removal_model=["bl",0],image=["i",0]); g["m"]=N("MaskToImage",mask=["b",0]); g["s"]=N("SaveImage",images=["m",0],filename_prefix=n+"_mask"); front(g)
