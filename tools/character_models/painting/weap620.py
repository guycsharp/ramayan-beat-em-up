"""Weapon paintings for the first bosses of levels 6 to 20."""
from comfy import *
import json,urllib.request
exec(open("paint_cast.py",encoding="utf8").read().split("C={")[0].replace("from comfy import *",""))
bow="perfectly vertical, seen flat from the side, a simple smooth crescent curve bulging to the left, tips curling, wrapped grip in the middle, no string, no arrow."
W={
"w_mclub":"One single heavy war club of a cave demon, perfectly vertical, thick end at the top, flat side view. Rough dark grey stone head with a cluster of short thick glowing turquoise crystals, silver bands, straight thick dark stone shaft, violet cloth wrapped grip, silver pommel at the bottom.",
"w_kbclub":"One single colossal giant's war club, perfectly vertical, thick end at the top, flat side view. Huge tree trunk thick dark iron and wood club widening strongly to the top, broad gold bands, big blunt gold studs, maroon cloth wrapped grip, round gold pommel at the bottom.",
"w_isword":"One single slim elegant straight ancient Indian sword, perfectly vertical, point up, flat side view. Black steel blade with a violet lightning pattern and bright silver bevelled edges, silver coiled serpent guard with an amethyst, black wrapped grip, silver pommel.",
"w_ibow":"One single magical serpent war bow, black scales limbs with silver bands, silver snake head tips, violet grip, "+bow,
"w_rsword":"One single royal broad crescent curved sword of a demon king, the famous Chandrahasa moon blade, perfectly vertical, point up, flat side view. Broad shining pale silver curved blade like a crescent moon with bevelled edge and gold inlay, gold sun guard with a ruby, crimson wrapped grip, gold pommel.",
"w_rbow":"One single royal golden war bow, thick gold limbs with ruby gems and crimson bands, purple grip, "+bow}
for n,p in W.items():
    g=image(p+ST+" Isolated object, centred, whole object visible with margin.",[1,2],n,512,1152)
    urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8199/prompt",json.dumps({"prompt":g,"front":True}).encode(),{"Content-Type":"application/json"}))
