"""Weapons, built along +Y from the grip, held in either hand."""
import numpy as np
from .field import rot
from .mesh import tube, ring, ball, lathe, place, plate
from .wardrobe import GOLD, GOLD2

STEEL, WOOD = "#c9d6e2", "#7a4524"


def _path(y, x=0.):
    y = np.asarray(y, float)
    return np.stack([np.broadcast_to(x, y.shape), y, 0 * y], 1)


def sword(c, side="Right", bone=None, length=.78, blade=STEEL, curve=.0, wide=1.0, grip="#7c1f2a", guard=GOLD):
    """Broad leaf-shaped blade (khadga), or a curved sabre when curve > 0."""
    y = np.linspace(.09, .09 + length, 11)
    t = np.linspace(0, 1, 11)
    w = np.interp(t, [0, .12, .5, .78, .93, 1], [.036, .036, .043, .056, .036, .002]) * wide
    p = _path(y, -curve * t ** 2 * length)
    c.weapon(tube(p, np.stack([np.full(11, .012) * np.interp(t, [0, .9, 1], [1, .8, .1]), w], 1), 4, up=(1, 0, 0)), blade, side, bone, 25, .62)
    c.weapon(tube(p[:9] * [1, 1, 1], np.stack([np.full(9, .0145), w[:9] * .22], 1), 4, up=(1, 0, 0)), "#8fa3b8", side, bone, 25, .5)
    c.weapon(tube(_path([-.085, .07]), .0175, 8), grip, side, bone)
    c.weapon(place(lathe([(.02, -.012), (.034, -.004), (.034, .008), (.02, .02)], 10), at=(0, .075, 0)), guard, side, bone)
    c.weapon(tube([(-.085, .10, 0), (-.06, .078, 0), (0, .072, 0), (.06, .078, 0), (.085, .10, 0)], [.007, .016, .02, .016, .007], 6), guard, side, bone)
    c.weapon(ball((0, -.10, 0), (.03, .028, .03), 8), guard, side, bone)


def bow(c, side="Left", color="#a4371f", trim=GOLD, half=.62, string="BowString"):
    """Recurve bow; the string follows its own bone so it can be drawn."""
    n = 25
    y = np.linspace(-half, half, n)
    a = np.abs(y) / half
    x = -.17 * a ** 1.7 + .10 * np.clip(a - .72, 0, 1) ** 1.2 * 3.0 + .035 * np.exp(-(a / .22) ** 2) - .035
    w = np.interp(a, [0, .1, .16, .4, .85, 1], [.022, .022, .032, .030, .017, .010])
    p = _path(y, x)
    c.weapon(tube(p, np.stack([w * .85, w], 1), 6, up=(1, 0, 0)), color, side)
    for i in (2, 9, 15, 22):
        q = p[i - 1:i + 2]
        c.weapon(tube(q, w[i] * 1.22, 7), trim, side)
    for i in (0, -1):
        c.weapon(ball(p[i], .017, 7), trim, side)
    sx = x[2]
    ends = p[[2, -3]]
    mid = np.array([sx, 0, 0])
    R, g = c.held(side), c.grip[side]
    c.rig.add(string, side + "Hand", g + R @ mid * c.u)
    P, F, t = place(tube(np.stack([ends[0], mid, ends[1]]), .0045, 4), R, g, c.u)

    def w8(P, t):
        W = c.rig.one(side + "Hand", len(P))
        k = 1 - np.abs(np.clip(t, 0, 1) - .5) * 2
        W[:, c.rig.index[side + "Hand"]] = 1 - k
        W[:, c.rig.index[string]] = k
        return W
    c.add((P, F, t), "#f7efd8", w8, 180, .8)
    c.props["string"] = string


def arrow(c, side="Right", bone="Arrow", length=.80, head="#dfe8f0", feather="#e8472e", fire=False):
    """Nocked arrow in the drawing hand, hidden until a clip shows it."""
    c.rig.add(bone, side + "Hand", c.grip[side])
    c.props["arrow"] = bone
    c.weapon(tube(_path([0, length]), .0085, 6), "#d9a55b", side, bone)
    c.weapon(place(tube(_path([0, .03, .12]), np.array([[.006, .02], [.012, .036], [.001, .002]]), 4, up=(1, 0, 0)), at=(0, length, 0)), head, side, bone, 25, .7)
    for a in (0, 120, 240):
        c.weapon(place(plate([(.004, .02), (.034, .035), (.034, .11), (.004, .15)], .005), rot(0, a, 0)), feather, side, bone)
    if fire:
        for i, (s, col) in enumerate(((1, "#ff7a1a"), (.62, "#ffd84a"))):
            f = [(0, 0), (.035, .0), (.052, .05), (.045, .11), (.03, .16), (.012, .22), (0, .27)]
            c.weapon(place(lathe([(r * s, y * s) for r, y in f], 8), at=(0, length - .02 + .02 * i, .0)), col, side, bone, 180, .85)


