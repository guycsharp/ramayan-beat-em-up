import json,urllib.request
from comfy import *
import cast620 as c
C=c.C
import inspect
def front(g):
    import comfy
    r=urllib.request.Request("http://127.0.0.1:8199/prompt",json.dumps({"prompt":g,"front":True}).encode(),{"Content-Type":"application/json"}); print(urllib.request.urlopen(r).read()[:80])
m=C["suvannamaccha"].replace("A modest high necked golden scale armour tunic covering the whole torso and shoulders","She wears a long sleeved white silk tunic with a closed high collar under a solid golden scale breastplate that covers her whole chest, belly and waist without any gap, joined to the fish tail by a wide gold belt")
k=C["kabandha"].replace("Two extremely long thick arms stretched out horizontally to both sides with huge clawed hands","T-pose: both enormously long thick arms stretched straight out sideways exactly horizontal at shoulder height, each arm longer than the body is wide, big closed fists")
for n,p,w,h in(("suvannamaccha3",m,1088,1024),("kabandha3",k,1408,832)): front(image(p+c.ST,[3,4],"d_"+n,w,h))
