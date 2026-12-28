from PIL import Image,ImageDraw,ImageFont
import numpy as np
f=ImageFont.truetype("arial.ttf",15)
S=Image.new("RGB",(1800,900),"white")
for i,n in enumerate(("lakshmana","rama")):
    im=Image.open(f"cin/m_{n}.png"); a=np.asarray(im,float); bg=a[5,5]
    sat=a.max(2)-a.min(2); dark=a.mean(2)<bg.mean()-75
    m=(sat>45)|dark
    ys=np.nonzero(m.sum(1)>4)[0]; xs=np.nonzero(m.sum(0)>4)[0]
    y0,y1,x0,x1=ys[0],ys[-1],xs[0],xs[-1]; h=y1-y0; cx=(x0+x1)/2
    k=860/h; c=im.crop((int(cx-450/k),int(y0-10/k),int(cx+450/k),int(y0+890/k))).resize((900,900))
    d=ImageDraw.Draw(c)
    for t in np.arange(0,1.01,.05):
        y=10+860*(1-t); d.line((0,y,900,y),fill=(255,0,0) if round(t*20)%2==0 else (255,170,170)); d.text((2,y-15),f"{t:.2f}",font=f,fill=(200,0,0))
    for t in np.arange(-.5,.51,.05):
        x=450+860*t; d.line((x,0,x,900),fill=(0,0,255) if round(t*20)%2==0 else (170,170,255)); d.text((x+1,880),f"{t:.2f}"[-4:],font=f,fill=(0,0,200))
    S.paste(c,(i*900,0)); print(n,(x0,x1,y0,y1))
S.save("grid.png")
