"""Characters of the second round: the two giantesses of the sea crossing and three people of the story scenes. Original designs from the traditional descriptions."""
import os
import numpy as np
from kit import clips as k
from kit import scenes, serpent
from kit.sculpt import Sculpt, smoothstep
from kit.sculptfig import BODY
from ._rakshasa import HERE, demon, richer, swipe
from .level6_9 import furry_tail, back

dark = lambda c: c @ [.3, .59, .11]
sat = lambda c: c.max(1) - c.min(1)
ax = lambda P: np.abs(P[:, 0])


def painted(mask):
    """Remembers what the mask picked in the painted pose, before the arms were straightened."""
    def go(P, c):
        go.found = np.asarray(mask(P, c), float)
        return mask(P, c)
    return go


def loose(c, w, mask, share):
    """Hair and shawls that were kept out of the arms as "head" are given to other bones. share: points -> {bone: weight}"""
    P, m = c.part.P.copy(), mask.found[:, None]

    def go(P0, fig):
        W = np.asarray(w(P0, fig)).copy()
        S = np.zeros_like(W)
        for b, v in share(P).items():
            S[:, fig.rig.index[b]] += v
        return W * (1 - m) + S * m
    return go


# --- the sea crossing ------------------------------------------------------
def afloat(c, water):
    """The origin moves from the soles to the water line. water: its height on the body, 0..1"""
    d = np.array([0, water, 0])
    c.part.P = c.part.P - d
    c.rig.pos = [np.array(p) - d * c.H for p in c.rig.pos]
    c.grip = {s: g - d * c.H for s, g in c.grip.items()}
    for s in c.rig.springs:
        s["tip"] = s["tip"] - d * c.H


STILL = dict(lf=(.05, 0, .02), rf=(.05, 0, -.02), lt=(0, 8), rt=(0, 8))
SEA = dict(k.STANCE["fist"], **STILL, hip=(0, 0, 0), hr=(0, -10, 0), sp=(12, 4, 0), hd=(-8, 8, 0), rh=(.62, -.34, .52), lh=(.60, -.24, .60))


def sea_moves(s, deep, **attacks):
    """Nobody walks or falls here: she glides through the water, goes under when beaten and comes up again. deep: how far down she is out of sight."""
    m = dict(idle=(True, [(0, s), (1.3, {**s, "rp": (0, -.05, 0), "sp": (s["sp"][0] + 4, s["sp"][1], 0), "rh": (.66, -.40, .48), "lh": (.64, -.30, .56)}), (2.6, s)]))
    lean = {**s, "sp": (26, 0, 0), "hd": (-22, 0, 0)}
    a = {**lean, "hr": (6, -16, 0), "rh": (.50, -.20, .74), "lh": (.80, -.55, -.10), "rp": (0, -.03, 0)}
    b = {**lean, "hr": (6, 16, 0), "lh": (.50, -.20, .74), "rh": (.80, -.55, -.10), "rp": (0, -.03, 0)}
    m["walk"] = True, [(0, a), (.35, {**lean, "rp": (0, .03, 0)}), (.7, b), (1.05, {**lean, "rp": (0, .03, 0)}), (1.4, a)]
    m["hurt"] = k.seq(s, (.08, dict(rp=(0, -.06, -.12), hr=(-8, -16, 0), sp=(-18, -12, 5), hd=(-18, 8, 8), rh=(.74, .05, .20), lh=(.70, .12, .26))), (.20, dict(rp=(0, -.08, -.08), sp=(18, -6, 0), hd=(14, 6, -4))), (.50, None))
    under = dict(rp=(0, -.80, -.18), hr=(-10, 0, 0), sp=(-18, 0, 0), hd=(-18, 8, 0), rh=(.80, .10, .10), lh=(.78, .16, .10))
    m["knocked_down"] = k.seq(s, (.12, dict(rp=(0, -.05, -.14), hr=(-14, 0, 0), sp=(-28, 0, 0), hd=(-16, 6, 0), rh=(.74, .44, .20), lh=(.72, .50, .22))), (.55, under), (.80, dict(under, rp=(0, -.74, -.18))), (1.0, dict(under, rp=(0, -.76, -.18))))
    m["get_up"] = False, [(0, {**s, **under, "rp": (0, -.76, -.18)}), (.45, {**s, "rp": (0, -.30, -.06), "hr": (6, 0, 0), "sp": (30, 0, 0), "hd": (10, 0, 0), "rh": (.6, -.55, .4), "lh": (.6, -.55, .4)}), (.75, {**s, "rp": (0, .06, 0), "hr": (0, -10, 0), "sp": (2, 2, 0), "hd": (-14, 6, 0)}), (1.0, s)]
    m["dead"] = k.seq(s, (.18, dict(rp=(0, -.04, -.12), hr=(-10, -10, 0), sp=(-24, -8, 6), hd=(-24, 8, 10), rh=(.70, .30, .30), lh=(.66, .36, .30))), (.65, dict(rp=(0, -.30, -.12), hr=(0, 0, 0), sp=(10, 0, 4), hd=(24, 0, 6), rh=(.70, .20, .30), lh=(.70, .30, .30))),
                      (1.5, dict(rp=(0, -deep, -.14), hr=(-6, 0, 0), sp=(-6, 0, 0), hd=(-16, 0, 8), rh=(.42, .78, .16), lh=(.46, .74, .16))), (1.8, dict(rp=(0, -deep - .15, -.14))))
    m.update({n: f(s) for n, f in attacks.items()})
    return m


