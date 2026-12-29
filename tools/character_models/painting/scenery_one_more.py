"""one_more.py name seeds text : paints an extra version with its own description, ahead of the queue"""
import sys,os,json; sys.path.insert(0,"E:/games-dev/ramayan-goldenaxe/tools/scenery_paintings"); os.environ["COMFYUI"]="http://127.0.0.1:8199"; sys.dont_write_bytecode=True
import paint as p
n,s,t=sys.argv[1:4]; w,h,_=p.PICTURES[n]; p.PICTURES[n]=(w,h,p.STYLE+p.CUTOUT+t); J=[]
for k in s.split(","): J.append((json.loads(p.ask("/prompt",{"prompt":p.workflow(n,int(k)),"front":True}))["prompt_id"],os.path.join(p.FOLDER,f"{n}_{k}.png")))
for j,f in J: p.finish(j,f)
