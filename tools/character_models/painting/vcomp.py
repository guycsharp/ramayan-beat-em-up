from comfy import *
from PIL import Image
import glob, numpy as np, cv2
src=open("vult.py",encoding="utf8").read(); exec(open("paint_cast.py",encoding="utf8").read().split("ready()")[0])
B=src.split('B=("')[1].split('")')[0]; A=src.split('A=("')[1].split('")')[0].replace("No wings visible. ","")
ready(); js=[]
for w in ("vwing","jv_body","jv_head"):
    g={"bl":N("LoadBackgroundRemovalModel",bg_removal_name="birefnet.safetensors"),"i":N("LoadImage",image=w+".png")}
    g["b"]=N("RemoveBackground",bg_removal_model=["bl",0],image=["i",0]); g["m"]=N("MaskToImage",mask=["b",0]); g["s"]=N("SaveImage",images=["m",0],filename_prefix=w+"_mask"); js.append(submit(g))
for j in js: print(wait(j,200)["status"]["status_str"])
def load(n):
    a=cv2.imread(f"cin/{n}.png"); m=cv2.imread(sorted(glob.glob(f"cout/{n}_mask_*.png"))[-1],0); return a,m
w,wm=load("vwing"); wm[735:850,95:172]=0
cv2.imwrite("vwing_mask.png",wm)
def put(C,a,m,k,at,anchor,flip=False,shade=1.,ang=0):
    """anchor: pixel in a that lands on at."""
    M=np.array([[k,0,0],[0,k,0]],float); c,s=np.cos(np.radians(ang)),np.sin(np.radians(ang))
    R=np.array([[c,s],[-s,c]])*k
    if flip: R=np.diag([-1,1])@R
    t=np.array(at)-R@np.array(anchor); M=np.c_[R,t]
    h,W=C.shape[:2]; a=cv2.warpAffine(a,M,(W,h),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(m,M,(W,h),flags=cv2.INTER_LINEAR)[...,None]/255.
    return C*(1-m)+a*shade*m
b,bm=load("jv_body"); h,hm=load("jv_head")
# full body
W,H=1664,1280; C=np.full((H,W,3),226.); k=.86; cx=W/2; ox,oy=(530,1020); top=H-34
for f,s in ((False,1),(True,-1)): C=put(C,w,wm,.98,(cx+s*62,top-(1020-330)*k),(190,650),f,.95,5)
sh=np.zeros((H,W),np.float32); cv2.ellipse(sh,(int(cx),top-28),(330,26),0,0,360,1,-1); C*=1-.35*cv2.GaussianBlur(sh,(0,0),12)[...,None]
C=put(C,b,bm,k,(cx,top),(ox,oy)); cv2.imwrite("cin/vc_body.png",C.clip(0,255).astype(np.uint8))
D=np.full((1024,1024,3),200.)
D=put(D,w,wm,1.25,(640,820),(190,650),False,.8,14); D=put(D,w,wm,1.25,(330,800),(190,650),True,.85,14)
D=put(D,h,hm,1,(0,0),(0,0)); cv2.imwrite("cin/vc_head.png",D.clip(0,255).astype(np.uint8))
a=cv2.imread("cin/vc_body.png"); d=cv2.resize(cv2.imread("cin/vc_head.png"),(1280,1280),interpolation=cv2.INTER_CUBIC); cv2.imwrite("jatayu_vulture_wings.png",np.hstack([d,a]))
