"""Moves for the story scenes: calm poses, Hanuman's flight and the mountain, Jatayu's hurt wing, the Brahmastra."""
import numpy as np
from . import clips as k
from .field import rot

STAND = dict(hip=(0, -.015, 0), hr=(0, 0, 0), sp=(2, 0, 0), hd=(4, 0, 0), lf=(.02, 0, .04), rf=(.02, 0, -.03), lt=(0, 12), rt=(0, 12), two=0)
PALMS = dict(rh=(-.40, -.30, .46), lh=(-.40, -.30, .46), rw=(-.30, .95, .15), lw=(-.30, .95, .15), re=(.9, -.6, 0), le=(.9, -.6, 0))


def peace(s, inward=0., **props):
    """Stands at rest with joined palms, breathing."""
    p = {**s, **STAND, **PALMS, **props}
    p.update({h: (p[h][0] - inward, *p[h][1:]) for h in ("rh", "lh")})
    return True, [(0, p), (1., {**p, "sp": (4, 0, 0), "hd": (7, 0, 0), "hip": (0, -.022, 0)}), (2., p)]


def sit(s, low, **props):
    """Sits on the ground with the arms round the knees, head bowed. low: how far the hips go down."""
    p = {**s, "hip": (0, low, 0), "hr": (-8, 0, 0), "sp": (30, 0, 0), "hd": (20, 8, 0), "lf": (-.03, .03, .62), "rf": (-.03, .03, .56), "lt": (0, 6), "rt": (0, 6), "two": 0,
         "rh": (-.10, -.38, .74), "lh": (-.10, -.44, .72), "rw": (-.9, 0, .3), "lw": (-.9, 0, .3), "re": (.9, -.4, 0), "le": (.9, -.4, 0), **props}
    return True, [(0, p), (1.1, {**p, "sp": (33, 0, 0), "hd": (24, 8, 0)}), (2.2, p)]


def brahmastra(s, T=2.5):
    """The great shot: draws slowly, holds, lets go at 1.75 s of 2.5."""
    loop, keys = k.magic(s, 1.6)
    a, b = (0, .18, .38, .44, .59, .80, .885, .915, .98, 1.08, 1.6), (0, .18, .42, .50, .72, 1.35, 1.715, 1.75, 1.84, 2.02, T)
    return loop, [(float(np.interp(t, a, b)), d) for t, d in keys]


def _tilted(c, pitch, height, **d):
    """The whole body tipped forward by pitch, hips at this height (fraction of the body) above the origin."""
    h = c.rig["Hips"]
    at = (np.array([0, height * c.H, 0]) - rot(pitch, 0, 0) @ [0, h[1], h[2]]) / c.u
    return dict(root=(pitch, 0, 0), rp=(0, at[1], at[2]), **d)


def fly(c, s):
    """Level flight, left arm stretched ahead, the mace beside him, tail streaming."""
    p = {**s, **_tilted(c, 74, .5, hip=(0, 0, 0), hr=(0, 0, 0), sp=(-8, 0, 0), hd=(-50, 0, 0), lh=(.02, .95, .18), lw=(0, 1, .1), le=(.7, 0, -.7), rh=(.62, -.66, .10), rw=(.10, -1, .15), re=(.8, -.2, -.5),
                          lf=(-.02, .04, -.06), rf=(.0, .16, -.02), lt=(64, 4), rt=(66, 4), two=0, trail=1.)}
    x, y, z = p["rp"]
    return True, [(0, p), (.4, {**p, "rp": (x, y + .03, z), "sp": (-10, 0, 3), "rf": (0, .06, -.08)}), (.8, {**p, "rp": (x, y + .05, z), "lf": (-.02, .14, -.02), "rf": (0, .04, -.06)}), (1.2, {**p, "rp": (x, y + .02, z), "sp": (-7, 0, -3), "lf": (-.02, .08, -.04), "rf": (0, .1, -.04)}), (1.6, p)]


