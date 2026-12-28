"""Reusable clothes, hair and jewellery. Each function dresses one figure."""
import numpy as np
from .field import Field, rot
from .mesh import tube, ring, ball, lathe, place, plate

GOLD, GOLD2 = "#f0ac2b", "#c9781c"


def pleats(f, n, amp, y0, y1, u):
    def g(p):
        a = np.arctan2(p[:, 0], p[:, 2])
        k = np.clip((y1 * u - p[:, 1]) / ((y1 - y0) * u), 0, 1)
        return amp * u * k * np.sin(a * n + p[:, 1] / u * 5)
    f.disp.append(g)


def dhoti(c, color, border, hem=.21, loose=1.0, band=.055, folds=.011, top=.90):
    """Wrapped cloth, gathered at each leg, with a painted border."""
    u, lx, X, L = c.u, c.lx, c.X, c.s["legs"]
    B = c.s["belly"]
    f = Field()
    f.ell("Hips", X(0, .825, .0), np.array([.172 * c.s["waist"] ** .5 * (1.08 if c.s["female"] else 1), .10, .138 + .04 * B]) * u, .04 * u)
    f.cap("*UpperLeg", X(lx, .76, 0), X(lx + .012, .50, .012), .125 * L * u, .118 * L * loose * u, .05 * u)
    f.cap("*LowerLeg", X(lx + .014, .47, .012), X(lx + .02, hem + .07, -.01), .112 * L * loose * u, .088 * L * loose * u, .05 * u)
    f.ell("*UpperLeg", X(.09, .765, -.065), np.array([.115, .12, .105]) * u, .05 * u)
    f.ell("Hips", X(0, .60, .115), np.array([.055, .20, .035]) * u, .04 * u)

    def g(p):
        x = np.abs(p[:, 0]) - lx * u
        a = np.arctan2(x, p[:, 2])
        k = np.clip((.84 * u - p[:, 1]) / (.3 * u), 0, 1)
        return folds * u * k * np.sin(a * 9 + p[:, 1] / u * 9)
    f.disp.append(g)
    bc = c.pal(border)

    def then(m):
        m.paint(lambda P: (hem + band) * u - P[:, 1] + .004 * u * np.sin(P[:, 0] * 60 / u), bc)
    x = (lx + .19 * L * loose) * u
    c.add_soft(f, ((-x, (hem - .06) * u, -.26 * u), (x, top * u + .04 * u, (.28 + .1 * B) * u)), .024 * u, color, .03 * u, then=then, share=2.2)
    c.hidden = lambda P: (f(P) < .035 * u) & (P[:, 1] > (hem + .07) * u) & (P[:, 1] < .87 * u) & (np.abs(P[:, 0]) < .4 * u)
    c.cloth = f
    return f


def skirt(c, color, border, hem=.10, flare=.25, band=.05, folds=14, top=.88):
    """Long skirt following both legs."""
    u, X = c.u, c.X
    f = Field()
    f.ell("Hips", X(0, .82, 0), np.array([.18, .10, .14]) * u, .05 * u)
    f.cap("*UpperLeg", X(.07, .75, 0), X(.085, .45, 0), .125 * u, (.09 + flare * .28) * u, .12 * u)
    f.cap("*LowerLeg", X(.085, .45, 0), X(.10, hem + .02, -.01), (.09 + flare * .28) * u, (.08 + flare * .48) * u, .12 * u)
    f.items.append((lambda p: p[:, 1] - hem * u, "&", 0, "Hips"))
    pleats(f, folds, .012, hem, .75, u)
    call = Field.__call__
    f.__class__ = type("Cut", (Field,), {"__call__": lambda s, p: np.maximum(_uncut(s, p), hem * u - p[:, 1])})
    f.items.pop()

    def _uncut(s, p):
        return call(s, p)
    bc = c.pal(border)

    def then(m):
        m.paint(lambda P: (hem + band) * u - P[:, 1], bc)
        m.paint(lambda P: np.minimum(P[:, 1] - (hem + band * 1.45) * u, (hem + band * 1.75) * u - P[:, 1]), bc)
    x = (.20 + flare * .55) * u
    c.add_soft(f, ((-x, (hem - .03) * u, -x), (x, (top + .06) * u, x)), .026 * u, color, .09 * u, then=then, share=2.4)
    c.hidden = lambda P: (f(P) < .035 * u) & (P[:, 1] > (hem + .07) * u) & (P[:, 1] < .87 * u) & (np.abs(P[:, 0]) < .4 * u)
    c.cloth = f
    return f


