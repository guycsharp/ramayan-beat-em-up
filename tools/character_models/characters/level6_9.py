"""Maricha's forest, Kabandha's wood and Kishkindha: bosses of levels 6 to 11. Original designs from the traditional descriptions."""
import os
import numpy as np
from kit import clips as k
from kit.turned import Tail
from ._rakshasa import demon, richer, hold, timed, sweep, swipe, smash, pound, spell

dark = lambda c: c @ [.3, .59, .11]
grey = lambda c: c.max(1) - c.min(1) < .13


def maricha():
    """Shape changer dressed as a hermit: deer antlers, beads and a deer skin. attack_2 calls up his illusions."""
    J = dict(Hips=(0, .395), Spine=(0, .45), Chest=(0, .50), UpperChest=(0, .55), Neck=(0, .625), Head=(0, .665), Shoulder=(.05, .60), UpperArm=(.145, .597),
             LowerArm=(.250, .553), Hand=(.335, .540), UpperLeg=(.075, .33), LowerLeg=(.115, .19), Foot=(.125, .065), Toes=(.165, .020))
    hair = lambda P, c: grey(c) & (dark(c) < .45) & (P[:, 1] > .44) & ((P[:, 2] < -.03) | (P[:, 1] > .60) | (np.abs(P[:, 0]) < .045) & (P[:, 2] > .05)) & (np.abs(P[:, 0]) < .16)
    c, w = demon("maricha", 2.2, J, (.390, .530), reach=.085, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .665) | (P[:, 1] > .635) & (np.abs(P[:, 0]) < .07) & (P[:, 2] > .02) | hair(P, c),
                 cloth=lambda P, c: (P[:, 1] > .25) & (P[:, 1] < .46),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .055) & (P[:, 2] > .07) & (P[:, 1] < .37) & (P[:, 1] > .14), hem=.15)
    return c, k.moves("fist", lie=.36, idle_time=2.3, attack_1=lambda s: swipe(s, .85, .42, .55), attack_2=lambda s: spell(s, 1.1, .64)), w


def _earth(c, met, pos, n):
    """The sculpt came out red; back to the brown of the painting."""
    c, met = richer(c, met, pos, n)
    lum = (c @ [.3, .59, .11])[:, None]
    k = np.clip((c[:, :1] / (c[:, 1:2] + .02) - 1.7) / .4, 0, 1)
    return np.clip(c + (lum * [1.62, .95, .70] * 1.15 - c) * k * .9, 0, 1), met


def _long_slam(s):
    """Both long arms come down in front of him at .87 of 1.4 s."""
    return k.seq(s, (.24, dict(hip=(0, -.12, 0), sp=(22, 0, 0), hr=(0, 0, 0), rh=(.55, -.35, .10), lh=(.55, -.35, .10))),
                 (.62, dict(hip=(0, .03, -.03), hr=(-6, 0, 0), sp=(-20, 0, 0), rh=(.20, .85, .10), lh=(.20, .85, .10), rw=(-.2, .5, -.8), lw=(-.2, .5, -.8), lf=(.2, .0, .10), rf=(.2, .0, -.10))),
                 (.87, dict(hip=(0, -.20, .10), hr=(10, 0, 0), sp=(38, 0, 0), rh=(.10, -.10, .74), lh=(.10, -.10, .74), rw=(-.2, -.35, .9), lw=(-.2, -.35, .9), lf=(.2, 0, .24), rf=(.2, 0, -.20))),
                 (1.04, dict(hip=(0, -.19, .10))), (1.4, None))


def kabandha():
    """The headless giant: one eye in the chest, a mouth in the belly and arms that reach across the road."""
    J = dict(Hips=(0, .33), Spine=(0, .42), Chest=(0, .54), UpperChest=(0, .68), Neck=(0, .97), Head=(0, .98), Shoulder=(.16, .78), UpperArm=(.375, .735),
             LowerArm=(.530, .560), Hand=(.660, .365), UpperLeg=(.15, .26), LowerLeg=(.205, .15), Foot=(.215, .075), Toes=(.250, .020))
    c, w = demon("kabandha", 2.9, J, (.690, .250), reach=.30, cuff=.04, paw=True, stretch=1.4, look=_earth, head=lambda P, c: P[:, 1] > 9,
                 cloth=lambda P, c: (c[:, 1] > c[:, 0] * .85) & (P[:, 1] < .42),
                 sash=lambda P, c: (c[:, 1] > c[:, 0] * .85) & (np.abs(P[:, 0]) < .12) & (P[:, 2] > .08) & (P[:, 1] < .27), hem=.07)
    st = dict(k.STANCE["fist"], hip=(0, -.05, 0), sp=(8, 4, 0), hd=(0, 0, 0), rh=(.62, -.44, .36), lh=(.56, -.40, .50), rw=(-.2, -.2, .9), lw=(-.2, -.2, .9))
    m = k.moves(st, lie=.63, step=1.1, idle_time=2.6, attack_1=lambda s: swipe(s, 1.1, .55, .72), attack_2=_long_slam)
    for n in ("knocked_down", "dead", "get_up"):  # long arms stay above the ground
        loop, keys = m[n]
        m[n] = loop, [(t, {**d, **{h: ((d[h][0], d[h][1], .12) if d.get("root", (0,))[0] == -90 else tuple(v * .6 for v in d[h])) for h in ("rh", "lh") if h in d and d is not st}}) for t, d in keys]
    return c, m, w


