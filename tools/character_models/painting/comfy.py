import json, time, urllib.request, urllib.error, os, sys
B="http://127.0.0.1:8199"
def req(p,d=None):
    r=urllib.request.Request(B+p, json.dumps(d).encode() if d is not None else None, {"Content-Type":"application/json"})
    try: return json.loads(urllib.request.urlopen(r,timeout=30).read() or b"{}")
    except urllib.error.HTTPError as e: print(e.read().decode()[:3000]); raise
def ready():
    for _ in range(60):
        try: return req("/system_stats")
        except Exception: time.sleep(1)
def submit(g): return req("/prompt",{"prompt":g})["prompt_id"]
def wait(i,limit=560):
    t=time.time()
    while time.time()-t<limit:
        h=req("/history/"+i)
        if i in h:
            s=h[i]["status"]
            if s["status_str"]!="success":
                for m in s["messages"]:
                    if m[0]=="execution_error": print(m[1]["node_type"], m[1]["exception_message"][:1500])
            return h[i]
        time.sleep(1)
    return None
def N(t,**k): return {"class_type":t,"inputs":k}
def image(prompt,seeds,name,w=1024,h=1024):
    g={"u":N("UNETLoader",unet_name="z_image_turbo_int8_convrot.safetensors",weight_dtype="default"),
       "c":N("CLIPLoader",clip_name="qwen_3_4b_fp4_mixed.safetensors",type="lumina2",device="default"),
       "v":N("VAELoader",vae_name="ae.safetensors"),"m":N("ModelSamplingAuraFlow",model=["u",0],shift=3.0),
       "p":N("CLIPTextEncode",text=prompt,clip=["c",0]),"z":N("ConditioningZeroOut",conditioning=["p",0]),
       "l":N("EmptySD3LatentImage",width=w,height=h,batch_size=1)}
    for s in seeds:
        g[f"k{s}"]=N("KSampler",model=["m",0],positive=["p",0],negative=["z",0],latent_image=["l",0],seed=s,steps=9,cfg=1.0,sampler_name="res_multistep",scheduler="simple",denoise=1.0)
        g[f"d{s}"]=N("VAEDecode",samples=[f"k{s}",0],vae=["v",0])
        g[f"s{s}"]=N("SaveImage",images=[f"d{s}",0],filename_prefix=f"{name}_{s}")
    return g