def _claw(s):
    """A wide rake with the right claw, from high behind the shoulder across the front (.50 to .68 s of 1.1)."""
    return k.seq(s, (.34, dict(rp=(0, .03, -.08), hr=(-4, -34, 0), sp=(-6, -26, 0), hd=(0, 52, 0), rh=(.74, .62, -.02), rw=(.1, .9, -.3), lh=(.42, -.30, .50))),
                 (.50, dict(rp=(0, -.03, .20), hr=(12, 6, 0), sp=(28, 14, 0), hd=(-24, -14, 0), rh=(.24, .06, .97), rw=(-.3, .3, .9), lh=(.66, -.40, -.10))),
                 (.68, dict(rp=(0, -.05, .20), hr=(12, 18, 0), sp=(32, 34, 0), hd=(-24, -40, 0), rh=(-.42, -.34, .76), rw=(-.9, .1, .4))), (.78, dict(rh=(-.46, -.38, .70))), (1.1, None))


def _shadow_grab(s):
    """Reaches far down and out over the water (.70 s), closes both hands on the shadow and drags it in (1.25 s)."""
    low = dict(rp=(0, -.10, .22), hr=(16, 0, 0), sp=(44, 0, 0), hd=(-44, 0, 0))
    return k.seq(s, (.35, dict(rp=(0, .06, -.10), hr=(-6, 0, 0), sp=(-14, 0, 0), hd=(2, 0, 0), rh=(.66, .52, .10), lh=(.66, .52, .10), rw=(.1, 1, .2), lw=(.1, 1, .2))),
                 (.70, dict(low, rh=(.16, .02, .96), lh=(.16, .02, .96), rw=(0, -.2, 1), lw=(0, -.2, 1))), (.85, dict(low, rh=(.04, -.02, .95), lh=(.04, -.02, .95))),
                 (1.25, dict(rp=(0, -.02, -.08), hr=(-6, 0, 0), sp=(6, 0, 0), hd=(8, 0, 0), rh=(.10, -.36, .44), lh=(.10, -.36, .44), rw=(-.5, .7, .4), lw=(-.5, .7, .4))), (1.40, dict(rp=(0, -.03, -.06), sp=(9, 0, 0))), (1.7, None))


