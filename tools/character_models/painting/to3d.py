from comfy import *
import shutil,sys
def model(img,name,seed=42,faces=60000,res=1024,tex=2048,remesh=512):
    g={"i":N("LoadImage",image=img),"bl":N("LoadBackgroundRemovalModel",bg_removal_name="birefnet.safetensors"),
    "bg":N("RemoveBackground",bg_removal_model=["bl",0],image=["i",0]),
    "cr":N("ImageCropToMask",images=["i",0],masks=["bg",0],width=1024,height=1024,pad_factor=1.0,grow_mask=0,background="#000000"),
    "cv":N("CLIPVisionLoader",clip_name="dino_v3_vit_l.safetensors"),
    "co":N("Trellis2Conditioning",clip_vision_model=["cv",0],image=["cr",0]),
    "u":N("UNETLoader",unet_name="trellis_2_int8_convrot.safetensors",weight_dtype="default"),
    "sv":N("VAELoader",vae_name="trellis_2_shape_vae_bf16.safetensors"),"tv":N("VAELoader",vae_name="trellis_2_texture_vae_bf16.safetensors"),
    "c1":N("CFGOverride",model=["u",0],cfg=1.0,start_percent=.667,end_percent=1.0),"r1":N("RescaleCFG",model=["c1",0],multiplier=.7),"m1":N("ModelSamplingSD3",model=["r1",0],shift=5.0),
    "c2":N("CFGOverride",model=["u",0],cfg=1.0,start_percent=.769,end_percent=1.0),"r2":N("RescaleCFG",model=["c2",0],multiplier=.5),
    "e":N("EmptyTrellis2LatentStructure",batch_size=1),
    "k1":N("KSampler",model=["m1",0],positive=["co",0],negative=["co",1],latent_image=["e",0],seed=seed,steps=12,cfg=7.5,sampler_name="euler",scheduler="normal",denoise=1.0),
    "vs":N("VaeDecodeStructureTrellis2",samples=["k1",0],vae=["sv",0],resolution="32"),
    "s1":N("Trellis2ShapeStage",positive=["co",0],negative=["co",1],voxel=["vs",0]),
    "k2":N("KSampler",model=["r2",0],positive=["s1",0],negative=["s1",1],latent_image=["s1",2],seed=seed,steps=16,cfg=7.5,sampler_name="euler",scheduler="normal",denoise=1.0),
    "up":N("Trellis2UpsampleStage",positive=["s1",0],negative=["s1",1],shape_latent=["k2",0],vae=["sv",0],target_resolution=res),
    "k3":N("KSampler",model=["r2",0],positive=["up",0],negative=["up",1],latent_image=["up",2],seed=seed,steps=12,cfg=7.5,sampler_name="euler",scheduler="simple",denoise=1.0),
    "ds":N("VaeDecodeShapeTrellis",samples=["k3",0],vae=["sv",0]),
    "ts":N("Trellis2TextureStage",positive=["up",0],negative=["up",1],shape_latent=["k3",0]),
    "k4":N("KSampler",model=["u",0],positive=["ts",0],negative=["ts",1],latent_image=["ts",2],seed=seed+1,steps=12,cfg=1.0,sampler_name="euler",scheduler="normal",denoise=1.0),
    "dt":N("VaeDecodeTextureTrellis",samples=["k4",0],vae=["tv",0],shape_subdivides=["ds",1]),
    "rm":{"class_type":"RemeshMesh","inputs":{"mesh":["ds",0],"resolution":remesh,"sign_mode":"solid","sign_mode.fill":20.0,"sign_mode.qef":False,"band":1.0,"project_back":0.0,"fix_poles":False,"smooth_iters":2,"drop_small_components":.01,"precluster_max_verts":20000000}},
    "de":{"class_type":"DecimateMesh","inputs":{"mesh":["rm",0],"target_face_count":faces,"placement_mode":"midpoint"}},
    "sm":N("MeshSmoothNormals",mesh=["de",0],crease_angle=180.0),
    "uv":N("UnwrapMesh",mesh=["sm",0],segmenter="pec",resolution=tex,padding=4,weld_distance=.0002),
    "bk":N("BakeTextureFromVoxel",mesh=["uv",0],voxel_colors=["dt",0],reference_mesh=["ds",0],texture_size=tex),
    "ap":N("ApplyTextureToMesh",mesh=["uv",0],base_color=["bk",0],metallic=["bk",1],roughness=["bk",2]),
    "f":N("MeshToFile3D",mesh=["ap",0]),"sa":N("Save3DAdvanced",model_3d=["f",0],filename_prefix=name,viewport_state="",width=1024,height=1024),
    "sc":N("SaveImage",images=["cr",0],filename_prefix=name+"_crop")}
    g["ao"]=N("BakeAmbientOcclusion",low_poly=["uv",0],high_poly=["dh",0],resolution=1024,samples=96,max_distance=.35,strength=1.0,bias=.01)
    g["ss"]=N("SaveImage",images=["ao",0],filename_prefix=name+"_ao")
    g["dh"]={"class_type":"DecimateMesh","inputs":{"mesh":["rm",0],"target_face_count":250000,"placement_mode":"midpoint"}}
    g["fh"]=N("MeshToFile3D",mesh=["dh",0]); g["sh"]=N("Save3DAdvanced",model_3d=["fh",0],filename_prefix=name+"_high",viewport_state="",width=1024,height=1024)
    return g
if __name__=="__main__":
    src,name=sys.argv[1:3]; shutil.copy(src,"cin/"+name+".png"); ready(); t=time.time()
    f=int(sys.argv[3]) if len(sys.argv)>3 else 14000; r=wait(submit(model(name+".png",name,faces=f,tex=int(sys.argv[4]) if len(sys.argv)>4 else 2048)),400); print(time.time()-t, r and r["status"]["status_str"], r and json.dumps(r["outputs"])[:400])
