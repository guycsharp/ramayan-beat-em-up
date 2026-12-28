from comfy import *
from PIL import Image
import glob
ST=open("paint_cast.py",encoding="utf8").read().split('ST="')[1].split('"')[0]
W=("Game asset, digital painting: one single spread VULTURE wing alone, no bird, no body, isolated and centred, whole wing inside the picture with empty margin on every side. Wing root at the lower left, the wing reaches up and to the right. Very broad, long, heavy plank shaped vulture wing, "
"seven long separated finger feathers at the tip with deep gaps between them, ragged slightly worn feather ends, a thick muscular leading edge. Colours: small dusty pale buff brown covert feathers along the leading edge, a row of dark brown feathers below, long almost black slate flight feathers. No gold, no metal, no jewellery.")
ready(); jobs=[]
jobs.append(submit(image(W+ST,[1,2,3],"vw",1024,1024)))
for tag,dn in (("vx",.80),("vy",.90)):
    g=image(W+ST,[1,2,3],tag); g["im"]=N("LoadImage",image="jwing_old.png"); g["en"]=N("VAEEncode",pixels=["im",0],vae=["v",0])
    for k in (1,2,3): g[f"k{k}"]["inputs"].update(latent_image=["en",0],denoise=dn,steps=14)
    jobs.append(submit(g))
for j in jobs: r=wait(j,500); print(r and r["status"]["status_str"],flush=True)
S=Image.new("RGB",(1530,1530))
for r,t in enumerate(("vw","vx","vy")):
    for i in (1,2,3): S.paste(Image.open(sorted(glob.glob(f"cout/{t}_{i}_*.png"))[-1]).convert("RGB").resize((505,505)),((i-1)*510,r*510))
S.save("wc.png")
