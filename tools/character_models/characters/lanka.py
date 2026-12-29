"""Ravana's sons, generals and brother: bosses of levels 11 to 19. Original designs from the traditional descriptions."""
import copy
import os
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from kit import clips as k
from kit.field import rot
from kit.turned import Turned
from kit.weapons import arrow, bowstring
from ._rakshasa import HERE, demon, richer, hold, timed, sweep, swipe, smash, pound, spell, shoot
from ._roll import roll
from .level6_9 import _stamp, back, furry_tail

dark = lambda c: c @ [.3, .59, .11]
ax = lambda P: np.abs(P[:, 0])


def _flat_bow(moves, first=0):
    """Lying down, the bow lies flat instead of standing in the ground."""
    for n in ("knocked_down", "dead", "get_up"):
        loop, keys = moves[n]
        skip = keys[-1 if n == "get_up" else 0][1]
        moves[n] = loop, [(t, dict(d, lw=(.93, .30, .20)) if "lw" in d and d is not skip else d) for t, d in keys]
    return moves


def _archer(c, sword, bow, wide=1.2, feather="#7a3fd0", step=.034):
    """A sword in the right hand and a strung bow in the left."""
    c.rig.add("Sword", "RightHand", c.grip["Right"])
    c.props["sword"] = "Sword"
    hold(c, "sword", "Right", sword, .11, wide=1.15, thick=.016, bevel=.03, step=step, bone="Sword", long=True)
    b, mid = hold(c, "bow", "Left", bow, .5, wide=wide, thick=.018, bevel=.02, step=step, turn=rot(0, 180, 0))
    bowstring(c, b, bow, wide, mid)
    arrow(c, feather=feather)


def akshayakumara():
    """Ravana's youngest son: quick, proud, with a light straight sword. throw sends out his magic arrows at .52 of .9 s."""
    J = dict(Hips=(0, .405), Spine=(0, .45), Chest=(0, .495), UpperChest=(0, .535), Neck=(0, .61), Head=(0, .645), Shoulder=(.045, .575), UpperArm=(.118, .563),
             LowerArm=(.232, .553), Hand=(.325, .545), UpperLeg=(.06, .33), LowerLeg=(.105, .18), Foot=(.130, .065), Toes=(.160, .020))
    hair = lambda P, c: (dark(c) < .10) & (P[:, 1] > .44) & (P[:, 2] < -.04) & (ax(P) < .14)
    c, w = demon("akshayakumara", 2.0, J, (.372, .545), ahead=.045, reach=.075, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .64) | (P[:, 1] > .625) & (ax(P) < .06) | hair(P, c),
                 cloth=lambda P, c: (P[:, 1] > .25) & (P[:, 1] < .44),
                 sash=lambda P, c: (ax(P) < .052) & (P[:, 2] > .06) & (P[:, 1] < .37) & (P[:, 1] > .16), hem=.17,
                 plates=lambda P, c: (ax(P) > .095) & (ax(P) < .185) & (P[:, 1] > .545) & (c[:, 0] > c[:, 2] * 1.5))
    hold(c, "sword", "Right", 1.20, .13, wide=1.1, thick=.016, bevel=.03, step=.035, long=True)
    return c, k.moves("sword", lie=.34, attack_1=lambda s: timed(k.slash_right(s), .5, (.40, .25), (.56, .33)), attack_2=lambda s: timed(k.slash_back(s), .55, (.40, .28), (.56, .36)),
                      attack_3=lambda s: timed(k.thrust(s), .8, (.44, .40), (.60, .52)), throw=lambda s: spell(s, .9, .52)), w


