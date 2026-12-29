"""Animals of the full game. Original designs. The sculpts are side views, turned to look along +z."""
import os
import numpy as np
from kit.beast import Beast, BASE, common, face_front, gait, idle, seq, weights
from kit.finish import painter
from kit.sculpt import Sculpt
from kit.sculptfig import BODY
from ._rakshasa import HERE, richer


def _animal(name, height, yaw, joints, ends, tail=None, trunk=None, soft=.03, look=richer, paint=False):
    """paint: lay the painting over the front; only right when the sculpt still stands at the angle of the painting."""
    src = os.path.join(HERE, "sources", name)
    b = Sculpt(src, "body", BODY[2:], look, flat=.12, finish=painter(src) if paint else None)
    face_front(b, yaw)
    c = Beast(b, height, joints, tail, trunk)
    c.src = src
    return c, weights(soft, ends)


STAND = dict(BASE)


def _toss(s, T, hit, end, dip=1., rush=.16):
    """Head down, a short rush, then horns or antlers come up."""
    return seq(s, (hit * .55, dict(at=(0, -.03, -.10), body=(3, 0, 0), neck=(34 * dip, 0, 0), head=(20 * dip, 0, 0), fl=(0, 0, .03), fr=(0, .05, .02))),
               (hit, dict(at=(0, -.05, rush), body=(5, 0, 0), neck=(40 * dip, 0, 0), head=(10, 0, 0), fl=(0, 0, .22), fr=(0, 0, -.04), hl=(0, 0, -.03), hr=(0, 0, .14))),
               ((hit + end) / 2, dict(at=(0, .0, rush + .02), body=(-5, 0, 0), neck=(-8, 0, 0), head=(-20, 0, 0))),
               (end, dict(at=(0, .01, rush + .01), body=(-7, 0, 0), neck=(-24, 8, 0), head=(-14, 0, 0))), (T, None))


def _pounce(s, T, hit):
    """Crouches, springs with both front paws and bites."""
    return seq(s, (hit * .5, dict(at=(0, -.12, -.12), body=(4, 0, 0), neck=(-8, 0, 0), head=(6, 0, 0))),
               (hit * .8, dict(at=(0, .06, .12), body=(-24, 0, 0), neck=(6, 0, 0), head=(-14, 0, 0), fl=(0, .34, .34), fr=(0, .28, .28), flt=-30, frt=-30, hl=(0, 0, .0), hr=(0, 0, -.04))),
               (hit, dict(at=(0, -.02, .26), body=(-4, 0, 0), neck=(20, 0, 0), head=(6, 0, 0), fl=(0, .04, .40), fr=(0, .02, .36), flt=0, frt=0, hl=(0, .02, .06), hr=(0, .02, .02))),
               (hit + .12, dict(at=(0, -.05, .26), neck=(26, 10, 0))), (T * .82, dict(at=(0, .0, .08), fl=(0, .06, .14), fr=(0, 0, .02), hl=(0, 0, 0), hr=(0, 0, 0), neck=(0, 0, 0))), (T, None))


def _kick(s, T, hit, end):
    """Turns the weight to the front legs and throws both hind legs out... towards the front: rears and strikes with the hooves."""
    return seq(s, (hit * .5, dict(at=(0, -.05, -.06), body=(3, 0, 0), neck=(-10, 0, 0))),
               (hit, dict(at=(0, .0, .06), body=(-38, 0, 0), neck=(26, 0, 0), head=(12, 0, 0), fl=(0, .52, .30), fr=(0, .38, .22), flt=-20, frt=30)),
               (end, dict(body=(-32, 0, 0), at=(0, 0, .10), fl=(0, .36, .40), fr=(0, .44, .30), flt=20, frt=-10)),
               (T * .85, dict(at=(0, -.03, .03), body=(3, 0, 0), neck=(6, 0, 0), head=(0, 0, 0), fl=(0, 0, .06), fr=(0, 0, .03), flt=0, frt=0)), (T, None))


