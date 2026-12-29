"""Janasthana: Khara's army and its three leaders. Original designs from the traditional descriptions."""
import numpy as np
from kit import clips as k
from kit.surrender import surrender
from kit.field import rot
from kit.turned import Turned
from kit.weapons import arrow, bowstring
from ._rakshasa import demon, hold, retime

dark = lambda c: c @ [.3, .59, .11]
SWEEP = (.42, .50), (.55, .66)


def rakshasa_elite():
    """One of Khara's fourteen: black iron, red crest and a battle axe."""
    J = dict(Hips=(0, .41), Spine=(0, .47), Chest=(0, .53), UpperChest=(0, .585), Neck=(0, .655), Head=(0, .69), Shoulder=(.06, .63), UpperArm=(.145, .612),
             LowerArm=(.235, .560), Hand=(.318, .512), UpperLeg=(.08, .34), LowerLeg=(.122, .19), Foot=(.14, .065), Toes=(.165, .020))
    c, w = demon("rakshasa_elite", 2.1, J, (.350, .495), reach=.10, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .725) | (P[:, 1] > .665) & (np.abs(P[:, 0]) < .098),
                 cloth=lambda P, c: (P[:, 1] > .25) & (P[:, 1] < .47) | (P[:, 1] > .16) & (P[:, 1] < .30) & (P[:, 2] < -.095) & (np.abs(P[:, 0]) < .07),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .045) & (P[:, 2] > .085) & (P[:, 1] < .38) & (P[:, 1] > .15), hem=.17,
                 plates=lambda P, c: (np.abs(P[:, 0]) > .102) & (np.abs(P[:, 0]) < .255) & (P[:, 1] > .575 + .0 * P[:, 0]) & (c[:, 0] < c[:, 1] * 2.0))
    hold(c, "axe", "Right", 1.45, .18, wide=1., thick=.03, bevel=.03, step=.035, long=True)
    return c, surrender(c, k.moves("club", lie=.36, attack_1=lambda s: retime(k.heavy_swing(s, .89), *SWEEP))), w


def trishiras():
    """Three heads, a green sword and a bow. throw is the arrow: it leaves the string at .60 of 1.0 s."""
    J = dict(Hips=(0, .40), Spine=(0, .455), Chest=(0, .505), UpperChest=(0, .555), Neck=(0, .62), Head=(0, .66), Shoulder=(.055, .59), UpperArm=(.135, .575),
             LowerArm=(.240, .520), Hand=(.345, .512), UpperLeg=(.075, .34), LowerLeg=(.125, .175), Foot=(.14, .065), Toes=(.17, .020))
    hair = lambda P, c: (dark(c) < .10) & (c[:, 2] < .22) & (P[:, 1] > .43) & ((P[:, 2] < -.055) | (P[:, 1] > .60) & (np.abs(P[:, 0]) < .135))
    c, w = demon("trishiras", 2.4, J, (.392, .512), reach=.095, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .652) | (P[:, 1] > .625) & (np.abs(P[:, 0]) < .08) & (P[:, 2] > -.02) | hair(P, c),
                 cloth=lambda P, c: (P[:, 1] > .23) & (P[:, 1] < .46) | (P[:, 1] > .15) & (P[:, 1] < .30) & (P[:, 2] < -.09) & (np.abs(P[:, 0]) < .07),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .055) & (P[:, 2] > .10) & (P[:, 1] < .37) & (P[:, 1] > .15), hem=.16)
    c.rig.add("Sword", "RightHand", c.grip["Right"])
    c.props["sword"] = "Sword"
    hold(c, "sword", "Right", 1.55, .11, wide=1.15, thick=.016, bevel=.03, step=.035, bone="Sword", long=True)
    L, wide = 1.65, 1.2
    b, mid = hold(c, "bow", "Left", L, .5, wide=wide, thick=.018, bevel=.02, step=.034, turn=rot(0, 180, 0))
    bowstring(c, b, L, wide, mid)
    arrow(c, feather="#2f8f4a")
    m = k.moves("sword", lie=.435, step=.95, idle_time=2.3, attack_1=lambda s: retime(k.heavy_swing(s, .845), *SWEEP),
                      attack_2=lambda s: retime(k.overhead(s, two=0), (.45, .58), (.54, .70)), throw=lambda s: retime(k.bow_shot(s, 1.0), (.69, .60)))
    for n in ("knocked_down", "dead", "get_up"):  # the bow lies flat instead of standing in the ground
        loop, keys = m[n]
        m[n] = loop, [(t, dict(d, lw=(.93, .30, .20)) if "lw" in d and d is not keys[0 if n != "get_up" else -1][1] else d) for t, d in keys]
    return c, m, w


