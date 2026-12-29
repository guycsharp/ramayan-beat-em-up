import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_fill_holes,binary_opening,label
o=lambda n:Image.open(f"cout/d_{n}_00001_.png").convert("RGB")
def cut(im):
    a=np.asarray(im,float); bg=np.median(np.concatenate([a[:6].reshape(-1,3),a[:,:6].reshape(-1,3)]),0)
    m=binary_fill_holes(binary_opening(np.abs(a-bg).max(2)>34,iterations=2)); l,k=label(m); m=l==1+np.argmax(np.bincount(l.ravel())[1:])
    return Image.fromarray(np.dstack([a,m*255.]).astype(np.uint8))
body=cut(o("ravbody_2")); h=cut(o("ravhead_1")); w,H=h.size; h=h.crop((0,0,w,int(H*.78))); h=h.crop(h.getbbox())
A=np.asarray(h).copy(); yy,xx=np.mgrid[:A.shape[0],:A.shape[1]]; hw=A.shape[1]; hh=A.shape[0]; dark=A[...,:3].max(2)<60
t=np.clip((yy/hh-.70)/.24,0,1); jaw=np.abs(xx-hw/2)<hw*.27*np.sqrt(1-t**2)
A[...,3]=np.where((yy/hh>.70)&~jaw&~(dark&(yy/hh<.86)),0,A[...,3]); h=Image.fromarray(A); h=h.crop(h.getbbox())
W=1500; c=Image.new("RGBA",(W,1080),(226,226,226,255)); cx=W//2-0; off=cx-body.width//2
def put(x,y,s,flip):
    q=h.resize((int(h.width*s),int(h.height*s)),Image.LANCZOS); q=q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q; c.alpha_composite(q,(int(x-q.width/2),int(y-q.height)))
for i in (4,3,2,1,0):
    put(cx-112-i*78,338+i*4,.36-.028*i,0)
    if i<4: put(cx+112+i*92,338+i*4,.36-.028*i,1)
c.alpha_composite(body,(off,40)); c.convert("RGB").crop((130,0,1370,1080)).save("cin/ravana_ten.png")
f=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",26)
def sheet(items,cols,out):
    cw,ch=440,470; S=Image.new("RGB",(cols*cw,-(-len(items)//cols)*ch),"#e4e4e4"); d=ImageDraw.Draw(S)
    for i,(t,n) in enumerate(items):
        q=Image.open("cin/ravana_ten.png") if n=="ten" else o(n); q.thumbnail((cw-8,ch-50),Image.LANCZOS); x,y=i%cols*cw,i//cols*ch
        S.paste(q,(x+(cw-q.width)//2,y+46+(ch-50-q.height)//2)); d.text((x+cw//2,y+24),t,fill="#222",font=f,anchor="mm")
    S.save(out)
sheet([("6 Maricha","maricha_1"),("6 Maricha as the deer","maricha_deer_2"),("7 Kabandha","kabandha3_3"),("8 Dundubhi","dundubhi_2"),("9 Mayavi","mayavi_2"),("10 Vali","vali_1"),("11 Akshayakumara","akshayakumara_1"),("12 Suvannamaccha","suvannamaccha3_4"),("13 Dhumraksha","dhumraksha_2"),("14 Vajradamshtra","vajradamshtra_1"),("15 Prahasta","prahasta_2"),("16 Kumbhakarna","kumbhakarna_1"),("17 Atikaya","atikaya_1"),("18 Indrajit","indrajit_2"),("19 Makaradhwaja","makaradhwaja_1"),("19 Ahiravana","ahiravana_2"),("20 Mahodara","mahodara_2"),("20 Ravana","ten")],6,"levels6_20_bosses.png")
sheet([("6 Wild beast","beast_1"),("7 Giant bat","bat_1"),("8 Vanara scout","vscout_1"),("8 Buffalo","buffalo_1"),("9 Cave demon","cave_1"),("10 Vanara guard","vguard_1"),("12 Merfolk","merfolk_2"),("14 War elephant","elephant_2"),("Lanka soldier","soldier_2"),("15 Shield bearer","shield_1"),("18 Sorcerer","sorcerer_1")],6,"levels6_20_enemies.png")
