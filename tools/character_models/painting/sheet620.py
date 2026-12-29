"""Contact sheet of the design paintings: sheet620.py out.png columns name ..."""
import sys,glob
from PIL import Image,ImageDraw
S="C:/Users/manan/AppData/Local/Temp/claude/s/956441104340/scratchpad/cout/"
out,c,*n=sys.argv[1:]; c=int(c); f=[(x,p) for x in n for p in sorted(glob.glob(S+f"d_{x}_[1-6]_*.png")+glob.glob(S+f"d_{x}_0*.png"))]
im=Image.new("RGB",(c*400,-(-len(f)//c)*380),"white"); d=ImageDraw.Draw(im)
for i,(x,p) in enumerate(f):
    q=Image.open(p).convert("RGB"); q.thumbnail((400,376)); im.paste(q,(i%c*400,i//c*380)); d.text((i%c*400+6,i//c*380+4),p[len(S):],fill="red")
im.save(out)
