from comfy import *
from to3d import model
from PIL import Image
Image.open("cout/lakshmana_2_00001_.png").convert("RGB").save("cin/m_lakshmana.png")
Image.open("cout/w_twin_1_00001_.png").convert("RGB").save("cin/w_twin.png")
ready()
g={"bl":N("LoadBackgroundRemovalModel",bg_removal_name="birefnet.safetensors"),"i":N("LoadImage",image="w_twin.png")}
g["b"]=N("RemoveBackground",bg_removal_model=["bl",0],image=["i",0]); g["m"]=N("MaskToImage",mask=["b",0]); g["s"]=N("SaveImage",images=["m",0],filename_prefix="w_twin_mask")
a=submit(g); b=submit(model("m_lakshmana.png","t_lakshmana",faces=10500))
for i in(a,b): r=wait(i,900); print(r and r["status"]["status_str"],flush=True)
