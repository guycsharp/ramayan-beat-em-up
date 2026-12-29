"""Shared builder for sculpted demons, so each one only states what is different."""
import os
import numpy as np
from kit import clips as k
from kit import fit
from kit.cutout import Cutout
from kit.finish import painter
from kit.sculpt import Sculpt, smoothstep
from kit.sculptfig import SculptFigure, BODY

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def richer(c, met, pos, n):
    """The sculpt's own colours are a little dull beside the painting. Leather, hair and iron keep their own colour, not mirror metal."""
    lum = (c @ [.3, .59, .11])[:, None]
    return np.clip(lum + (c - lum) * 1.18, 0, 1) * 1.04, met * 0


def demon(name, height, joints, grip, head, reach=.10, cuff=.03, cloth=None, sash=None, hem=.2, tail=None, top=None, flat=.12, look=richer, paw=False, plates=None, stretch=1., drop=None, ahead=0.):
    """joints: painted positions, fractions of height. head, cloth, sash, tail, top: masks (points, colours) -> 0..1"""
    src = os.path.join(HERE, "sources", name)
    b = Sculpt(src, "body", BODY[2:], look, flat=flat, finish=painter(src))
    b.P[:, 2] -= ahead  # long hair pushes the body off the middle; ahead: how far, as a fraction of height
    P, col = b.P.copy(), b.vertex_color
    if drop:  # stray pieces of the sculpt, such as the stub of a painted-out tail
        b.F = b.F[~drop(P, col)[b.F].all(1)]
    j = fit.depth(P, joints)
    j["Toes"][2] = j["Foot"][2] + .06
    g = np.array([*grip, fit.depth(P, {"g": grip})["g"][2]])
    m = lambda f: None if f is None else np.asarray(f(P, col), float)
    H = np.clip(m(head), 0, 1)
    arm, parts = fit.arm_masks(P, j, H, reach, cuff, g if paw else None)
    arm = fit.soften(arm[:, None], P, b.F, 5 if len(b.F) < 8000 else 9)[:, 0]
    if plates:  # stiff shoulder guards: kept out of the bending, then turned half as far as the arm
        guard = fit.soften((m(plates) * (1 - H))[:, None], P, b.F, 3)[:, 0] > .3
        arm = arm * ~guard
    b.P, b.N, jt, g = fit.straighten(P, b.N, j, g, arm, parts)
    if stretch != 1:  # longer arms, hands keep their size
        a, h = jt["UpperArm"][0], jt["Hand"][0]
        far = lambda x: x + (stretch - 1) * np.clip(x - a, 0, h - a)
        b.P[:, 0] += (far(np.abs(b.P[:, 0])) - np.abs(b.P[:, 0])) * np.sign(b.P[:, 0]) * (arm > .5)
        jt = {n: np.array([far(v[0]), *v[1:]]) if n in ("LowerArm", "Hand") else v for n, v in jt.items()}
        g = np.array([far(g[0]), *g[1:]])
    if plates:
        d = j["LowerArm"] - j["UpperArm"]
        half = fit.turn(d, d / np.linalg.norm(d) + [1., 0, 0])
        k = np.where(P[:, :1] < 0, -1., 1.) * [1, 0, 0] + [0, 1, 1]
        b.P[guard] = (((P * k - j["UpperArm"]) @ half.T + j["UpperArm"]) * k)[guard]
        b.N[guard] = ((b.N * k) @ half.T * k)[guard]
    c = SculptFigure(b, height, jt, g)
    c.src = src
    if plates:
        for side, k in (("Left", 1), ("Right", -1)):
            c.guard(side + "Guard", (side + "Shoulder", side + "UpperArm"), .5)
        c.rigid = {"LeftGuard": (guard & (P[:, 0] > 0)).astype(float), "RightGuard": (guard & (P[:, 0] < 0)).astype(float)}
    X = lambda *p: np.array(p) * height
    if sash:
        z = np.percentile(P[m(sash) > .5][:, 2], 80)
        y = np.linspace(jt["Hips"][1], hem, 4)
        c.rig.chain("Sash", "Hips", [X(0, v, z) for v in y], stiff=.16, gravity=.001)
    if top:
        q = P[m(top) > .5]
        c.rig.chain("Topknot", "Head", [X(*np.r_[0, q[:, 1].min(), np.median(q[:, 2])]), X(*q.mean(0) + [0, .05, 0])], stiff=.25, damp=.72)
    if tail:
        q = P[m(tail) > .5]
        a, e = q[np.abs(q[:, 0]).argmin()], q[np.abs(q[:, 0]).argmax()]
        c.rig.chain("Tail", "Hips", [X(*a), X(*e)], stiff=.14, damp=.8)
    return c, lambda _, fig: fit.weights(P, j, arm, parts, fig.rig, H, m(cloth), hem, m(sash), m(tail), m(top))


def hold(c, picture, side, length, grip_at, wide=1., thick=.02, bevel=.03, step=.04, bone=None, turn=None, long=False, make=None):
    """A painted weapon held in one hand; grip_at is the height of the hand on it, 0..1.
    long: it gets its own bone, so that it can turn in the fist instead of going through the ground."""
    w = make(c.src, picture, (640, 448)) if make else Cutout(c.src, picture, (640, 448), thick=thick, bevel=bevel, step=step)
    R = c.held(side) if turn is None else c.held(side) @ turn
    near = np.abs(w.P[:, 1] - grip_at)
    mid = np.median(w.P[near < max(.04, near.min() + 1e-6)][:, 0]) if make is None else 0.
    if long:
        bone = bone or "Weapon"
        if bone not in c.rig.index:
            c.rig.add(bone, side + "Hand", c.grip[side])
    c.attach(w, R, c.grip[side] - R @ [mid * length * wide, grip_at * length, 0], [length * wide, length, length], bone or side + "Hand")
    if long:
        c.long = getattr(c, "long", []) + [(bone, c.parts[-1][1], R @ [0, 1., 0])]
    return w, mid


def retime(clip, *marks):
    """Move clip times: marks are (old fraction, new fraction) of the length."""
    loop, keys = clip
    T = keys[-1][0]
    a, b = zip((0, 0), *marks, (1, 1))
    return loop, [(float(np.interp(t / T, a, b)) * T, k) for t, k in keys]


def timed(clip, length, *marks):
    """Fit a clip to a length in seconds: marks are (fraction of the old clip, seconds in the new one)."""
    loop, keys = clip
    T = keys[-1][0]
    a, b = zip((0, 0), *marks, (1, length))
    return loop, [(float(np.interp(t / T, a, b)), k) for t, k in keys]


# where the blow lands in the shared clips, as fractions of their length
def sweep(s, length, start, end):
    return timed(k.heavy_swing(s), length, (.42, start), (.56, end))


def swipe(s, length, start, end, side="r"):
    return timed(k.claw(s, side), length, (.38, start), (.53, end))


def smash(s, length, hit):
    return timed(k.overhead(s, two=0), length, (.54, hit))


def pound(s, length, hit):
    return timed(k.slam(s), length, (.452, hit))


def spell(s, length, release):
    return timed(k.cast(s), length, (.417, release))


def shoot(s, length, release):
    return timed(k.bow_shot(s), length, (.69, release))
