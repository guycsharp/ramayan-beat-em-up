"""Mahodara's roll."""
import numpy as np
from kit import clips as k


def roll(s, centre=.95, radius=.80):
    """Curls up and rolls head over heels; the belly comes down at .60 of 1.2 s. centre: height of the middle of the body, radius: of the ball, both in body units."""
    ball = dict(hr=(0, 0, 0), sp=(52, 0, 0), hd=(40, 0, 0), rh=(.10, -.55, .55), lh=(.10, -.55, .55), rw=(-.6, -.2, .7), lw=(-.6, -.2, .7), lf=(.16, .40, .30), rf=(.16, .40, .24), lt=(20, 10), rt=(20, 10))
    ks = [(.20, dict(hip=(0, -.26, 0), hr=(0, 0, 0), sp=(36, 0, 0), hd=(16, 0, 0)))]
    land = dict(hip=(0, -.28, .05), sp=(34, 0, 0), hd=(-14, 0, 0), rh=(.70, -.35, .30), lh=(.70, -.35, .30), rw=ball["rw"], lw=ball["lw"], lf=(.20, 0, .34), rf=(.20, 0, -.26), lt=(0, 10), rt=(20, 25))
    for i in range(1, 9):
        t = 2 * np.pi * i / 8
        o = {5: .10, 6: .35, 7: .70, 8: 1}.get(i, 0)  # the legs come out of the ball on the way down, not all at once on landing
        p = {n: tuple(np.array(ball.get(n, (0, 0, 0)), float) * (1 - o) + np.array(land.get(n, (0, 0, 0)), float) * o) for n in {**ball, **land}}
        if i == 8:
            p = {n: v for n, v in p.items() if n not in ("rw", "lw", "hr")}
        ks.append((.22 + .38 * i / 8, dict(p, root=(360 * i / 8, 0, 0), rp=(0, (radius - centre * np.cos(t)) * (i < 8), -centre * np.sin(t)))))
    return k.seq(s, *ks, (.78, dict(hip=(0, -.22, .05))), (1.2, None))