def conform(fields, pts, lift):
    """Fit points onto whatever is outermost there."""
    P = np.asarray(pts, float)
    for _ in range(10):
        d = np.array([f(P) for f in fields])
        k = d.argmin(0)
        g = np.array([f.grad(P) for f in fields])[k, np.arange(len(P))]
        g[:, 1] = 0
        g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
        P = P - (d.min(0) - lift)[:, None] * g * .7
    return P


def band(c, fields, centre, R, rx, rz, r, color, bone, lift=0., n=22, squash=1.):
    """A ring that hugs the surface under it."""
    a = 2 * np.pi * np.arange(n) / n
    p = np.stack([rx * np.cos(a), 0 * a, -rz * np.sin(a)], 1) @ np.asarray(R).T + centre
    p = conform(fields, p, lift)
    c.add(tube(p, np.full((n, 2), [r * 1.1, r * squash * 1.1]), 4, up=(0, 1, 0), closed=True), color, bone)
    return p


def belt(c, color=GOLD, gem="#d42a3a", y=.872, r=.024, wide=1.0):
    X, u, s = c.X, c.u, c.s
    B = s["belly"]
    rx, rz = (.168 * s["waist"] ** .5 * wide * (1.06 if s["female"] else 1) + .035 * B), (.133 * wide + .10 * B)
    for dy, k in ((0, 1.), (-.034, .62)):
        p = band(c, [c.body] + ([c.cloth] if hasattr(c, "cloth") else []), X(0, y + dy, .02 * B), np.eye(3), rx * u, rz * u, r * k * u, color if k == 1 else GOLD2, "Hips", r * .35 * u, 24)
        z = max(p[:, 2].max() / u, z) if dy else p[:, 2].max() / u
    c.add(ball(X(0, y - .008, z + .012), np.array([.05, .046, .024]) * u, 12), color, "Hips")
    c.add(ball(X(0, y - .008, z + .03), np.array([.027, .025, .016]) * u, 10), gem, "Hips", 180, .7)


def cloth_strip(c, name, parent, pts, color, width=.05, thick=.009, border=None, up=(0, 0, 1), stiff=.16, flare=1.35):
    """Hanging cloth that swings."""
    u = c.u
    pts = [np.asarray(p, float) for p in pts]
    bones = c.rig.chain(name, parent, pts, stiff=stiff, gravity=.0015)
    from scipy.interpolate import CubicSpline
    t = np.linspace(0, 1, len(pts))
    x = np.linspace(0, 1, 3 * len(pts))
    path = CubicSpline(t, np.array(pts))(x)
    wd = width * (.55 + (flare - .55) * x) * u
    R = np.stack([wd, np.full(len(x), thick * u)], 1)
    c.add(tube(path, R, 6, up=up), color, lambda P, tt: c.rig.along(bones, tt), 50)
    if border:
        e = path[-2:] + np.array([0, -.002, 0])
        c.add(tube(np.stack([path[-1] + (path[-2] - path[-1]) * .55, path[-1] * 1.0 + (path[-1] - path[-2]) * .12]),
                   np.stack([wd[-2:] * 1.06, np.full(2, thick * 1.5 * u)], 1), 6, up=up), border, bones[-1], 50)
    return bones


def armband(c, bone, x, r, color=GOLD, gem=None, wide=.022, both=True, sides=8):
    """Ring round an arm; x measured along the arm from the shoulder joint."""
    u = c.u
    b = c.s["bulk"]

    def one(side, k):
        o = c.X(k * (c.sx + x), 1.312, -.02)
        c.add(ring(o, r * b * u, r * b * u, wide * u, rot(0, 0, 90), n=18, sides=6, squash=.55), color, side + bone)
        if gem:
            c.add(ball(o + [0, (r * b + .014) * u, .0], np.array([.024, .018, .024]) * u, 8), gem, side + bone, 180, .7)
    c.both(one) if both else one("Right", -1)


