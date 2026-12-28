"""Birds: their own skeleton, weights and flying poses."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from .body import Figure
from .field import rot
from .pose import FPS, swing, bake
from .sculpt import smoothstep
from .sculptfig import SculptFigure, limb

FLAT = (30, 20, 26)  # how far each wing piece points up in the sculpt, degrees
BASE = dict(at=(0, 0, 0), body=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), wp=(40, 0, 0), flap=(0, 0, 0), sweep=(0, 0, 0), leg=(0, 0, 0), claw=(0, 0, 0), tilt=(0, 0, 0))


class Bird(SculptFigure):
    def __init__(self, body, height, j):
        Figure.__init__(self, height=height, budget=20000)
        self.H, self.part, self.j = height, body, j
        self.parts, self.used, self.halfway = [], 0, []
        r = self.rig
        X = lambda n, k=1: np.array(j[n]) * [k, 1, 1] * height
        for n, p in (("Hips", None), ("Spine", "Hips"), ("Chest", "Spine"), ("Neck", "Chest"), ("Head", "Neck")):
            r.add(n, p, X(n))
        for side, k in (("Left", 1), ("Right", -1)):
            for n, p in (("Wing1", "Chest"), ("Wing2", side + "Wing1"), ("Wing3", side + "Wing2"), ("UpperLeg", "Hips"), ("Foot", side + "UpperLeg"), ("Toes", side + "Foot")):
                r.add(side + n, p, X(n, k))
        r.chain("Tail", "Hips", [X("Tail"), (X("Tail") + X("TailTip")) / 2, X("TailTip")], stiff=.3, damp=.7)
        self.u = height * .5

    def animate(self, clips):
        return {n: bake(self.rig, *self.pose(keys, loop)) for n, (loop, keys) in clips.items()}

    def pose(self, keys, loop):
        cur, rows, times = dict(BASE), [], []
        for t, d in keys:
            assert not set(d) - set(BASE), d
            cur = {**cur, **d}
            rows.append(cur)
            times.append(t)
        if loop:
            rows[-1] = rows[0]
        n = max(int(round(times[-1] * FPS)), 2) + 1
        x = np.linspace(0, times[-1], n)
        q = {}
        for k in BASE:
            Y = np.array([r[k] for r in rows], float)
            q[k] = CubicSpline(times, Y, bc_type="periodic")(x) if loop and len(times) > 2 else PchipInterpolator(times, Y)(x)
        r, I = self.rig, self.rig.index
        rest, nb = np.array(r.pos), len(r.names)
        G, T = np.zeros((n, nb, 3, 3)), np.zeros((n, nb, 3))
        for f in range(n):
            g = {k: v[f] for k, v in q.items()}
            done = set()

            def put(b, R):
                i, p = I[b], r.parent[I[b]]
                G[f, i], T[f, i] = R, rest[i] + g["at"] * self.H if p < 0 else T[f, p] + G[f, p] @ (rest[i] - rest[p])
                done.add(b)
            p, yaw, roll = g["body"]
            turn = rot(0, yaw, 0) @ rot(0, 0, roll)
            put("Hips", turn @ rot(p, 0, 0))
            put("Spine", turn @ rot(p * 1.0, 0, 0))
            put("Chest", turn @ rot(p * .95, 0, 0))
            put("Neck", turn @ rot(p * .55, 0, 0) @ rot(*g["neck"]))
            put("Head", turn @ rot(p * .12, 0, 0) @ rot(*g["head"]))
            for side, k in (("Left", 1), ("Right", -1)):
                for i in range(3):
                    # flap: up and down, sweep: back, wp: 0 feathers hang down .. 90 feathers point back; tilt: one wing more than the other
                    a = g["flap"][i] + k * g["tilt"][i]
                    put(f"{side}Wing{i + 1}", turn @ rot(0, 0, k * a) @ rot(0, k * g["sweep"][i], 0) @ rot(g["wp"][0] + g["wp"][1] * i, 0, 0) @ rot(0, 0, -k * FLAT[i]))
                l = turn @ rot(p, 0, 0) @ rot(g["leg"][0] + k * g["leg"][1], 0, k * g["leg"][2])
                put(side + "UpperLeg", l)
                put(side + "Foot", l @ rot(g["claw"][0], 0, 0))
                put(side + "Toes", l @ rot(g["claw"][0] + g["claw"][1], 0, 0))
            for b in r.names:
                if b not in done:
                    put(b, G[f, r.parent[I[b]]])
        swing(r, G, T, loop, self.u)
        return G, T


def weights(P, c):
    """Which bones move which part of the bird, from the sculpt's own coordinates."""
    r, j = c.rig, c.j
    W = np.zeros((len(P), len(r.names)))
    s, y, z = P.T
    x = np.abs(s)

    def put(b, w):
        W[:, r.index[b]] += w
    tail = smoothstep(.02, -.05, z) * smoothstep(.33, .27, y) * (x < .26)
    wing = np.where(y > .5, smoothstep(.135, .19, x), smoothstep(.135, .155, x) * (y > .24)) * (1 - tail)
    pieces = limb(x, [j["Wing2"][0] + .02, j["Wing3"][0]], .05)
    for side, k in (("Left", 1), ("Right", -1)):
        for i, w in enumerate(pieces):
            put(f"{side}Wing{i + 1}", wing * (s * k > 0) * w)
    body = (1 - wing) * (1 - tail)
    t = np.clip((.31 - y) / .24, 0, 1)
    put("Tail1", tail * (1 - smoothstep(.3, .7, t)))
    put("Tail2", tail * smoothstep(.3, .7, t))
    head = body * smoothstep(j["Head"][1] - .04, j["Head"][1] + .03, y)
    neck = body * smoothstep(j["Neck"][1] - .05, j["Neck"][1] + .04, y) - head
    put("Head", head)
    put("Neck", neck)
    body = body - head - neck
    leg = body * smoothstep(.30, .19, y) * smoothstep(.0, .025, np.where(y < .2, 1, x))
    foot = leg * smoothstep(j["Foot"][1] + .015, j["Foot"][1] - .015, y)
    toe = leg * smoothstep(j["Toes"][1] + .02, j["Toes"][1] - .005, y)
    for side, k in (("Left", 1), ("Right", -1)):
        m = smoothstep(-.01, .01, s * k)
        put(side + "UpperLeg", (leg - foot) * m)
        put(side + "Foot", (foot - toe) * m)
        put(side + "Toes", toe * m)
    body = body - leg
    a, b, d = limb(y, [j["Spine"][1], j["Chest"][1]], .04)
    for n, w in (("Hips", a), ("Spine", b), ("Chest", d)):
        put(n, body * w)
    return np.maximum(W, 0) + 1e-9


