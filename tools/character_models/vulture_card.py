"""Head up close and full body side by side on plain grey, as in the painting. python vulture_card.py out.png"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from build import OUT
from kit.gltf import Glb
from portrait import cutout
g = Glb(os.path.join(OUT, "jatayu.glb"))
H = 1280
def ground(w, c):
    return Image.fromarray((np.full((H, w, 3), c)).astype("u1")).convert("RGBA")
a = ground(H, 200); a.alpha_composite(cutout(g, "idle", 0, -48, (H, H), 1.30, (.10, 1.58, .12), line=.004))
b = ground(1664, 226)
yy, xx = np.mgrid[0:H, 0:1664]
s = np.exp(-(((xx - 832) / 330) ** 2 + ((yy - 1235) / 26) ** 2))[..., None] * .4
b = Image.fromarray((np.asarray(b.convert("RGB")) * (1 - s)).astype("u1")).convert("RGBA")
S = 1664
f = cutout(g, "idle", 0, 0, (S, S), 3.35, (0, 1.40, 0), line=.006)
b.alpha_composite(f.crop((0, S - H - 225, S, S - 225)))
out = Image.new("RGB", (H + 1664, H)); out.paste(a.convert("RGB"), (0, 0)); out.paste(b.convert("RGB"), (H, 0)); out.save(sys.argv[1])