def bracer(c, color, trim=GOLD, gem=None, x0=.285, x1=.425, r0=.076, r1=.06):
    u, b = c.u, c.s["bulk"]

    def one(side, k):
        pr = [(0, 0), (r0 * b, 0), (r0 * b + .008, .012), (r0 * b * .97, .02), ((r0 + r1) / 2 * b, (x1 - x0) / 2), (r1 * b + .004, x1 - x0 - .02), (r1 * b + .014, x1 - x0 - .008), (r1 * b, x1 - x0), (0, x1 - x0)]
        c.add(place(lathe(pr[1:3] + pr[4:8], 12), rot(0, 0, -90 * k), c.X(k * (c.sx + x0), 1.312, -.018), u), color, side + "LowerArm", 50)
        for x, r in ((x0 + .006, r0), (x1 - .006, r1)):
            c.add(ring(c.X(k * (c.sx + x), 1.312, -.018), (r * b + .004) * u, (r * b + .004) * u, .012 * u, rot(0, 0, 90), n=16, sides=5), trim, side + "LowerArm")
        if gem:
            m = (x0 + x1) / 2
            c.add(ball(c.X(k * (c.sx + m), 1.312 + (r0 + r1) / 2 * b, -.018), np.array([.03, .02, .03]) * u, 9), trim, side + "LowerArm")
            c.add(ball(c.X(k * (c.sx + m), 1.322 + (r0 + r1) / 2 * b, -.018), np.array([.019, .02, .019]) * u, 8), gem, side + "LowerArm", 180, .7)
    c.both(one)


def anklets(c, color=GOLD, y=.165, r=.062, wide=.018, double=True):
    u, L = c.u, c.s["legs"] ** .6
    for dy in ((0, .03) if double else (0,)):
        c.both(lambda side, k: c.add(ring(c.X(k * (c.lx + .019), y + dy, -.018), r * L * u, r * L * u, wide * u, n=16, sides=6, squash=.8), color, side + "LowerLeg"))


def pauldron(c, color, trim=GOLD, gem=None, size=1.0, layers=2, both=True):
    """Chunky layered shoulder guard."""
    u, b = c.u, c.s["bulk"]

    def one(side, k):
        for i in range(layers):
            z = size * (1 - .16 * i)
            a = np.linspace(.12, 1.25, 4)
            pr = [(np.sin(t) * .135 * z * b, np.cos(t) * .105 * z * b) for t in a][::-1]
            pr = [(pr[0][0] * .9, pr[0][1])] + pr
            R = rot(0, 0, -k * (18 + 30 * i))
            o = c.X(k * (c.sx + .01 + .045 * i * size), 1.322 + .018 - .022 * i, -.02)
            c.add(place(lathe(pr, 14), R, o, u), color, side + "UpperArm", 60)
            rr = np.sin(1.25) * .135 * z * b
            c.add(ring(o + R @ np.array([0, np.cos(1.25) * .105 * z * b, 0]) * u, rr * u, rr * u, .013 * u, R, n=18, sides=5), trim, side + "UpperArm")
        if gem:
            R = rot(0, 0, -k * 18)
            o = c.X(k * (c.sx + .01), 1.34, -.02) + R @ np.array([0, .105 * size * b, 0]) * u
            c.add(ball(o, np.array([.034, .02, .034]) * u, 10), trim, side + "UpperArm")
            c.add(ball(o + R @ [0, .012 * u, 0], np.array([.022, .02, .022]) * u, 8), gem, side + "UpperArm", 180, .7)
    c.both(one) if both else one("Left", 1)


def on_body(c, pts, lift=.012):
    """Push points out to sit just above the skin."""
    P = np.asarray(pts, float)
    for _ in range(12):
        P = P - (c.body(P) - lift * c.u)[:, None] * c.body.grad(P) * .8
    return P


def necklace(c, drop=.13, width=.12, r=.012, color=GOLD, gem=None, beads=0, bead_r=.017, start=1.375):
    """A loop round the neck resting on the chest."""
    X, u = c.X, c.u
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    front = np.clip(np.cos(a), 0, 1)
    pts = np.stack([np.sin(a) * width * u, (start - .03 * (1 - front) - drop * front ** 1.6) * u, np.cos(a) * .10 * u], 1)
    P = on_body(c, pts, r / 1.6)
    w = c.follow(c.body, .05)
    if beads:
        from scipy.interpolate import interp1d
        Q = np.vstack([P, P[:1]])
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        at = interp1d(d, Q, axis=0)(np.linspace(0, d[-1], beads, endpoint=False))
        for p in at:
            c.add(ball(p, bead_r * u, 5), color, w, 180)
    else:
        c.add(tube(P, r * u, 6, closed=True), color, w)
    if gem:
        p = P[0]
        c.add(ball(p + [0, -.012 * u, .006 * u], np.array([.036, .036, .016]) * u, 12), GOLD, "UpperChest")
        c.add(ball(p + [0, -.012 * u, .018 * u], np.array([.022, .022, .014]) * u, 10), gem, "UpperChest", 180, .7)


