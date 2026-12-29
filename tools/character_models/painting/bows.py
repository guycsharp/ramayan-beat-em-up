from comfy import *
import json,urllib.request
exec(open("paint_cast.py",encoding="utf8").read().split("C={")[0].replace("from comfy import *",""))
B="One single ornate heavy recurve war bow, perfectly vertical, seen flat from the side, a simple smooth crescent curve bulging to the left, tips curling, %s, wrapped grip in the middle, no string, no arrow."
for n,p in {"w_ibow":"black lacquer limbs with silver bands and silver tips, violet","w_rbow":"thick polished gold limbs with ruby gems and gold tips, crimson"}.items():
    g=image(B%p+ST+" Isolated object, centred, whole object visible with margin.",[5,6,7],n,512,1152)
    urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8199/prompt",json.dumps({"prompt":g,"front":True}).encode(),{"Content-Type":"application/json"}))