def quiver(c, color="#8c2f23", trim=GOLD, feather="#f4efe2", feather2="#e8472e", side=1):
    X, u = c.X, c.u
    o, R = X(-.05 * side, 1.12, -.215), rot(-6, 0, 24 * side)
    pr = [(.05, -.23), (.066, -.215), (.062, -.1), (.074, .16), (.082, .19), (.074, .20), (.06, .185), (0.001, .16)]
    c.add(place(lathe(pr, 12), R, o, u), color, "UpperChest", 50)
    for y, r in ((-.2, .068), (.0, .069), (.185, .083)):
        c.add(place(ring((0, y, 0), r, r, .011, n=14, sides=5), R, o, u), trim, "UpperChest")
    for i, (x, z, h) in enumerate(((-.035, .01, .33), (.0, .03, .36), (.036, .0, .34), (.004, -.034, .31))):
        c.add(place(tube(_path([.12, h]) + [x, 0, z], .007, 5), R, o, u), "#d9a55b", "UpperChest")
        for a in (20, 110):
            s = place(plate([(0, .0), (.024, .015), (.026, .075), (0, .10), (-.026, .075), (-.024, .015)], .005), rot(0, a, 0), (x, h - .085, z))
            c.add(place(s, R, o, u), feather if i % 2 else feather2, "UpperChest")


def shaft(c, length=1.3, back=.45, r=.017, color=WOOD, side="Right", bone=None):
    c.weapon(tube(_path([-back, length - back]), r, 7), color, side, bone)
    c.weapon(ball((0, -back, 0), (r * 1.6, r * 1.6, r * 1.6), 6), GOLD, side, bone)
    return length - back


def club(c, color="#6b4a2f", spikes="#e9ddc0", length=.62, r=.085, n=3, side="Right", bone=None, bands="#8b8f98"):
    """Knotted club with spikes."""
    y = np.array([-.10, 0, .15, length * .55, length * .85, length, length + .03])
    w = np.array([.026, .022, .032, r * .8, r, r * .85, .01])
    c.weapon(tube(_path(y), w, 8), color, side, bone, 50)
    for i in range(n):
        h = length * (.60 + .32 * i / max(n - 1, 1))
        for j in range(5):
            a = 2 * np.pi * (j + .5 * (i % 2)) / 5
            d = np.array([np.cos(a), 0, np.sin(a)])
            c.weapon(tube([d * r * .75 + [0, h, 0], d * (r + .055) + [0, h, 0]], [.02, .001], 4), spikes, side, bone, 60, .65)
    c.weapon(place(ring((0, length * .47, 0), r * .82, r * .82, .014, n=10)), bands, side, bone)


def mace(c, color=GOLD, dark=GOLD2, r=.155, length=.78, side="Right", bone=None, gem=None):
    """Gada: round fluted head on a short shaft."""
    c.weapon(tube(_path([-.14, length - r]), .021, 8), dark, side, bone)
    c.weapon(ball((0, -.15, 0), (.036, .034, .036), 8), color, side, bone)
    n = 16
    a = np.linspace(-np.pi / 2, np.pi / 2, 8)
    P, F, t = lathe(np.stack([np.cos(a) * r, np.sin(a) * r * .95 + length], 1), n)
    th = np.arctan2(P[:, 2], P[:, 0])
    P[:, [0, 2]] *= (1 + .07 * np.cos(th * 8))[:, None]
    c.weapon((P, F, t), color, side, bone, 70, .62)
    c.weapon(ring((0, length, 0), r * 1.03, r * 1.03, .016, n=16), dark, side, bone)
    c.weapon(lathe([(.045, length - r * 1.16), (.06, length - r * 1.0), (.05, length - r * .86), (.001, length - r * .86)], 10), dark, side, bone)
    c.weapon(lathe([(.05, length + r * .86), (.052, length + r * .98), (.022, length + r * 1.12), (.001, length + r * 1.42)], 8), dark, side, bone)
    if gem:
        for s in (1, -1):
            c.weapon(ball((0, length, s * r), (.04, .04, .025), 8), gem, side, bone, 180, .7)


def spear(c, kind="spear", length=1.75, back=.62, color=WOOD, head=STEEL, tassel="#e0392f", s=1.0, side="Right", bone=None):
    top = shaft(c, length, back, .017 * s, color, side, bone)
    c.weapon(place(lathe([(.028, -.03), (.034, 0), (.026, .05), (.001, .05)], 8), at=(0, top, 0), s=s), GOLD, side, bone)
    leaf = np.array([[.006, .012], [.012, .05], [.012, .042], [.001, .001]])
    if kind == "spear":
        c.weapon(place(tube(_path([.03, .12, .20, .36]), leaf, 4, up=(1, 0, 0)), at=(0, top, 0), s=s), head, side, bone, 25, .68)
    else:  # trident
        c.weapon(place(tube(_path([.03, .16, .24, .40]), leaf * [1, .8], 4, up=(1, 0, 0)), at=(0, top, 0), s=s), head, side, bone, 25, .68)
        for k in (1, -1):
            p = np.array([(0, .04, 0), (k * .07, .055, 0), (k * .115, .12, 0), (k * .105, .22, 0), (k * .125, .32, 0)])
            c.weapon(place(tube(p, np.array([[.011, .014], [.011, .017], [.011, .02], [.011, .024], [.001, .001]]), 4, up=(1, 0, 0)), at=(0, top, 0), s=s), head, side, bone, 40, .68)
    if tassel:
        c.weapon(place(tube([(0, -.02, 0), (.02, -.09, .01), (.028, -.19, 0)], [.02, .042, .001], 6), at=(0, top, 0), s=s), tassel, side, bone, 60)


