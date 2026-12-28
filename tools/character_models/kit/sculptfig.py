"""Character made of sculpted parts: skeleton, weights, one shared texture."""
import numpy as np
from scipy.sparse import coo_matrix, diags
from . import gltf
from .body import Figure
from .field import SIDES
from .mesh import Mesh
from .sculpt import ATLAS, smoothstep

BODY = (0, 0, 2048, 1600)  # x, y, width, height inside the atlas
TEXTURE = 1024  # saved size; the atlas is painted larger and scaled down
SLOTS = [(0, 1600, 640, 448), (640, 1600, 640, 448), (1280, 1600, 640, 448)]
RAMPS = (1920, 1600)


class SculptFigure(Figure):
    """joints: fractions of body height for one side; x is mirrored."""

    def __init__(self, body, height, joints, grip, **spec):
        super().__init__(height=height, budget=20000, **spec)
        self.H, self.part, self.j = height, body, joints
        self.parts, self.used, self.halfway = [], 0, []
        r = self.rig
        for n, p in (("Hips", None), ("Spine", "Hips"), ("Chest", "Spine"), ("UpperChest", "Chest"), ("Neck", "UpperChest"), ("Head", "Neck")):
            r.add(n, p, np.array(joints[n]) * height)
        for side, k in SIDES:
            for n, p in (("Shoulder", "UpperChest"), ("UpperArm", side + "Shoulder"), ("LowerArm", side + "UpperArm"), ("Hand", side + "LowerArm")):
                r.add(side + n, p, np.array(joints[n]) * [k, 1, 1] * height)
        for side, k in SIDES:
            for n, p in (("UpperLeg", "Hips"), ("LowerLeg", side + "UpperLeg"), ("Foot", side + "LowerLeg"), ("Toes", side + "Foot")):
                r.add(side + n, p, np.array(joints[n]) * [k, 1, 1] * height)
        self.u = joints["Hips"][1] * height / .82
        self.grip = {side: np.array(grip) * [k, 1, 1] * height for side, k in SIDES}

    def held(self, side):
        k = 1.0 if side == "Left" else -1.0
        return np.array([[k, 0, 0], [0, 0, -k], [0, 1, 0]])

    def weapon(self, shape, color, side="Right", bone=None, crease=40, shade=.55):
        from .mesh import place
        self.add(place(shape, self.held(side), self.grip[side], 1.0), color, bone or side + "Hand", crease, shade)

    def attach(self, part, R, at, scale, bone, slot=None):
        """Place a sculpted prop (height 1, base at 0) in the rest pose, in metres. A part used twice shares its picture."""
        P = part.P * scale @ np.asarray(R).T + at
        N = part.N / np.asarray(scale) @ np.asarray(R).T + 1e-9
        old = [p[4] for p in self.parts if p[0].img is part.img]
        self.parts.append((part, P, N / np.linalg.norm(N, axis=1, keepdims=True), bone, slot or (old[0] if old else SLOTS[self.used])))
        self.used += not old

    def spread(self, W, P, F, amount):
        """Soften weights along the surface."""
        _, k = np.unique(np.round(P, 5), axis=0, return_inverse=True)
        k = k.reshape(-1)
        n = k.max() + 1
        e = np.concatenate([k[F[:, [0, 1]]], k[F[:, [1, 2]]], k[F[:, [2, 0]]]])
        e = np.concatenate([e, e[:, ::-1]])
        A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr()
        A.data[:] = 1
        A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
        w = np.zeros((n, W.shape[1]))
        w[k] = W
        for _ in range(amount):
            w = .5 * w + .5 * (A @ w)
        return w[k]

    def guard(self, name, between, w):
        """Rigid armour that turns part of the way with a limb."""
        self.rig.add(name, between[0], self.rig[between[1]])
        self.halfway.append((name, *between, w))

    def finish(self, weights, smooth=5):
        """All parts -> one mesh with atlas coordinates, plus the atlas picture."""
        b = self.part
        img = np.zeros((ATLAS, ATLAS, 3))
        ms, uvs = [], []

        def put(part, P, N, W, slot):
            x, y, w, h = slot
            assert part.size == (w, h), (part.size, slot)
            img[y:y + h, x:x + w] = part.img
            ms.append(Mesh(P, N, W, np.zeros(len(P)), part.F, np.zeros(len(part.F), int)))
            uvs.append(((part.UV * [w, h] + [x, y]) / ATLAS)[part.F.reshape(-1)])
        W = weights(b.P, self)
        W = self.spread(W / W.sum(1, keepdims=True), b.P, b.F, smooth)
        for bone, m in getattr(self, "rigid", {}).items():
            m = m[:, None]
            W = W * (1 - m) + self.rig.one(bone, len(W)) * m
        put(b, b.P * self.H, b.N, W, BODY)
        for part, P, N, bone, slot in self.parts:
            put(part, P, N, self.rig.one(bone, len(P)) if isinstance(bone, str) else bone(self.rig), slot)
        if self.hards:
            m = Mesh.join([f() for f in self.hards])
            ramps = np.asarray(gltf.Image.open(gltf.io.BytesIO(gltf.texture(self.pal.colors))).convert("RGB")) / 255.
            assert len(self.pal.colors) <= 8
            img[RAMPS[1]:RAMPS[1] + gltf.RAMP, RAMPS[0]:] = ramps[:gltf.RAMP, :128]
            i = m.F.reshape(-1)
            uvs.append(np.stack([RAMPS[0] + (np.repeat(m.C, 3) + .5) * gltf.CELL, RAMPS[1] + 2.5 + np.clip(m.S[i], 0, 1) * (gltf.RAMP - 5)], 1) / ATLAS)
            ms.append(m)
        k = ATLAS // TEXTURE
        img = img.reshape(TEXTURE, k, TEXTURE, k, 3).mean((1, 3))
        return Mesh.join(ms), np.concatenate(uvs), img


def limb(t, cuts, soft):
    """Split 0..1.. along a limb into overlapping bands: returns one weight per section."""
    s = [smoothstep(c - soft, c + soft, t) for c in cuts]
    out = [1 - s[0]]
    for a, b in zip(s[:-1], s[1:]):
        out.append(a * (1 - b))
    return out + [s[-1]]
