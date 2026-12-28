"""Creature features and heavier gear: horns, fur, tails, armour, extra heads."""
import numpy as np
from .field import Field, rot
from .mesh import tube, ring, ball, lathe, place, plate, skin
from .wardrobe import GOLD, GOLD2, on_body, band

BONE = "#f3e6c4"


def spikes(c, color, roots, length, width, bone="Head", lean=(0, 0, 0), flat=.5, sides=4, shade=.55):
    """Tapered tufts. roots: [(head-space point, direction)]."""
    for p, d in roots:
        p, d = np.asarray(p, float), np.asarray(d, float)
        d = d / np.linalg.norm(d)
        L = length * (1 + .18 * np.sin(p[0] * 91 + p[1] * 57))
        l = np.asarray(lean)
        q = [c.h(*(p - d * .02)), c.h(*(p + d * L * .5 + l * L * .2)), c.h(*(p + d * L + l * L * .8))]
        w = np.array([width, width * .72, .001]) * c.hs
        c.add(tube(q, np.stack([w, w * flat], 1), sides, up=(0, 0, 1) if abs(d[2]) < .8 else (0, 1, 0)), color, bone, 60, shade)


def wild_hair(c, color, n=13, length=.17, width=.055, up=.5, front=.12):
    """Shaggy hair standing out from the scalp."""
    r = []
    for row, (e, m) in enumerate(((22, n), (52, max(n - 4, 5)), (80, 3))):
        for i in range(m):
            a = np.radians(-150 + 300 * i / max(m - 1, 1)) + np.pi
            y, z = np.sin(np.radians(e)), np.cos(np.radians(e))
            d = np.array([np.sin(a) * z, y, np.cos(a) * z])
            if d[2] > .55 and e < 40:
                continue
            r.append((np.array([0, .05, -.02]) + d * [.15, .145, .16], d + [0, up * .5, -.35]))
    spikes(c, color, r, length, width, flat=.6)


def bald_cover(c, color, volume=1.0, front=.05):
    from .wardrobe import hair_cap
    return hair_cap(c, color, front=front, volume=volume, strands=.009)


def horns(c, color=BONE, size=1.0, kind="up", at=(.09, .13, .03), rings=2, band_color="#8a6a44"):
    """kind: up (rakshasa), buffalo (wide crescent), curl (ram)."""
    for k in (1, -1):
        t = np.linspace(0, 1, 8)
        if kind == "up":
            p = np.stack([at[0] + .10 * np.sin(t * 1.7), at[1] + .20 * t, at[2] - .02 - .07 * t ** 2 + .05 * t], 1)
            w = .036 * (1 - t) ** .7
        elif kind == "buffalo":
            p = np.stack([at[0] + .27 * np.sin(t * 2.1), at[1] + .02 + .24 * t ** 2 - .05 * np.sin(np.pi * t), at[2] - .04 - .06 * t], 1)
            w = .05 * (1 - t) ** .6
        else:
            a = t * 4.6
            p = np.stack([at[0] + .05 + .05 * t, at[1] - .04 + .085 * np.cos(a), at[2] - .06 - .085 * np.sin(a)], 1)
            w = .042 * (1 - t) ** .6
        p = (p - at) * size + at
        p[:, 0] *= k
        w = np.maximum(w * size, .001)
        c.add(tube([c.h(*q) for q in p], w * c.hs, 6), color, "Head", 60, .6)
        for i in range(1, rings + 1):
            c.add(tube([c.h(*q) for q in (p[i] + (p[i] - p[i + 1]) * .16, p[i] + (p[i + 1] - p[i]) * .16)], w[i] * 1.14 * c.hs, 6), band_color, "Head", 60)


def beard(c, color, length=.14, n=7, width=.036):
    r = []
    for i in range(n):
        a = np.linspace(-1, 1, n)[i]
        r.append(((a * .10, -.125 - .045 * (1 - a * a), .10 - .075 * a * a), (a * .55, -1, .12)))
    spikes(c, color, r, length, width, flat=.7)