def lift(s):
    """Bends down, takes hold with both hands (.70 s) and has the load overhead at 1.55 s of 2. The mace is put away."""
    grip = dict(hip=(0, -.36, -.06), hr=(0, 0, 0), sp=(50, 0, 0), hd=(-24, 0, 0), lf=(.22, 0, .10), rf=(.22, 0, -.06), lt=(0, 20), rt=(4, 20), rh=(.40, -.72, .46), lh=(.40, -.72, .46), rw=(-.1, .2, 1), lw=(-.1, .2, 1), re=(.9, -.2, -.4), le=(.9, -.2, -.4), two=0)
    top = dict(hip=(0, -.05, 0), sp=(-8, 0, 0), hd=(-14, 0, 0), rh=(.30, .90, .10), lh=(.30, .90, .10), rw=(0, .3, 1), lw=(0, .3, 1), rt=(0, 20), lf=(.20, 0, .10), rf=(.20, 0, -.06))
    return k.seq({**s}, (.12, dict(held=.01)), (.55, dict(grip, held=.01)), (.72, dict(grip, hip=(0, -.38, -.06), held=.01)), (1.05, dict(hip=(0, -.24, 0), sp=(28, 0, 0), hd=(-20, 0, 0), rh=(.50, -.10, .75), lh=(.50, -.10, .75), held=.01)),
                 (1.55, dict(top, held=.01)), (1.75, dict(top, hip=(0, -.09, 0), held=.01)), (2.0, dict(top, held=.01)))


def carry(c, s):
    """Flies half upright, the left palm flat under the mountain, the mace in the other hand."""
    q = 34
    p = {**s, **_tilted(c, q, .5, hip=(0, 0, 0), hr=(0, 0, 0), sp=(-4, 0, 0), hd=(-22, 0, 0), lh=(.52, .84, .02), lw=(.1, .2, 1), le=(.8, -.2, -.5), rh=(.66, -.60, .20), rw=(.3, -.5, .8), re=(.8, -.2, -.5),
                          lf=(0, .34, .24), rf=(0, .06, -.12), lt=(40, 4), rt=(60, 4), two=0, trail=.6)}
    x, y, z = p["rp"]
    return True, [(0, p), (.8, {**p, "rp": (x, y + .05, z), "lf": (0, .30, .20), "rf": (0, .10, -.10)}), (1.6, p)]


def hurt_wing(c, s):
    """Jatayu: wing_hurt (1.5 s, struck at .15 s) and glide_hurt. The left wing folds and hangs, the right one stays open."""
    limp = dict(wl=(-104, -130, -134), wls=(16, 26, 30))
    glide = {**s, "root": (30, 0, 9), "rp": (0, .46, -.36), "hr": (0, 0, 0), "sp": (8, 0, 0), "hd": (-22, -6, -6), "rh": (.62, -.40, .24), "lh": (.36, -.62, .24), "lf": (0, .10, -.06), "rf": (0, .16, -.02), "lt": (54, 4), "rt": (56, 4),
             "wf": (16, 12, 6), "ws": (8, 10, 14), "wp": (8, 0, 0), "wt": (0,), **limp}
    x, y, z = glide["rp"]
    loop = True, [(0, glide), (.8, {**glide, "rp": (x, y + .04, z), "root": (28, 0, 6), "wf": (22, 18, 12), "hd": (-20, -4, -4)}), (1.6, glide)]
    hit = k.seq(s, (.15, dict(root=(-12, 0, -10), rp=(0, .34, -.05), sp=(-14, 14, -6), hd=(-14, -12, -8), rh=(.8, .1, .2), lh=(.8, .3, .1), wf=(54, 48, 34), wl=(8, 10, 10))),
                (.45, dict(root=(10, 0, 20), rp=(0, .22, -.18), sp=(16, 0, 0), hd=(6, 0, -6), rh=(.7, -.1, .3), lh=(.3, -.5, .3), wf=(30, 24, 10), wl=(-70, -80, -70), wls=(12, 18, 22))),
                (.85, dict(root=(24, 0, 16), rp=(0, .30, -.30), sp=(14, 0, 0), hd=(-8, 0, 0), wf=(-6, -14, -24), **limp)), (1.5, glide))
    return dict(wing_hurt=hit, glide_hurt=loop)