def cross_strap(c, color, width=.026, side=1, r=.008):
    """Strap or sacred thread from the left shoulder to the right hip."""
    X, u = c.X, c.u
    a = np.linspace(0, 2 * np.pi, 34, endpoint=False)
    sx = c.s["shoulders"]
    pts = np.stack([side * (.035 + .115 * np.cos(a)) * sx * u, (1.135 + .235 * np.cos(a)) * u, .14 * np.sin(a) * u], 1)
    P = on_body(c, pts, r)
    N = c.body.grad(P)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    V = np.cross(T, N)
    ring_ = np.stack([P + V * width * u - N * .004 * u, P + V * width * u * .8 + N * r * u, P - V * width * u * .8 + N * r * u, P - V * width * u - N * .004 * u], 1)
    n = len(P)
    F = []
    for i in range(n):
        j = (i + 1) % n
        for q in range(4):
            w = (q + 1) % 4
            F += [(i * 4 + q, j * 4 + w, i * 4 + w), (i * 4 + q, j * 4 + q, j * 4 + w)]
    F = np.array(F)
    Q = ring_.reshape(-1, 3)
    e = Q[F]
    if (np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]) * np.repeat(N, 8, 0)).sum() < 0:
        F = F[:, ::-1]
    c.add((Q, F, np.zeros(len(Q))), color, c.follow(c.body, .05), 50)


def hair_cap(c, color, front=.10, length=.0, topknot=None, volume=1.0, strands=.006, low=-.12):
    """Hair mass with combed grooves; the face stays clear."""
    h, hs = c.h, c.hs
    f = Field()
    r = np.array([.172, .165, .182]) * volume
    f.ell("Head", h(0, .052, -.028), r * hs, .03 * hs)
    f.ell("Head", h(0, low + .04, -.10), np.array([.13, .13, .085]) * volume * hs, .06 * hs)
    if topknot:
        ty, tr = topknot
        f.ell("Head", h(0, ty, -.03), np.array([tr, tr * .95, tr]) * hs, .015 * hs)
        f.ell("Head", h(0, ty + tr * .9, -.035), np.array([tr * .62, tr * .55, tr * .62]) * hs, .012 * hs)
    f.ell("Head", h(0, -.075, .165), np.array([.138, front + .10, .155]) * hs, .025 * hs, "-")
    for k in (1, -1):
        f.ell("Head", h(k * .19, -.03, .03), np.array([.055, .07, .06]) * hs, .02 * hs, "-")

    def g(p):
        q = (p - c.hc) / hs
        a = np.arctan2(q[:, 0], q[:, 2] + .03)
        b = np.arctan2(q[:, 1] - .05, np.hypot(q[:, 0], q[:, 2]))
        return strands * hs * np.sin(a * 16 + 3 * np.sin(b * 3))
    f.disp.append(g)
    c.add_soft(f, (h(-.24, -.26, -.27), h(.24, .55 if topknot else .30, .20)), .0225 * hs, color, .02 * hs, share=1.5)
    c.covered = lambda P: f(P) < -.012 * hs
    c.hair = f
    return f


def lock(c, name, pts, r, color, stiff=.14, sides=7, flat=.7, parent="Head", tip=.12):
    """One thick hair lock that swings; pts in head space."""
    P = [c.h(*p) for p in pts]
    bones = c.rig.chain(name, parent, P, stiff=stiff, gravity=.001)
    from scipy.interpolate import CubicSpline
    x = np.linspace(0, 1, 3 * len(P))
    path = CubicSpline(np.linspace(0, 1, len(P)), np.array(P))(x)
    w = r * c.hs * np.where(x < .3, .75 + .25 * x / .3, 1 - (1 - tip) * (np.clip(x - .3, 0, 1) / .7) ** 1.6)
    c.add(tube(path, np.stack([w, w * flat], 1), sides), color, lambda Q, t: c.rig.along(bones, t), 60)


def earrings(c, color=GOLD, r=.026, gem=None, x=.155, y=-.085):
    for k in (1, -1):
        c.add(ring(c.h(k * x, y, .0), r * c.hs, r * c.hs, .0095 * c.hs, rot(90, 0, 0) @ rot(0, 0, 0), n=14, sides=5), color, "Head")
        if gem:
            c.add(ball(c.h(k * x, y - r - .012, .0), .015 * c.hs, 7), gem, "Head", 180, .65)