# --- moves: heights in body heights above the ground ------------------------
UP, DOWN = (38, 30, 14), (-24, -34, -48)
HOVER = dict(at=(0, .17, 0), body=(22, 0, 0), neck=(-4, 0, 0), head=(2, 0, 0), wp=(48, 0, 0), flap=UP, sweep=(4, 6, 10), leg=(20, 6, 0), claw=(15, 10, 0))


def beat(s, T, up=UP, down=DOWN, bob=.035, n=1, **more):
    """n wing beats: quick down, slower up, tips trailing behind."""
    x, y, z = s["at"]
    mid1 = tuple((a * .45 + b * .55) + d for a, b, d in zip(up, down, (-6, 6, 30)))
    mid2 = tuple((a * .5 + b * .5) + d for a, b, d in zip(up, down, (8, -8, -26)))
    keys = []
    for i in range(n):
        o = T * i / n
        keys += [(o, {**s, "flap": up}), (o + T / n * .22, dict(flap=mid1, at=(x, y + bob * .2, z))), (o + T / n * .45, dict(flap=down, at=(x, y + bob, z))), (o + T / n * .72, dict(flap=mid2, at=(x, y + bob * .5, z)))]
    return True, keys + [(T, {**s, "flap": up})]


def seq(s, *keys):
    return False, [(0, s)] + [(t, s if d is None else d) for t, d in keys]


