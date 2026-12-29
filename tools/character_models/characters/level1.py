"""Dandaka Forest: foot soldier, archer and Viradha. Original designs from the traditional descriptions."""
import numpy as np
from kit import clips as k
from kit.surrender import surrender
from kit.field import rot
from kit.weapons import arrow, bowstring
from ._rakshasa import demon, hold, retime

dark = lambda c: c @ [.3, .59, .11]


def rakshasa_grunt():
    J = dict(Hips=(0, .33), Spine=(0, .40), Chest=(0, .46), UpperChest=(0, .53), Neck=(0, .59), Head=(0, .63), Shoulder=(.05, .565), UpperArm=(.125, .555),
             LowerArm=(.22, .518), Hand=(.318, .508), UpperLeg=(.085, .30), LowerLeg=(.112, .165), Foot=(.12, .065), Toes=(.14, .022))
    purple = lambda P, c: (c[:, 2] > c[:, 1] * 1.15) & (P[:, 1] < .45) & (P[:, 1] > .13) & (np.abs(P[:, 0]) < .2)
    c, w = demon("rakshasa_grunt", 1.9, J, (.37, .507),
                 head=lambda P, c: (P[:, 1] > .625) | ((dark(c) < .16) & (P[:, 1] > .585) & (np.abs(P[:, 0]) < .16)),
                 cloth=lambda P, c: purple(P, c) | (P[:, 1] > .29) & (P[:, 1] < .42),
                 sash=lambda P, c: purple(P, c) & (np.abs(P[:, 0]) < .066) & (P[:, 2] > .06) & (P[:, 1] < .33), hem=.15)
    hold(c, "club", "Right", 1.05, .20, wide=1.0, thick=.075, bevel=.075)
    return c, surrender(c, k.moves("club", lie=.38, attack_1=lambda s: retime(k.heavy_swing(s), (.42, .50), (.55, .66)))), w


def rakshasa_archer():
    J = dict(Hips=(0, .33), Spine=(0, .385), Chest=(0, .44), UpperChest=(0, .49), Neck=(0, .565), Head=(0, .595), Shoulder=(.04, .54), UpperArm=(.10, .54),
             LowerArm=(.21, .537), Hand=(.335, .54), UpperLeg=(.06, .30), LowerLeg=(.10, .17), Foot=(.125, .065), Toes=(.14, .022))
    teal = lambda P, c: (c[:, 1] > c[:, 0] * 1.05) & (P[:, 1] < .40) & (P[:, 1] > .10)
    front = lambda P, c: (np.abs(P[:, 0]) < .062) & (P[:, 2] > .045) & (P[:, 1] < .33) & (P[:, 1] > .11)
    c, w = demon("rakshasa_archer", 1.75, J, (.39, .54), reach=.075, cuff=.025,
                 head=lambda P, c: (P[:, 1] > .59) | ((dark(c) < .14) & (P[:, 1] > .53) & (np.abs(P[:, 0]) > .06) & (np.abs(P[:, 0]) < .14)),
                 cloth=lambda P, c: teal(P, c) | (P[:, 1] > .27) & (P[:, 1] < .40) | (P[:, 1] > .215) & (np.abs(P[:, 0]) > .13),
                 sash=front, hem=.12,
                 top=lambda P, c: ((P[:, 1] > .885) | (P[:, 0] > .125) & (P[:, 1] > .82) & (dark(c) < .2)) & (dark(c) < .3))
    L, wide = 1.25, 1.2
    c.rig.add("Bow", "LeftHand", c.grip["Left"])
    b, mid = hold(c, "bow", "Left", L, .5, wide=wide, thick=.018, bevel=.02, step=.034, turn=rot(0, 180, 0), bone="Bow")
    bowstring(c, b, L, wide, mid, bone="Bow")
    arrow(c, feather="#1f8f7a")
    return c, surrender(c, k.moves("bow", lie=.40, attack_1=lambda s: retime(k.bow_shot(s, 1.1), (.69, .60)))), w


def viradha():
    """Huge forest demon in a tiger skin, with sunken eyes, a great belly and an iron trident."""
    J = dict(Hips=(0, .36), Spine=(0, .42), Chest=(0, .50), UpperChest=(0, .58), Neck=(0, .655), Head=(0, .69), Shoulder=(.07, .64), UpperArm=(.18, .635),
             LowerArm=(.295, .55), Hand=(.385, .465), UpperLeg=(.10, .32), LowerLeg=(.125, .17), Foot=(.135, .065), Toes=(.155, .022))
    beard = lambda P, c: (dark(c) < .16) & (P[:, 1] > .575) & (np.abs(P[:, 0]) < .19)
    tail = lambda P, c: (P[:, 0] > .185) & (P[:, 1] < .25) & (P[:, 1] > .08) & (P[:, 2] < -.12)
    c, w = demon("viradha", 2.8, J, (.415, .405), reach=.125, cuff=.04,
                 head=lambda P, c: (P[:, 1] > .72) | (P[:, 1] > .665) & (np.abs(P[:, 0]) < .12) | beard(P, c),
                 cloth=lambda P, c: (P[:, 1] > .27) & (P[:, 1] < .42) | (P[:, 1] > .21) & (dark(c) > .38) & (P[:, 1] < .42),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .075) & (P[:, 2] > .05) & (P[:, 1] < .36) & (P[:, 1] > .11), hem=.13, tail=tail)
    hold(c, "trident", "Right", 3.0, .42, wide=1.45, thick=.018, bevel=.016, step=.03, long=True)
    return c, k.moves("spear", lie=.41, step=1.0, idle_time=2.4, attack_1=lambda s: retime(k.heavy_swing(s, off=(.62, -.72, .05)), (.42, .50), (.55, .66)),
                      attack_2=lambda s: retime(k.overhead(s, two=0), (.45, .58), (.54, .70)), special=k.slam), w
