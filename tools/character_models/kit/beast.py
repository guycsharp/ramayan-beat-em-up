"""Four-legged animals. They use the humanoid bone names: arms are front legs, legs are hind legs."""
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator, CubicSpline
from .body import Figure
from .field import rot
from .pose import FPS, two_bone, swing, bake
from .steady import Steady, limb, LEG
from .sculpt import smoothstep
from .sculptfig import SculptFigure

LEGS = dict(fl=("Left", 1, "UpperArm", "LowerArm", "Hand"), fr=("Right", -1, "UpperArm", "LowerArm", "Hand"), hl=("Left", 1, "UpperLeg", "LowerLeg", "Foot"), hr=("Right", -1, "UpperLeg", "LowerLeg", "Foot"))
BASE = dict(at=(0, 0, 0), body=(0, 0, 0), bend=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), root=(0, 0, 0), **{k: (0, 0, 0) for k in LEGS}, **{k + "t": (0,) for k in LEGS}, loose=(0,), trunk=(0, 0), ear=(0,))


def face_front(b, yaw):
    """Turn the sculpt so that the animal looks along +z, then make it height 1 again."""
    R = rot(0, yaw, 0)
    b.P, b.N = b.P @ R.T, b.N @ R.T
    lo, up = b.P.min(0), b.P.max(0)
    b.P = (b.P - [(lo[0] + up[0]) / 2, lo[1], (lo[2] + up[2]) / 2]) / (up[1] - lo[1])


class Beast(SculptFigure):
    """j: joints as fractions of height, (x, y, z), x for the left side. Legs may differ left and right: give Left... and Right... names."""

    def __init__(self, body, height, j, tail=None, trunk=None):
        Figure.__init__(self, height=height, budget=20000)
        self.H, self.part, self.j = height, body, j
        self.parts, self.used, self.halfway = [], 0, []
        r = self.rig
        for n, p in (("Hips", None), ("Spine", "Hips"), ("Chest", "Spine"), ("UpperChest", "Chest"), ("Neck", "UpperChest"), ("Head", "Neck")):
            r.add(n, p, np.array(j[n], float) * height)
        for side, k in (("Left", 1), ("Right", -1)):
            X = lambda n: np.array(j[side + n] if side + n in j else np.array(j[n]) * [k, 1, 1], float) * height
            r.add(side + "Shoulder", "UpperChest", (X("UpperArm") + np.array(j["UpperChest"]) * height) / 2)
            for n, p in (("UpperArm", side + "Shoulder"), ("LowerArm", side + "UpperArm"), ("Hand", side + "LowerArm"), ("UpperLeg", "Hips"), ("LowerLeg", side + "UpperLeg"), ("Foot", side + "LowerLeg")):
                r.add(side + n, p, X(n))
            r.add(side + "Toes", side + "Foot", X("Foot") + np.array([0, -.03, .02]) * height)
        self.tail = r.chain("Tail", "Hips", [np.array(p) * height for p in tail], stiff=.2, damp=.8, gravity=.001) if tail else []
        self.trunk = []
        for i, p in enumerate(trunk or []):
            self.trunk.append(r.add(f"Trunk{i + 1}", self.trunk[-1] if i else "Head", np.array(p, float) * height))
        self.u = height

    def animate(self, clips):
        return {n: bake(self.rig, *self.pose(keys, loop)) for n, (loop, keys) in clips.items()}

    def pose(self, keys, loop):
        cur, rows, times = dict(BASE), [], []
        for t, d in keys:
            assert not set(d) - set(BASE), d
            cur = {**cur, **{k: v if isinstance(v, tuple) else (v,) for k, v in d.items()}}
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
        st = Steady(loop)
        for stage in ("bend", "done"):
            st.begin(stage)
            G, T = self._solve(q, n, st)
            st.end()
        swing(self.rig, G, T, loop, self.u * .5)
        return G, T

    def _solve(self, q, n, st):
        r, I, H = self.rig, self.rig.index, self.H
        rest, nb = np.array(r.pos), len(r.names)
        G, T = np.zeros((n, nb, 3, 3)), np.zeros((n, nb, 3))
        for f in range(n):
            g = {k: v[f] for k, v in q.items()}
            done = set()

            def put(b, R, p=None):
                i, a = I[b], r.parent[I[b]]
                G[f, i] = R
                T[f, i] = p if p is not None else rest[i] + g["at"] * H if a < 0 else T[f, a] + G[f, a] @ (rest[i] - rest[a])
                done.add(b)
            R = rot(*g["body"])
            put("Hips", R)
            for b in ("Spine", "Chest", "UpperChest"):
                R = R @ rot(*(g["bend"] / 3))
                put(b, R)
            N = R @ rot(*g["neck"])
            put("Neck", N)
            put("Head", N @ rot(*g["head"]))
            for i, b in enumerate(self.trunk):
                put(b, G[f, r.parent[I[b]]] @ rot(g["trunk"][0], g["trunk"][1], 0))
            for c, (side, k, a, b, e) in LEGS.items():
                if a == "UpperArm":
                    put(side + "Shoulder", R)
                pr = r.parent[I[side + a]]
                A = T[f, pr] + G[f, pr] @ (rest[I[side + a]] - rest[pr])
                p0, p1, p2 = (rest[I[side + v]] for v in (a, b, e))
                l1, l2 = np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1)
                s = np.clip(g["loose"][0], 0, 1)  # loose: the leg moves with the body instead of standing on the ground
                foot = (p2 + g[c] * [k, 1, 1] * H) * (1 - s) + (A + G[f, pr] @ (p2 - p0 + g[c] * [k, 1, 1] * H)) * s
                base = np.array([0, 0, 1. if a == "UpperArm" else -1.])
                pole = G[f, pr] @ base
                E, F, R1, R2 = limb(st, side + a, f, G[f, pr], (p0, p1, p2), base, A, foot, pole, LEG, two_bone)
                put(side + a, R1, A)
                put(side + b, R2, E)
                flat = rot(g[c + "t"][0], 0, 0)
                # from standing on the ground to moving with the body, by way of the shortest turn
                K = Rotation.from_matrix(G[f, pr]).as_rotvec() * s
                put(side + e, Rotation.from_rotvec(K).as_matrix() @ flat, F)
            for b in r.names:
                if b not in done:
                    put(b, G[f, r.parent[I[b]]])
            Rr = rot(*g["root"])
            G[f], T[f] = Rr @ G[f], T[f] @ Rr.T
        return G, T


