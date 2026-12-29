from comfy import *
import json,urllib.request,cast620 as c
def front(g): urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8199/prompt",json.dumps({"prompt":g,"front":True}).encode(),{"Content-Type":"application/json"}))
b=c.T+"The mighty demon king of Lanka in the ancient Indian epic, "+c.R+": one single head, two arms, very broad powerful majestic body, deep royal blue skin, proud fierce face with thick curled black moustache, golden eyes, small fangs, tall pointed gold crown with rubies. Magnificent gold chest plate with ruby gems, big smooth gold shoulder plates, broad gold and ruby necklace, gold belt with a round sun ruby buckle, rich purple dhoti with gold border and a scarlet front sash, gold bracers, gold greaves and boots."+c.Q
g=image(b+c.ST,[1,2,3],"d_ravbody",1088,1024); g["im"]=c.N("LoadImage",image="ram_t.png"); g["en"]=c.N("VAEEncode",pixels=["im",0],vae=["v",0])
for k in (1,2,3): g[f"k{k}"]["inputs"].update(latent_image=["en",0],denoise=.93,steps=14)
front(g)
h="Premium mobile fantasy RPG character part, digital painting. Only one single isolated head with a short neck, no shoulders, no body, straight front view, symmetrical, centred: the demon king of Lanka of the ancient Indian epic, deep royal blue skin, proud fierce face with thick curled black moustache, golden eyes, small fangs, pointed ears with gold earrings, tall pointed gold crown with rubies."
front(image(h+c.ST,[1,2,3],"d_ravhead",832,1024))
