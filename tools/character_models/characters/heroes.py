"""Playable heroes. Original designs based on the traditional descriptions."""
import os
import numpy as np
from kit import clips, scenes
from kit.field import rot
from kit.mesh import tube, place, lathe
from kit.sculpt import Sculpt, smoothstep
from kit.sculptfig import SculptFigure, BODY, limb
from kit.cutout import Cutout
from kit.turned import Turned, Tail
from kit.finish import painter
from kit.surrender import drops
from kit.weapons import arrow
from kit.worn import wear
from ._rakshasa import demon, hold, retime, richer
from .rama_look import SRC, recolor

# joints as fractions of total height
JOINTS = dict(Hips=(0, .34, .03), Spine=(0, .385, .03), Chest=(0, .44, .03), UpperChest=(0, .50, .025), Neck=(0, .585, .015), Head=(0, .625, .015),
              Shoulder=(.045, .555, .02), UpperArm=(.125, .550, .03), LowerArm=(.237, .545, .03), Hand=(.355, .545, .035),
              UpperLeg=(.065, .30, .025), LowerLeg=(.107, .178, .025), Foot=(.137, .062, .0), Toes=(.145, .025, .075))


def _weights(P, c):
    """Which bones move which part of Rama's body."""
    r = c.rig
    W = np.zeros((len(P), len(r.names)))
    s, y, z = P[:, 0], P[:, 1], P[:, 2]
    x = np.abs(s)

    def put(bone, w):
        W[:, r.index[bone]] += w
    dark = c.part.vertex_color
    hairy = (dark[:, 2] > dark[:, 0] + .08) & (dark @ [.3, .59, .11] < .36)
    head = np.maximum(smoothstep(.600, .625, y) * (x < .30), (hairy & (y > .53) & (x < .22) & ((z < .0) | (y > .58))).astype(float))
    rest = 1 - head
    # hair at the back and the topknot swing on their own bones
    loose = head * hairy * smoothstep(.70, .58, y) * smoothstep(-.03, -.09, z)
    top = head * smoothstep(.885, .91, y) * (x < .11) * (np.abs(z - .015) < .11)
    put("Head", head - loose - top)
    put("Topknot1", top)
    put("Hair1", loose * smoothstep(.57, .64, y))
    put("Hair2", loose * (1 - smoothstep(.57, .64, y)))
    # arms, with the shoulder guards riding between shoulder and arm
    arm = rest * smoothstep(.095, .15, x) * smoothstep(.44, .475, y)
    ua, la, ha = limb(x, [.237, .357], .018)
    # shoulder guards stay rigid and turn half-way with the arm
    round_arm = np.hypot(y - .548, z - .03)
    plate = (rest > .5) & (x > .078) & (x < .215) & ((y > .588) | ((round_arm > .050) & (y > .505) & (np.abs(z - .03) > .046)) | ((y > .572) & (x < .15)))
    c.rigid = {"LeftGuard": (plate & (s > 0)).astype(float), "RightGuard": (plate & (s < 0)).astype(float)}
    for side, k in (("Left", 1), ("Right", -1)):
        m = arm * (s * k > 0)
        put(side + "UpperArm", m * ua)
        put(side + "LowerArm", m * la)
        put(side + "Hand", m * ha)
    body = rest - arm
    low = smoothstep(.395, .355, y)
    a, b, d = limb(y, [.445, .50], .025)
    neck = smoothstep(.575, .60, y) * (x < .07)
    put("Neck", body * neck)
    t = body * (1 - neck) * (1 - low)
    put("Spine", t * a)
    put("Chest", t * b)
    put("UpperChest", t * d)
    # skirt, front sash and legs
    low = body * low
    sash = low * (x < .062) * (z > .095) * (y > .17) * (y < .372) * smoothstep(.375, .36, y)
    sash = sash * (dark[:, 0] > dark[:, 2] + .05)
    i = np.clip((.36 - y) / .15 * 3 - .5, 0, 2)
    for n in range(3):
        put(f"Sash{n + 1}", sash * np.clip(1 - np.abs(i - n), 0, 1))
    low = low - sash
    red = (dark[:, 0] > 2.2 * dark[:, 1])
    skirt = (y > .262) & (red | (np.hypot(x, z - .03) > .088 + .28 * (.36 - y)))
    leg = np.where(skirt, .50 * smoothstep(.36, .27, y), smoothstep(.335, .245, y))
    put("Hips", low * (1 - leg))
    ul, ll, ft = limb(-y, [-.182, -.066], .014)
    toe = ft * smoothstep(.07, .10, z)
    for side, k in (("Left", 1), ("Right", -1)):
        m = low * leg * smoothstep(-.014, .014, s * k)
        put(side + "UpperLeg", m * ul)
        put(side + "LowerLeg", m * ll)
        put(side + "Foot", m * (ft - toe))
        put(side + "Toes", m * toe)
    return np.maximum(W, 0) + 1e-9