def weights(leg_soft=.03, ends=None):
    """Every point follows the nearest bones. ends: where the head, feet and tail end, and how wide each bone's flesh is; body, skull: points kept off the legs, points kept on the head."""
    ends = ends or {}

    def go(P, c):
        r, H = c.rig, c.H
        X = lambda n: r[n] / H
        W = np.zeros((len(P), len(r.names)))
        seg = [("Hips", ends.get("rump", X("Hips")), X("Spine"), 1.), ("Spine", X("Spine"), X("Chest"), 1.), ("Chest", X("Chest"), X("UpperChest"), 1.), ("UpperChest", X("UpperChest"), X("Neck"), 1.),
               ("Neck", X("Neck"), X("Head"), ends.get("neck", .8)), ("Head", X("Head"), np.array(ends["nose"]), ends.get("head", .8))]
        if "crown" in ends:
            seg.append(("Head", X("Head"), np.array(ends["crown"]), ends.get("head", .8)))
        for s in ("Left", "Right"):
            for a, b in (("UpperArm", "LowerArm"), ("LowerArm", "Hand"), ("UpperLeg", "LowerLeg"), ("LowerLeg", "Foot")):
                seg.append((s + a, X(s + a), X(s + b), ends.get("leg", .55)))
            for a in ("Hand", "Foot"):
                seg.append((s + a, X(s + a), X(s + a) * [1, 0, 1] + [0, 0, .03], ends.get("leg", .55)))
        for names in (c.tail, c.trunk):
            for i, n in enumerate(names):
                e = X(names[i + 1]) if i + 1 < len(names) else X(n) + (X(n) - X(names[i - 1]))
                seg.append((n, X(n), e, ends.get("tail" if names is c.tail else "trunk", .4)))
        D = np.zeros((len(P), len(seg)))
        for i, (n, a, b, w) in enumerate(seg):
            d = b - a
            t = np.clip((P - a) @ d / (d @ d + 1e-9), 0, 1)
            D[:, i] = np.linalg.norm(P - a - t[:, None] * d, axis=1) / w
            if n.startswith(("Left", "Right")) and "Shoulder" not in n:  # a leg only moves its own side
                k = 1 if n.startswith("Left") else -1
                D[:, i] += np.clip(-k * (P[:, 0] - ends.get("mid", 0)) + .0, 0, None) * 6
        legs = np.array([n.startswith(("Left", "Right")) for n, *_ in seg])
        if "body" in ends:  # cloth and flanks that must not follow a leg
            D[np.ix_(ends["body"](P), legs)] += 9
        if "skull" in ends:  # ears, horns, tusks
            D[np.ix_(ends["skull"](P), np.array([n != "Head" for n, *_ in seg]))] += 9
        m = D.min(1, keepdims=True)
        K = np.exp(-((D - m) / leg_soft) ** 2 * .5)
        for i, s in enumerate(seg):
            W[:, r.index[s[0]]] += K[:, i]
        return W + 1e-9
    return go


