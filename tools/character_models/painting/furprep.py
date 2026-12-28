import numpy as np
from PIL import Image
S="C:/Users/manan/AppData/Local/Temp/claude/s/956441104340/scratchpad/"
im=Image.open(S+"cout/fur_1_00001_.png").convert("RGB").crop((390,110,660,1000))
a=np.rot90(np.asarray(im,float)/255,-1); a=np.asarray(Image.fromarray((a*255).astype("u1")).resize((640,448),Image.LANCZOS),float)/255
a=a*[.93,.78,.55]
v=np.linspace(0,1,448)[:,None,None]; a=a*(.60+.55*v)            # underside darker
u=np.linspace(0,1,640)[None,:,None]; k=np.clip((u-.80)/.12,0,1); a=a*(1-k)+(a*[.72,.55,.45])*k   # dark tuft
Image.fromarray((a.clip(0,1)*255).astype("u1")).save("sources/hanuman/fur.png")
