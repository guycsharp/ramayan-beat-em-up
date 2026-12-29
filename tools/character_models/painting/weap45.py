from comfy import *
from PIL import Image
import glob
from to3d import model
exec(open("paint_cast.py",encoding="utf8").read().split("C={")[0].replace("from comfy import *",""))
W={
"w_emace":"One single heavy ancient Indian iron war mace, perfectly vertical, head at the top, flat side view. Large round black iron head with brass bands and blunt brass studs, short brass finial, long straight thick dark iron shaft, dark red cloth wrapped grip, round brass pommel at the bottom.",
"w_spear":"One single long ancient Indian war spear, perfectly vertical, point up, flat side view. Broad leaf shaped bronze blade with bevelled bright edges, a small ochre and violet cloth tassel below the blade, very long straight slim dark wood shaft with bronze rings, small bronze cap at the bottom.",
"w_drum":"One single ancient Indian dhol barrel drum lying on its side, seen straight from the side, the round drum axis horizontal, fat barrel body of polished dark red wood, zigzag cream rope lacing along the whole body, thick yellow cloth rings at both ends, pale leather drum skins at the left and right ends, brass studs.",
"w_stick":"One single thick wooden drum beater stick, perfectly vertical, flat side view, round padded cream leather head at the top, plain polished brown wood handle with yellow cloth wrapping at the bottom.",
"w_parigha":"One single enormous ancient Indian iron bound war bludgeon, perfectly vertical, thick end at the top, flat side view. Long thick pillar shaped polished steel club widening to the top, wide gold bands, rows of blunt steel studs, midnight blue cloth wrapped grip, round gold pommel at the bottom.",
"w_ksword":"One single huge ancient Indian broad curved war sword, perfectly vertical, point up, flat side view. Very broad dark steel blade with an ember red gradient and a thick bevelled bright edge, gold demon face guard, black wrapped grip, round gold pommel with a ruby.",
"w_kmace":"One single royal demon king war mace, perfectly vertical, head at the top, flat side view. Large round fluted gold and black iron head with a ruby band and short pointed finial, straight thick black iron shaft with gold rings, blood red wrapped grip, gold pommel at the bottom.",
"w_tsword":"One single ancient Indian straight broad sword with a flared tip, perfectly vertical, point up, flat side view. Broad pale steel blade with an emerald green gradient, thick bevelled bright edges, gold guard with an emerald, dark green wrapped grip, round gold pommel.",
"w_tbow":"One single ornate heavy recurve war bow, perfectly vertical, seen flat from the side, a simple smooth crescent curve bulging to the left, tips curling, dark green lacquer limbs with thick gold bands and gold tips, purple wrapped grip in the middle, no string, no arrow.",
}
ready(); js=[]
for n,p in W.items():
    w,h=(1024,768) if n=="w_drum" else (512,1152); js.append((n,submit(image(p+ST+" Isolated object, centred, whole object visible with margin.",[1,2,3],n,w,h))))
for n,j in js: r=wait(j,560); print(n,r and r["status"]["status_str"],flush=True)
S=Image.new("RGB",(27*110+20,560),"#e2e2e2")
for i,n in enumerate(W):
    for k in (1,2,3):
        im=Image.open(sorted(glob.glob(f"cout/{n}_{k}_*.png"))[-1]).convert("RGB"); im.thumbnail((108,540) if n!="w_drum" else (108,300)); S.paste(im,((i*3+k-1)*110,0))
S=S.resize((S.width*3//4*1,S.height*3//4)) if 0 else S; S.save("w45.png")