# --- moves: distances in body heights ----------------------------------------
def seq(s, *keys):
    return False, [(0, s)] + [(t, s if d is None else d) for t, d in keys]


def gait(s, T, stride=.16, lift=.08, bob=.012, pairs=(0, .5, .5, 0), nod=4):
    """Legs step in pairs across the body."""
    keys = []
    for i in range(9):
        p = i / 8
        d = dict(s)
        for leg, o in zip(("fl", "fr", "hl", "hr"), pairs):
            q = (p + o) % 1
            z, y = (stride * (1 - 4 * q), 0) if q < .5 else (-stride * np.cos(np.pi * (q - .5) * 2), lift * np.sin(np.pi * (q - .5) * 2))
            d[leg] = (0, y, z)
            d[leg + "t"] = (28 * np.sin(np.pi * (q - .5) * 2) if q > .5 else 0,)
        c = np.cos(4 * np.pi * p)
        d["at"] = tuple(np.array(s.get("at", (0, 0, 0))) + [0, -bob - bob * c, 0])
        d["neck"] = tuple(np.array(s.get("neck", (0, 0, 0))) + [nod * c, 0, 0])
        d["body"] = tuple(np.array(s.get("body", (0, 0, 0))) + [0, 0, 1.5 * np.sin(2 * np.pi * p)])
        keys.append((T * p, d))
    return True, keys


def idle(s, T=2.2, **more):
    a = lambda k, v: tuple(np.array(s.get(k, (0, 0, 0))) + v)
    return True, [(0, s), (T * .5, {**s, "at": a("at", [0, -.012, 0]), "neck": a("neck", [4, 0, 0]), "head": a("head", [-2, 3, 0]), **more}), (T, s)]


def common(s, side=.24, drop=None):
    """hurt, fall on the side, stay there, stand up. side: half the width of the body, so it lies on the ground. drop: how far the hips come down."""
    drop = drop if drop is not None else .6 - side
    lie = dict(at=(-.05, -drop, 0), body=(0, 0, 86), bend=(4, 0, 0), neck=(16, 0, 0), head=(8, 0, 0), loose=1, fl=(.03, .06, .10), fr=(.02, .03, .03), hl=(.03, .06, -.02), hr=(.02, .02, -.08))
    fall = [(.12, dict(at=(0, .02, -.07), body=(-9, 0, 10), neck=(-22, 10, 0), head=(-10, 0, 0), fl=(.02, .08, .06), fr=(0, .05, .05), loose=0)),
            (.36, dict(lie, at=(-.05, -drop * .55, -.04), body=(0, 0, 58), neck=(-14, 0, 0))), (.50, lie), (.60, dict(lie, at=(-.05, -drop + .025, 0), body=(0, 0, 82)))]
    return dict(hurt=seq(s, (.08, dict(at=(0, -.02, -.05), body=(-4, 0, 4), neck=(-20, 14, 0), head=(-12, 8, 0))), (.20, dict(at=(0, -.03, -.03), neck=(8, 4, 0))), (.42, None)),
                knocked_down=seq(s, *fall, (.72, lie), (.85, lie)),
                dead=seq(s, *fall, (.72, lie), (1.0, dict(lie, neck=(22, 0, 0), head=(12, 0, 0))), (1.5, dict(lie, neck=(22, 0, 0), head=(12, 0, 0)))),
                get_up=(False, [(0, lie), (.28, dict(lie, at=(-.02, -drop * .35, 0), body=(0, 0, 40), neck=(-20, 0, 0), loose=0)), (.52, dict(at=(0, -.20, 0), body=(-8, 0, 8), neck=(-12, 0, 0), loose=0, fl=(0, 0, .04), fr=(0, 0, .02), hl=(0, 0, 0), hr=(0, 0, 0))),
                                (.78, dict(at=(0, -.05, 0), body=(6, 0, 0))), (1.05, s)]))
