"""The road to Janasthana: spearman, drummer and Dushana. Original designs from the traditional descriptions."""
import os
import numpy as np
from kit import clips as k
from kit.surrender import surrender
from kit.sculpt import raw, smooth_normals
from ._rakshasa import demon, hold, retime

dark = lambda c: c @ [.3, .59, .11]


def rakshasa_spearman():
    """Lean runner with a long black plume and a leaf-bladed spear."""
    J = dict(Hips=(0, .40), Spine=(0, .455), Chest=(0, .51), UpperChest=(0, .56), Neck=(0, .645), Head=(0, .685), Shoulder=(.05, .605), UpperArm=(.130, .595),
             LowerArm=(.245, .535), Hand=(.350, .530), UpperLeg=(.07, .34), LowerLeg=(.115, .19), Foot=(.135, .065), Toes=(.165, .020))
    hair = lambda P, c: (dark(c) < .12) & (P[:, 1] > .43) & (P[:, 2] < -.06) | (dark(c) < .12) & (P[:, 1] > .60) & (np.abs(P[:, 0]) > .07) & (np.abs(P[:, 0]) < .16)
    c, w = demon("rakshasa_spearman", 1.95, J, (.395, .533), reach=.095, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .69) | (P[:, 1] > .665) & (P[:, 2] > .05) | hair(P, c),
                 cloth=lambda P, c: (P[:, 1] > .30) & (P[:, 1] < .47),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .052) & (P[:, 2] > .115) & (P[:, 1] < .38) & (P[:, 1] > .15), hem=.16)
    hold(c, "spear", "Right", 2.35, .40, wide=1.25, thick=.018, bevel=.016, step=.03, long=True)
    return c, surrender(c, k.moves("spear", lie=.42, attack_1=lambda s: retime(k.thrust(s, .9375), (.44, .54), (.59, .63)))), w


class _Drum:
    """The sculpted drum, lying across: height 1 is its length, along x."""

    def __init__(self, folder, size=(640, 448)):
        m = raw(os.path.join(folder, "drum.glb"))
        P = m["P"] - (m["P"].max(0) + m["P"].min(0)) / 2
        x = np.array([.02, .085, .76]) / np.linalg.norm([.02, .085, .76])  # from skin to skin
        z = np.cross(x, [0, 1., 0])
        z /= np.linalg.norm(z)
        P = P @ np.stack([x, np.cross(z, x), z]).T
        P /= np.ptp(P[:, 0])
        self.P, self.F, self.UV, self.size = P, m["F"], m["UV"], size
        self.N = smooth_normals(P, m["F"])
        self.img = np.asarray(m["base"].resize(size), float) / 255


def _beat(s):
    """One beat with both sticks, on the skins at .50 of 1.0 s."""
    up = dict(rh=(.95, -.02, .42), lh=(.95, -.02, .42), rw=(-.35, .9, .2), lw=(-.35, .9, .2))
    hit = dict(rh=(.66, -.52, .52), lh=(.66, -.52, .52), rw=(-1, -.12, .1), lw=(-1, -.12, .1))
    return k.seq(s, (.18, dict(hip=(0, -.09, 0), sp=(10, 0, 0))), (.38, dict(up, hip=(0, -.02, -.03), sp=(-12, 0, 0), hd=(-6, 8, 0))),
                 (.50, dict(hit, hip=(0, -.12, .03), sp=(14, 0, 0), hd=(-10, 8, 0))), (.58, dict(hit, rh=(.74, -.44, .50), lh=(.74, -.44, .50), rw=(-.9, .3, .2), lw=(-.9, .3, .2))), (1., None))


def rakshasa_drummer():
    """War drummer: a big red drum on the belly, one stick in each hand. His beat drives the others on."""
    J = dict(Hips=(0, .36), Spine=(0, .42), Chest=(0, .48), UpperChest=(0, .54), Neck=(0, .615), Head=(0, .655), Shoulder=(.055, .59), UpperArm=(.145, .575),
             LowerArm=(.245, .535), Hand=(.335, .530), UpperLeg=(.09, .31), LowerLeg=(.135, .17), Foot=(.15, .065), Toes=(.18, .020))
    c, w = demon("rakshasa_drummer", 1.9, J, (.385, .528), reach=.095, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .655) | (P[:, 1] > .62) & (np.abs(P[:, 0]) < .09) & (P[:, 2] > .06),
                 cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .42) | (P[:, 1] > .12) & (P[:, 1] < .30) & (P[:, 2] < -.09),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .06) & (P[:, 2] > .10) & (P[:, 1] < .31) & (P[:, 1] > .12), hem=.14)
    for side in ("Right", "Left"):
        hold(c, "stick", side, .50, .14, thick=.10, bevel=.09, step=.05)
        if side == "Right":
            stick = c.parts[-1][0]
        else:
            c.parts[-1] = (stick, *c.parts[-1][1:4], c.parts[-2][4])
            c.used -= 1
    c.attach(_Drum(c.src), np.eye(3), np.array([0, .415, .225]) * 1.9, [.64] * 3, "Spine")
    st = dict(k.STANCE["drum"], rh=(.78, -.38, .50), lh=(.78, -.38, .50), rw=(-.30, .70, .60), lw=(-.30, .70, .60), re=(.8, -.6, -.3), le=(.8, -.6, -.3))
    return c, surrender(c, k.moves(st, lie=.42, attack_1=_beat)), w


def dushana():
    """Khara's general: steel and gold, long tusks and an iron bludgeon."""
    J = dict(Hips=(0, .41), Spine=(0, .47), Chest=(0, .53), UpperChest=(0, .59), Neck=(0, .67), Head=(0, .71), Shoulder=(.065, .645), UpperArm=(.165, .620),
             LowerArm=(.268, .530), Hand=(.335, .455), UpperLeg=(.085, .34), LowerLeg=(.135, .19), Foot=(.15, .065), Toes=(.175, .020))
    c, w = demon("dushana", 2.3, J, (.358, .425), reach=.115, cuff=.035,
                 head=lambda P, c: (P[:, 1] > .775) | (P[:, 1] > .66) & (np.abs(P[:, 0]) < .125) & (dark(c) < .5) | (dark(c) < .10) & (P[:, 1] > .55) & (np.abs(P[:, 0]) < .13) | (P[:, 2] > .10) & (P[:, 1] > .60) & (np.abs(P[:, 0]) < .13),
                 cloth=lambda P, c: (P[:, 1] > .255) & (P[:, 1] < .48) | (P[:, 1] > .14) & (P[:, 1] < .30) & (P[:, 2] < -.09) & (np.abs(P[:, 0]) < .07),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .058) & (P[:, 2] > .08) & (P[:, 1] < .37) & (P[:, 1] > .13), hem=.15,
                 plates=lambda P, c: (np.abs(P[:, 0]) > .118) & (np.abs(P[:, 0]) < .295) & (P[:, 1] > .590) & (dark(c) > .22))
    hold(c, "bludgeon", "Right", 1.7, .17, wide=1.15, thick=.10, bevel=.09, step=.035, long=True)
    return c, k.moves("club", lie=.40, step=.95, idle_time=2.3, attack_1=lambda s: retime(k.heavy_swing(s, .75), (.42, .48), (.55, .62)),
                      attack_2=lambda s: retime(k.overhead(s, 1.125, two=0), (.45, .58), (.54, .68))), w
