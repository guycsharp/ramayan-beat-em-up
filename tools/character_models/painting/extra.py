from comfy import *
from PIL import Image, ImageDraw
import runpy,sys
src=open("paint_cast.py",encoding="utf8").read().split("ready()")[0]; exec(src)
im=Image.open("cout/hanuman_3_00001_.png").convert("RGB"); bg=im.getpixel((1000,20)); d=ImageDraw.Draw(im)
f=lambda x,y:((x-1360)*1.6,y*1.6)
d.rectangle([f(1800,30),f(2038,262)],fill=bg); d.polygon([f(1791,334),f(2038,334),f(2038,520),f(1791,520)],fill=bg)
im.save("cin/hanuman_notail.png")
ready(); jobs=[]
p=C["hanuman"].split(" A long thick golden furry tail")[0]+" No tail."
g=image(p+ST,[1,2],"hanuman_nt",1088,1024)
g["im"]=N("LoadImage",image="hanuman_notail.png"); g["en"]=N("VAEEncode",pixels=["im",0],vae=["v",0])
for k in(1,2): g[f"k{k}"]["inputs"].update(latent_image=["en",0],denoise=.45,steps=14)
jobs.append(submit(g))
jobs.append(submit(image("Flat square texture filling the whole picture edge to edge: thick golden tawny monkey fur, big painted clumps all pointing straight down, rich smooth gradients from dark amber shadow to bright yellow highlight, hand painted mobile RPG game art, even lighting, no objects, no text.",[1],"fur",1024,1024)))
J="Premium mobile fantasy RPG character, digital painting, one single creature, full body, straight front view, symmetrical. Jatayu, the ancient noble king of vultures and eagles of the ancient Indian epic: a giant majestic eagle with golden brown and copper feathers, cream white head and neck feathers with a swept back crest, big strong hooked golden beak, fierce wise amber eyes, broad chest, both huge wings fully stretched out horizontally to the left and right with large clear separate layered feathers, dark brown and teal wing tips, short fanned tail below, two strong yellow legs hanging down with big open black talons. Wears a small gold crown with ruby and a gold neck collar with a red gem. Chibi proportions, big head. Simple bold readable shapes."
jobs.append(submit(image(J+ST,[1,2,3],"jatayu",1536,1024)))
for j in jobs: r=wait(j,400); print(r and r["status"]["status_str"])