def _buckle(b, src, at=(-.009, .427), size=.076, rim=.140, bulge=.022):
    """A round sun buckle laid over the front of the belt."""
    im = np.asarray(Image.open(os.path.join(src, "buckle.png")).convert("RGB"), float) / 255
    off = lambda p: (p[:, :2] - at) / size
    d = off(b.P)
    r = np.hypot(*d.T)
    on = (r < 1.0) & (b.P[:, 2] > .05)
    b.P[on, 2] = rim + bulge * (1 - r[on] ** 2)
    b.N[on] = np.c_[d[on] * .5, np.ones(on.sum())]
    b.N[on] /= np.linalg.norm(b.N[on], axis=1, keepdims=True)
    d = off(b.pos)
    t = (np.hypot(*d.T) < 1.02) & (b.pos[:, 2] > .05)
    h, w = im.shape[:2]
    x, y = np.clip((d[t] * [.49, -.49] + .5) * [w, h], 0, [w - 1, h - 1]).astype(int).T
    flat = b.img.reshape(-1, 3)
    c = flat[b.ids]
    old = (c.min(1) > .3) & (c[:, 0] - c[:, 2] > .08) & (c[:, 0] - c[:, 2] < .35) & (b.pos[:, 1] > .47) & (np.hypot(*d.T) < 1.6) & (b.pos[:, 2] > .05)
    flat[b.ids[old]] = c[old] * [.32, .36, .42]  # what is left of the bone colour behind it
    flat[b.ids[t]] = im[y, x]
    full = np.zeros(len(flat), bool)
    full[b.ids] = True
    _, ix = distance_transform_edt(~full.reshape(b.img.shape[:2]), return_indices=True)
    b.img = b.img[ix[0], ix[1]]


def dhumraksha():
    """Smoke eye: grey skin, iron and orange, a glowing mace. cast breathes out the smoke at .64 of 1.1 s."""
    J = dict(Hips=(0, .425), Spine=(0, .48), Chest=(0, .54), UpperChest=(0, .60), Neck=(0, .69), Head=(0, .73), Shoulder=(.07, .66), UpperArm=(.180, .645),
             LowerArm=(.272, .555), Hand=(.335, .538), UpperLeg=(.085, .33), LowerLeg=(.130, .17), Foot=(.140, .07), Toes=(.170, .020))
    beard = lambda P, c: (P[:, 1] > .565) & (ax(P) < .05) & (P[:, 2] > .10)
    c, w = demon("dhumraksha", 2.6, J, (.392, .538), reach=.11, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .775) | (P[:, 1] > .69) & (ax(P) < .115) & (P[:, 2] > .0) | (P[:, 1] > .72) & (ax(P) < .12) | beard(P, c),
                 cloth=lambda P, c: (P[:, 1] > .22) & (P[:, 1] < .48),
                 sash=lambda P, c: (ax(P) < .060) & (P[:, 2] > .09) & (P[:, 1] < .36) & (P[:, 1] > .13), hem=.15,
                 plates=lambda P, c: (ax(P) > .125) & (ax(P) < .285) & (P[:, 1] > .632 + .12 * np.maximum(.2 - ax(P), 0)))
    _buckle(c.part, c.src)
    hold(c, "mace", "Right", 1.45, .17, thick=.055, bevel=.05, long=True)
    return c, k.moves("club", lie=.42, step=.95, idle_time=2.3, attack_1=lambda s: sweep(s, .95, .47, .62), attack_2=lambda s: smash(s, 1.2, .66), cast=lambda s: spell(s, 1.1, .64)), w


def vajradamshtra():
    """Diamond tooth: golden skin, copper armour set with diamonds, a bronze club. cast throws a bolt at .64 of 1.1 s."""
    J = dict(Hips=(0, .405), Spine=(0, .46), Chest=(0, .51), UpperChest=(0, .565), Neck=(0, .64), Head=(0, .68), Shoulder=(.06, .635), UpperArm=(.155, .625),
             LowerArm=(.260, .543), Hand=(.332, .512), UpperLeg=(.08, .33), LowerLeg=(.120, .18), Foot=(.135, .065), Toes=(.170, .020))
    beard = lambda P, c: (c[:, 0] < .5) & (P[:, 1] > .58) & (ax(P) < .11) & (P[:, 2] > .07)
    c, w = demon("vajradamshtra", 2.5, J, (.365, .472), reach=.10, cuff=.03, paw=True,
                 head=lambda P, c: (P[:, 1] > .735) | (P[:, 1] > .645) & (ax(P) < .105) | beard(P, c),
                 cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .45),
                 sash=lambda P, c: (ax(P) < .056) & (P[:, 2] > .09) & (P[:, 1] < .36) & (P[:, 1] > .14), hem=.15,
                 plates=lambda P, c: (ax(P) > .118) & (ax(P) < .265) & (P[:, 1] > .600))
    hold(c, "club", "Right", 1.40, .16, thick=.05, bevel=.045, long=True)
    return c, k.moves("club", lie=.40, step=.95, idle_time=2.3, attack_1=lambda s: sweep(s, .9, .45, .59), attack_2=lambda s: spell(s, 1.1, .64)), w


