"""Second round repairs: a stepped temple roof for the Pushpaka Vimana, and a bronze sun buckle for Dhumraksha. Needs m_vimana.png in cin."""
import os
from comfy import *
from PIL import Image
exec(open("cast25.py", encoding="utf8").read().split("\nif __name__")[0].split("\nC = {")[0])
V = src.split('"vimana": "')[1].split('",')[0]
old = "a domed golden pavilion on slender pillars with red silk curtains and a tiered temple spire"
assert old in V
V = V.replace(old, "a golden temple pavilion on four square pillars with red silk curtains; its roof is a steep stepped pyramid of many flat square golden layers with sharp straight edges, each smaller than the one below, with a small slender golden spire on top")
ready()
IN = "C:/Users/manan/AppData/Local/Temp/claude/s/956441104340/scratchpad/cin/m_vimana.png"
w, h = Image.open(IN).size
g = image(V, [5, 6], "e_vimana", w, h)
g["im"] = N("LoadImage", image="m_vimana.png"); g["en"] = N("VAEEncode", pixels=["im", 0], vae=["v", 0])
for k in (5, 6): g[f"k{k}"]["inputs"].update(latent_image=["en", 0], denoise=.86, steps=14)
a = submit(g)
b = submit(image("Hand painted digital painting, premium mobile fantasy game art. One single round bronze belt buckle seen exactly from the front, filling the picture: a domed bronze disc with a raised rim, a carved sun with wavy rays, one round orange gem in the middle, soft highlights from the upper left. Isolated on a completely plain flat black background. No text.", [1, 2], "e_buckle", 512, 512))
for j in (a, b): print(wait(j, 900)["status"]["status_str"], flush=True)