def arms_flat(pos):
    """Arms turn away from the painted light, so they get less of it."""
    return .55 * smoothstep(.19, .24, np.abs(pos[:, 0])) * (pos[:, 1] > .42)


def torso(c):
    """What a bowstring worn across the chest lies on."""
    P = c.part.P
    return P[(P[:, 1] > .29) & (P[:, 1] < .60) & (np.abs(P[:, 0]) < np.where(P[:, 1] < .42, .19, .14)) & (P[:, 2] > -.02)] * c.H


def rama():
    H = 1.85
    c = SculptFigure(Sculpt(SRC, "body", BODY[2:], recolor, finish=painter(SRC), flat=arms_flat), H, JOINTS, (.402, .543, .038))
    X = lambda *p: np.array(p) * H
    r = c.rig
    r.chain("Sash", "Hips", [X(0, .362, .135), X(0, .31, .14), X(0, .26, .15), X(0, .20, .155)], stiff=.16, gravity=.001)
    r.chain("Hair", "Head", [X(0, .68, -.07), X(0, .60, -.10), X(0, .53, -.13)], stiff=.22, damp=.7)
    r.chain("Topknot", "Head", [X(0, .895, .015), X(0, .99, .015)], stiff=.25, damp=.72)
    for side in ("Left", "Right"):
        c.guard(side + "Guard", (side + "Shoulder", side + "UpperArm"), .5)
    # sword
    r.add("Sword", "RightHand", c.grip["Right"])
    c.props["sword"] = "Sword"
    L = 1.10
    s = Cutout(SRC, "sword", (640, 448), thick=.017, bevel=.022)
    R = c.held("Right")
    c.attach(s, R, c.grip["Right"] - R @ [0, .150 * L, 0], [L * 1.55, L, L], "Sword")
    # bow on the back, painted with its string side at +X; the string crosses the chest
    wear(c, Cutout(SRC, "bow", (640, 448), thick=.016, bevel=.02), 1.22, 1.25, -38, X(0, .485, -.085), torso(c))
    arrow(c, length=.98, head="#ffd84a")
    # quiver on the right hip
    q = Sculpt(SRC, "quiver", (640, 448), flat=.15)
    c.attach(q, rot(-24, 0, 16), X(-.105, .255, -.045), np.array([.60, .56, .60]), "Hips")
    m = clips.sword_and_magic(lie=.36)
    st = clips.STANCE["sword"]
    return c, dict(m, peace=scenes.peace(st, sword=.01), brahmastra=scenes.brahmastra(st)), _weights


def _silver(c, met, pos, n):
    """Armour stays metal; skin, hair and cloth do not."""
    lum = c @ [.3, .59, .11]
    y, x = pos[:, 1], np.abs(pos[:, 0])
    hair = (lum < .22) & (y > .57) & (x < .22)
    skin = (c[:, 0] > c[:, 2] * 1.5) & (c[:, 1] < c[:, 0] * .78) & (lum > .2)
    blue = c[:, 2] > c[:, 0] * 1.35
    cloth = (y > .14) & (y < .30) & (lum > .5) & (c.max(1) - c.min(1) < .3)
    met = met * ~(hair | skin | blue | cloth)
    return np.clip(lum[:, None] + (c - lum[:, None]) * 1.12, 0, 1), met


