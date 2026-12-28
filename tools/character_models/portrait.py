"""Finished-look pictures: painted light, dark outlines, on a background picture.
python portrait.py out.png background.png rama"""
import os
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter
from build import OUT
from kit.gltf import Glb
from kit.render import shot


def cutout(g, clip, t, yaw, size, span, center, ss=2, line=.006):
    """RGBA picture with thin dark outlines round the figure and where parts overlap."""
    rgb, dep, nor, k = shot(g, clip, t, yaw, 4, size=size, span=span, center=center, ss=ss, buffers=True)
    r = max(int(round(line * k)), 1)
    n = 2 * r + 1
    on = dep > -8
    grown = gaussian_filter(maximum_filter(on.astype(float), n), .7)
    step = (maximum_filter(dep, r + 1) - dep) * on  # something nearer right beside this point
    inner = gaussian_filter(np.clip((step - .035) / .03, 0, 1) * (step < 8), .6)
    shade = gaussian_filter(np.clip((maximum_filter(dep, 6 * r + 1) - dep - .04) / .05, 0, 1) * on, 3 * r)
    out = rgb * (1 - .38 * (shade * on)[..., None] * np.array([1, 1.05, .8]))
    ink = np.array([.10, .05, .09])
    k = np.where(on, inner * .85, 1)[..., None]
    out = out * (1 - k) + ink * k
    a = np.where(on, 1, grown)
    im = Image.fromarray((np.dstack([np.clip(out, 0, 1), a]) * 255).astype("u1"), "RGBA")
    return im.resize(size, Image.LANCZOS)


def place(bg, fig, x, feet, width):
    """Paste with a soft contact shadow. feet = row where the soles touch the ground."""
    w, h = bg.size
    yy, xx = np.mgrid[0:h, 0:w]
    s = np.exp(-(((xx - x) / width) ** 2 + ((yy - feet) / (width * .16)) ** 2) ** 1.5)[..., None] * .55
    b = np.asarray(bg, float)
    b = b * (1 - s) + np.array([20, 50, 25]) * s
    out = Image.fromarray(b.astype("u1")).convert("RGBA")
    px, py = int(x - fig.width / 2), int(feet - fig.height * .93)
    out.alpha_composite(fig.crop((max(-px, 0), max(-py, 0), fig.width, fig.height)), (max(px, 0), max(py, 0)))
    return out.convert("RGB")


if __name__ == "__main__":
    out, back, name = sys.argv[1:4]
    g = Glb(os.path.join(OUT, name + ".glb"))
    bg = Image.open(back).convert("RGB").resize((1800, 1200), Image.LANCZOS)
    S = 1080
    span = 2.15
    for x, yaw in ((450, 0), (1380, 27)):
        fig = cutout(g, "idle", 0, yaw, (S, S), span, (0, span * .43, 0))
        bg = place(bg, fig, x, 1120, 300)
    bg.save(out)
    small = Image.open(back).convert("RGB").resize((720, 480), Image.LANCZOS)
    fig = cutout(g, "idle", 0, 27, (210, 210), span, (0, span * .43, 0), ss=4, line=.009)
    place(small, fig, 360, 430, 55).save(out.replace(".png", "_small.png"))
