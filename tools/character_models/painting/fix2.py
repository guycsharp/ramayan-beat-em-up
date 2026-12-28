from comfy import *
from to3d import model
from PIL import Image, ImageDraw
import numpy as np
q=req("/queue"); req("/queue",{"clear":True})
try: req("/interrupt",{})
except Exception as e: print(e)
im=Image.open("cin/m_hanuman.png").convert("RGB"); d=ImageDraw.Draw(im); d.polygon([(798,430),(866,430),(866,459),(850,456),(825,449),(808,446)],fill=im.getpixel((1000,20))); im.save("cin/m_hanuman.png"); im.crop((740,380,960,560)).resize((660,540)).save("tuft.png")
a=np.asarray(Image.open("cout/sita_d_2_00001_.png").convert("RGB"),float)/255
r,g,b=a[...,0],a[...,1],a[...,2]
yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]
box=(yy>480)&(yy<575)&(xx>445)&(xx<595)
skin=box&(r>g*1.25)&(g>b*1.12)&(g<.62)&(r<.92)
lum=a@[.3,.59,.11]
k=skin[...,None].astype(float)
from scipy.ndimage import gaussian_filter
k=np.clip(gaussian_filter(k,(1,1,0))*1.3,0,1)
pink=np.clip(np.array([.95,.36,.62])*(lum/np.median(lum[skin]))[...,None],0,1)
Image.fromarray(((a*(1-k)+pink*k)*255).astype("u1")).save("cin/sita_2.png")
src=open("paint_cast.py",encoding="utf8").read().split("ready()")[0]; exec(src)
p=C["sita"].replace("lotus pink fitted blouse with short sleeves and gold borders","long lotus pink silk tunic with short sleeves and gold borders, the same pink silk covers the whole chest, stomach and waist down to the gold belt")+" Small gold handled throwing daggers in pink sheaths on both sides of the belt."
gr=image(p+ST,[1,2],"sita_e",1088,1024); gr["im"]=N("LoadImage",image="sita_2.png"); gr["en"]=N("VAEEncode",pixels=["im",0],vae=["v",0])
gr["k1"]["inputs"].update(latent_image=["en",0],denoise=.4,steps=14); gr["k2"]["inputs"].update(latent_image=["en",0],denoise=.55,steps=14)
r_=wait(submit(gr),300); print(r_ and r_["status"]["status_str"])
S=Image.new("RGB",(1632,512)); S.paste(Image.open("cin/sita_2.png").resize((544,512)),(0,0))
for i in(1,2): S.paste(Image.open(f"cout/sita_e_{i}_00001_.png").convert("RGB").resize((544,512)),(544*i,0))
S.save("se.png")
for n,f in (("hanuman",10500),("jambavan",12000),("jatayu",12500)): print(n,submit(model(f"m_{n}.png","t_"+n,faces=f)))
