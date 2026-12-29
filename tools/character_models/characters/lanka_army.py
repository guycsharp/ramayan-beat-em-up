"""Ordinary enemies of levels 6 to 20 that walk on two legs. Original designs from the traditional descriptions."""
import numpy as np
from kit import clips as k
from kit.surrender import surrender
from ._rakshasa import demon, hold, timed, sweep, swipe, smash, spell
from .level6_9 import back, furry_tail

dark = lambda c: c @ [.3, .59, .11]
ax = lambda P: np.abs(P[:, 0])


def lanka_soldier():
    """Foot soldier of Lanka; the other guards are the same man in other colours."""
    J = dict(Hips=(0, .425), Spine=(0, .48), Chest=(0, .54), UpperChest=(0, .595), Neck=(0, .68), Head=(0, .725), Shoulder=(.065, .665), UpperArm=(.176, .652),
             LowerArm=(.260, .550), Hand=(.328, .530), UpperLeg=(.08, .34), LowerLeg=(.130, .18), Foot=(.140, .07), Toes=(.175, .020))
    c, w = demon("lanka_soldier", 1.9, J, (.372, .525), reach=.105, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .745) | (P[:, 1] > .69) & (ax(P) < .10),
                 cloth=lambda P, c: (P[:, 1] > .26) & (P[:, 1] < .48),
                 sash=lambda P, c: (ax(P) < .056) & (P[:, 2] > .09) & (P[:, 1] < .40) & (P[:, 1] > .18), hem=.20,
                 plates=lambda P, c: (ax(P) > .110) & (ax(P) < .265) & (P[:, 1] > .612) & (c[:, 0] > c[:, 2]))
    hold(c, "sword", "Right", 1.15, .12, wide=1.15, thick=.016, bevel=.03, step=.045, long=True)
    return c, surrender(c, k.moves("sword", lie=.40, attack_1=lambda s: sweep(s, .85, .42, .55))), w


def _bash(s):
    """The shield goes forward with the whole body behind it, .45 to .59 of .9 s."""
    return k.seq(s, (.28, dict(hip=(0, -.14, -.12), hr=(0, 10, 0), sp=(10, 26, 0), hd=(-6, -30, 0), lh=(.42, -.30, .25))),
                 (.45, dict(hip=(0, -.18, .16), hr=(0, -20, 0), sp=(20, -24, 0), hd=(-10, 40, 0), lh=(.10, -.10, .88), rh=(.70, -.45, -.30), rt=(32, 25))),
                 (.59, dict(lh=(.05, -.06, .92), hip=(0, -.18, .19))), (.9, None))


def shield_bearer():
    """Heavy guard behind a great round shield, a flanged mace in the other hand."""
    J = dict(Hips=(0, .42), Spine=(0, .475), Chest=(0, .53), UpperChest=(0, .58), Neck=(0, .65), Head=(0, .69), Shoulder=(.065, .635), UpperArm=(.170, .620),
             LowerArm=(.256, .545), Hand=(.318, .518), UpperLeg=(.08, .34), LowerLeg=(.125, .19), Foot=(.140, .07), Toes=(.175, .020))
    c, w = demon("shield_bearer", 2.0, J, (.362, .510), reach=.10, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .735) | (P[:, 1] > .655) & (ax(P) < .125) & (P[:, 2] > .03) | (P[:, 1] > .69) & (ax(P) < .11),
                 cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .46),
                 sash=lambda P, c: (ax(P) < .060) & (P[:, 2] > .08) & (P[:, 1] < .38) & (P[:, 1] > .14), hem=.15,
                 plates=lambda P, c: (ax(P) > .118) & (ax(P) < .270) & (P[:, 1] > .592))
    hold(c, "mace", "Right", .95, .18, thick=.05, bevel=.045, step=.06, long=True)
    # the shield stands upright in front of the left fist
    from kit.cutout import Cutout
    s = Cutout(c.src, "shield", (640, 448), thick=.05, bevel=.06, step=.10)
    y = c.held("Left") @ [0, 1., 0]
    z = np.array([1., 0, 0]) - y * y[0]
    z /= np.linalg.norm(z)
    R, size = np.stack([np.cross(y, z), y, z], 1), 1.05
    c.attach(s, R, c.grip["Left"] + z * .13 - y * size / 2, np.ones(3) * size, "LeftHand")
    st = dict(k.STANCE["club"], lh=(.30, -.32, .66), lw=(-.05, 1., .12), le=(.9, -.5, .1))
    return c, surrender(c, k.moves(st, lie=.40, step=.95, attack_1=_bash)), w