def simhika():
    """The shadow catcher, a giantess of the deep. attack_1: claw, .50 to .68 of 1.1 s. attack_2: takes hold of the shadow at .75 s, drags it in until 1.25 s of 1.7."""
    J = dict(Hips=(0, .42), Spine=(0, .47), Chest=(0, .53), UpperChest=(0, .60), Neck=(0, .725), Head=(0, .775), Shoulder=(.06, .680), UpperArm=(.150, .660),
             LowerArm=(.250, .570), Hand=(.345, .545), UpperLeg=(.08, .34), LowerLeg=(.125, .18), Foot=(.130, .065), Toes=(.160, .020))
    hair = lambda P, c: (c[:, 1] > c[:, 0] * 1.25) & (c[:, 1] > c[:, 2] * .88) & (P[:, 1] > .60)
    iron = lambda P, c: (ax(P) > .112) & (ax(P) < .265) & (P[:, 1] > .604) & (P[:, 1] < .765) & (P[:, 2] > -.045) & ~hair(P, c)
    c, w = demon("simhika", 4.9, J, (.385, .543), reach=.15, cuff=.03, ahead=.05,
                 head=lambda P, c: (P[:, 1] > .80) | (P[:, 1] > .755) & (ax(P) < .10) & (P[:, 2] > .05) | hair(P, c), plates=iron)
    afloat(c, .37)
    return c, sea_moves(SEA, 1.55, attack_1=_claw, attack_2=_shadow_grab), w


def _bite(s):
    """Draws the head back and lunges out over the water with it (.55 s)."""
    return k.seq(s, (.35, dict(rp=(0, .04, -.16), hr=(-8, 0, 0), sp=(-18, 0, 0), hd=(-10, 0, 0), rh=(.84, .10, .10), lh=(.84, .10, .10))),
                 (.55, dict(rp=(0, -.04, .30), hr=(18, 0, 0), sp=(44, 0, 0), hd=(-36, 0, 0), rh=(.74, -.30, -.40), lh=(.74, -.30, -.40))),
                 (.66, dict(rp=(0, -.08, .32), sp=(50, 0, 0), hd=(-16, 0, 0))), (1.1, None))


def _roar(s):
    """Swells up and roars at the sky, arms spread; the roar lasts from .55 to 1.15 s."""
    big = dict(rp=(0, .14, .02), hr=(-4, 0, 0), sp=(-16, 0, 0), hd=(-22, 0, 0), rh=(.90, .30, .16), lh=(.90, .30, .16), rw=(.4, .9, .2), lw=(.4, .9, .2))
    return k.seq(s, (.32, dict(rp=(0, -.14, 0), hr=(4, 0, 0), sp=(32, 0, 0), hd=(12, 0, 0), rh=(.16, -.36, .54), lh=(.16, -.36, .54))), (.55, big), (.75, dict(big, hd=(-26, 4, 0), sp=(-18, 2, 0))), (.95, dict(big, hd=(-24, -4, 0), sp=(-18, -2, 0))), (1.15, big), (1.6, None))


def _bless(s):
    """Bows over joined hands. Ends still."""
    p = dict(rp=(0, -.04, 0), hr=(0, 0, 0), sp=(8, 0, 0), hd=(14, 0, 0), rh=(-.26, -.20, .62), lh=(-.26, -.20, .62), rw=(-.3, .95, .15), lw=(-.3, .95, .15), re=(.9, -.6, 0), le=(.9, -.6, 0))
    return k.seq(s, (.5, dict(sp=(16, 0, 0), hd=(12, 0, 0), rh=(.30, -.44, .56), lh=(.30, -.44, .56))), (1.1, p), (1.6, dict(p, hd=(20, 0, 0))), (2.0, dict(p, hd=(18, 0, 0))))


