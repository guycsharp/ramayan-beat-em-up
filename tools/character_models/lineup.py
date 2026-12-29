"""Several characters on one background.  python lineup.py out.png background.png name:clip@time:yaw:x[:feet] ..."""
import os
import sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from build import OUT
from kit.gltf import Glb
from portrait import cutout, place

W, H, PX = 2400, 1350, int(os.environ.get("PX", 330))  # pixels per metre


def one(item):
    name, clip, yaw, x, *feet = item.split(":")
    clip, t = clip.split("@")
    g = Glb(os.path.join(OUT, name + ".glb"))
    span = 6.4 if name == "kabandha" else max(g.P[:, 1].max() * 1.5, 2.6, np.ptp(g.P[:, 0]) * 1.35 if name == "jatayu" else 0, 5.4 if name in ("subahu", "khara", "dushana", "trishiras", "kabandha", "ravana") else 0)
    s = int(span * PX)
    return cutout(g, clip, float(t), float(yaw), (s, s), span, (0, span * .43, 0)), float(x), float(feet[0]) if feet else 1235, g.P[:, 1].max()


if __name__ == "__main__":
    out, back, *items = sys.argv[1:]
    bg = Image.open(back).convert("RGB").resize((W, int(W * 816 / 1216)), Image.LANCZOS)
    bg = bg.crop((0, bg.height - H, W, bg.height))
    with ProcessPoolExecutor(4) as ex:
        figs = list(ex.map(one, items))
    for fig, x, feet, tall in sorted(figs, key=lambda f: f[2]):
        bg = place(bg, fig, x, feet, 130 * tall if feet > 1000 else 1)  # no shadow in the sky
    bg.save(out)