def sorcerer():
    """Hooded sorcerer with a crystal staff; the curse leaves at .64 of 1.1 s."""
    J = dict(Hips=(0, .425), Spine=(0, .475), Chest=(0, .52), UpperChest=(0, .565), Neck=(0, .635), Head=(0, .68), Shoulder=(.05, .60), UpperArm=(.145, .590),
             LowerArm=(.262, .553), Hand=(.345, .541), UpperLeg=(.075, .34), LowerLeg=(.115, .18), Foot=(.130, .065), Toes=(.160, .020))
    c, w = demon("sorcerer", 1.8, J, (.392, .524), reach=.085, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .665) | (P[:, 1] > .53) & (ax(P) < .045) & (P[:, 2] > .07) & (dark(c) < .14),
                 cloth=lambda P, c: (P[:, 1] > .16) & (P[:, 1] < .46),
                 sash=lambda P, c: (ax(P) < .045) & (P[:, 2] > .08) & (P[:, 1] < .38) & (P[:, 1] > .15), hem=.17)
    hold(c, "staff", "Right", 1.75, .45, wide=1.2, thick=.03, bevel=.025, step=.04, long=True)
    return c, surrender(c, k.moves("cast", lie=.38, idle_time=2.3, attack_1=lambda s: spell(s, 1.1, .64))), w


def cave_demon():
    """Stone skinned demon of the cave with fists like boulders."""
    J = dict(Hips=(0, .415), Spine=(0, .49), Chest=(0, .57), UpperChest=(0, .66), Neck=(0, .745), Head=(0, .785), Shoulder=(.10, .75), UpperArm=(.270, .735),
             LowerArm=(.335, .545), Hand=(.392, .375), UpperLeg=(.09, .32), LowerLeg=(.150, .17), Foot=(.165, .075), Toes=(.195, .020))
    c, w = demon("cave_demon", 1.8, J, (.385, .265), reach=.145, cuff=.04, paw=True,
                 head=lambda P, c: (P[:, 1] > .80) & (ax(P) < .165) & (P[:, 1] > .80 + .55 * np.maximum(ax(P) - .10, 0)) | (P[:, 1] > .735) & (ax(P) < .09) & (P[:, 2] > .06),
                 cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .46) & (ax(P) < .235),
                 sash=lambda P, c: (ax(P) < .070) & (P[:, 2] > .09) & (P[:, 1] < .32) & (P[:, 1] > .11), hem=.13)
    return c, surrender(c, k.moves("fist", lie=.46, step=.95, idle_time=2.3, attack_1=lambda s: swipe(s, .85, .42, .55)), low=-.45), w


TAIL = [(.01, -.045, -.09), (.03, -.025, -.22), (.045, .085, -.28), (.04, .205, -.24), (.03, .305, -.235), (.02, .37, -.31), (.015, .35, -.385)]


def _tail(c, H, y, k=1.):
    z = back(c, y)
    furry_tail(c, H, [(0, y - .005, z)] + [(a, y + b * k, z + d * k) for a, b, d in TAIL], tuft=False, thick=.85)


def vanara_scout():
    """Young forest vanara with a leaf headband; yields."""
    H = 1.6
    J = dict(Hips=(0, .37), Spine=(0, .42), Chest=(0, .475), UpperChest=(0, .53), Neck=(0, .60), Head=(0, .635), Shoulder=(.05, .60), UpperArm=(.137, .592),
             LowerArm=(.260, .548), Hand=(.362, .537), UpperLeg=(.075, .30), LowerLeg=(.115, .17), Foot=(.125, .065), Toes=(.165, .020))
    c, w = demon("vanara_scout", H, J, (.415, .525), reach=.09, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .66) | (P[:, 1] > .61) & (ax(P) < .08) & (P[:, 2] > .02),
                 cloth=lambda P, c: (P[:, 1] > .26) & (P[:, 1] < .43) & ((c[:, 1] > c[:, 0] * .8) | (P[:, 1] > .33)),
                 sash=lambda P, c: (ax(P) < .056) & (P[:, 2] > .07) & (P[:, 1] < .34) & (P[:, 1] > .16), hem=.17)
    _tail(c, H, .35)
    return c, k.moves("fist", end="yield", lie=.36, idle_time=1.8, step=.7, attack_1=lambda s: swipe(s, .7, .35, .45)), w


def vanara_guard():
    """Armoured guard of Kishkindha with a bronze mace; attack_3 is his leap. Yields."""
    H = 1.8
    J = dict(Hips=(0, .40), Spine=(0, .45), Chest=(0, .505), UpperChest=(0, .555), Neck=(0, .62), Head=(0, .655), Shoulder=(.055, .612), UpperArm=(.147, .600),
             LowerArm=(.254, .543), Hand=(.343, .530), UpperLeg=(.075, .32), LowerLeg=(.115, .18), Foot=(.130, .065), Toes=(.165, .020))
    c, w = demon("vanara_guard", H, J, (.392, .517), reach=.09, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .69) | (P[:, 1] > .645) & (ax(P) < .085) | (P[:, 1] > .605) & (ax(P) < .055) & (P[:, 2] > .05),
                 cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .44),
                 sash=lambda P, c: (ax(P) < .062) & (P[:, 2] > .08) & (P[:, 1] < .36) & (P[:, 1] > .15), hem=.16,
                 plates=lambda P, c: (ax(P) > .108) & (ax(P) < .245) & (P[:, 1] > .575) & (c[:, 0] > c[:, 2] * 1.35) & (dark(c) > .2))
    hold(c, "mace", "Right", .98, .18, thick=.07, bevel=.06, step=.06, long=True)
    _tail(c, H, .38)
    return c, k.moves("club", end="yield", lie=.36, attack_1=lambda s: sweep(s, .8, .40, .52), attack_3=lambda s: timed(k.leap_slam(s), .9, (.448, .45))), w
