from comfy import *
from to3d import model
from PIL import Image
Image.open("cout/sita_e_1_00001_.png").convert("RGB").save("cin/m_sita.png")
Image.open("cout/w_dagger_1_00001_.png").convert("RGB").save("cin/w_dagger.png")
g={"bl":N("LoadBackgroundRemovalModel",bg_removal_name="birefnet.safetensors"),"i":N("LoadImage",image="w_dagger.png")}
g["b"]=N("RemoveBackground",bg_removal_model=["bl",0],image=["i",0]); g["m"]=N("MaskToImage",mask=["b",0]); g["s"]=N("SaveImage",images=["m",0],filename_prefix="w_dagger_mask"); submit(g)
print(submit(model("m_sita.png","t_sita",faces=10500)))
