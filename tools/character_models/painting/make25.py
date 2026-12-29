"""3D bodies for cast25.py. Run from the folder that holds cin and cout:  python make25.py bodies [name ...]"""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from comfy import *
from to3d import model
exec(open(HERE + "/paint_cast.py", encoding="utf8").read().split("C={")[0].replace("from comfy import *", ""))
D = HERE + "/../sources/_designs_round_2/"
if __name__ == "__main__":
    ready(); jobs = []
    if sys.argv[1] == "masks":  # name_seed
        for a in sys.argv[2:]:
            n = a[:-2]; shutil.copy(f"cout/{a}_00001_.png", f"cin/{n}.png")
            g = {"bl": N("LoadBackgroundRemovalModel", bg_removal_name="birefnet.safetensors"), "i": N("LoadImage", image=n + ".png")}
            g["b"] = N("RemoveBackground", bg_removal_model=["bl", 0], image=["i", 0]); g["m"] = N("MaskToImage", mask=["b", 0]); g["s"] = N("SaveImage", images=["m", 0], filename_prefix=n + "_mask"); jobs.append((n, submit(g)))
    else:
        for n in sys.argv[2:] or ("simhika", "surasa", "surpanakha", "sugriva", "vibhishana", "sea_serpent"):
            shutil.copy(D + n + ".png", f"cin/m_{n}.png"); jobs.append((n, submit(model(f"m_{n}.png", "t_" + n, faces={"sea_serpent": 5900, "vimana": 16000}.get(n, 12000)))))
    for n, j in jobs: t = time.time(); r = wait(j, 1500); print(n, r and r["status"]["status_str"], round(time.time() - t), flush=True)
