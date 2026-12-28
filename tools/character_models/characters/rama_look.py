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


def recolor(c, met, pos, n):
    """Clean base colours for the parts the painting does not show."""
    y = pos[:, 1]
    lum = c @ [.3, .59, .11]
    blue = smoothstep(.10, .22, c[:, 2] - c[:, 0]) * smoothstep(-.02, .06, c[:, 2] - c[:, 1])
    light = smoothstep(.25, .36, lum)
    hair, skin = blue * (1 - light) * (y > .5) * (np.abs(pos[:, 0]) < .2), blue * np.maximum(light, np.abs(pos[:, 0]) >= .2)
    med = lambda m, d: np.median(lum[m]) if m.any() else d
    c = mix(c, np.clip(hexc("#4a9ae0") * np.clip(lum / med(skin > .9, .47), .6, 1.2)[:, None], 0, 1), skin)
    c = mix(c, np.clip(hexc("#1c2c62") * np.clip(lum / med(hair > .9, .17), .5, 2.2)[:, None], 0, 1), hair)
    red = smoothstep(.45, .32, c[:, 1] / (c[:, 0] + .01)) * smoothstep(.2, .35, c[:, 0]) * (1 - blue)
    legs = (y > .13) & (y < .262)  # shaded trousers look red but are saffron
    red = red * ~(legs & ~((np.abs(pos[:, 0]) < .062) & (pos[:, 2] > .095)))
    c = mix(c, np.clip(hexc("#b8262a") * np.clip(lum / med(red > .9, .24), .6, 1.35)[:, None], 0, 1), red)
    cloth = smoothstep(.6, .35, met) * (1 - red) * (y > .13) * (y < .33) * (1 - blue)
    c = mix(c, np.clip(hexc("#f5811c") * np.clip(lum / med(cloth > .9, .5), .7, 1.2)[:, None], 0, 1), cloth)
    return c, met * (1 - np.max([blue, red, cloth], 0))
