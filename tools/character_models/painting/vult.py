from comfy import *
from PIL import Image
src=open("paint_cast.py",encoding="utf8").read().split("ready()")[0]; exec(src)
B=("an old humanoid Indian vulture king standing upright like a man. VULTURE HEAD, not an eagle: small completely bald head with bare wrinkled dusky pink-grey skin, no feathers on the head, no crest, heavy wrinkled skin folds over deep set dark amber eyes, a long heavy dull grey horn coloured beak strongly hooked at the tip. LONG BARE WRINKLED PINK-GREY NECK, curved forward like a vulture, clearly visible, rising out of a thick fluffy cream ruff of down feathers that lies only around the base of the neck on the shoulders. Slightly hunched high shoulders. ")
A=("Broad chested muscular body with slate dark brown feathers, two strong human shaped feathered arms with big clenched scaly hands with dark talon nails, strong feathered thighs, grey scaly shins and big clawed bird feet. Bronze and gold collar plate with turquoise gems below the ruff, gold upper arm rings and wrist guards, wide belt with a round sun buckle, deep turquoise short dhoti with gold border and front sash, a thin plain gold circlet with one small turquoise on the bald head. No wings visible. Simple bold readable shapes.")
Image.open("cout/jvul_3_00001_.png").convert("RGB").save("cin/jv.png")
ready(); jobs=[]
for tag,img,dn in (("va","jv.png",.88),("vb","ram_t.png",.95)):
    g=image(T+"Jatayu, "+B+A+ST,[1,2,3],tag,1088,1024); g["im"]=N("LoadImage",image=img); g["en"]=N("VAEEncode",pixels=["im",0],vae=["v",0])
    for k in (1,2,3): g[f"k{k}"]["inputs"].update(latent_image=["en",0],denoise=dn,steps=14)
    jobs.append(submit(g))
jobs.append(submit(image("Premium mobile fantasy RPG character portrait, digital painting, head and shoulders, three-quarter view facing right. Jatayu, "+B+"Bronze and gold collar plate with turquoise gems, dark brown feathered shoulders, a thin plain gold circlet with one small turquoise. Noble, wise and fierce."+ST,[1,2,3],"vp",1024,1024)))
for j in jobs: r=wait(j,500); print(r and r["status"]["status_str"],flush=True)
S=Image.new("RGB",(1950,1860))
import glob
for r,t in enumerate(("va","vb","vp")):
    for i in (1,2,3):
        im=Image.open(sorted(glob.glob(f"cout/{t}_{i}_*.png"))[-1]).convert("RGB"); im.thumbnail((640,615)); S.paste(im,((i-1)*650,r*620))
S.save("pc.png")
