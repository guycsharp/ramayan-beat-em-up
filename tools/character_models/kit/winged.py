"""Wings for a figure with arms and legs, and the moves of a flying fighter."""
import copy
import numpy as np
from . import clips
from .cutout import Cutout
from .field import SIDES, rot
from .sculpt import smooth_normals
from .sculptfig import limb

FLAT = (30, 20, 26)  # how far each wing piece points up in the sculpt, degrees
REST = (("wf", (0., 0., 0.)), ("ws", (0., 0., 0.)), ("wp", (0., 0., 0.)), ("wt", (0.,)), ("wl", (0., 0., 0.)), ("wls", (0., 0., 0.)))
ROOT, ELBOW, WRIST = np.array([-.411, .303, 0]), np.array([-.212, .575, 0]), np.array([.06, .70, 0])  # joints in the wing picture
SLOT = (0, 1600, 1280, 448)


def wing(src):
    """Left wing cut from the painting: thick along the arm, thin at the feathers, curved like a real one."""
    w = Cutout(src, "wing", SLOT[2:], thick=.028, bevel=.09, step=.05, detail=.004)
    x, y, z = w.P.T
    t = (x - ROOT[0]) / .95
    w.P = np.stack([x, y, z - .13 * t ** 2 - .16 * (1 - y) ** 2 + .05], 1)
    w.N = smooth_normals(w.P, w.F)
    return w


def wings(c, wing, at, length):
    """wing: sculpt of the left wing. at: where it grows out of the back, metres."""
    z = np.median(wing.P[np.hypot(wing.P[:, 0] - ROOT[0], wing.P[:, 1] - ROOT[1]) < .08][:, 2])
    for side, k in SIDES:
        w, m = wing, np.array([k, 1, 1])
        if k < 0:
            w = copy.copy(wing)
            w.P, w.N, w.F = wing.P * m, wing.N * m, wing.F[:, ::-1]
        o = np.array(at) * m - (ROOT + [0, 0, z]) * m * length
        for i, p in enumerate((ROOT, ELBOW, WRIST)):
            c.rig.add(f"{side}Wing{i + 1}", f"{side}Wing{i}" if i else "UpperChest", o + (p + [0, 0, z]) * m * length)
        parts = limb(wing.P[:, 0], [ELBOW[0] + .03, WRIST[0]], .07)
        c.attach(w, np.eye(3), o, np.full(3, length), lambda rig, side=side: sum(rig.one(f"{side}Wing{i + 1}", len(p)) * p[:, None] for i, p in enumerate(parts)), SLOT)
    c.extra, c.after = REST, pose


def pose(c, G, T, q):
    """wf: each piece up and down, ws: back, wp: feathers turn away from the back, wt: one wing more than the other."""
    r = c.rig
    I, up = r.index, r.index["UpperChest"]
    for f in range(len(G)):
        for side, k in SIDES:
            for i in range(3):
                b = I[f"{side}Wing{i + 1}"]
                p = r.parent[b]
                hurt = k > 0  # wl, wls: the left wing alone
                a = q["wf"][f, i] + k * q["wt"][f, 0] + hurt * q["wl"][f, i]
                T[f, b] = T[f, p] + G[f, p] @ (r.pos[b] - r.pos[p])
                G[f, b] = G[f, up] @ rot(0, 0, k * a) @ rot(0, k * (q["ws"][f, i] + hurt * q["wls"][f, i]), 0) @ rot(q["wp"][f, 0] + q["wp"][f, 1] * i, 0, 0) @ rot(0, 0, -k * FLAT[i])


# --- moves ------------------------------------------------------------------
UP, DOWN = (40, 32, 16), (-22, -32, -46)
HOVER = dict(root=(12, 0, 0), rp=(0, .24, -.15), hip=(0, 0, 0), hr=(0, -20, 0), sp=(8, 4, 0), hd=(-16, 16, 0), two=0,
             rh=(.62, -.42, .36), rw=(-.2, .6, .7), lh=(.52, -.24, .56), lw=(-.3, .7, .6), re=(.8, -.5, -.4), le=(.8, -.5, -.4),
             lf=(.02, .16, .20), rf=(.04, .05, -.16), lt=(38, 8), rt=(48, 14), wf=UP, ws=(14, 14, 16), wp=(22, 0, 0), wt=0)