def lakshmana():
    """Rama's younger brother: golden fair skin, silver armour, twin swords."""
    H = 1.80
    J = dict(Hips=(0, .335), Spine=(0, .385), Chest=(0, .44), UpperChest=(0, .50), Neck=(0, .575), Head=(0, .612), Shoulder=(.045, .55), UpperArm=(.125, .543),
             LowerArm=(.235, .535), Hand=(.345, .535), UpperLeg=(.065, .295), LowerLeg=(.105, .172), Foot=(.135, .062), Toes=(.145, .025))
    dark = lambda c: c @ [.3, .59, .11]
    blue = lambda P, c: (c[:, 2] > c[:, 0] * 1.2)
    c, base = demon("lakshmana", H, J, (.385, .535), reach=.085, cuff=.025, look=_silver, flat=arms_flat,
                    head=lambda P, c: (P[:, 1] > .605) & (np.abs(P[:, 0]) < .105) | (P[:, 1] > .635) | (dark(c) < .2) & (P[:, 1] > .53) & (np.abs(P[:, 0]) < .17) & ((P[:, 2] < -.02) | (P[:, 1] > .60)),
                    cloth=lambda P, c: (P[:, 1] > .24) & (P[:, 1] < .40) & (blue(P, c) | (np.hypot(P[:, 0], P[:, 2] - .03) > .088 + .28 * (.36 - P[:, 1]))),
                    sash=lambda P, c: (np.abs(P[:, 0]) < .062) & (P[:, 2] > .085) & (P[:, 1] < .345) & (P[:, 1] > .17), hem=.19,
                    top=lambda P, c: (P[:, 1] > .885) & (np.abs(P[:, 0]) < .08))
    for side in ("Left", "Right"):
        c.guard(side + "Guard", (side + "Shoulder", side + "UpperArm"), .5)
    P = c.part.P
    s, x, y, z = P[:, 0], np.abs(P[:, 0]), P[:, 1], P[:, 2]
    z0 = c.j["UpperArm"][2]
    plate = (x > .075) & (x < .205) & (y < .63) & ((y > .585) | (np.hypot(y - .543, z - z0) > .050) & (y > .50) & (np.abs(z - z0) > .046) | (y > .570) & (x < .15))

    def weigh(Q, fig):
        W = base(Q, fig)
        head = W[:, [fig.rig.index[b] for b in ("Head", "Topknot1")]].sum(1) > .5
        fig.rigid = {"LeftGuard": (plate & (s > 0) & ~head).astype(float), "RightGuard": (plate & (s < 0) & ~head).astype(float)}
        return W
    # one sword in each hand
    L = .98
    w = Cutout(c.src, "sword", (640, 448), thick=.017, bevel=.022)
    c.props["sword"] = ["Sword", "SwordLeft"]
    for side, bone in (("Right", "Sword"), ("Left", "SwordLeft")):
        c.rig.add(bone, side + "Hand", c.grip[side])
        R = c.held(side)
        c.attach(w, R, c.grip[side] - R @ [0, .150 * L, 0], [L * 1.35, L, L], bone)
    wear(c, Cutout(c.src, "bow", (640, 448), thick=.016, bevel=.02), 1.19, 1.25, -38, np.array([0, .485, -.085]) * H, torso(c))
    arrow(c, length=.95, head="#ffd84a", feather="#3b6fe0")
    q = Sculpt(c.src, "quiver", (640, 448), _bluer, flat=.15)
    c.attach(q, rot(-24, 0, 16), np.array([-.105, .255, -.045]) * H, np.array([.58, .54, .58]), "Hips")
    m = clips.sword_and_magic("dual", lie=.36, step=.72, attack_1=clips.twin_right, attack_2=clips.twin_left, attack_3=clips.twin_cross)
    return c, dict(m, peace=scenes.peace(clips.STANCE["dual"], sword=.01)), weigh


