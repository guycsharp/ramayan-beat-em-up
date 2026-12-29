import sys,os; sys.path.insert(0,"E:/games-dev/ramayan-goldenaxe/tools/scenery_paintings"); os.environ["COMFYUI"]="http://127.0.0.1:8199"; sys.dont_write_bytecode=True
import paint as p, json
soft=p.STYLE.replace("high contrast, warm sunlight from the upper left with pale yellow highlights, deep cool blue-green shadows, ","flat even overcast light, ")
assert soft!=p.STYLE
J=[]
def go(n,text,seeds):
    w,h,_=p.PICTURES[n]; p.PICTURES[n]=(w,h,text)
    for s in seeds: J.append((json.loads(p.ask("/prompt",{"prompt":p.workflow(n,s),"front":True}))["prompt_id"],os.path.join(p.FOLDER,f"{n}_{s}.png")))
t=p.PICTURES["cliff_city"][2].replace(p.FLAT,"").replace("A long row of warm golden sandstone cliffs running from the left edge to the right edge","Architectural front elevation, orthographic: one level horizontal wall of warm golden sandstone rock, equally tall everywhere, seen exactly from the front, filling the width")
go("cliff_city",t,(3,4,5))
for n in sys.argv[1:]: go(n,p.PICTURES[n][2].replace(p.STYLE,soft).replace(p.EVEN," The whole ground is lit evenly, one flat brightness everywhere, no shadows at all."),(3,4))
for j,f in J: p.finish(j,f)
