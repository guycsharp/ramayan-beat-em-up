"""Bosses of the levels added for the full story: Sumali, Ayomukhi, Mahanada, Kalanemi. Original designs from the traditional descriptions."""
import numpy as np
from kit import clips as k
from ._rakshasa import demon, hold, sweep, swipe, smash, pound, spell

dark = lambda c: c @ [.3, .59, .11]
sat = lambda c: c.max(1) - c.min(1)
ax = lambda P: np.abs(P[:, 0])


def sumali():
    """Old demon general who attacked heaven: ram horns, white beard, steel armour, a storm mace. attack_2 throws fire at .64 of 1.1 s."""
    J = dict(Hips=(0, .42), Spine=(0, .48), Chest=(0, .54), UpperChest=(0, .60), Neck=(0, .69), Head=(0, .735), Shoulder=(.06, .665), UpperArm=(.155, .650),
             LowerArm=(.245, .570), Hand=(.325, .485), UpperLeg=(.08, .34), LowerLeg=(.130, .18), Foot=(.145, .065), Toes=(.170, .020))
    beard = lambda P, c: (c.min(1) > .45) & (sat(c) < .18) & (P[:, 1] > .52) & (ax(P) < .085) & (P[:, 2] > .04)
    c, w = demon("sumali", 2.8, J, (.362, .455), reach=.095, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .765) | (P[:, 1] > .705) & (ax(P) < .10) | beard(P, c),
                 cloth=lambda P, c: (P[:, 1] > .18) & (P[:, 1] < .42),
                 sash=lambda P, c: (ax(P) < .062) & (P[:, 2] > .08) & (P[:, 1] < .38) & (P[:, 1] > .14), hem=.16,
                 plates=lambda P, c: (ax(P) > .118) & (ax(P) < .262) & (P[:, 1] > .605))
    hold(c, "smace", "Right", 1.65, .17, thick=.05, bevel=.045, long=True)
    return c, k.moves("club", lie=.42, step=.95, idle_time=2.4, attack_1=lambda s: sweep(s, 1.0, .5, .65), attack_2=lambda s: spell(s, 1.1, .64)), w


def ayomukhi():
    """Giantess of the forest in bark and fur, who fights with her bare hands."""
    J = dict(Hips=(0, .42), Spine=(0, .48), Chest=(0, .54), UpperChest=(0, .61), Neck=(0, .725), Head=(0, .765), Shoulder=(.055, .670), UpperArm=(.140, .645),
             LowerArm=(.232, .580), Hand=(.318, .530), UpperLeg=(.075, .35), LowerLeg=(.115, .18), Foot=(.140, .070), Toes=(.165, .020))
    hair = lambda P, c: (dark(c) < .13) & (sat(c) < .10) & (P[:, 1] > .45) & ((P[:, 2] < -.05) | (P[:, 1] > .70)) & (ax(P) < .175)
    c, w = demon("ayomukhi", 2.7, J, (.362, .515), reach=.08, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .775) | (P[:, 1] > .74) & (ax(P) < .06) | hair(P, c),
                 cloth=lambda P, c: (P[:, 1] > .145) & (P[:, 1] < .42),
                 sash=lambda P, c: (ax(P) < .065) & (P[:, 2] > .07) & (P[:, 1] < .38) & (P[:, 1] > .11), hem=.14)
    return c, k.moves("fist", lie=.36, step=.9, idle_time=2.2, attack_1=lambda s: swipe(s, .9, .45, .59), attack_2=lambda s: pound(s, 1.3, .75)), w


def mahanada():
    """The loud one: a roaring general with a flaming beard and a mace like a temple bell."""
    J = dict(Hips=(0, .40), Spine=(0, .455), Chest=(0, .51), UpperChest=(0, .57), Neck=(0, .655), Head=(0, .695), Shoulder=(.065, .635), UpperArm=(.165, .610),
             LowerArm=(.262, .550), Hand=(.355, .535), UpperLeg=(.085, .33), LowerLeg=(.135, .18), Foot=(.150, .065), Toes=(.185, .020))
    beard = lambda P, c: (c[:, 0] > .5) & (c[:, 0] > c[:, 2] * 2.5) & (P[:, 1] > .53) & (ax(P) < .115) & (P[:, 2] > .06)
    c, w = demon("mahanada", 2.7, J, (.405, .535), reach=.105, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .715) | (P[:, 1] > .645) & (ax(P) < .105) | beard(P, c),
                 cloth=lambda P, c: (P[:, 1] > .18) & (P[:, 1] < .40),
                 sash=lambda P, c: (ax(P) < .060) & (P[:, 2] > .08) & (P[:, 1] < .34) & (P[:, 1] > .11), hem=.13,
                 plates=lambda P, c: (ax(P) > .118) & (ax(P) < .255) & (P[:, 1] > .592))
    hold(c, "mhammer", "Right", 1.55, .17, thick=.06, bevel=.05, long=True)
    return c, k.moves("club", lie=.42, step=1.0, idle_time=2.3, attack_1=lambda s: sweep(s, .95, .47, .62), attack_2=lambda s: smash(s, 1.2, .66)), w


def kalanemi():
    """Demon in a hermit's robe with a crystal staff. attack_1 sends the curse at .64 of 1.1 s, attack_2 swings the staff."""
    J = dict(Hips=(0, .405), Spine=(0, .455), Chest=(0, .505), UpperChest=(0, .56), Neck=(0, .655), Head=(0, .695), Shoulder=(.05, .620), UpperArm=(.140, .605),
             LowerArm=(.240, .550), Hand=(.340, .535), UpperLeg=(.075, .33), LowerLeg=(.120, .18), Foot=(.145, .065), Toes=(.180, .020))
    beard = lambda P, c: (c.min(1) > .42) & (sat(c) < .15) & (P[:, 1] > .56) & (ax(P) < .085) & (P[:, 2] > .05)
    c, w = demon("kalanemi", 2.4, J, (.388, .532), reach=.09, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .695) | (P[:, 1] > .665) & (ax(P) < .08) | beard(P, c),
                 cloth=lambda P, c: (P[:, 1] > .13) & (P[:, 1] < .42),
                 sash=lambda P, c: (ax(P) < .055) & (P[:, 2] > .08) & (P[:, 1] < .38) & (P[:, 1] > .19), hem=.2)
    hold(c, "kstaff", "Right", 2.2, .45, wide=1.2, thick=.03, bevel=.025, step=.04, long=True)
    return c, k.moves("cast", lie=.38, idle_time=2.3, attack_1=lambda s: spell(s, 1.1, .64), attack_2=lambda s: sweep(s, 1.0, .5, .65)), w
