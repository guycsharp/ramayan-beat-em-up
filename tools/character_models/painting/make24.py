"""Weapons and 3D bodies for cast24.py. Run from the folder that holds cin and cout:  python make24.py weapons | bodies [name ...]"""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from comfy import *
from to3d import model
exec(open(HERE + "/paint_cast.py", encoding="utf8").read().split("C={")[0].replace("from comfy import *", ""))
D = HERE + "/../sources/_designs_24_levels/"
W = {
"w_smace": "One single royal storm war mace of an ancient demon general, perfectly vertical, thick end at the top, flat side view. Large round dark blue steel head with eight thick vertical flanges, wide gold bands with a thunder cloud pattern, one glowing violet gem in the middle, short gold spike on top, straight thick dark steel shaft, crimson wrapped grip, gold pommel at the bottom.",
"w_mhammer": "One single heavy war mace shaped like a huge bronze temple bell, perfectly vertical, the closed bell at the top, flat side view. Massive round bronze bell head with raised rings and blunt gold studs, orange cloth band below it, straight thick dark wood shaft with bronze rings, maroon wrapped grip, round bronze pommel at the bottom.",
"w_kstaff": "One single long ascetic's magic staff, perfectly vertical, flat side view. Straight gnarled pale grey wood pole, at the top the wood curls around one big glowing icy green crystal, brown prayer beads and a small saffron cloth tied below it, thin silver rings, plain pointed lower end.",
}
if __name__ == "__main__":
    ready(); jobs = []
    if sys.argv[1] == "weapons":
        for n, p in W.items():
            jobs.append((n, submit(image(p + ST + " Isolated object, centred, whole object visible with margin.", [1, 2], n, 512, 1152))))
    elif sys.argv[1] == "masks":  # name_seed
        for a in sys.argv[2:]:
            n = a[:-2]; shutil.copy(f"cout/{a}_00001_.png", f"cin/{n}.png")
            g = {"bl": N("LoadBackgroundRemovalModel", bg_removal_name="birefnet.safetensors"), "i": N("LoadImage", image=n + ".png")}
            g["b"] = N("RemoveBackground", bg_removal_model=["bl", 0], image=["i", 0]); g["m"] = N("MaskToImage", mask=["b", 0]); g["s"] = N("SaveImage", images=["m", 0], filename_prefix=n + "_mask"); jobs.append((n, submit(g)))
    else:
        for n in sys.argv[2:] or ("sumali", "ayomukhi", "mahanada", "kalanemi", "vimana"):
            shutil.copy(D + n + ".png", f"cin/m_{n}.png"); jobs.append((n, submit(model(f"m_{n}.png", "t_" + n, faces=16000 if n == "vimana" else 12000))))
    for n, j in jobs: t = time.time(); r = wait(j, 1500); print(n, r and r["status"]["status_str"], round(time.time() - t), flush=True)
