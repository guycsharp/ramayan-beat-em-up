"""Shared builder for sculpted demons, so each one only states what is different."""
import os
import numpy as np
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


def demon(name, height, joints, grip, head, reach=.10, cuff=.03, cloth=None, sash=None, hem=.2, tail=None, top=None, flat=.12, look=richer, paw=False, plates=None):
    """joints: painted positions, fractions of height. head, cloth, sash, tail, top: masks (points, colours) -> 0..1"""
    src = os.path.join(HERE, "sources", name)
    b = Sculpt(src, "body", BODY[2:], look, flat=flat, finish=painter(src))
    P, col = b.P.copy(), b.vertex_color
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