def crown(c, color=GOLD, gem="#d42a3a", trim=GOLD2, h=.20, r=.165, y=.10, points=0, tiers=2):
    """Tall domed crown (kirita)."""
    hs = c.hs
    o = c.h(0, y, -.02)
    R = rot(-8, 0, 0)
    pr = [(r * .9, -.01), (r * 1.06, 0), (r * 1.10, .025), (r * 1.02, .05)]
    for i in range(tiers):
        a, b = 1 - i * .26, .05 + (h - .05) * i / tiers
        n = (h - .05) / tiers
        pr += [(r * a, b + .004), (r * (a - .04), b + n * .55), (r * (a - .16), b + n * .92), (r * (a - .13), b + n)]
    pr += [(r * .22, h + .015), (r * .26, h + .035), (r * .12, h + .055), (0.001, h + .085)]
    c.add(place(lathe(pr, 20), R, o, hs), color, "Head", 45)
    c.add(place(ring((0, .028, 0), r * 1.1, r * 1.1, .014, n=22, sides=5), R, o, hs), trim, "Head")
    c.add(place(plate([(0, -.055), (.05, -.03), (.06, .02), (.028, .06), (0, .12), (-.028, .06), (-.06, .02), (-.05, -.03)], .03, .8), R, o + R @ np.array([0, .06, r * 1.07]) * hs, hs), color, "Head", 30)
    c.add(place(ball((0, .055, r * 1.07 + .016), (.024, .03, .015), 10), R, o, hs), gem, "Head", 180, .7)
    for k in range(1, points + 1):
        for s in (1, -1):
            a = np.radians(38 * k) * s
            Q = R @ rot(0, np.degrees(a), 0)
            c.add(place(plate([(0, -.04), (.034, -.02), (.026, .03), (0, .085), (-.026, .03), (-.034, -.02)], .024, .8), Q, o + Q @ np.array([0, .05, r * 1.07]) * hs, hs), color, "Head", 30)


def headband(c, color=GOLD, gem="#d42a3a", y=.118, r=.013):
    hs = c.hs
    p = band(c, [c.head] + ([c.hair] if hasattr(c, "hair") else []), c.h(0, y, -.02), rot(-10, 0, 0), .15 * hs, .15 * hs, r * hs, color, "Head", r * .3 * hs, 24, 1.5)
    if gem:
        f = p[p[:, 2].argmax()]
        c.add(ball(f + np.array([0, .008, .004]) * hs, np.array([.027, .036, .014]) * hs, 10), color, "Head")
        c.add(ball(f + np.array([0, .008, .015]) * hs, np.array([.017, .024, .013]) * hs, 8), gem, "Head", 180, .7)


def on_head(c, pts, lift):
    """Push head-space points straight onto the face."""
    P = np.array([c.h(*p) for p in pts])
    for _ in range(12):
        P[:, 2] -= (c.head(P) - lift * c.hs) * .8
    return P


def forehead_mark(c, kind, color="#ffffff", color2="#e23b2e"):
    """Raised mark: 'vaishnava' (U with a centre line), 'shaiva' (three bars) or 'bindi'."""
    def line(pts, r, col, taper=False):
        w = np.full(len(pts), r) * (np.linspace(.45, 1, len(pts)) if taper else 1)
        c.add(tube(on_head(c, pts, .001), np.stack([w, w * .45], 1) * c.hs, 5), col, "Head", 180, .7)
    if kind == "vaishnava":
        t = np.linspace(-1, 1, 11)
        line([(.0165 * np.sign(x) * min(abs(x) * 2.2, 1) * (1 + .25 * abs(x)), .048 + .062 * max(abs(x) - .3, 0) / .7, .14) for x in t], .0042, color)
        line([(0, y, .14) for y in np.linspace(.058, .108, 5)], .0042, color2, True)
    elif kind == "shaiva":
        for y, w in ((.060, .036), (.078, .043), (.096, .043)):
            line([(x, y, .14) for x in np.linspace(-w, w, 6)], .0046, color)
        line([(0, .070, .14), (0, .078, .14), (0, .086, .14)], .010, color2)
    else:
        p = on_head(c, [(0, .066, .14)], .001)[0]
        c.add(ball(p, np.array([.0125, .0125, .005]) * c.hs, 9), color2, "Head", 180, .7)
