import glob, cv2, numpy as np
def tone(p, out):
    im=cv2.imread(sorted(glob.glob(p))[-1]); h=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2HSV)
    H,S,V=h[...,0],h[...,1],h[...,2]
    d=np.abs((H-348+180)%360-180)
    m=np.clip((26-d)/8,0,1)*np.clip((S-.10)/.10,0,1)*np.clip((V-.30)/.15,0,1)
    m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
    h[...,0]=(H+12)%360; h[...,1]=S*.62; h[...,2]=V*.84
    r=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)*255
    o=(im*(1-m)+r*m).clip(0,255).astype(np.uint8); cv2.imwrite(out,o); return o
a=tone("cout/vp_2_*.png","jv_head.png"); b=tone("cout/va_1_*.png","jv_body.png")
b=cv2.resize(b,(round(b.shape[1]*1024/b.shape[0]),1024)); cv2.imwrite("jatayu_vulture_painting.png",np.hstack([a,b]))