def prahasta():
    """Old commander of Lanka's army: white beard, red armour, a long war pestle."""
    J = dict(Hips=(0, .425), Spine=(0, .48), Chest=(0, .535), UpperChest=(0, .59), Neck=(0, .67), Head=(0, .71), Shoulder=(.06, .65), UpperArm=(.165, .640),
             LowerArm=(.252, .563), Hand=(.332, .530), UpperLeg=(.08, .34), LowerLeg=(.125, .19), Foot=(.135, .07), Toes=(.160, .020))
    white = lambda P, c: (c.min(1) > .55) & (P[:, 1] > .59) & (ax(P) < .09) & (P[:, 2] > .04)
    c, w = demon("prahasta", 2.7, J, (.378, .530), reach=.10, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .745) | (P[:, 1] > .69) & (ax(P) < .11) | white(P, c),
                 cloth=lambda P, c: (P[:, 1] > .23) & (P[:, 1] < .46),
                 sash=lambda P, c: (ax(P) < .060) & (P[:, 2] > .08) & (P[:, 1] < .38) & (P[:, 1] > .15), hem=.16,
                 plates=lambda P, c: (ax(P) > .115) & (ax(P) < .278) & (P[:, 1] > .585))
    hold(c, "club", "Right", 1.75, .17, make=Turned, long=True)
    return c, k.moves("club", lie=.42, step=1.0, idle_time=2.4, attack_1=lambda s: sweep(s, .95, .47, .62), attack_2=lambda s: smash(s, 1.2, .66)), w


def _past_belly(clip):
    """A hand that crosses the body swings out in front of a big belly, not through it."""
    loop, keys = clip
    far = lambda v: (v[0] * .45, v[1] * .5, max(v[2], .90)) if v[0] < .12 and v[2] > 0 else v
    return loop, [(t, {**d, **{h: far(d[h]) for h in ("rh", "lh") if h in d}}) for t, d in keys]


def kumbhakarna():
    """The sleeping giant: bare hands big enough to pick up a horse. stamp is an extra move, lands at 1.0 of 1.6 s."""
    J = dict(Hips=(0, .355), Spine=(0, .42), Chest=(0, .49), UpperChest=(0, .565), Neck=(0, .665), Head=(0, .71), Shoulder=(.085, .655), UpperArm=(.235, .640),
             LowerArm=(.340, .500), Hand=(.380, .375), UpperLeg=(.10, .27), LowerLeg=(.150, .15), Foot=(.165, .065), Toes=(.200, .020))
    beard = lambda P, c: (dark(c) < .14) & (P[:, 1] > .565) & (ax(P) < .26) & ((P[:, 2] > .06) & (ax(P) < .16) | (P[:, 1] > .69) | (P[:, 2] < -.12))
    c, w = demon("kumbhakarna", 4.6, J, (.380, .285), reach=.125, cuff=.04, paw=True,
                 head=lambda P, c: (P[:, 1] > .765) | (P[:, 1] > .695) & (ax(P) < .165) & (P[:, 2] > -.02) | beard(P, c),
                 cloth=lambda P, c: (P[:, 1] > .18) & (P[:, 1] < .39) & (ax(P) < .29) | (P[:, 1] > .07) & (P[:, 1] < .25) & (P[:, 2] < -.12),
                 sash=lambda P, c: (ax(P) < .080) & (P[:, 2] > .10) & (P[:, 1] < .27) & (P[:, 1] > .08), hem=.10)
    return c, k.moves("fist", lie=.56, step=1.3, idle_time=3.0, attack_1=lambda s: _past_belly(swipe(s, 1.2, .60, .78)), attack_2=lambda s: pound(s, 1.6, 1.0), stamp=lambda s: _stamp(s, 1.6, 1.0)), w


