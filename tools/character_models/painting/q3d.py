from comfy import *
from to3d import model
from PIL import Image, ImageDraw
im=Image.open("cout/hanuman_nt_1_00001_.png").convert("RGB"); d=ImageDraw.Draw(im); bg=im.getpixel((1000,20))
d.rectangle([785,380,900,436],fill=bg); im.save("cin/m_hanuman.png"); im.crop((700,340,1088,600)).resize((776,520)).save("tuft.png")
Image.open("cout/jambavan_1_00001_.png").convert("RGB").save("cin/m_jambavan.png")
Image.open("cout/jatayu_2_00001_.png").convert("RGB").save("cin/m_jatayu.png")
src=open("paint_cast.py",encoding="utf8").read().split("ready()")[0]; exec(src)
ready(); jobs=[]
p=C["sita"].replace("lotus pink fitted blouse with short sleeves and gold borders","long lotus pink tunic with short sleeves and gold borders that fully covers the chest, stomach and waist down to the belt, no bare midriff, a light polished gold breastplate over it").replace("gold belt with round lotus buckle","gold belt with round lotus buckle with a row of small gold handled throwing daggers in pink sheaths on both hips")
g=image(p+ST,[1,2,3],"sita_d",1088,1024); g["im"]=N("LoadImage",image="sita_1.png"); g["en"]=N("VAEEncode",pixels=["im",0],vae=["v",0])
Image.open("cout/sita_1_00001_.png").convert("RGB").save("cin/sita_1.png")
for k in(1,2,3): g[f"k{k}"]["inputs"].update(latent_image=["en",0],denoise=.72,steps=14)
jobs.append(submit(g))
jobs.append(submit(image("One single ancient Indian throwing dagger, perfectly vertical, point up, flat side view. Broad short leaf-shaped glassy steel blade with pale rose to silver gradient, bright diagonal reflections, thick bevelled bright edges, a small gold lotus guard, lotus pink wrapped grip, round gold pommel with a small ruby."+ST+" Isolated object, centred, whole object visible with margin.",[1,2],"w_dagger",640,1024)))
Image.open("cout/w_gada_1_00001_.png").convert("RGB").save("cin/w_gada.png")
g={"bl":N("LoadBackgroundRemovalModel",bg_removal_name="birefnet.safetensors"),"i":N("LoadImage",image="w_gada.png")}
g["b"]=N("RemoveBackground",bg_removal_model=["bl",0],image=["i",0]); g["m"]=N("MaskToImage",mask=["b",0]); g["s"]=N("SaveImage",images=["m",0],filename_prefix="w_gada_mask"); jobs.append(submit(g))
for j in jobs: r=wait(j,400); print(r and r["status"]["status_str"],flush=True)
S=Image.new("RGB",(1700,520)); o=lambda n:Image.open(f"cout/{n}_00001_.png").convert("RGB")
for i in range(3): S.paste(o(f"sita_d_{i+1}").resize((425,400)),(i*425,0))
for i in range(2): S.paste(o(f"w_dagger_{i+1}").resize((200,320)),(1290+i*205,0))
S.save("sd.png")
for n,f in (("hanuman",10500),("jambavan",12000),("jatayu",12500)): print(n,submit(model(f"m_{n}.png","t_"+n,faces=f)))
