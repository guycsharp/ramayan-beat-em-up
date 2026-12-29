"""Keeps limbs from flipping over.

The direction an elbow, knee or wrist turns to is undefined while the limb points straight along it,
and changes sides when the limb swings past it. Taken frame by frame that spins the skin half a turn
at once. Here such an angle is measured from the shortest way out of the rest pose, and made to
change smoothly over the whole clip."""
import numpy as np

ARM, LEG, WRIST = np.radians(80), np.radians(60), np.radians(75)
FASTEST = np.radians(38)  # per frame


def unit(v):
    return v / (np.linalg.norm(v) + 1e-9)


def arc(a, b):
    """The shortest rotation from direction a to direction b."""
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), a @ b
    if c < -.9999:
        v = unit(np.cross(a, [.3, .2, 1]))
        return 2 * np.outer(v, v) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def turn(axis, angle):
    x, y, z = unit(axis)
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * K @ K


def angle(a, b, axis):
    """From a to b about axis, and how far b stands off the axis (0 to 1)."""
    axis = unit(axis)
    a, c = a - axis * (a @ axis), b - axis * (b @ axis)
    return np.arctan2(np.cross(a, c) @ axis, a @ c), np.linalg.norm(c) / (np.linalg.norm(b) + 1e-9)


def soft(a, most):
    return most * np.tanh(a / most)


def smooth(a, trust, loop):
    """A series of angles without jumps; those with little trust follow their neighbours."""
    a, w = np.array(a), np.array(trust) ** 2 + 1e-3
    n = len(a)
    drift = 0
    if loop:  # a frame carried along from pose to pose comes back slightly turned
        drift = ((a[-1] - a[0] + np.pi) % (2 * np.pi) - np.pi) * np.arange(n) / (n - 1)
        a, w = (a - drift)[:-1], w[:-1]
    m = len(a)
    D = np.eye(m, k=1) - np.eye(m)
    if loop:
        D[-1, 0] = 1
    else:
        D = D[:-1]
    z = np.exp(1j * a)
    for much in (.4, 1.5, 5, 15, 50, 200):
        s = np.linalg.solve(np.diag(w) + much * D.T @ D, w * z)
        out = np.unwrap(np.angle(s))
        if np.abs(np.diff(out)).max(initial=0) < FASTEST:
            break
    return (np.append(out, out[0] + 2 * np.pi * np.round((out[-1] - out[0]) / (2 * np.pi))) if loop else out) + drift


class Steady:
    """solve() runs once per stage; each stage settles one more kind of angle."""
    STAGES = ("bend", "roll", "wrist", "done")

    def __init__(self, loop):
        self.loop, self.set, self.stage = loop, {}, None

    def begin(self, stage):
        self.stage, self.seen, self.last, self.held = stage, {}, {}, {}

    def end(self):
        for k, v in self.seen.items():
            self.set[k] = smooth(*zip(*v), self.loop)

    def __call__(self, kind, limb, f, a, trust):
        k = kind, limb
        if kind == self.stage:
            self.seen.setdefault(k, []).append((a, trust))
        return self.set[k][f] if k in self.set else a

    def carry(self, k, R, w):
        """A hand frame that keeps pointing along w, carried on from the frame before."""
        R = self.held.get(k, R)
        self.held[k] = R = arc(R[:, 2], w) @ R
        return R

    def follow(self, k, a):
        """The same angle, without the jump from half a turn to minus half a turn."""
        if k in self.last:
            a = self.last[k] + (a - self.last[k] + np.pi) % (2 * np.pi) - np.pi
        self.last[k] = a
        return a


def limb(st, key, f, base, rest, front, a, target, pole, most, two_bone):
    """Bends one arm or leg. base: rotation of the body it hangs on. rest: its three joints in the rest
    pose. front: where the joint bends to in the rest pose. Returns joint, end and both rotations."""
    r0, r1, r2 = rest
    l1, l2 = np.linalg.norm(r1 - r0), np.linalg.norm(r2 - r1)
    d, along = target - a, unit(r2 - r0)
    way = arc(base @ along, d) @ base
    side = unit(front - along * (front @ along))
    phi, trust = angle(way @ side, pole, d)
    phi = st("bend", key, f, phi, trust)
    p = turn(d, phi) @ way @ side
    E, H = two_bone(a, target, l1, l2, p)
    # twist of the upper bone, from the plane in which the limb bends
    R1 = arc(base @ unit(r1 - r0), E - a) @ base
    t, _ = angle(R1 @ np.cross(along, side), np.cross(unit(d), p), E - a)
    R1 = turn(E - a, soft(st.follow((key, "twist"), t), most)) @ R1
    R2 = arc(R1 @ unit(r2 - r1), H - E) @ R1
    return E, H, R1, R2


HAND_FASTEST = np.radians(62)  # per frame; a weapon in full swing
NEAR = .38  # of an arm's length
AWAY = np.array([.30, -.12, .30])  # outward, up, forward


def directions(v, loop):
    """Aims without jumps. Between two poses an aim can shrink to nothing and come out on the other
    side; it is led round the front instead, and never turns faster than a hard swing."""
    size = np.linalg.norm(v, axis=1, keepdims=True)
    trust = np.clip(size, 0, 1) ** 2
    d = v + np.array([.1, .35, .6]) * np.clip(.55 - size, 0, 1)
    d = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
    want, n = d.copy(), len(d)
    for step in range(400):
        near = np.sum(d[1:] * d[:-1], 1)
        if np.arccos(np.clip(near, -1, 1)).max() < HAND_FASTEST:
            break
        if loop:
            a, b = np.r_[d[-2:-1], d[:-1]], np.r_[d[1:], d[1:2]]
        else:
            a, b = np.r_[d[:1], d[:-1]], np.r_[d[1:], d[-1:]]
        fast = np.arccos(np.clip(np.minimum(np.sum(a * d, 1), np.sum(b * d, 1)), -1, 1))[:, None] > HAND_FASTEST * .8
        e = want * trust * .15 + d * .5 + (a + b) * .5 * fast + np.array([.02, .06, .1]) * fast
        d = e / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-9)
    return d


def clear_of_shoulder(v):
    """A hand on its way past the shoulder goes round it, not through it."""
    size = np.linalg.norm(v, axis=1, keepdims=True)
    return v + AWAY * np.clip(1 - size / NEAR, 0, 1)