def _stamp(s, T, hit):
    """Rears up on the hind legs and comes down with both front feet; trunk: the elephant's trunk goes up with it."""
    return seq(s, (hit * .35, dict(at=(0, -.04, -.04), body=(4, 0, 0), neck=(8, 0, 0))),
               (hit * .75, dict(at=(0, .01, -.03), body=(-24, 0, 0), neck=(-4, 0, 0), head=(-8, 0, 0), fl=(0, .34, .06), fr=(0, .28, .02), flt=25, frt=25, trunk=(-34, 0))),
               (hit, dict(at=(0, -.05, .04), body=(5, 0, 0), neck=(10, 0, 0), head=(6, 0, 0), fl=(0, 0, .06), fr=(0, 0, .04), flt=0, frt=0, trunk=(4, 0))),
               (hit + .16, dict(at=(0, -.045, .04))), (T, None))


def _tusks(s, T, hit):
    """The war elephant lowers its head, walks into the blow and swings tusks and trunk upwards."""
    return seq(s, (hit * .55, dict(at=(0, -.02, -.07), body=(2, 0, 0), neck=(16, -8, 0), head=(12, 0, 0), trunk=(12, 0), fl=(0, .06, .04))),
               (hit * .9, dict(at=(0, -.03, .10), body=(3, 0, 0), neck=(18, 0, 0), head=(10, 0, 0), trunk=(6, 0), fl=(0, 0, .16), hr=(0, 0, .10))),
               (hit * 1.12, dict(at=(0, 0, .12), body=(-4, 0, 0), neck=(-14, 6, 0), head=(-12, 0, 0), trunk=(-30, 0))), (T, None))


def maricha_deer():
    """The golden deer that Maricha turned into, to lure Rama away. attack_1 tosses its antlers, attack_2 rears and strikes with the hooves."""
    J = dict(Hips=(0, .47, -.24), Spine=(0, .475, -.12), Chest=(0, .48, 0), UpperChest=(0, .50, .13), Neck=(0, .57, .23), Head=(0, .73, .315),
             UpperArm=(.070, .42, .13), LowerArm=(.090, .24, .140), Hand=(.100, .075, .148), UpperLeg=(.070, .42, -.23),
             LeftLowerLeg=(.105, .255, -.335), LeftFoot=(.135, .07, -.312), RightLowerLeg=(-.092, .255, -.385), RightFoot=(-.108, .07, -.368))
    c, w = _animal("maricha_deer", 1.4, -28, J, dict(nose=(-.03, .68, .45), crown=(0, .92, .25), rump=(0, .50, -.33), leg=.5, tail=.35),
                   tail=[(0, .53, -.355), (0, .54, -.405), (0, .58, -.455)])
    s = STAND
    return c, dict(common(s, drop=.34), idle=idle(s, 2.4), walk=gait(s, .8, stride=.11), attack_1=_toss(s, .9, .45, .59), attack_2=_kick(s, .6, .30, .39)), w


def wild_beast():
    """Tiger-like forest beast with a black mane. attack_1 is a pounce."""
    J = dict(Hips=(0, .62, -.40), Spine=(0, .62, -.20), Chest=(0, .62, 0), UpperChest=(0, .65, .22), Neck=(0, .73, .42), Head=(0, .77, .59),
             UpperArm=(.150, .52, .30), LeftLowerArm=(.175, .28, .285), LeftHand=(.180, .10, .310), RightLowerArm=(-.170, .28, .325), RightHand=(-.172, .10, .360),
             UpperLeg=(.115, .50, -.37), LeftLowerLeg=(.170, .25, -.490), LeftFoot=(.185, .08, -.440), RightLowerLeg=(-.160, .25, -.560), RightFoot=(-.175, .08, -.510))
    c, w = _animal("wild_beast", 1.2, -29, J, dict(nose=(0, .66, .80), crown=(0, .90, .64), rump=(0, .62, -.48), neck=.95, head=.95, leg=.55, tail=.4),
                   tail=[(0, .66, -.56), (0, .46, -.65), (0, .27, -.74), (0, .30, -.85)], paint=True)
    s = dict(STAND, neck=(6, 0, 0))
    return c, dict(common(s, drop=.38), idle=idle(s, 2.2), walk=gait(s, .75, stride=.15, lift=.07), attack_1=_pounce(s, .9, .45)), w