def surasa():
    """Mother of the serpents, who tests Hanuman. attack_1 bites at .55 of 1.1 s, attack_2 roars from .55 to 1.15 s of 1.6. Yields with a blessing (2 s)."""
    J = dict(Hips=(0, .42), Spine=(0, .47), Chest=(0, .525), UpperChest=(0, .59), Neck=(0, .70), Head=(0, .74), Shoulder=(.055, .645), UpperArm=(.130, .625),
             LowerArm=(.230, .570), Hand=(.345, .540), UpperLeg=(.075, .34), LowerLeg=(.110, .18), Foot=(.120, .065), Toes=(.170, .020))
    hair = lambda P, c: (c[:, 0] < .12) & (c[:, 1] > c[:, 0] * 1.8) & (np.abs(c[:, 1] - c[:, 2]) < .10) & (P[:, 1] > .42) & ((P[:, 2] < -.045) | (P[:, 1] > .60) & (ax(P) > .07))
    c, w = demon("surasa", 5.0, J, (.390, .540), reach=.085, cuff=.03, ahead=.12,
                 head=lambda P, c: (P[:, 1] > .745) | (P[:, 1] > .715) & (ax(P) < .06) & (P[:, 2] > .04) | hair(P, c))
    afloat(c, .36)
    m = sea_moves(SEA, 1.6, attack_1=_bite, attack_2=_roar)
    m["yield"] = _bless(SEA)
    return c, m, w


# --- the story scenes ------------------------------------------------------
def surpanakha():
    """Ravana's sister. She only threatens (attack_1, claws out at .42 to .56 of .9 s)."""
    J = dict(Hips=(0, .385), Spine=(0, .435), Chest=(0, .485), UpperChest=(0, .535), Neck=(0, .610), Head=(0, .650), Shoulder=(.045, .590), UpperArm=(.115, .570),
             LowerArm=(.210, .495), Hand=(.300, .530), UpperLeg=(.075, .32), LowerLeg=(.115, .18), Foot=(.135, .065), Toes=(.170, .020))
    red = lambda c: (c[:, 0] > .3) & (c[:, 1] < c[:, 0] * .62) & (c[:, 2] < c[:, 0] * .35)
    hang = painted(lambda P, c: (P[:, 2] < -.045) & (P[:, 1] > .12) & (P[:, 1] < .60) & ((P[:, 2] < -.075) | (ax(P) > .15)) | (P[:, 1] < .42) & (P[:, 0] > .165) & (P[:, 1] > .15) & (P[:, 2] < .0))
    side = lambda P, c: (ax(P) > .135) & (P[:, 1] > .56) & (ax(P) < .22) & red(c) & (P[:, 2] < .03)
    c, w = demon("surpanakha", 2.05, J, (.345, .562), reach=.08, cuff=.025,
                 head=lambda P, c: (P[:, 1] > .675) | (P[:, 1] > .635) & (ax(P) < .06) & (P[:, 2] > .02) | hang(P, c) | side(P, c),
                 cloth=lambda P, c: (P[:, 1] > .22) & (P[:, 1] < .42),
                 sash=lambda P, c: (ax(P) < .055) & (P[:, 2] > .09) & (P[:, 1] < .37) & (P[:, 1] > .09), hem=.11)

    def share(P):
        a = smoothstep(.52, .66, P[:, 1])
        b = smoothstep(.34, .46, P[:, 1]) * (1 - a)
        return {"Head": a, "UpperChest": b, "Hips": 1 - a - b}
    s = dict(k.STANCE["cast"], hip=(0, -.03, 0), hr=(0, -14, 0), sp=(4, 6, 4), hd=(-2, 12, -4), rh=(.46, -.40, .40), lh=(.40, -.62, .16), lw=(.2, .3, 1), lf=(.09, 0, .16), rf=(.09, 0, -.14), rt=(0, 25))
    return c, k.moves(s, lie=.34, idle_time=2.4, step=.95, attack_1=lambda s: swipe(s, .9, .42, .56), peace=lambda s: scenes.peace(s, -.09)), loose(c, w, hang, share)