def _dark_back(c, met, pos, n):
    """The ends of his long hair came out green where the sculpt thought they were skin."""
    c, met = richer(c, met, pos, n)
    k = ((pos[:, 2] < -.085) & (pos[:, 1] > .47) & (pos[:, 1] < .74) & (np.abs(pos[:, 0]) < .15) & (c[:, 1] > c[:, 0] * 1.15))[:, None]
    return np.where(k, (c @ [.3, .59, .11])[:, None] * [.28, .28, .32], c), met


def atikaya():
    """Ravana's huge son in golden armour, with a golden mace. cast throws fire at .64 of 1.1 s."""
    J = dict(Hips=(0, .43), Spine=(0, .485), Chest=(0, .54), UpperChest=(0, .595), Neck=(0, .68), Head=(0, .735), Shoulder=(.06, .655), UpperArm=(.158, .640),
             LowerArm=(.248, .563), Hand=(.335, .525), UpperLeg=(.075, .35), LowerLeg=(.115, .20), Foot=(.130, .07), Toes=(.155, .020))
    hair = lambda P, c: (dark(c) < .10) & (P[:, 1] > .48) & (ax(P) < .13) & ((P[:, 2] < -.04) | (P[:, 1] > .62))
    c, w = demon("atikaya", 3.1, J, (.383, .522), reach=.10, cuff=.03, look=_dark_back,
                 head=lambda P, c: (P[:, 1] > .745) | (P[:, 1] > .725) & (ax(P) < .06) | hair(P, c),
                 cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .47),
                 sash=lambda P, c: (ax(P) < .060) & (P[:, 2] > .07) & (P[:, 1] < .40) & (P[:, 1] > .16), hem=.17,
                 plates=lambda P, c: (ax(P) > .105) & (ax(P) < .255) & (P[:, 1] > .605) & (c[:, 0] > c[:, 1] * 1.05))
    hold(c, "mace", "Right", 1.75, .17, make=Turned, long=True)
    return c, k.moves("club", lie=.42, step=1.05, idle_time=2.5, attack_1=lambda s: sweep(s, 1.0, .50, .65), attack_2=lambda s: spell(s, 1.1, .64)), w


def indrajit():
    """Conqueror of Indra: silver hair, storm light under the skin, a bow and a dark sword."""
    J = dict(Hips=(0, .425), Spine=(0, .475), Chest=(0, .53), UpperChest=(0, .58), Neck=(0, .665), Head=(0, .70), Shoulder=(.055, .625), UpperArm=(.152, .612),
             LowerArm=(.250, .550), Hand=(.333, .537), UpperLeg=(.075, .34), LowerLeg=(.115, .19), Foot=(.135, .07), Toes=(.160, .020))
    hair = lambda P, c: (c.min(1) > .33) & (c.max(1) - c.min(1) < .14) & ((P[:, 2] < -.085) & (P[:, 1] > .42) | (P[:, 2] < -.145) | (ax(P) < .095) & (P[:, 1] > .575) & (P[:, 1] < .73) & (P[:, 2] > -.02) & (ax(P) > .035))
    c, w = demon("indrajit", 2.2, J, (.372, .537), reach=.09, cuff=.03, ahead=.065,
                 head=lambda P, c: (P[:, 1] > .735) | (P[:, 1] > .695) & (ax(P) < .09) | hair(P, c),
                 cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .47),
                 sash=lambda P, c: (ax(P) < .058) & (P[:, 2] > .08) & (P[:, 1] < .39) & (P[:, 1] > .19), hem=.20,
                 plates=lambda P, c: (ax(P) > .098) & (ax(P) < .245) & (P[:, 1] > .600))
    _archer(c, 1.45, 1.55)
    return c, _flat_bow(k.moves("sword", lie=.40, idle_time=2.2, attack_1=lambda s: shoot(s, .8, .46), attack_2=lambda s: timed(k.thrust(s), .7, (.44, .35), (.60, .45)),
                                attack_3=lambda s: spell(s, 1.1, .64))), w