def moves():
    s = HOVER
    fly = dict(s, at=(0, .20, 0), body=(58, 0, 0), neck=(-6, 0, 0), wp=(74, 0, 0), leg=(38, 4, 0), claw=(25, 20, 0), sweep=(8, 12, 18))
    lie = dict(at=(0, -.215, 0), body=(82, 0, 0), neck=(20, 10, 0), head=(38, 24, 10), wp=(86, 0, 0), flap=(-22, -20, -16), sweep=(14, 20, 26), leg=(18, 6, 8), claw=(42, 0, 0), tilt=(0, 0, 0))
    a = dict(idle=beat(s, .9), walk=beat(fly, .7, bob=.03))
    # rears up and rakes with both feet
    a["attack_1"] = seq(s, (.14, dict(at=(0, .30, -.06), body=(-6, 0, 0), flap=(55, 48, 30), leg=(-10, 0, 0), claw=(35, 20, 0), neck=(10, 0, 0))),
                        (.27, dict(at=(0, .20, .20), body=(-34, 0, 0), flap=(10, 0, -20), wp=(20, 0, 0), leg=(-52, 8, 0), claw=(-12, -30, 0), neck=(24, 0, 0), head=(14, 0, 0))),
                        (.36, dict(at=(0, .15, .24), body=(-28, 0, 0), flap=(-14, -26, -40), leg=(-40, 10, 0), claw=(10, 35, 0))), (.62, None))
    # draws the head back, then stabs with the beak
    a["attack_2"] = seq(s, (.13, dict(at=(0, .20, -.08), body=(2, 0, 0), neck=(-30, 0, 0), head=(6, 0, 0), flap=(50, 40, 20))),
                        (.24, dict(at=(0, .15, .20), body=(52, 0, 0), neck=(26, 0, 0), head=(22, 0, 0), flap=(8, -6, -30), sweep=(16, 22, 28))),
                        (.31, dict(at=(0, .14, .21), neck=(30, 0, 0), head=(30, 0, 0), flap=(-16, -28, -40))), (.54, None))
    # climbs, folds the wings and dives claws first
    a["attack_3"] = seq(s, (.18, dict(at=(0, .28, -.05), flap=(-26, -36, -46), body=(8, 0, 0))),
                        (.36, dict(at=(0, .62, -.08), body=(-4, 0, 0), flap=(58, 52, 40), wp=(30, 0, 0), leg=(10, 0, 0))),
                        (.50, dict(at=(0, .52, .06), body=(48, 0, 0), flap=(44, 24, 0), sweep=(38, 52, 64), wp=(66, 0, 0), leg=(-60, 4, 0), claw=(-10, -20, 0))),
                        (.64, dict(at=(0, .10, .30), body=(20, 0, 0), flap=(40, 34, 20), sweep=(26, 34, 40), leg=(-72, 8, 0), claw=(-10, -35, 0), neck=(10, 0, 0), head=(16, 0, 0))),
                        (.74, dict(at=(0, .10, .30), flap=(-8, -20, -36), sweep=(6, 10, 14), claw=(10, 30, 0))), (1.05, None))
    gust = lambda t, z: [(t, dict(at=(0, .34, z - .02), body=(18, 0, 0), flap=(64, 58, 44), sweep=(-6, -4, 0), wp=(34, 0, 0))),
                         (t + .16, dict(at=(0, .38, z), body=(30, 0, 0), flap=(-6, -2, 20), sweep=(-22, -26, -24), wp=(20, 0, 0))),
                         (t + .24, dict(at=(0, .40, z), body=(26, 0, 0), flap=(-34, -46, -58), sweep=(-28, -34, -36)))]
    a["magic"] = seq(s, (.22, dict(at=(0, .10, -.04), flap=(-26, -36, -46), body=(30, 0, 0), neck=(6, 0, 0))), *gust(.50, 0), *gust(.95, .02), *gust(1.40, .04), (2.05, None))
    a["jump"] = seq(s, (.10, dict(at=(0, .13, 0), flap=(52, 44, 26))), (.26, dict(at=(0, .28, 0), body=(6, 0, 0), flap=(-34, -46, -56), leg=(34, 0, 0))),
                    (.44, dict(at=(0, .30, 0), body=(24, 0, 0), flap=(24, 18, 6))), (.66, dict(flap=(20, 14, 2))), (.82, dict(at=(0, .15, 0), flap=(-20, -30, -40), body=(12, 0, 0))), (1.0, None))
    a["hurt"] = seq(s, (.08, dict(at=(0, .20, -.10), body=(-18, 0, 8), neck=(-14, 0, 0), head=(-20, 14, 0), flap=(44, 56, 50), tilt=(10, 12, 16), leg=(-20, 14, 0))),
                    (.19, dict(at=(0, .13, -.09), body=(30, 0, 5), neck=(12, 0, 0), head=(22, 8, 0), flap=(-8, -20, -34))), (.42, None))
    fall = [(.12, dict(at=(0, .24, -.10), body=(-20, 0, 10), head=(-20, 0, 0), flap=(50, 60, 54), tilt=(8, 12, 12))),
            (.34, dict(at=(0, .06, -.04), body=(46, 0, 12), flap=(52, 48, 36), head=(26, 10, 0), leg=(0, 0, 0))),
            (.48, dict(lie, flap=(16, 24, 26))), (.58, dict(lie, at=(0, -.205, 0), flap=(-20, -8, 0)))]
    a["knocked_down"] = seq(s, *fall, (.72, lie), (.85, lie))
    a["dead"] = seq(s, *fall, (.72, dict(lie, head=(30, 10, 0))), (.95, dict(lie, head=(34, 16, 6))), (1.25, lie), (1.5, lie))
    a["get_up"] = False, [(0, lie), (.20, dict(lie, at=(0, -.15, 0), leg=(34, 6, 8), body=(66, 0, 0), neck=(-10, 0, 0), head=(0, 0, 0), flap=(26, 24, 16))),
                          (.42, dict(at=(0, .06, 0), body=(34, 0, 0), flap=(-10, -20, -34), wp=(56, 0, 0), leg=(10, 4, 0), claw=(10, 10, 0))),
                          (.62, dict(at=(0, .11, 0), flap=(56, 48, 30))), (.80, dict(at=(0, .20, 0), body=(16, 0, 0), flap=(-30, -40, -50))), (1.05, s)]
    return a