def _bluer(c, met, pos, n):
    """Rama's red quiver in Lakshmana's blue."""
    red = smoothstep(.45, .32, c[:, 1] / (c[:, 0] + .01)) * smoothstep(.2, .35, c[:, 0])
    k = red[:, None]
    return c * (1 - k) + c[:, [2, 1, 0]] * [.9, 1.5, 1.0] * k, met * (1 - red)


def turn_fists(c, start, end, hollow):
    """Turns both hands a quarter round the forearm, for fists sculpted with the thumb up: a shaft can then run through them.
    The forearm twists along from start to end. hollow: the middle of the closed fist afterwards (fractions of height)."""
    P, N, (_, y, z) = c.part.P, c.part.N, c.j["Hand"]
    x = np.abs(P[:, 0])
    a = np.pi / 2 * smoothstep(start, end, x) * (x > start)
    s, k = np.sin(a), np.cos(a)
    v, w = P[:, 1] - y, P[:, 2] - z
    P[:, 1], P[:, 2] = y + v * k - w * s, z + v * s + w * k
    N[:, 1], N[:, 2] = N[:, 1] * k - N[:, 2] * s, N[:, 1] * s + N[:, 2] * k
    c.grip = {side: np.array(hollow) * [m, 1, 1] * c.H for side, m in (("Left", 1), ("Right", -1))}


def hanuman():
    """Mighty vanara: golden fur, gold crown and mace, long tail."""
    H = 1.95
    J = dict(Hips=(0, .355), Spine=(0, .41), Chest=(0, .465), UpperChest=(0, .525), Neck=(0, .60), Head=(0, .635), Shoulder=(.05, .575), UpperArm=(.135, .553),
             LowerArm=(.24, .525), Hand=(.350, .530), UpperLeg=(.075, .30), LowerLeg=(.115, .165), Foot=(.145, .065), Toes=(.170, .022))
    red = lambda P, c: (c[:, 0] > c[:, 1] * 2.4) & (P[:, 1] > .13) & (P[:, 1] < .36)
    c, w = demon("hanuman", H, J, (.400, .525), reach=.09, cuff=.03, flat=arms_flat,
                 head=lambda P, c: (P[:, 1] > .665) | (P[:, 1] > .635) & (np.abs(P[:, 0]) < .16) | (P[:, 1] > .612) & (np.abs(P[:, 0]) < .085) & (P[:, 2] > .02),
                 cloth=lambda P, c: red(P, c) | (P[:, 1] > .27) & (P[:, 1] < .42) | (P[:, 1] > .215) & (P[:, 1] < .3) & (np.abs(P[:, 0]) > .135),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .05) & (P[:, 2] > .05) & (P[:, 1] < .33) & (P[:, 1] > .13), hem=.15)
    turn_fists(c, .27, .40, (.476, .524, -.075))
    hold(c, "gada", "Right", 1.12, .13, long=True, make=Turned)  # by its red leather handle
    # tail: out behind, up in a big S, over his own bones
    z = c.part.P[(np.abs(c.part.P[:, 1] - .37) < .02) & (np.abs(c.part.P[:, 0]) < .03)][:, 2].min() + .02
    path = np.array([(0, .365, z), (.01, .325, z - .10), (.03, .36, z - .235), (.045, .48, z - .285), (.04, .60, z - .235), (.03, .70, z - .235), (.02, .765, z - .315), (.015, .745, z - .395)]) * H
    t = Tail(path, [(0, .042 * H), (.1, .035 * H), (.70, .029 * H), (.82, .044 * H), (.90, .036 * H), (.96, .018 * H), (1, .001)], os.path.join(c.src, "fur.png"), (640, 448))
    names = c.rig.chain("Tail", "Hips", list(t.curve(np.linspace(0, 1, 7))), stiff=.20, damp=.80)
    c.attach(t, np.eye(3), np.zeros(3), np.ones(3), lambda rig: rig.along(names, t.t))
    c.drops = drops(c)
    c.extra = ("held", 1.), ("trail", 0.)
    st = dict(clips.STANCE["club"], off=(.17,))  # in a blow with both hands the left one goes above the right
    m = clips.moves(st, lie=.40, jump=clips.jump, attack_1=lambda s: retime(clips.heavy_swing(s), (.30, .30)), attack_2=clips.mace_upswing, attack_3=clips.leap_slam, magic=clips.giant_smash)
    return c, dict(m, fly=scenes.fly(c, st), lift=scenes.lift(st), carry=scenes.carry(c, st), peace=scenes.peace(st, .05, held=.01)), w


