"""Turns simple pose descriptions into bone rotations, with planted feet and aimed hands."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from .field import rot
from .steady import Steady, limb, arc, turn, angle, soft, directions, clear_of_shoulder, ARM, LEG, WRIST

FPS = 30
BASE = dict(
    root=(0, 0, 0), rp=(0, 0, 0), hip=(0, 0, 0), hr=(0, 0, 0), sp=(0, 0, 0), hd=(0, 0, 0),
    lh=(.15, -.9, .1), rh=(.15, -.9, .1), le=(.5, -.3, -.8), re=(.5, -.3, -.8), lw=(0, .3, 1), rw=(0, .3, 1),
    lf=(0, 0, 0), rf=(0, 0, 0), lt=(0, 8), rt=(0, 8), two=(0,), off=(-.3,))


def sample(keys, loop, extra=()):
    """keys: [(time, {part: value})]; parts not named keep their previous value."""
    cur = {**{k: v if isinstance(v, tuple) else (v,) for k, v in extra}, **BASE}
    rows, times = [], []
    for t, d in keys:
        bad = set(d) - set(cur)
        assert not bad, bad
        cur = {**cur, **{k: (v if isinstance(v, (tuple, list, np.ndarray)) else (v,)) for k, v in d.items()}}
        rows.append(cur)
        times.append(t)
    if loop:
        rows[-1] = rows[0]
    n = max(int(round(times[-1] * FPS)), 2) + 1
    x = np.linspace(times[0], times[-1], n)
    out = {}
    for k in cur:
        Y = np.array([r[k] for r in rows], float)
        out[k] = CubicSpline(times, Y, bc_type="periodic")(x) if loop and len(times) > 2 else PchipInterpolator(times, Y)(x)
    return out, n


def unit(v):
    return v / (np.linalg.norm(v) + 1e-9)


def frame(d, p):
    """Rotation whose X axis is d and whose Z axis leans towards p."""
    d = unit(d)
    z = p - d * (p @ d)
    z = unit(z) if np.linalg.norm(z) > 1e-4 else unit(np.cross(d, [.3, .2, 1]))
    return np.stack([d, np.cross(z, d), z], 1)


def two_bone(a, t, l1, l2, pole):
    d = t - a
    D = np.clip(np.linalg.norm(d), abs(l1 - l2) + 1e-3, (l1 + l2) * .998)
    d = unit(d)
    p = pole - d * (pole @ d)
    p = unit(p) if np.linalg.norm(p) > 1e-4 else unit(np.cross(d, [1, 0, .1]))
    x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    return a + d * x + p * np.sqrt(max(l1 * l1 - x * x, 0)), a + d * D


def solve(rig, keys, loop, u, grip=None, feet=True, extra=()):
    q, n = sample(keys, loop, extra)
    for c in "rl":
        q[c + "w"] = directions(q[c + "w"], loop)
        q[c + "h"] = clear_of_shoulder(q[c + "h"])
    st = Steady(loop)
    for stage in st.STAGES:
        st.begin(stage)
        G, T = _solve(rig, q, n, u, grip, feet, st)
        st.end()
    return G, T, q


def _solve(rig, q, n, u, grip, feet, st):
    nb = len(rig.names)
    has = lambda b: b in rig.index
    rest = np.array(rig.pos)
    G = np.zeros((n, nb, 3, 3))
    T = np.zeros((n, nb, 3))
    I = rig.index
    for f in range(n):
        g = {k: v[f] for k, v in q.items()}
        done = {}

        def put(b, R, p=None):
            pr = rig.parent[I[b]]
            if p is None:
                p = T[f, pr] + G[f, pr] @ (rest[I[b]] - rest[pr]) if pr >= 0 else rest[I[b]]
            G[f, I[b]], T[f, I[b]] = R, p
            done[I[b]] = 1
        R = rot(*g["hr"])
        put("Hips", R, rest[I["Hips"]] + g["hip"] * u)
        sp = g["sp"]
        for b, w in (("Spine", .3), ("Chest", .35), ("UpperChest", .35)):
            if has(b):
                R = R @ rot(*(sp * w))
                put(b, R)
        Rc = R
        if has("Neck"):
            put("Neck", R @ rot(*(g["hd"] * .35)))
            put("Head", R @ rot(*g["hd"]))
        hand = {}
        for side, k, c in (("Right", -1, "r"), ("Left", 1, "l")):
            if not has(side + "UpperArm"):
                continue
            m = np.array([k, 1, 1])
            t = g[c + "h"] * m
            lift = np.clip(unit(t)[1] * .5 + .2, 0, 1)
            put(side + "Shoulder", Rc @ rot(0, -k * 14 * np.clip(t[2], -.6, 1), k * 26 * lift))
            pr = I[side + "Shoulder"]
            A = T[f, pr] + G[f, pr] @ (rest[I[side + "UpperArm"]] - rest[pr])
            ua, la, hh = (rest[I[side + b]] for b in ("UpperArm", "LowerArm", "Hand"))
            l1, l2 = np.linalg.norm(la - ua), np.linalg.norm(hh - la)
            tgt = A + Rc @ t * (l1 + l2)
            W = unit(g[c + "w"] * m)
            if side == "Left" and g["two"][0] > .01 and "Right" in hand:
                rp, rw = hand["Right"]
                w2 = np.clip(g["two"][0], 0, 1)
                W = unit(W * (1 - w2) + rw * w2)
                gl = grip["Left"] - hh
                fw = unit(rp + rw * g["off"][0] * u - A)
                xh = unit(fw - W * (fw @ W))
                Rh = np.stack([xh, np.cross(W, xh), W], 1)
                tgt = tgt * (1 - w2) + (rp + rw * g["off"][0] * u - Rh @ gl) * w2
            pole = Rc @ (g[c + "e"] * m)
            E, H, R1, R2 = limb(st, side + "Arm", f, Rc, (ua, la, hh), np.array([0, 0, -1.]), A, tgt, pole, ARM, two_bone)
            put(side + "UpperArm", R1, A)
            # the hand points as asked, and rolls about that direction to line up with the forearm
            Rh = st.carry(side, R2, W)
            roll, trust = angle(Rh[:, 0] * k, H - E, W)
            Rh = turn(W, st("roll", side, f, roll, trust)) @ Rh
            # share the wrist twist with the forearm
            z = R2.T @ Rh[:, 2]
            ang = st("wrist", side, f, np.arctan2(-z[1], z[2]), np.hypot(z[1], z[2]))
            ang = soft(st.follow((side, "wrist"), ang) * .5, WRIST)
            R2 = R2 @ rot(np.degrees(ang), 0, 0)
            put(side + "LowerArm", R2, E)
            put(side + "Hand", Rh, H)
            if grip is not None:
                hand[side] = (H + Rh @ (grip[side] - hh), W)
        if feet and has("LeftUpperLeg"):
            for side, k, c in (("Right", -1, "r"), ("Left", 1, "l")):
                ul, ll, ft = (rest[I[side + b]] for b in ("UpperLeg", "LowerLeg", "Foot"))
                l1, l2 = np.linalg.norm(ll - ul), np.linalg.norm(ft - ll)
                pr = I["Hips"]
                A = T[f, pr] + G[f, pr] @ (ul - rest[pr])
                pt, yw = g[c + "t"]
                toe = rest[I[side + "Toes"]] - ft
                p = ft + g[c + "f"] * [k, 1, 1] * (l1 + l2) + [0, max(np.sin(np.radians(pt)), 0) * toe[2], 0]
                pole = rot(0, k * yw + g["hr"][1] * .3, 0) @ np.array([k * .12, 0, 1.])
                E, H, R1, R2 = limb(st, side + "Leg", f, G[f, pr], (ul, ll, ft), np.array([0, 0, 1.]), A, p, pole, LEG, two_bone)
                put(side + "UpperLeg", R1, A)
                put(side + "LowerLeg", R2, E)
                Rf = rot(0, k * yw, 0) @ rot(pt, 0, 0)
                put(side + "Foot", Rf, H)
                put(side + "Toes", rot(0, k * yw, 0) @ rot(min(pt * .25, pt), 0, 0))
        # everything else rides on its parent
        for b in range(nb):
            if b not in done:
                pr = rig.parent[b]
                G[f, b] = G[f, pr] if pr >= 0 else np.eye(3)
                T[f, b] = T[f, pr] + G[f, pr] @ (rest[b] - rest[pr]) if pr >= 0 else rest[b]
        Rr, rp = rot(*g["root"]), g["rp"] * u
        G[f] = Rr @ G[f]
        T[f] = T[f] @ Rr.T + rp
    return G, T


def swing(rig, G, T, loop, u, floor=True, trail=None):
    """Hanging bones lag behind the body. trail: 0..1 per frame, a tail streams out behind a flying body."""
    n = len(G)
    rest = np.array(rig.pos)
    for s in rig.springs:
        ids = [rig.index[b] for b in s["bones"]]
        par = rig.parent[ids[0]]
        pts = np.array([rest[i] for i in ids] + [s["tip"]])
        lens = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        frames = list(range(n - 1)) * 3 + [0] if loop else [0] * 25 + list(range(n))
        cur = vel = None
        rec = {}
        for step, f in enumerate(frames):
            anchor = T[f, par] + G[f, par] @ (pts[0] - rest[par])
            goal = anchor + (pts - pts[0]) @ G[f, par].T
            if trail is not None and s["bones"][0].startswith("Tail"):
                line = np.outer(np.r_[0, np.cumsum(lens)], [0, .16, -1.]) + np.outer(np.sin(np.linspace(0, 5, len(pts))) * .05 * u, [0, 1., 0])
                goal = goal * (1 - trail[f]) + (anchor + line) * trail[f]
            if cur is None:
                cur, vel = goal.copy(), np.zeros_like(goal)
            for _ in range(2):
                nxt = cur.copy()
                nxt[0] = anchor
                for i in range(1, len(pts)):
                    base = goal[i] - goal[i - 1] + nxt[i - 1]
                    vel[i] = vel[i] * s["damp"] + (base - cur[i]) * s["stiff"] + np.array([0, -s["gravity"] * u, 0])
                    p = cur[i] + vel[i]
                    d = unit(p - nxt[i - 1])
                    g0 = unit(goal[i] - goal[i - 1])
                    c = d @ g0
                    if c < .55:  # limit the bend
                        d = unit(g0 * .55 + unit(d - g0 * c) * .835)
                    p = nxt[i - 1] + d * lens[i - 1]
                    if floor and p[1] < .03 * u:
                        p[1] = .03 * u
                    vel[i] = (p - cur[i])
                    nxt[i] = p
                cur = nxt
            rec[step] = cur
        off = len(frames) - n
        for f in range(n):
            c = rec[off + f]
            Rp = G[f, par]
            for j, i in enumerate(ids):
                a, b = Rp @ unit(pts[j + 1] - pts[j]), unit(c[j + 1] - c[j])
                v, w = np.cross(a, b), 1 + a @ b
                K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
                Rp = (np.eye(3) + K + K @ K / max(w, 1e-3)) @ Rp
                G[f, i], T[f, i] = Rp, c[j]


def bake(rig, G, T, scales=None):
    """World pose -> per-bone animation tracks."""
    par = np.array(rig.parent)
    L = G.copy()
    m = par >= 0
    L[:, m] = np.einsum("fbji,fbjk->fbik", G[:, par[m]], G[:, m])
    rest = np.array(rig.pos)
    tr = {i: T[:, i] for i in np.flatnonzero(~m)}
    # bones moved away from their joint, such as a drawn bowstring
    for i in np.flatnonzero(m):
        loc = np.einsum("fji,fj->fi", G[:, par[i]], T[:, i] - T[:, par[i]])
        if np.abs(loc - (rest[i] - rest[par[i]])).max() > 2e-3:
            tr[i] = loc
    return dict(R=L, T=tr, S=scales or {})