def _gore(s):
    """Head down, then the horns come up from below."""
    return k.seq(s, (.30, dict(hip=(0, -.16, -.12), hr=(0, -8, 0), sp=(34, -6, 0), hd=(26, 6, 0), rh=(.62, -.40, -.25), lh=(.62, -.40, -.25), rw=(-.2, .1, 1), lw=(-.2, .1, 1))),
                 (.50, dict(hip=(0, -.26, .16), hr=(4, 0, 0), sp=(50, 0, 0), hd=(22, 0, 0), rh=(.60, -.30, -.50), lh=(.60, -.30, -.50), lf=(.16, 0, .56), rt=(34, 25))),
                 (.62, dict(hip=(0, -.10, .20), hr=(-4, 0, 0), sp=(2, 0, 0), hd=(-34, 0, 0), rh=(.70, -.20, -.30), lh=(.70, -.20, -.30))),
                 (.74, dict(sp=(0, 0, 0), hd=(-32, 0, 0))), (1.0, None))


def _charge(s):
    """Paws the ground, then runs horns first from .65 to .85 s."""
    low = dict(hip=(0, -.20, .14), hr=(8, 0, 0), sp=(48, 0, 0), hd=(8, 0, 0), rh=(.55, -.35, -.55), lh=(.55, -.35, -.55), rw=(-.2, -.2, .9), lw=(-.2, -.2, .9))
    return k.seq(s, (.18, dict(hip=(0, -.14, -.06), sp=(26, 0, 0), hd=(6, 0, 0), rf=(.14, .12, -.10), rt=(20, 20))), (.32, dict(rf=(.14, 0, -.46), rt=(44, 20), sp=(34, 0, 0), hd=(14, 0, 0))),
                 (.46, dict(rf=(.14, .12, -.10), rt=(20, 20))), (.58, dict(low, rf=(.12, .10, .40), lf=(.12, 0, -.30), lt=(40, 10), rt=(-8, 8))),
                 (.70, dict(low, lf=(.12, .10, .42), rf=(.12, 0, -.34), rt=(42, 10), lt=(-8, 8))), (.82, dict(low, rf=(.12, .06, .40), lf=(.12, 0, -.32), lt=(40, 10), rt=(-6, 8), hd=(-2, 0, 0))),
                 (.92, dict(hip=(0, -.10, .16), hr=(-4, 0, 0), sp=(4, 0, 0), hd=(-30, 0, 0), rf=(.14, 0, .50), rt=(0, 10))), (1.3, None))


def _stamp(s, length=1.3, hit=.78):
    """Lifts one leg high and stamps."""
    return timed(k.seq(s, (.25, dict(hip=(0, -.14, 0), sp=(18, 0, 0))), (.55, dict(hip=(.05, .0, -.05), hr=(-8, 0, 0), sp=(-16, 0, 0), hd=(8, 0, 0), rf=(.16, .46, .26), rt=(-10, 10), rh=(.80, .20, .05), lh=(.80, .20, .05))),
                       (.70, dict(hip=(0, -.22, .10), hr=(8, 0, 0), sp=(34, 0, 0), hd=(-16, 0, 0), rf=(.18, 0, .42), rt=(0, 14), rh=(.70, -.50, .20), lh=(.70, -.50, .20))),
                       (.86, dict(hip=(0, -.20, .10))), (1.2, None)), length, (.583, hit))


def dundubhi():
    """The buffalo demon: fights with his horns. stamp is an extra move, lands at .78 of 1.3 s."""
    J = dict(Hips=(0, .425), Spine=(0, .48), Chest=(0, .54), UpperChest=(0, .60), Neck=(0, .70), Head=(0, .745), Shoulder=(.075, .67), UpperArm=(.200, .660),
             LowerArm=(.280, .565), Hand=(.318, .520), UpperLeg=(.09, .33), LowerLeg=(.135, .18), Foot=(.140, .075), Toes=(.170, .020))
    mane = lambda P, c: (dark(c) < .13) & (P[:, 1] > .57) & (np.abs(P[:, 0]) < .12) & (np.abs(P[:, 2]) > .03)
    c, w = demon("dundubhi", 2.8, J, (.362, .510), reach=.13, cuff=.035, paw=True,
                 head=lambda P, c: (P[:, 1] > .765) | (P[:, 1] > .68) & (np.abs(P[:, 0]) < .09) & (P[:, 2] > .07) | mane(P, c) & (P[:, 1] > .60),
                 cloth=lambda P, c: (P[:, 1] > .22) & (P[:, 1] < .47),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .058) & (P[:, 2] > .09) & (P[:, 1] < .38) & (P[:, 1] > .13), hem=.15)
    return c, k.moves("fist", lie=.42, step=1.0, idle_time=2.4, attack_1=_gore, attack_3=_charge, stamp=_stamp), w