def _rose(c, met, pos, n):
    """The sculpt turned Sita's pink silk purple; back to the pink of the painting."""
    k = (smoothstep(1.3, 1.7, c[:, 0] / (c[:, 1] + .02)) * smoothstep(1.2, 1.6, c[:, 2] / (c[:, 1] + .02)))[:, None]
    lum = (c @ [.3, .59, .11])[:, None]
    c = c * (1 - k) + (lum * np.array([1.75, .66, 1.12]) * 1.12) * k
    return richer(np.clip(c, 0, 1), met, pos, n)


def sita():
    """Warrior princess: pink and yellow silk, lotus in her hair, throwing daggers."""
    H = 1.70
    J = dict(Hips=(0, .37), Spine=(0, .42), Chest=(0, .47), UpperChest=(0, .53), Neck=(0, .615), Head=(0, .65), Shoulder=(.035, .59), UpperArm=(.095, .58),
             LowerArm=(.195, .548), Hand=(.300, .540), UpperLeg=(.055, .32), LowerLeg=(.095, .19), Foot=(.135, .065), Toes=(.160, .02))
    dark = lambda c: c @ [.3, .59, .11]
    braid = lambda P, c: (P[:, 0] > .02) & (P[:, 0] < .23) & (P[:, 1] < .665) & (P[:, 1] > .30) & (P[:, 2] < -.02) & ((dark(c) < .17) | (P[:, 1] < .45) & (P[:, 0] > .10) & (P[:, 2] < -.06))
    c, base = demon("sita", H, J, (.343, .538), reach=.07, cuff=.025, flat=arms_flat, look=_rose,
                    head=lambda P, c: (P[:, 1] > .67) | (P[:, 1] > .645) & (np.abs(P[:, 0]) < .12) | braid(P, c),
                    cloth=lambda P, c: (P[:, 1] > .30) & (P[:, 1] < .46) | (P[:, 1] > .24) & (np.hypot(P[:, 0], P[:, 2]) > .10),
                    sash=lambda P, c: (np.abs(P[:, 0]) < .045) & (P[:, 2] > .05) & (P[:, 1] < .37) & (P[:, 1] > .13), hem=.15)
    P, col = c.part.P.copy(), c.part.vertex_color
    q = braid(P, col)
    ys = np.linspace(.64, .345, 5)
    mid = [np.median(P[q & (np.abs(P[:, 1] - y) < .03)], 0) if (q & (np.abs(P[:, 1] - y) < .03)).any() else np.array([.1, y, -.05]) for y in ys]
    names = c.rig.chain("Braid", "Head", [np.r_[m[0], y, m[2]] * H for m, y in zip(mid, ys)], stiff=.18, damp=.76)

    def weigh(Q, fig):
        W = base(Q, fig)
        hair = fig.rig.along(names, np.clip((.64 - P[:, 1]) / .295, 0, 1))
        k = (q * smoothstep(.665, .635, P[:, 1]))[:, None]
        return W * (1 - k) + hair * k
    L = .47
    w = Cutout(c.src, "dagger", (640, 448), thick=.030, bevel=.035, step=.05)
    c.props.update(sword="Dagger", left="DaggerLeft")
    for side, bone in (("Right", "Dagger"), ("Left", "DaggerLeft")):
        c.rig.add(bone, side + "Hand", c.grip[side])
        R = c.held(side)
        c.attach(w, R, c.grip[side] - R @ [0, .17 * L, 0], [L * 1.1, L, L], bone)
    m = clips.moves("dagger", lie=.33, step=.70, jump=clips.jump, attack_1=clips.throw_right, attack_2=clips.throw_left, attack_3=clips.throw_both, dodge=clips.dodge, magic=clips.earth_call)
    st = clips.STANCE["dagger"]
    return c, dict(m, peace=scenes.peace(st, .05, sword=.01, left=.01), sit=scenes.sit(st, -.56, sword=.01, left=.01)), weigh