def buffalo():
    """Wild black buffalo of Dundubhi's herd. attack_1 is a charge that ends in a toss of the horns."""
    J = dict(Hips=(0, .65, -.55), Spine=(.02, .66, -.35), Chest=(.04, .66, -.12), UpperChest=(.04, .66, .08), Neck=(.01, .66, .28), Head=(-.04, .68, .47),
             LeftUpperArm=(.180, .50, .085), LeftLowerArm=(.200, .26, .100), LeftHand=(.200, .09, .100), RightUpperArm=(-.090, .50, .045), RightLowerArm=(-.092, .26, .035), RightHand=(-.095, .09, .035),
             LeftUpperLeg=(.160, .50, -.53), LeftLowerLeg=(.180, .24, -.635), LeftFoot=(.200, .09, -.575), RightUpperLeg=(-.130, .50, -.57), RightLowerLeg=(-.095, .24, -.695), RightFoot=(-.100, .09, -.665))
    c, w = _animal("buffalo", 1.6, 0, J, dict(nose=(-.12, .50, .72), crown=(-.06, .82, .52), rump=(0, .65, -.66), neck=.95, head=.95, leg=.55, tail=.35, mid=.05,
                                              body=lambda P: P[:, 1] > .60, skull=lambda P: (np.abs(P[:, 0] + .02) > .17) & (P[:, 1] > .58) & (P[:, 2] > .26) & (P[:, 1] < .95)),
                   tail=[(-.02, .76, -.75), (-.08, .58, -.765), (-.15, .42, -.74), (-.22, .33, -.64)])
    s = STAND
    return c, dict(common(s, drop=.35), idle=idle(s, 2.6), walk=gait(s, .95, stride=.11, lift=.06), attack_1=_toss(s, 1.3, .65, .80, dip=.75, rush=.22)), w


def war_elephant():
    """War elephant of Lanka with red cloth and gold. attack_1 swings the tusks, attack_3 rears and stamps."""
    J = dict(Hips=(0, .68, -.42), Spine=(0, .69, -.26), Chest=(0, .69, -.10), UpperChest=(0, .70, .05), Neck=(0, .72, .15), Head=(0, .74, .27),
             LeftUpperArm=(.140, .50, .075), LeftLowerArm=(.148, .28, .105), LeftHand=(.148, .09, .130), RightUpperArm=(-.140, .50, .030), RightLowerArm=(-.138, .28, .025), RightHand=(-.135, .09, .025),
             UpperLeg=(.140, .52, -.47), LowerLeg=(.140, .27, -.515), Foot=(.140, .09, -.510))
    trunk = [(0, .62, .45), (0, .50, .47), (0, .38, .425), (0, .265, .42), (0, .20, .50), (0, .26, .585)]
    c, w = _animal("war_elephant", 3.0, 0, J, dict(nose=(0, .60, .36), crown=(0, .92, .30), rump=(0, .66, -.54), neck=1.1, head=1.1, leg=.6, tail=.3, trunk=.45,
                                                   body=lambda P: (P[:, 1] > .60) | (P[:, 1] > .47) & (np.abs(P[:, 0]) > .20) & (P[:, 2] < .03),
                                                   skull=lambda P: (np.abs(P[:, 0]) > .085) & (P[:, 1] > .40) & (P[:, 2] > .33) | (np.abs(P[:, 0]) > .165) & (P[:, 1] > .565) & (P[:, 2] > .035)),
                   tail=[(0, .69, -.635), (0, .50, -.675), (0, .30, -.655), (0, .22, -.65)], trunk=trunk)
    s = STAND
    return c, dict(common(s, drop=.39), idle=idle(s, 3., trunk=(5, 3)), walk=gait(s, 1.3, stride=.09, lift=.05, nod=3),
                   attack_1=_tusks(s, 1.5, .75), attack_3=_stamp(s, 1.4, .84)), w