def makaradhwaja():
    """Hanuman's sea-born son: silver and teal fur, a shell mace. He yields and becomes a friend."""
    H = 2.1
    J = dict(Hips=(0, .385), Spine=(0, .435), Chest=(0, .49), UpperChest=(0, .54), Neck=(0, .61), Head=(0, .65), Shoulder=(.05, .595), UpperArm=(.145, .585),
             LowerArm=(.265, .553), Hand=(.372, .540), UpperLeg=(.075, .31), LowerLeg=(.115, .18), Foot=(.135, .065), Toes=(.170, .020))
    c, w = demon("makaradhwaja", H, J, (.425, .522), reach=.09, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .685) | (P[:, 1] > .635) & (ax(P) < .10) | (P[:, 1] > .605) & (ax(P) < .06) & (P[:, 2] > .05),
                 cloth=lambda P, c: (P[:, 1] > .23) & (P[:, 1] < .43),
                 sash=lambda P, c: (ax(P) < .056) & (P[:, 2] > .08) & (P[:, 1] < .34) & (P[:, 1] > .13), hem=.14,
                 plates=lambda P, c: (ax(P) > .108) & (ax(P) < .225) & (P[:, 1] > .572) & (dark(c) > .3))
    hold(c, "mace", "Right", 1.25, .17, make=Turned, long=True)
    z = back(c, .36)
    furry_tail(c, H, [(0, .355, z), (.01, .31, z - .09), (.03, .33, z - .22), (.045, .44, z - .28), (.04, .56, z - .24), (.03, .66, z - .235), (.02, .725, z - .31), (.015, .705, z - .385)])
    return c, k.moves("club", end="yield", lie=.36, attack_1=lambda s: sweep(s, .7, .33, .43), attack_2=lambda s: timed(k.mace_upswing(s), .65, (.40, .32), (.53, .41)),
                      attack_3=lambda s: timed(k.leap_slam(s), 1.1, (.448, .55))), w


def ahiravana():
    """Sorcerer king of the underworld: cobra crown, a living snake round his neck and a snake sword."""
    J = dict(Hips=(0, .435), Spine=(0, .49), Chest=(0, .545), UpperChest=(0, .60), Neck=(0, .69), Head=(0, .74), Shoulder=(.06, .665), UpperArm=(.158, .655),
             LowerArm=(.254, .560), Hand=(.325, .532), UpperLeg=(.075, .35), LowerLeg=(.125, .19), Foot=(.130, .07), Toes=(.165, .020))
    beard = lambda P, c: (dark(c) < .10) & (P[:, 1] > .60) & (ax(P) < .055) & (P[:, 2] > .07)
    c, w = demon("ahiravana", 2.7, J, (.376, .532), reach=.095, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .79) | (P[:, 1] > .75) & (ax(P) < .055) & (P[:, 2] > .03) | beard(P, c),
                 cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .50),
                 sash=lambda P, c: (ax(P) < .056) & (P[:, 2] > .08) & (P[:, 1] < .41) & (P[:, 1] > .18), hem=.20,
                 plates=lambda P, c: (ax(P) > .125) & (ax(P) < .225) & (P[:, 1] > .672) & (dark(c) < .25))
    hold(c, "sword", "Right", 1.75, .11, wide=1.15, thick=.016, bevel=.03, step=.035, long=True)
    return c, k.moves("sword", lie=.40, step=.95, idle_time=2.4, attack_1=lambda s: sweep(s, .95, .47, .62), attack_2=lambda s: spell(s, 1.1, .64)), w


def mahodara():
    """Big belly: cheerful and heavy, fights with his fists and rolls over whoever stands in the way."""
    J = dict(Hips=(0, .375), Spine=(0, .44), Chest=(0, .51), UpperChest=(0, .58), Neck=(0, .68), Head=(0, .715), Shoulder=(.08, .665), UpperArm=(.215, .646),
             LowerArm=(.325, .530), Hand=(.390, .474), UpperLeg=(.09, .29), LowerLeg=(.145, .16), Foot=(.150, .065), Toes=(.185, .020))
    c, w = demon("mahodara", 2.6, J, (.413, .408), reach=.115, cuff=.035, paw=True,
                 head=lambda P, c: (P[:, 1] > .735) | (P[:, 1] > .69) & (ax(P) < .095) & (P[:, 2] > .02),
                 cloth=lambda P, c: (P[:, 1] > .18) & (P[:, 1] < .44) & (ax(P) < .29),
                 sash=lambda P, c: (ax(P) < .080) & (P[:, 2] > .10) & (P[:, 1] < .27) & (P[:, 1] > .10), hem=.12)
    return c, k.moves("fist", lie=.48, idle_time=2.3, attack_1=lambda s: _past_belly(swipe(s, .7, .35, .45)), attack_2=lambda s: _past_belly(swipe(s, .7, .35, .45, "l")), attack_3=roll), w