def _bear(c, met, pos, n):
    """Muzzle, belly and paws in the tan of the painting instead of orange."""
    k = (smoothstep(1.35, 1.65, c[:, 0] / (c[:, 1] + .02)) * smoothstep(.22, .36, c[:, 0]))[:, None]
    lum = (c @ [.3, .59, .11])[:, None]
    return richer(np.clip(c * (1 - k) + lum * np.array([1.42, .92, .68]) * k, 0, 1), met, pos, n)


def eyes(c, x, y, r, out=32, shift=0., sink=0., colour="#ffb52b"):
    """Bright round eyes set into the head, so that they can be seen from the side."""
    P = c.part.P
    z = max(np.percentile(P[np.hypot(P[:, 0] - k * x, P[:, 1] - y) < r * 1.3][:, 2], 70) for k in (1, -1))
    for k in (1, -1):
        R = rot(0, k * out, 0) @ rot(90, 0, 0)
        for s, up, col in ((1.18, -.30, "#20100c"), (1, 0, colour), (.50, .62, "#140a08"), (.17, 1.0, "#ffffff")):
            f = [(np.sin(a) * r * s, np.cos(a) * r * s * .55) for a in np.linspace(np.pi / 2, .001, 5)]
            at = np.array([k * x - shift, y, z - r * .25 - (sink if k > 0 else 0)]) + rot(0, k * out, 0) @ [r * .28 * (s < .3), r * .30 * (s < .3), up * r * .55]
            c.add(place(lathe(f, 12), R, at * c.H, c.H), col, "Head", 180, .8)


def jambavan():
    """Old king of the bears: dark fur with grey brows, gold and emeralds."""
    H = 2.30
    J = dict(Hips=(0, .37), Spine=(0, .44), Chest=(0, .51), UpperChest=(0, .58), Neck=(0, .68), Head=(0, .72), Shoulder=(.07, .67), UpperArm=(.200, .655),
             LowerArm=(.285, .585), Hand=(.340, .505), UpperLeg=(.105, .29), LowerLeg=(.130, .165), Foot=(.145, .065), Toes=(.160, .022))
    c, w = demon("jambavan", H, J, (.345, .435), reach=.13, cuff=.04, flat=arms_flat, paw=True, look=_bear,
                 head=lambda P, c: (P[:, 1] > .775 + .25 * np.clip(-P[:, 2] - .05, 0, .2)) | (P[:, 1] > .67) & (np.abs(P[:, 0]) < .115) & (P[:, 2] > .075) | (P[:, 1] > .73) & (np.abs(P[:, 0]) < .14) & (P[:, 2] > .02),
                 cloth=lambda P, c: (P[:, 1] > .185) & (P[:, 1] < .43) & ((c[:, 1] > c[:, 0] * .72) | (np.hypot(P[:, 0], P[:, 2]) > .16)) | (P[:, 2] < -.14) & (P[:, 1] < .36) | (P[:, 1] > .32) & (P[:, 1] < .43),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .065) & (P[:, 2] > .09) & (P[:, 1] < .33) & (P[:, 1] > .09), hem=.11)
    eyes(c, .054, .797, .021, shift=.005, sink=.009)
    return c, clips.moves("fist", lie=.44, step=.95, idle_time=2.4, jump=clips.jump, attack_1=clips.claw, attack_2=lambda s: clips.claw(s, "l"), attack_3=clips.slam, grab=clips.grab, throw=clips.hurl, magic=clips.roar_stomp), w