def moustache(c, color, length=.10, curl=.035, width=.015):
    for k in (1, -1):
        t = np.linspace(0, 1, 6)
        p = [c.h(k * (.006 + length * x), -.076 - .022 * np.sin(x * 2.4) + curl * x ** 3 * 1.6, .163 - .085 * x ** 1.6) for x in t]
        c.add(tube(p, width * c.hs * np.array([.7, 1, .95, .75, .45, .05]), 5), color, "Head", 180, .45)


def fur_face(c, face="#f2c79a", brow_y=.075, w=.125):
    """Bare face inside darker fur."""
    def region(P):
        q = (P - c.hc) / c.hs
        x, y = np.abs(q[:, 0]), q[:, 1]
        eyes = 1 - ((x - .055) / .075) ** 2 - ((y - .012) / .062) ** 2
        muzzle = 1 - (x / (w * .80)) ** 2 - ((y + .085) / .085) ** 2
        return np.where(q[:, 2] > .03, np.maximum(eyes, muzzle), -1)
    c.face_paint.insert(0, lambda m: m.paint(region, c.pal(face)))


def ruff(c, color, n=9, length=.10, width=.045, y0=-.12, y1=.11):
    """Cheek fur framing the face."""
    r = []
    for k in (1, -1):
        for i in range(n // 2 + 1):
            t = i / (n // 2)
            a = np.radians(-62 + 118 * t)
            p = np.array([k * .145 * np.cos(a), -.015 + .16 * np.sin(a), .035 - .02 * np.cos(a)])
            r.append((p, (k * np.cos(a), np.sin(a) * .9 + .1, -.35)))
    spikes(c, color, r, length, width, flat=.55)


def limb_fur(c, color, length=.075, n=3):
    """Tufts at the elbows and calves."""
    X, u, b = c.X, c.u, c.s["bulk"]

    def one(side, k):
        for i in range(n):
            x = c.sx + .20 + .05 * i
            c.add(tube([X(k * x, 1.29, -.055 * b), X(k * (x - .02), 1.275, -.055 * b - length * .6), X(k * (x - .055), 1.265, -.055 * b - length)], np.array([[.03, .022], [.02, .014], [.001, .001]]) * u, 4), color, side + "LowerArm", 60)
    c.both(one)


def tail(c, color, tip=None, length=1.0, r=.034, curl=1.0, tuft=True, name="Tail"):
    """Long tail that swings; S-curve rising behind the back."""
    X = c.X
    t = np.linspace(0, 1, 8)
    P = np.stack([.10 * np.sin(t * 5) * curl, .86 - .30 * np.sin(t * 2.6) * (1 - t * .2) + 1.02 * t ** 2 * curl * length, -.13 - .62 * length * np.sin(t * 2.2)], 1)
    pts = [X(*p) for p in P]
    bones = c.rig.chain(name, "Hips", pts, stiff=.13, damp=.78)
    from scipy.interpolate import CubicSpline
    x = np.linspace(0, 1, 20)
    path = CubicSpline(t, np.array(pts))(x)
    c.add(tube(path, r * c.u * (1 - .35 * x), 7), color, bones, 80)
    if tuft:
        d = path[-1] - path[-2]
        d /= np.linalg.norm(d)
        c.add(tube([path[-1] - d * .02 * c.u, path[-1] + d * .05 * c.u, path[-1] + d * .12 * c.u, path[-1] + d * .2 * c.u], np.array([.02, .058, .045, .001]) * c.u, 7), tip or color, bones[-1], 80)
    return bones


class Shell(Field):
    """Armour or cloth lying on the body: the body grown outward and trimmed."""

    def __init__(self, body, grow, trim):
        super().__init__()
        self.body, self.grow, self.trim = body, grow, trim

    def __call__(self, p):
        d = np.maximum(self.body(p) - self.grow, self.trim(p))
        for g in self.disp:
            d = d - g(p)
        return d

    def weights(self, p, rig, soft):
        return self.body.weights(p, rig, soft)


def cuirass(c, color, trim_color=GOLD, y0=.90, y1=1.30, grow=.022, scales=None, gem=None, share=1.4):
    """Breastplate. scales: second colour for painted scale rows."""
    u, sx = c.u, c.sx

    def trim(p):
        x, y = np.abs(p[:, 0]) / u, p[:, 1] / u
        arm = np.hypot((x - sx - .03) / 1.0, (y - 1.30) / 1.35) * -1 + .105
        neck = .115 - np.hypot(x / 1.1, (y - 1.40) / 1.0)
        return np.max([y0 - y, y - y1 - .06, arm, neck, x - sx - .01], 0) * u
    f = Shell(c.body, grow * u, trim)
    tc = c.pal(trim_color)

    def then(m):
        if scales:
            sc = c.pal(scales)
            m.paint(lambda P: np.sin(P[:, 1] / u * 75 + 1.2 * np.abs(np.sin(np.arctan2(P[:, 0], P[:, 2] + .001) * 7))) - .15, sc)
        m.paint(lambda P: trim(P) + .020 * u, tc)
        return m
    x = (sx + .06) * u
    B = c.s["belly"]
    c.add_soft(f, ((-x, (y0 - .04) * u, -.26 * u), (x, (y1 + .1) * u, (.28 + .2 * B) * u)), .024 * u, color, .03 * u, then=then, share=share)
    old = c.hidden
    c.hidden = lambda P: old(P) | ((trim(P) < -.035 * u))
    if gem:
        p = on_body(c, [c.X(0, 1.20, .2)], grow + .008)[0]
        c.add(ball(p, np.array([.05, .05, .018]) * u, 12), trim_color, "UpperChest")
        c.add(ball(p + [0, 0, .012 * u], np.array([.032, .032, .016]) * u, 10), gem, "UpperChest", 180, .7)
    return f


def stripes(c, field_attr, color, freq=46, amount=-.25):
    """Tiger stripes painted on a garment already added as c.cloth."""
    i = [k for k, p in enumerate(c.soft) if p[0] is getattr(c, field_attr)][0]
    p = list(c.soft[i])
    u, old, col = c.u, p[5], c.pal(color)

    def then(m):
        old and old(m)
        m.paint(lambda P: np.sin(P[:, 1] / u * freq + 2.2 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 3) + 4 * P[:, 0] / u) + amount * 1.0 - .25, col)
        return m
    p[5], p[6] = then, p[6] * 1.5
    c.soft[i] = tuple(p)


def skull_string(c, n=5, size=.036, color=BONE, y=1.30, drop=.12):
    """Garland of small skulls across the chest."""
    a = np.linspace(-1, 1, n)
    P = on_body(c, [c.X(.15 * x, y - drop * (1 - x * x), .16) for x in a], size * .55)
    line = on_body(c, [c.X(.17 * x, y - drop * (1 - x * x) + .02, .16) for x in np.linspace(-1, 1, 9)], .004)
    c.add(tube(line, .007 * c.u, 4), "#4a3020", "UpperChest")
    for p in P:
        s = size * c.u
        c.add(ball(p, np.array([1, 1, .85]) * s, 8), color, "UpperChest", 180, .65)
        c.add(ball(p + np.array([0, -.75, .2]) * s, np.array([.6, .45, .55]) * s, 6), color, "UpperChest", 180, .6)
        for k in (1, -1):
            c.add(ball(p + np.array([k * .38, .0, .74]) * s, np.array([.26, .3, .2]) * s, 5), "#2a1612", "UpperChest", 180, .3)


def cape(c, color, border=GOLD, length=.62, width=.20):
    """Short cloak on its own swinging bones."""
    X, u = c.X, c.u
    pts = [X(0, 1.33, -.15), X(0, 1.33 - length * .33, -.215), X(0, 1.33 - length * .66, -.25), X(0, 1.33 - length, -.27)]
    bones = c.rig.chain("Cape", "UpperChest", pts, stiff=.16, damp=.72, gravity=.001)
    t = np.linspace(0, 1, 8)
    n = 9
    P, F = [], []
    for i, y in enumerate(t):
        for s in (0, 1):
            for j in range(n):
                a = -1 + 2 * j / (n - 1)
                w = width * (.95 + .55 * y)
                z = np.interp(y, [0, .33, .66, 1], [-.15, -.215, -.25, -.27]) + .05 * a * a * (1 - y) + .014 * np.cos(a * 9) * y
                P.append(X(a * w, 1.33 - length * y, z - .012 * s))
    m = 2 * n
    for i in range(len(t) - 1):
        for j in range(n - 1):
            a, b = i * m + j, (i + 1) * m + j
            F += [(a, b, b + 1), (a, b + 1, a + 1), (a + n, b + n + 1, b + n), (a + n, a + n + 1, b + n + 1)]
        for j, f in ((0, 1), (n - 1, 0)):
            a, b = i * m + j, (i + 1) * m + j
            q = [(a, a + n, b + n), (a, b + n, b)]
            F += q if f else [x[::-1] for x in q]
    L = (len(t) - 1) * m
    for j in range(n - 1):
        F += [(L + j, L + n + j, L + n + j + 1), (L + j, L + n + j + 1, L + j + 1)]
    W = lambda P, tt: c.rig.along(bones, np.clip((1.33 - P[:, 1] / u) / length, 0, 1))
    c.add((np.array(P), np.array(F), None), color, W, 60)
    e = np.array(P)[L:L + n] - [0, .004 * u, .006 * u]
    c.add(tube(e, .014 * u, 5), border, W, 60)


def shield(c, color="#8c2f23", trim=GOLD, size=.34, side="Left"):
    """Round shield strapped over the fist."""
    k = 1 if side == "Left" else -1
    o = c.grip[side] + c.X(k * .035, -.0, 0)
    R = rot(0, 0, -90 * k)
    pr = [(.001, -.035), (size * .98, -.03), (size, 0), (size * .8, .035), (size * .45, .06), (.001, .068)]
    c.add(place(lathe(pr, 18), R, o, c.u), color, side + "Hand", 50)
    c.add(place(ring((0, 0, 0), size, size, .02, n=18), R, o, c.u), trim, side + "Hand")
    c.add(place(ball((0, .07, 0), (.075, .045, .075), 10), R, o, c.u), trim, side + "Hand")
    for i in range(6):
        a = np.pi * i / 3
        c.add(place(ball((np.cos(a) * size * .66, .048, np.sin(a) * size * .66), (.022, .018, .022), 6), R, o, c.u), trim, side + "Hand")


def drum(c, color="#a4371f", trim=GOLD):
    """Barrel war drum slung in front of the waist."""
    o, R = c.X(0, .97, .30 + .12 * c.s["belly"]), rot(0, 0, 90)
    pr = [(.001, -.20), (.115, -.20), (.13, -.19), (.165, 0), (.13, .19), (.115, .20), (.001, .20)]
    c.add(place(lathe(pr, 14), R, o, c.u), color, "Spine", 50)
    for s in (1, -1):
        c.add(place(lathe([(.001, .198), (.118, .198), (.118, .206), (.001, .206)], 14), R @ rot(0 if s > 0 else 180, 0, 0), o, c.u), "#f1e2c0", "Spine", 50, .7)
        c.add(place(ring((0, s * .185, 0), .13, .13, .014, n=14), R, o, c.u), trim, "Spine")
    p = on_body(c, [c.X(.20 * np.cos(a) * .8, 1.14 + .22 * np.sin(a), -.14 if False else .14) for a in np.linspace(.0, np.pi, 9)], .008)
    c.add(tube(p, .013 * c.u, 5), "#5a3018", c.follow(c.body, .05), 60)


def extra_head(c, name, spec, at, yaw=0, scale=1., budget=850, dress=None):
    """A lighter copy of a head on its own bone, beside the main one."""
    from .body import Humanoid
    h = Humanoid(**{**c.s, **spec, "budget": budget, "only_head": True, "lite": True})
    if dress:
        dress(h)
    m = h.build()
    o = c.h(*at)
    R = rot(0, yaw, 0)
    m.P = (m.P - h.hc) @ R.T * scale + o
    m.N = m.N @ R.T
    c.rig.add(name, "Head", o)
    m.C = np.array([c.pal(x) for x in h.pal.colors])[m.C]
    c.extras.append((m, name))