def mayavi():
    """Demon of the cave: crystal armour and a crystal war club."""
    J = dict(Hips=(0, .42), Spine=(0, .48), Chest=(0, .54), UpperChest=(0, .595), Neck=(0, .68), Head=(0, .72), Shoulder=(.06, .655), UpperArm=(.155, .638),
             LowerArm=(.245, .555), Hand=(.312, .527), UpperLeg=(.085, .33), LowerLeg=(.130, .18), Foot=(.140, .07), Toes=(.170, .020))
    hair = lambda P, c: (dark(c) < .09) & (P[:, 1] > .58) & (np.abs(P[:, 0]) < .125) & (np.abs(P[:, 2]) > .05)
    c, w = demon("mayavi", 2.7, J, (.368, .525), reach=.105, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .795) | (P[:, 1] > .69) & (np.abs(P[:, 0]) < .10) | hair(P, c),
                 cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .47) | (P[:, 1] > .13) & (P[:, 1] < .30) & (P[:, 2] < -.10),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .062) & (P[:, 2] > .09) & (P[:, 1] < .37) & (P[:, 1] > .13), hem=.15,
                 plates=lambda P, c: (np.abs(P[:, 0]) > .118) & (np.abs(P[:, 0]) < .275) & (P[:, 1] > .600) & (dark(c) > .20))
    hold(c, "club", "Right", 1.55, .16, wide=1.1, thick=.10, bevel=.09, step=.035, long=True)
    return c, k.moves("club", lie=.42, step=.95, idle_time=2.4, attack_1=lambda s: sweep(s, .9, .45, .59), attack_2=lambda s: smash(s, 1.2, .70)), w


def furry_tail(c, height, path, picture="fur.png", thick=1.0, tuft=True):
    """A monkey's tail over his own bones. path: points as fractions of height, starting at the hips."""
    path = np.array(path) * height
    r = [(0, .036), (.1, .030), (.70, .025)] + ([(.82, .038), (.90, .031), (.96, .016)] if tuft else [(.92, .020)]) + [(1, .001)]
    t = Tail(path, [(a, b * height * thick) for a, b in r], os.path.join(c.src, picture), (640, 448))
    names = c.rig.chain("Tail", "Hips", list(t.curve(np.linspace(0, 1, 7))), stiff=.20, damp=.80)
    c.attach(t, np.eye(3), np.zeros(3), np.ones(3), lambda rig: rig.along(names, t.t))


def back(c, y):
    """Where the back is at this height."""
    P = c.part.P
    return P[(np.abs(P[:, 1] - y) < .02) & (np.abs(P[:, 0]) < .03)][:, 2].min() + .02


def vali():
    """King of Kishkindha: copper red fur, gold crown, fights with bare fists."""
    H = 2.5
    J = dict(Hips=(0, .39), Spine=(0, .445), Chest=(0, .50), UpperChest=(0, .555), Neck=(0, .625), Head=(0, .665), Shoulder=(.055, .610), UpperArm=(.150, .597),
             LowerArm=(.255, .543), Hand=(.350, .517), UpperLeg=(.08, .32), LowerLeg=(.120, .18), Foot=(.130, .065), Toes=(.165, .020))
    c, w = demon("vali", H, J, (.385, .470), reach=.10, cuff=.03, paw=True, drop=lambda P, c: (P[:, 2] < -.112) & (P[:, 1] < .30) & (P[:, 1] > .11) & (c[:, 0] > .25) & (c[:, 1] < c[:, 0] * .35) & (c[:, 2] < c[:, 0] * .5),
                 head=lambda P, c: (P[:, 1] > .70) | (P[:, 1] > .665) & (np.abs(P[:, 0]) < .115) | (P[:, 1] > .615) & (np.abs(P[:, 0]) < .06) & (P[:, 2] > .06),
                 cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .43),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .055) & (P[:, 2] > .08) & (P[:, 1] < .35) & (P[:, 1] > .14), hem=.15,
                 plates=lambda P, c: (np.abs(P[:, 0]) > .108) & (np.abs(P[:, 0]) < .245) & (P[:, 1] > .565) & (c[:, 1] > c[:, 0] * .55))
    z = back(c, .37)
    furry_tail(c, H, [(0, .365, z), (.01, .32, z - .09), (.03, .34, z - .22), (.045, .45, z - .28), (.04, .57, z - .24), (.03, .67, z - .235), (.02, .735, z - .31), (.015, .715, z - .385)])
    return c, k.moves("fist", lie=.38, idle_time=2.2, attack_1=lambda s: swipe(s, .65, .33, .42), attack_2=lambda s: swipe(s, .65, .33, .42, "l"),
                      attack_3=lambda s: timed(k.leap_slam(s), 1.1, (.448, .60))), w