def _jatayu_bird():
    """First version, a whole bird; kept but not built. King of vultures: copper feathers, cream head, gold crown. Flies all the time."""
    from kit import fly
    from kit.finish import overpaint
    src = os.path.join(os.path.dirname(SRC), "_jatayu_bird")
    k, off = 0.6165, np.array([0.0000, 0.1846, 0])  # his painting is wider than tall: size and place of the figure in it
    paint = None if painter(src) is None else lambda c, pos, n, H, HF: overpaint(c, pos * k + off, n, H * k + off, HF, src)
    b = Sculpt(src, "body", BODY[2:], richer, finish=paint, flat=.1)
    j = dict(Hips=(0, .34, .05), Spine=(0, .40, .07), Chest=(0, .48, .09), Neck=(0, .585, .13), Head=(0, .70, .155), Wing1=(.135, .565, .05), Wing2=(.285, .755, .06), Wing3=(.52, .81, -.06),
             UpperLeg=(.085, .27, .08), Foot=(.095, .165, .065), Toes=(.10, .06, .07), Tail=(0, .28, -.03), TailTip=(0, .05, -.34))
    return fly.Bird(b, 1.80, j), fly.moves(), fly.weights


def vulture(c, met, pos, n):
    """Dusky bare skin instead of bright pink, brown back like the painted chest, clean cream ruff."""
    c, met = richer(c, met, pos, n)
    lum = (c @ [.3, .59, .11])[:, None]
    skin = np.clip((c[:, 0] - c[:, 1] - .05) / .05, 0, 1) * np.clip((c[:, 2] - c[:, 1] * .80) / (c[:, 1] * .12 + 1e-6), 0, 1)
    low = np.clip((.70 - pos[:, 1]) / .04, 0, 1) * (pos[:, 1] > .45)
    tint = np.where(low[:, None] > .5, [1.42, .86, .68], [1.20, .92, .90])
    c = c + (np.clip(lum * tint * 1.08, 0, 1) - c) * (skin * .85)[:, None]
    ruff = (np.abs(pos[:, 0]) < .13) * (pos[:, 1] > .66) * (pos[:, 1] < .81) * np.clip((lum[:, 0] - .34) / .1, 0, 1) * np.clip((.24 - np.ptp(c, axis=1)) / .06, 0, 1) * (c[:, 0] > c[:, 2])
    c = c + ((.45 + .55 * lum) * [1.02, .95, .82] - c) * (ruff * .8)[:, None]
    return np.clip(c, 0, 1), met


def jatayu():
    """King of vultures as a winged warrior: bald wrinkled head on a long bare neck, cream ruff, arms, bird feet and great wings. Hovers all the time."""
    from kit import winged
    H, L = 1.85, 1.60
    J = dict(Hips=(0, .425), Spine=(0, .48), Chest=(0, .545), UpperChest=(0, .62), Neck=(0, .725), Head=(0, .84), Shoulder=(.06, .69), UpperArm=(.170, .665),
             LowerArm=(.262, .545), Hand=(.345, .452), UpperLeg=(.080, .36), LowerLeg=(.125, .215), Foot=(.125, .075), Toes=(.165, .022))
    c, w = demon("jatayu", H, J, look=vulture, grip= (.360, .365), reach=.115, cuff=.03, flat=arms_flat, paw=True,
                 head=lambda P, c: (np.abs(P[:, 0]) < .12) * np.clip((P[:, 1] - .785) / .07, 0, 1),
                 cloth=lambda P, c: (c[:, 1] > c[:, 0] * 1.1) & (P[:, 1] < .48) | (P[:, 1] > .37) & (P[:, 1] < .49) | (P[:, 2] < -.10) & (P[:, 1] < .40) | (P[:, 1] > .275) & (np.abs(P[:, 0]) > .15),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .065) & (P[:, 2] > .095) & (P[:, 1] < .385) & (P[:, 1] > .165), hem=.18)
    P = c.part.P
    back = P[(np.abs(P[:, 1] - .66) < .03) & (np.abs(np.abs(P[:, 0]) - .07) < .03)][:, 2].min()
    winged.wings(c, winged.wing(c.src), np.array([.065, .665, back + .035]) * H, L)
    return c, dict(winged.moves(), **scenes.hurt_wing(c, winged.HOVER)), w