def axe(c, length=.95, back=.30, blade=STEEL, trim=GOLD, s=1.0, double=False, side="Right", bone=None, color=WOOD):
    top = shaft(c, length, back, .02 * s, color, side, bone)
    out = np.array([(.0, -.05), (.10, -.10), (.19, -.17), (.245, -.06), (.245, .06), (.19, .17), (.10, .08), (.0, .05)])
    for k in (1, -1) if double else (1,):
        o = out * [k, 1]
        c.weapon(place(plate(o if k > 0 else o[::-1], .035, .8), at=(k * .01, top - .10 * s, 0), s=s), blade, side, bone, 25, .68)
    c.weapon(place(lathe([(.03, -.08), (.036, -.07), (.036, .07), (.03, .08)], 8), at=(0, top - .10 * s, 0), s=s), trim, side, bone)
    c.weapon(place(tube(_path([0, .10]), [.025, .001], 6), at=(0, top, 0), s=s), trim, side, bone)


def staff(c, orb="#b04bff", length=1.45, back=.65, color="#3a2430", trim=GOLD, side="Right", bone=None, skull=False):
    top = shaft(c, length, back, .019, color, side, bone)
    for a in range(4):
        d = np.array([np.cos(a * np.pi / 2), 0, np.sin(a * np.pi / 2)])
        c.weapon(tube([d * .015 + [0, top - .03, 0], d * .085 + [0, top + .05, 0], d * .08 + [0, top + .14, 0], d * .03 + [0, top + .21, 0]], [.016, .014, .011, .002], 5), trim, side, bone, 60)
    c.weapon(ball((0, top + .085, 0), (.062, .066, .062), 10), orb, side, bone, 180, .85)


def torch(c, side="Right", bone=None):
    c.weapon(tube(_path([-.12, .10, .36]), [.018, .022, .034], 7), WOOD, side, bone)
    c.weapon(place(lathe([(.03, .32), (.052, .34), (.055, .42), (.04, .43)], 8)), "#4a3020", side, bone)
    f = [(.035, 0), (.075, .05), (.07, .12), (.045, .19), (.02, .26), (0, .33)]
    for s, col, sh in ((1, "#ff7a1a", .75), (.66, "#ffd84a", .9)):
        c.weapon(place(lathe([(r * s, y * s) for r, y in f], 7), at=(0, .41 + .035 * (1 - s), 0 if s == 1 else .03)), col, side, bone, 180, sh)


def drumstick(c, side="Right"):
    c.weapon(tube(_path([-.06, .26]), .013, 6), WOOD, side)
    c.weapon(ball((0, .28, 0), (.04, .045, .04), 7), "#f1e2c0", side)


def boulder_fist(c, color="#8b8f98", side="Right"):
    """Heavy knuckle ring."""
    k = 1 if side == "Left" else -1
    o = c.X(k * (c.sx + .45 + .105 * c.s["hand"]), 1.31 - .015, -.02)
    c.add(place(ring((0, 0, 0), .07 * c.s["hand"], .085 * c.s["hand"], .022, n=12), rot(0, 0, 90), o, c.u), color, side + "Hand")


def bowstring(c, b, L, wide, mid, color="#fff3d0"):
    """String for a bow part b held in the left hand; the middle follows the drawing hand."""
    tips = [b.P[np.abs(b.P[:, 1] - y) < .02][:, 0].mean() for y in (.09, .91)]
    x = (np.mean(tips) - mid) * L * wide
    ends = [np.array([-x, -.41 * L, 0]), np.array([-x, .41 * L, 0])]
    hold = np.array([-x, 0, 0])
    r = c.rig
    r.add("BowString", "LeftHand", c.grip["Left"] + c.held("Left") @ hold)
    c.props["string"] = "BowString"

    def follow(P, t):
        W = r.one("LeftHand", len(P))
        k = 1 - np.abs(np.clip(t, 0, 1) - .5) * 2
        W[:, r.index["LeftHand"]], W[:, r.index["BowString"]] = 1 - k, k
        return W
    c.add(place(tube(np.stack([ends[0], hold, ends[1]]), .006, 4), c.held("Left"), c.grip["Left"]), color, follow, 180, .85)