def sugriva():
    """King of the vanaras and Rama's friend: cream fur and a jasmine garland, so that nobody takes him for his brother Vali."""
    H = 2.25
    J = dict(Hips=(0, .37), Spine=(0, .42), Chest=(0, .47), UpperChest=(0, .525), Neck=(0, .605), Head=(0, .645), Shoulder=(.055, .575), UpperArm=(.140, .555),
             LowerArm=(.245, .505), Hand=(.335, .530), UpperLeg=(.085, .30), LowerLeg=(.130, .17), Foot=(.120, .065), Toes=(.170, .020))
    c, w = demon("sugriva", H, J, (.385, .535), reach=.09, cuff=.03, drop=lambda P, c: (P[:, 2] < -.140) & (P[:, 1] < .37) & (P[:, 1] > .235) & (ax(P) < .06),
                 head=lambda P, c: (P[:, 1] > .67) | (P[:, 1] > .605) & (ax(P) < .09) & (P[:, 2] > .035) | (P[:, 1] > .655) & (ax(P) < .11),
                 cloth=lambda P, c: (P[:, 1] > .21) & (P[:, 1] < .41),
                 sash=lambda P, c: (ax(P) < .055) & (P[:, 2] > .055) & (P[:, 1] < .33) & (P[:, 1] > .13), hem=.15)
    z = back(c, .34)
    furry_tail(c, H, [(0, .335, z), (.01, .29, z - .09), (.03, .31, z - .22), (.045, .42, z - .28), (.04, .54, z - .24), (.03, .64, z - .235), (.02, .705, z - .31), (.015, .685, z - .385)])
    return c, k.moves("fist", lie=.38, idle_time=2.3, attack_1=lambda s: swipe(s, .7, .34, .45), peace=lambda s: scenes.peace(s, -.10)), w


def vibhishana():
    """Ravana's good brother, who comes to Rama for shelter: white and green, no weapon."""
    J = dict(Hips=(0, .39), Spine=(0, .445), Chest=(0, .495), UpperChest=(0, .545), Neck=(0, .625), Head=(0, .665), Shoulder=(.055, .595), UpperArm=(.160, .575),
             LowerArm=(.255, .560), Hand=(.350, .548), UpperLeg=(.08, .32), LowerLeg=(.125, .18), Foot=(.140, .065), Toes=(.180, .020))
    white = lambda P, c: (c.min(1) > .33) & (sat(c) < .25)
    shawl = painted(lambda P, c: (ax(P) > .085) & (ax(P) < .225) & (P[:, 1] < .66) & (P[:, 1] > .40) & white(P, c) | (ax(P) > .195) & (P[:, 1] < .47) & (P[:, 1] > .11))
    beard = lambda P, c: (dark(c) < .10) & (P[:, 1] > .575) & (ax(P) < .19)
    c, w = demon("vibhishana", 2.35, J, (.405, .548), reach=.075, cuff=.025,
                 drop=lambda P, c: (P[:, 2] < -.095) & (P[:, 1] > .42) & ((P[:, 1] < .578) | (P[:, 1] < .605) & (dark(c) > .10)),
                 head=lambda P, c: (P[:, 1] > .69) | (P[:, 1] > .645) & (ax(P) < .10) | beard(P, c) | shawl(P, c),
                 cloth=lambda P, c: (P[:, 1] > .22) & (P[:, 1] < .42),
                 sash=lambda P, c: (ax(P) < .055) & (P[:, 2] > .10) & (P[:, 1] < .36) & (P[:, 1] > .13), hem=.15)

    def share(P):
        a = smoothstep(.36, .52, P[:, 1])
        return {"UpperChest": a, "Hips": 1 - a}
    s = dict(k.STANCE["cast"], hip=(0, -.02, 0), hr=(0, -10, 0), sp=(3, 2, 0), hd=(0, 8, 0), rh=(.42, -.72, .24), rw=(.1, -.2, 1), lh=(.42, -.72, .24), lw=(.1, -.2, 1), lf=(.09, 0, .12), rf=(.09, 0, -.10), rt=(0, 25))
    return c, k.moves(s, lie=.38, idle_time=2.6, step=1.0, peace=lambda s: scenes.peace(s, .07, rh=(-.26, -.24, .80), lh=(-.26, -.24, .80))), loose(c, w, shawl, share)


# --- the small enemy of the sea crossing -------------------------------------
def _seq(s, *keys):
    return False, [(0, s)] + [(t, s if d is None else d) for t, d in keys]