def giant_bat():
    """Huge cave bat with purple wings and orange eyes. It hovers and never lands while it fights. attack_1 rakes with a claw."""
    from kit import winged
    from kit.sculpt import smoothstep
    from kit.sculptfig import limb
    from ._rakshasa import demon, timed
    H, Z = 1.1, .25
    keep = {}

    def wing(P):  # how much each point belongs to a wing
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2] + Z
        out = smoothstep(.30, .33, x)
        top = smoothstep(.55, .60, y) * smoothstep(.165, .215, x) * (1 - smoothstep(.0, .02, y - .86) * (x < .185))
        web = smoothstep(.10, .17, x) * smoothstep(.24, .17, z) * smoothstep(.31, .36, y)
        return np.maximum(np.maximum(out, top), web)

    def head(P, c):
        keep["wing"], keep["P"] = wing(P), P
        keep["thigh"] = (P[:, 1] < .345) & (P[:, 1] > .13) & (ax(P) > .10) & (P[:, 2] + Z < .295) & (keep["wing"] < .5)  # wide thighs right behind the hands
        return np.maximum((P[:, 1] > .67) * (ax(P) < .19), (keep["wing"] > .5) | keep["thigh"])
    ax = lambda P: np.abs(P[:, 0])
    J = dict(Hips=(0, .25), Spine=(0, .33), Chest=(0, .42), UpperChest=(0, .51), Neck=(0, .61), Head=(0, .68), Shoulder=(.08, .54), UpperArm=(.185, .52),
             LowerArm=(.235, .385), Hand=(.275, .285), UpperLeg=(.11, .23, -.03), LowerLeg=(.140, .135, .0), Foot=(.155, .055, -.04), Toes=(.200, .025, .06))
    c, base = demon("giant_bat", H, J, (.270, .225), head, reach=.085, cuff=.025, paw=True, ahead=Z)
    R, E, T = (.17, .60), (.33, .90), (.55, .72)
    for side, k in (("Left", 1), ("Right", -1)):
        for i, ((x, y), z) in enumerate(zip((R, E, T), (.20, .30, .15))):
            c.rig.add(f"{side}Wing{i + 1}", f"{side}Wing{i}" if i else "UpperChest", np.array([k * x, y, z - Z]) * H)
    tail = c.rig.chain("Tail", "Hips", [np.array(p) * H for p in ((0, .17, -.17), (0, .13, -.33), (0, .10, -.50), (0, .085, -.66), (0, .085, -.82))], stiff=.2, damp=.8)
    c.extra, c.after = winged.REST, winged.pose

    def w(P_, c):
        W = np.asarray(base(P_, c)).copy()
        P, k = keep["P"], keep["wing"]
        r = c.rig
        parts = limb(np.abs(P[:, 0]), [.34, .55], .07)
        X = sum(r.one(f"{s}Wing{i + 1}", len(P)) * (p * (P[:, 0] * n > 0))[:, None] for s, n in (("Left", 1), ("Right", -1)) for i, p in enumerate(parts))
        root = r.one("UpperChest", len(P))  # where the wing grows out of the back it moves with the back
        W = np.where((k > .5)[:, None], root, W)
        up = smoothstep(.17, .27, P[:, 1])[:, None]
        leg = sum(r.one(s + "UpperLeg", len(P)) * (P[:, 0] * n > 0)[:, None] for s, n in (("Left", 1), ("Right", -1)))
        W = np.where(keep["thigh"][:, None], r.one("Hips", len(P)) * up + leg * (1 - up), W)
        W = W * (1 - k[:, None]) + X * k[:, None]
        t = smoothstep(-.14, -.24, P[:, 2]) * (P[:, 1] < .30) * (np.abs(P[:, 0]) < .25) * (k < .5)
        return W * (1 - t[:, None]) + r.along(tail, np.clip((-.17 - P[:, 2]) / .65, 0, 1)) * t[:, None]
    m = winged.moves(lie=.36)
    m["attack_1"] = timed(m["attack_1"], .7, (.25 / .62, .35), (.36 / .62, .45))
    m["walk"] = winged.beat(dict(winged.HOVER, root=(34, 0, 0), rp=(0, .40, -.25), hd=(-32, 0, 0), sp=(4, 0, 0), hr=(0, 0, 0)), .6, .05)
    for n, (loop, keys) in m.items():  # short thick legs: they only tuck in a little; on the ground the wings lie forward of the back
        m[n] = loop, [(t, {**d, **{f: (.02, min(d[f][1] * .3 - .06, .02), d[f][2] * .3) for f in ("lf", "rf") if f in d}, **(dict(ws=(-24, -26, -28)) if d.get("wf") == (2, 0, -4) else {})}) for t, d in keys]
    return c, {n: m[n] for n in ("idle", "walk", "attack_1", "hurt", "knocked_down", "get_up", "dead")}, w