def _mace_smash(s):
    """The mace in the left hand comes straight down; it lands at .70 of 1.2 s. The sword stays low on the right."""
    return k.seq(s, (.26, dict(hip=(0, -.12, -.03), sp=(8, 14, 0), lh=(.55, -.30, -.10), lw=(.2, .5, -.6))),
                 (.50, dict(hip=(0, .0, -.06), hr=(-6, 14, 0), sp=(-22, 10, 0), hd=(6, -18, 0), lh=(.12, .84, .05), lw=(0, .55, -.85), rh=(.66, -.40, .34), rw=(.5, .1, .8), rf=(.12, .06, -.30), rt=(10, 20))),
                 (.70, dict(hip=(0, -.18, .14), hr=(8, -14, 0), sp=(34, -8, 0), hd=(-24, 16, 0), lh=(-.12, -.12, .90), lw=(0, .0, 1), rh=(.74, -.40, -.35), rw=(.6, .1, -.8), lf=(.14, 0, .50), rf=(.14, 0, -.36), rt=(34, 25))),
                 (.78, dict(hip=(0, -.21, .15), sp=(44, -8, 0), lh=(-.12, -.40, .76), lw=(0, -.35, .95))),
                 (.92, dict(sp=(44, -8, 0))),
                 (1.2, None))


def _mace_throw(s):
    """The mace leaves the left hand at .70 of 1.2 s and is back in the fist at the end."""
    return k.seq(s, (.28, dict(hip=(0, -.10, -.06), hr=(0, -6, 0), sp=(10, 14, 0), hd=(-10, -6, 0), lh=(.40, -.50, -.20), lw=(.2, .3, -.9))),
                 (.52, dict(hip=(0, -.05, -.10), hr=(0, 8, 0), sp=(-16, 34, 0), hd=(6, -36, 0), lh=(.55, .55, -.45), lw=(.1, .8, -.6), rh=(.66, -.35, .30), rw=(.5, .3, .6))),
                 (.68, dict(hip=(0, -.14, .14), hr=(0, -34, 0), sp=(22, -26, 0), hd=(-12, 54, 0), lh=(.08, .28, .92), lw=(0, .5, .85), rh=(.72, -.40, -.20), rw=(.6, .1, -.8), rt=(32, 30), left=1)),
                 (.72, dict(left=.01)),
                 (.84, dict(sp=(32, -36, 0), hd=(-16, 62, 0), lh=(-.25, -.40, .72), lw=(-.4, -.2, .9))),
                 (1.10, dict(s, left=.01)), (1.17, dict(s, left=1)), (1.2, None))


def khara():
    """Lord of Janasthana: a red sword in the right hand for the sweep, a round mace in the left for the smash and the throw."""
    J = dict(Hips=(0, .405), Spine=(0, .46), Chest=(0, .51), UpperChest=(0, .565), Neck=(0, .645), Head=(0, .685), Shoulder=(.055, .61), UpperArm=(.145, .590),
             LowerArm=(.245, .528), Hand=(.335, .520), UpperLeg=(.075, .34), LowerLeg=(.115, .19), Foot=(.13, .065), Toes=(.155, .020))
    beard = lambda P, c: (dark(c) < .16) & (P[:, 1] > .59) & (np.abs(P[:, 0]) < .13)
    c, w = demon("khara", 2.4, J, (.380, .528), reach=.10, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .71) | (P[:, 1] > .655) & (np.abs(P[:, 0]) < .075) | beard(P, c),
                 cloth=lambda P, c: (P[:, 1] > .25) & (P[:, 1] < .47) | (P[:, 1] > .12) & (P[:, 1] < .30) & (P[:, 2] < -.075) & (np.abs(P[:, 0]) < .07),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .056) & (P[:, 2] > .095) & (P[:, 1] < .37) & (P[:, 1] > .12), hem=.13,
                 plates=lambda P, c: (np.abs(P[:, 0]) > .100) & (np.abs(P[:, 0]) < .24) & (P[:, 1] > .60) & (dark(c) > .33))
    for side, bone, prop in (("Right", "Sword", "sword"), ("Left", "Mace", "left")):
        c.rig.add(bone, side + "Hand", c.grip[side])
        c.props[prop] = bone
    hold(c, "sword", "Right", 1.75, .10, wide=1.15, thick=.016, bevel=.03, step=.035, bone="Sword", long=True)
    hold(c, "mace", "Left", 1.35, .16, bone="Mace", make=Turned, long=True)
    st = dict(k.STANCE["sword"], lh=(.66, -.46, .30), lw=(.45, .62, .45))
    return c, k.moves(st, lie=.38, step=.95, idle_time=2.3, attack_1=lambda s: retime(k.heavy_swing(s, .8), *SWEEP),
                      attack_2=_mace_smash, throw=_mace_throw), w