def sea_serpent():
    """Neck and head out of the water, about 1.8 m. attack_1 bites at .45 of .9 s, attack_2 spits water at .62 of 1.2 s, dead dives away."""
    src = os.path.join(HERE, "sources", "sea_serpent")
    b = Sculpt(src, "body", BODY[2:], richer, flat=.12)  # painted from the side, so the front picture is not laid over it
    c = serpent.Serpent(b, 2.35, [(.12, .24), (.25, .29), (.38, .235), (.50, .11), (.65, .005), (.80, .04), (.855, .16), (.82, .38)], .235)
    s = dict(at=(0, 0, 0), turn=(0, 0, 0), bend=(0,) * 7, sway=(0,) * 7, roll=(0,))
    m = dict(idle=(True, [(0, s), (.55, {**s, "bend": (0, 3, 3, 1, -2, -3, -3), "sway": (0, 3, 3, 2, -3, -4, -2)}), (1.1, {**s, "at": (0, -.02, 0), "bend": (0, 1, 2, 3, 0, -3, -3)}), (1.65, {**s, "bend": (0, -1, 0, 2, 0, 0, -2), "sway": (0, -3, -3, -2, 3, 4, 2)}), (2.2, s)]))
    swim = {**s, "bend": (4, 6, 4, 4, 0, -8, -10)}
    m["walk"] = True, [(0, {**swim, "sway": (0, 8, 6, 0, -8, -6, 0)}), (.3, {**swim, "at": (0, .03, 0), "sway": (0,) * 7}), (.6, {**swim, "sway": (0, -8, -6, 0, 8, 6, 0)}), (.9, {**swim, "at": (0, .03, 0), "sway": (0,) * 7}), (1.2, {**swim, "sway": (0, 8, 6, 0, -8, -6, 0)})]
    m["attack_1"] = _seq(s, (.28, dict(at=(0, .02, -.05), bend=(-6, -12, -10, -4, 4, 14, 12))), (.45, dict(at=(0, .0, .10), bend=(8, 20, 18, 14, 2, -26, -24))), (.55, dict(bend=(8, 22, 20, 16, 4, -24, -12))), (.9, None))
    m["attack_2"] = _seq(s, (.40, dict(at=(0, .03, -.04), bend=(-4, -10, -8, -6, -8, -10, -14))), (.62, dict(at=(0, 0, .05), bend=(4, 12, 10, 6, 2, -12, -10))), (.80, dict(bend=(4, 13, 11, 7, 2, -13, -11))), (1.2, None))
    m["hurt"] = _seq(s, (.08, dict(at=(0, -.02, -.05), bend=(-8, -14, -10, -6, -4, -8, -14), sway=(0, 4, 6, 6, 4, 4, 6), roll=(10,))), (.20, dict(bend=(2, 8, 8, 6, 4, 6, 10), sway=(0, -2, -3, -3, -2, 0, 0), roll=(-6,))), (.42, None))
    under = dict(at=(0, -.62, -.05), bend=(-6, -8, -6, 0, 4, 6, -20), sway=(0, 4, 4, 4, 4, 0, 0), roll=(12,))
    m["knocked_down"] = _seq(s, (.12, dict(at=(0, 0, -.06), bend=(-10, -18, -14, -8, -6, -8, -10))), (.48, under), (.65, dict(under, at=(0, -.58, -.05))), (.8, dict(under, at=(0, -.60, -.05))))
    m["get_up"] = False, [(0, {**s, **under, "at": (0, -.60, -.05)}), (.40, {**s, "at": (0, -.20, 0), "bend": (2, 6, 6, 6, 4, 2, 4)}), (.65, {**s, "at": (0, .04, 0), "bend": (0, -4, -4, -2, 0, -2, -8)}), (.9, s)]
    m["dead"] = _seq(s, (.15, dict(at=(0, .0, -.05), bend=(-8, -14, -12, -8, -6, -10, -14), roll=(10,))), (.50, dict(at=(0, .04, .0), bend=(4, 14, 16, 18, 18, 14, 10), roll=(0,))), (.95, dict(at=(0, -.40, .10), bend=(12, 26, 26, 24, 20, 14, 8))), (1.4, dict(at=(0, -1.15, .12))))
    return c, m, serpent.weights