def beat(s, T, bob=.05, up=UP, down=DOWN):
    """One wing beat: quick down, slower up, tips trailing behind."""
    x, y, z = s["rp"]
    m1 = tuple(a * .45 + b * .55 + d for a, b, d in zip(up, down, (-6, 6, 30)))
    m2 = tuple(a * .5 + b * .5 + d for a, b, d in zip(up, down, (8, -8, -26)))
    s = {**s, "wf": up}
    return True, [(0, s), (T * .22, dict(wf=m1, rp=(x, y + bob * .2, z))), (T * .45, dict(wf=down, rp=(x, y + bob, z), **clips.add(s, rh=(.02, -.04, 0), lh=(.02, -.04, 0), lf=(0, -.05, 0), rf=(0, -.04, 0)))),
                  (T * .72, dict(wf=m2, rp=(x, y + bob * .5, z))), (T, s)]


def moves(lie=.36):
    s = HOVER
    seq = clips.seq
    fly = dict(s, root=(56, 0, 0), rp=(0, .72, -.66), hr=(0, 0, 0), sp=(6, 0, 0), hd=(-46, 0, 0), rh=(.55, -.62, .22), lh=(.55, -.62, .22), rw=(.1, -.2, 1), lw=(.1, -.2, 1),
               lf=(-.04, .02, -.04), rf=(-.02, .10, -.10), lt=(62, 4), rt=(66, 4), wp=(4, 0, 0), ws=(6, 10, 16))
    a = dict(idle=beat(s, .9), walk=beat(fly, .7, .04))
    # right claw rakes down across, wings throw him forward
    a["attack_1"] = seq(s, (.13, dict(root=(2, 0, 0), rp=(0, .30, -.12), hr=(0, -52, 0), sp=(-6, -30, 0), hd=(0, 72, 0), rh=(.62, .62, -.20), rw=(.1, .8, -.6), lh=(.30, -.20, .70), wf=(56, 48, 32))),
                        (.25, dict(root=(24, 0, 0), rp=(0, .20, .02), hr=(0, 14, 0), sp=(22, 30, 0), hd=(-26, -34, 0), rh=(.04, .06, .96), rw=(-.6, .6, .5), lh=(.70, -.40, -.20), lf=(.02, .30, .30), rf=(.04, .02, -.34), wf=(8, 0, -18))),
                        (.36, dict(sp=(30, 44, 0), hd=(-30, -46, 0), rh=(-.46, -.52, .52), rw=(-.9, .1, .2), wf=(-18, -28, -42))), (.62, None))
    # leans back and kicks with both clawed feet
    a["attack_2"] = seq(s, (.12, dict(root=(14, 0, 0), rp=(0, .40, -.20), hr=(0, -8, 0), sp=(22, 0, 0), lf=(.04, .50, .16), rf=(.04, .46, .10), lt=(10, 4), rt=(10, 4), wf=(56, 48, 30))),
                        (.23, dict(root=(-38, 0, 0), rp=(0, .42, .78), hr=(0, -4, 0), sp=(14, 0, 0), hd=(16, 4, 0), lf=(.04, .16, .62), rf=(.04, .06, .56), lt=(-44, 4), rt=(-40, 4), rh=(.80, -.20, .10), lh=(.80, -.20, .10), wf=(6, -4, -22))),
                        (.32, dict(rp=(0, .40, .86), wf=(-14, -26, -40))), (.54, None))
    # climbs, folds the wings and dives with both fists
    a["attack_3"] = seq(s, (.18, dict(rp=(0, .42, -.15), wf=(-26, -36, -46), sp=(14, 0, 0))),
                        (.36, dict(root=(-8, 0, 0), rp=(0, 1.12, -.10), hr=(0, 0, 0), sp=(-20, 0, 0), hd=(14, 0, 0), rh=(.10, .88, -.05), lh=(.10, .88, -.05), rw=(-.2, .5, -.8), lw=(-.2, .5, -.8), lf=(.04, .34, -.20), rf=(.04, .30, -.30), wf=(58, 50, 38), ws=(10, 10, 10))),
                        (.50, dict(root=(58, 0, 0), rp=(0, 1.05, -.45), sp=(6, 0, 0), hd=(-34, 0, 0), lf=(-.02, .04, -.10), rf=(-.02, .10, -.14), lt=(60, 4), rt=(60, 4), rh=(.06, .80, .50), lh=(.06, .80, .50), wf=(34, 14, -6), ws=(40, 54, 66))),
                        (.64, dict(root=(46, 0, 0), rp=(0, .34, -.10), sp=(30, 0, 0), hd=(-46, 0, 0), rh=(.0, .10, .96), lh=(.0, .10, .96), rw=(-.3, .2, .9), lw=(-.3, .2, .9), lf=(.06, .22, .10), rf=(.06, .10, -.20), wf=(44, 36, 22), ws=(20, 26, 30))),
                        (.74, dict(rp=(0, .28, -.06), rh=(.02, -.25, .92), lh=(.02, -.25, .92), wf=(-8, -20, -36), ws=(8, 10, 14))), (1.05, None))

    def gust(t, z):
        return [(t, dict(root=(-4, 0, 0), rp=(0, .62, z - .06), hr=(0, 0, 0), sp=(-20, 0, 0), hd=(8, 0, 0), rh=(.88, .42, -.20), lh=(.88, .42, -.20), rw=(.3, .9, -.2), lw=(.3, .9, -.2), lf=(.04, .16, -.10), rf=(.04, .06, -.24), wf=(62, 56, 42), ws=(10, 14, 20), wp=(14, 0, 0))),
                (t + .16, dict(root=(14, 0, 0), rp=(0, .70, z - .14), sp=(16, 0, 0), hd=(-20, 0, 0), rh=(.30, .10, .85), lh=(.30, .10, .85), rw=(-.2, .9, .4), lw=(-.2, .9, .4), wf=(-4, 0, 22), ws=(-26, -34, -36), wp=(6, 0, 0))),
                (t + .24, dict(rp=(0, .74, z - .14), sp=(22, 0, 0), rh=(.14, -.20, .90), lh=(.14, -.20, .90), wf=(-30, -40, -50), ws=(-32, -42, -48)))]
    a["magic"] = seq(s, (.22, dict(rp=(0, .14, -.18), sp=(30, 0, 0), hd=(-6, 0, 0), rh=(.05, -.40, .50), lh=(.05, -.40, .50), wf=(-26, -36, -46))), *gust(.50, 0), *gust(.95, .02), *gust(1.40, .04), (2.05, None))
    a["jump"] = seq(s, (.10, dict(rp=(0, .14, -.15), sp=(22, 0, 0), lf=(.04, .30, .20), rf=(.04, .24, -.16), wf=(54, 46, 28))), (.26, dict(root=(2, 0, 0), rp=(0, .52, -.06), sp=(-6, 0, 0), lf=(.02, .0, .0), rf=(.02, .02, -.10), wf=(-32, -44, -54))),
                    (.44, dict(root=(16, 0, 0), rp=(0, .56, -.18), sp=(12, 0, 0), lf=(.04, .34, .24), rf=(.04, .20, -.14), wf=(26, 20, 8))), (.66, dict(wf=(22, 16, 4))), (.82, dict(rp=(0, .20, -.15), wf=(-18, -28, -38))), (1.0, None))
    a["hurt"] = seq(s, (.08, dict(root=(-14, 0, 6), rp=(0, .30, -.10), sp=(-16, -12, 5), hd=(-16, 10, 8), rh=(.72, .0, .20), lh=(.68, .10, .30), wf=(46, 58, 50), wt=10)),
                    (.19, dict(root=(16, 0, 3), rp=(0, .16, -.26), sp=(24, -6, 0), hd=(16, 8, -4), rh=(.4, -.5, .4), lh=(.25, -.3, .5), wf=(-8, -20, -34))), (.42, None))
    flat = dict(wp=(0, 0, 0), ws=(0, 0, 0), wt=0)
    for name, make in (("knocked_down", clips.knocked_down), ("dead", clips.dead), ("get_up", clips.get_up)):
        loop, keys = make(s, lie)
        first, last, out = keys[0][0], keys[-1][0], []
        for t, k in keys:
            v = (t - first) / (last - first)
            if name == "get_up":  # rises off the ground on a big beat
                w = {} if v == 1 else dict(flat, wf=(2, 0, -4)) if v < .1 else dict(flat, wf=(30, 26, 16)) if v < .5 else dict(wf=(56, 48, 30), ws=s["ws"], wp=s["wp"])
            else:
                w = {} if v == 0 else dict(wf=(50, 58, 50), wt=8) if v < .25 else dict(wf=(44, 40, 30), wt=0) if v < .5 else dict(flat, wf=(14, 14, 8)) if v < .65 else dict(flat, wf=(2, 0, -4))
            out.append((t, {**k, **w}))
        a[name] = loop, out
    return a