class _Head:
    """One of Ravana's extra heads, height 1 from throat to crown."""

    def __init__(self, folder, size=(640, 448), cut=.265):
        from kit.sculpt import Sculpt
        from kit.finish import painter
        from ._rakshasa import richer
        b = Sculpt(folder, "body", size, richer, flat=.12, finish=painter(folder))
        F = b.F[b.P[b.F][:, :, 1].min(1) > cut]
        n = np.cross(b.P[F[:, 1]] - b.P[F[:, 0]], b.P[F[:, 2]] - b.P[F[:, 0]])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        F = F[~((n[:, 1] < -.55) & (b.P[F][:, :, 1].mean(1) < .42) & (b.P[F][:, :, 2].mean(1) < .10))]  # under the jaw, never seen
        used, F = np.unique(F, return_inverse=True)
        self.P, self.N, self.UV, self.F = b.P[used] - [0, cut, 0], b.N[used], b.UV[used], F.reshape(-1, 3)
        self.size, self.img = size, b.img


def ravana():
    """King of Lanka: ten heads in a row, a great sword and a bow. throw shoots the bow, cast throws fire, pound shakes the ground."""
    H = 3.4
    J = dict(Hips=(0, .425), Spine=(0, .48), Chest=(0, .535), UpperChest=(0, .59), Neck=(0, .675), Head=(0, .715), Shoulder=(.065, .650), UpperArm=(.180, .632),
             LowerArm=(.250, .550), Hand=(.315, .528), UpperLeg=(.08, .34), LowerLeg=(.130, .18), Foot=(.145, .07), Toes=(.175, .020))
    c, w = demon("ravana", H, J, (.370, .528), reach=.105, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .765) & (ax(P) < .15) | (P[:, 1] > .705) & (ax(P) < .10) | (dark(c) < .10) & (P[:, 1] > .64) & (ax(P) < .13),
                 cloth=lambda P, c: (P[:, 1] > .23) & (P[:, 1] < .47),
                 sash=lambda P, c: (ax(P) < .066) & (P[:, 2] > .09) & (P[:, 1] < .37) & (P[:, 1] > .12), hem=.14,
                 plates=lambda P, c: (ax(P) > .130) & (ax(P) < .255) & (P[:, 1] > .645) & (c[:, 0] > c[:, 2] * 1.4))
    h = _Head(os.path.join(HERE, "sources", "_ravhead"))
    # five on his left, four on his right, smaller and further back towards the ends
    mid, half = (h.P.max(0) + h.P.min(0)) / 2, (h.P.max(0) - h.P.min(0)) / 2
    for side, n in ((1, 5), (-1, 4)):
        inner = None
        for i in range(n):
            s = .285 * .92 ** (i + 1)
            x = .115 + .098 * i - .006 * i * i
            R, at = rot(0, side * (10 + 9 * i), -side * (3 + 3 * i)), np.array([side * x, .728 - .010 * i, -.012 - .016 * i])
            part = copy.copy(h)
            if inner:  # leave out what is buried in the next head
                R0, at0, s0 = inner
                q = ((h.P * s) @ R.T + at - at0) @ R0 / s0
                part.F = h.F[~((((q - mid) / (half * .80)) ** 2).sum(1) < 1)[h.F].all(1)]
            c.attach(part, R, at * H, [s * H] * 3, "Head")
            inner = R, at, s
    _archer(c, 1.75, 1.95, feather="#c0202a", step=.055)
    return c, _flat_bow(k.moves("sword", lie=.42, step=1.1, idle_time=2.6, attack_1=lambda s: sweep(s, .9, .45, .59), attack_2=lambda s: smash(s, 1.3, .65),
                                throw=lambda s: shoot(s, 1.0, .58), cast=lambda s: spell(s, 1.1, .64), pound=lambda s: pound(s, 1.4, .84))), w
