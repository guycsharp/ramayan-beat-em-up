"""Rama's colours, applied over the raw sculpt."""
import os
import numpy as np
from PIL import Image
from kit.sculpt import smoothstep

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sources", "rama")


def hexc(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def mix(a, b, k):
    return a * (1 - k[:, None]) + b * k[:, None]


def concept_face(c, pos, n):
    """Sharpen the eyes, brows and mouth from the original concept drawing."""
    im = np.asarray(Image.open(os.path.join(SRC, "concept_crop.png")).convert("RGB"), float) / 255
    S = im.shape[0]

    def at(p, s, dx, dy):
        x = np.clip((.5 + p[:, 0] * s + dx) * S - .5, 0, S - 1.01)
        y = np.clip((1 - p[:, 1] * s + dy) * S - .5, 0, S - 1.01)
        i, j = x.astype(int), y.astype(int)
        u, v = (x - i)[:, None], (y - j)[:, None]
        return (im[j, i] * (1 - u) + im[j, i + 1] * u) * (1 - v) + (im[j + 1, i] * (1 - u) + im[j + 1, i + 1] * u) * v
    box = (np.abs(pos[:, 0]) < .105) & (pos[:, 1] > .655) & (pos[:, 1] < .79) & (n[:, 2] > .45) & (pos[:, 2] > .05)
    q = np.flatnonzero(box)
    q = q[:: max(len(q) // 6000, 1)]
    best = (9, None)
    for step, r in ((.004, 5), (.0012, 4), (.0005, 3)):
        s0, x0, y0 = best[1] or (1.006, 0., .008)
        for s in np.clip(s0 + np.arange(-2, 3) * step, .995, 1.018):
            for dx in x0 + np.arange(-2, 3) * step:
                for dy in y0 + np.arange(-r, r + 1) * step:
                    e = np.abs(at(pos[q], s, dx, dy) - c[q]).mean()
                    if e < best[0]:
                        best = (e, (s, dx, dy))
    print("face alignment", best)
    f = at(pos, *best[1])
    w = smoothstep(.115, .095, np.abs(pos[:, 0])) * smoothstep(.645, .665, pos[:, 1]) * smoothstep(.80, .78, pos[:, 1]) * smoothstep(.35, .6, n[:, 2]) * (pos[:, 2] > .05)
    return mix(c, f, w), w


def recolor(c, met, pos, n):
    x, y = np.abs(pos[:, 0]), pos[:, 1]
    c, face = concept_face(c, pos, n)
    met = met * (1 - face)
    lum = c @ [.3, .59, .11]
    top, low = c.max(1), c.min(1)
    blue = smoothstep(.10, .22, c[:, 2] - c[:, 0]) * smoothstep(-.02, .06, c[:, 2] - c[:, 1])
    light = smoothstep(.25, .36, lum)
    hair = blue * (1 - light) * (y > .55) * (1 - face)
    skin = blue * light
    med = lambda m: np.median(lum[m]) if m.any() else .47
    ref = med((skin > .9) & (face < .01)) * (1 - face) + med((skin > .9) & (face > .99)) * face
    k = np.clip(lum / ref, .5, 1.25)[:, None]
    c = mix(c, np.clip(hexc("#55a6f2") * k, 0, 1), skin)
    c = mix(c, np.clip(hexc("#17215a") * np.clip(lum / .17, .45, 2.6)[:, None] ** 1.35, 0, 1), hair)
    # ivory lotus petals on the shoulders
    petal = smoothstep(.34, .24, (top - low) / (top + .01)) * smoothstep(.15, .3, lum) * (y > .5) * (y < .64) * (x > .06) * (1 - blue)
    c = mix(c, np.clip(hexc("#fff1d6") * (.62 + .55 * lum[:, None]), 0, 1), petal)
    # crimson cloth and saffron dhoti are cloth, not metal
    red = smoothstep(.45, .32, c[:, 1] / (c[:, 0] + .01)) * smoothstep(.2, .35, c[:, 0]) * (1 - blue) * (1 - face)
    c = mix(c, np.clip(hexc("#d81e33") * np.clip(lum / .24, .6, 1.35)[:, None], 0, 1), red)
    dhoti = smoothstep(.60, .74, (top - low) / (top + .01)) * (1 - red) * (y > .13) * (y < .33) * (1 - blue) * smoothstep(.6, .35, met)
    c = mix(c, np.clip(hexc("#ffb02a") * np.clip(lum / .50, .75, 1.2)[:, None], 0, 1), dhoti)
    met = met * (1 - np.max([blue, petal, red, dhoti], 0))
    return c, met
