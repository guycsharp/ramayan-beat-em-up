from comfy import *
import json,shutil,urllib.request
def front(g): urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8199/prompt",json.dumps({"prompt":g,"front":True}).encode(),{"Content-Type":"application/json"}))
for w in "w_dmace_2 w_vclub_2 w_pclub_1 w_amace_2 w_mkmace_2 w_gmace_2 w_shmace_2 w_asword_2 w_lsword_1 w_mtrident_2 w_staff_1 w_shield_1 w_aksword_1".split():
    n=w[:-2]
    from PIL import Image
    im=Image.open(f"cout/{w}_00001_.png").convert("RGB")
    if n=="w_aksword": im=im.rotate(180)  # painted with the handle up
    im.save(f"cin/{n}.png")
    g={"bl":N("LoadBackgroundRemovalModel",bg_removal_name="birefnet.safetensors"),"i":N("LoadImage",image=n+".png")}
    g["b"]=N("RemoveBackground",bg_removal_model=["bl",0],image=["i",0]); g["m"]=N("MaskToImage",mask=["b",0]); g["s"]=N("SaveImage",images=["m",0],filename_prefix=n+"_mask"); front(g)
