"""Write one rigged, animated, textured character as .glb, and read it back."""
import io
import json
import struct
import numpy as np
from PIL import Image

COLS, ROWS = 32, 2
CELL = 16
RAMP = 128


def quat(R):
    """(...,3,3) -> (...,4) xyzw"""
    from scipy.spatial.transform import Rotation
    s = R.shape[:-2]
    return Rotation.from_matrix(R.reshape(-1, 3, 3)).as_quat().reshape(*s, 4)


def texture(colors):
    """Each colour is a column running from deep shadow to highlight."""
    img = np.zeros((ROWS * RAMP, COLS * CELL, 3))
    t = np.linspace(0, 1, RAMP)[:, None]
    for i, c in enumerate(colors):
        c = np.array([int(c[j:j + 2], 16) for j in (1, 3, 5)]) / 255
        lum = c @ [.3, .59, .11]
        dark = np.clip((c * .5 + (c - lum) * .18) * [.92, .86, 1.08], 0, 1)
        light = np.clip(c + (1 - c) * .30 + (c - lum) * .15, 0, 1)
        ramp = np.where(t < .55, dark + (c - dark) * (t / .55) ** .9, c + (light - c) * ((t - .55) / .45))
        r, k = divmod(i, COLS)
        img[r * RAMP:(r + 1) * RAMP, k * CELL:(k + 1) * CELL] = ramp[:, None]
    b = io.BytesIO()
    Image.fromarray((img * 255).round().astype("u1")).save(b, "PNG", optimize=True)
    return b.getvalue()


def png(img):
    b = io.BytesIO()
    Image.fromarray((np.clip(img, 0, 1) * 255).round().astype("u1")).save(b, "PNG", optimize=True)
    return b.getvalue()


def ramp_uv(mesh):
    """Texture position of kit parts, which use colour ramps instead of a painted map."""
    idx = mesh.F.reshape(-1)
    col = np.repeat(mesh.C, 3).astype(int)
    v = (col // COLS + (np.clip(mesh.S[idx], 0, 1) * (RAMP - 5) + 2.5) / RAMP) / ROWS
    uv = np.stack([(col % COLS + .5) / COLS, v], 1)
    return uv


def write(path, name, mesh, rig, colors, clips, fps=30, uv=None, image=None):
    """uv (one per triangle corner) and image replace the colour ramps when given."""
    idx = mesh.F.reshape(-1)
    uv = ramp_uv(mesh) if uv is None else uv
    W = mesh.W[idx]
    top = np.argsort(-W, 1)[:, :4]
    w = np.take_along_axis(W, top, 1)
    w[w < .02 * w[:, :1]] = 0
    w /= w.sum(1, keepdims=True)
    top = np.where(w > 0, top, 0)
    key = np.concatenate([np.round(mesh.P[idx], 5), np.round(mesh.N[idx], 2), np.round(uv, 5)], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1).astype("u4")
    P, N, uv, top, w = mesh.P[idx][first], mesh.N[idx][first], uv[first], top[first], w[first]
    N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
    tri = inv.reshape(-1, 3)
    inv = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])].reshape(-1)

    buf, views, acc = bytearray(), [], []

    def view(b, target=None):
        while len(buf) % 4:
            buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), **({"target": target} if target else {})))
        buf.extend(b)
        return len(views) - 1

    def accessor(a, typ, target=None, bounds=False):
        ct = {"f4": 5126, "u4": 5125, "u2": 5123, "u1": 5121}[a.dtype.str[1:]]
        d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if bounds:
            d["min"], d["max"] = np.atleast_1d(a.min(0)).tolist(), np.atleast_1d(a.max(0)).tolist()
        acc.append(d)
        return len(acc) - 1

    f4 = lambda a: np.ascontiguousarray(a, "<f4")
    attr = dict(POSITION=accessor(f4(P), "VEC3", 34962, True), NORMAL=accessor(f4(N), "VEC3", 34962),
                TEXCOORD_0=accessor(f4(uv), "VEC2", 34962), JOINTS_0=accessor(top.astype("u1"), "VEC4", 34962),
                WEIGHTS_0=accessor(f4(w), "VEC4", 34962))
    ind = accessor(inv.astype("<u4"), "SCALAR", 34963)
    nb = len(rig.names)
    ibm = np.tile(np.eye(4), (nb, 1, 1))
    ibm[:, 3, :3] = -np.array(rig.pos)  # column-major
    ib = accessor(f4(ibm.reshape(nb, 16)), "MAT4")
    local = np.array([rig.pos[i] - (rig.pos[p] if p >= 0 else 0) for i, p in enumerate(rig.parent)])
    nodes = [dict(name=n, translation=local[i].tolist()) for i, n in enumerate(rig.names)]
    for i, p in enumerate(rig.parent):
        if p >= 0:
            nodes[p].setdefault("children", []).append(i)
    roots = [i for i, p in enumerate(rig.parent) if p < 0]
    nodes += [dict(name=name + "_mesh", mesh=0, skin=0), dict(name=name, children=roots + [nb])]
    anims = []
    for cname, c in clips.items():
        n = len(c["R"])
        tm = accessor(f4(np.arange(n) / fps), "SCALAR", None, True)
        S, ch = [], []

        def track(node, kind, val, typ):
            if np.abs(val - val[:1]).max() < 1e-5:
                val, inp = val[[0, 0]], accessor(f4(np.array([0, (n - 1) / fps])), "SCALAR", None, True)
            else:
                inp = tm
            S.append(dict(input=inp, output=accessor(f4(val), typ), interpolation="LINEAR"))
            ch.append(dict(sampler=len(S) - 1, target=dict(node=int(node), path=kind)))
        q = quat(c["R"])
        for i in range(1, n):
            q[i] *= np.where((q[i] * q[i - 1]).sum(-1, keepdims=True) < 0, -1, 1)
        for b in range(nb):
            track(b, "rotation", q[:, b], "VEC4")
        for b, tr in c["T"].items():
            track(b, "translation", tr, "VEC3")
        for b, sc in c.get("S", {}).items():
            track(b, "scale", np.repeat(sc[:, None], 3, 1), "VEC3")
        anims.append(dict(name=cname, samplers=S, channels=ch))
    img = view(texture(colors) if image is None else png(image))
    g = dict(asset=dict(version="2.0", generator="ramayan character kit"), scene=0, scenes=[dict(nodes=[nb + 1])],
             nodes=nodes, meshes=[dict(name=name, primitives=[dict(attributes=attr, indices=ind, material=0)])],
             skins=[dict(joints=list(range(nb)), inverseBindMatrices=ib, skeleton=roots[0])],
             materials=[dict(name=name, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.75))],
             textures=[dict(source=0, sampler=0)], samplers=[dict(magFilter=9729, minFilter=9729, wrapS=33071, wrapT=33071)],
             images=[dict(bufferView=img, mimeType="image/png")], animations=anims,
             accessors=acc, bufferViews=views)
    while len(buf) % 4:
        buf.append(0)
    g["buffers"] = [dict(byteLength=len(buf))]
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(buf)))
        f.write(struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))
    return dict(tris=len(inv) // 3, verts=len(P))


class Glb:
    """Independent reader used for checking and rendering."""

    def __init__(self, path):
        d = open(path, "rb").read()
        magic, ver, total = struct.unpack_from("<4sII", d)
        assert magic == b"glTF" and ver == 2 and total == len(d), "bad header"
        n = struct.unpack_from("<I", d, 12)[0]
        self.g = g = json.loads(d[20:20 + n])
        self.bin = d[28 + n:]
        pr = g["meshes"][0]["primitives"][0]
        a = {k: self.acc(v) for k, v in pr["attributes"].items()}
        self.P, self.N, self.UV, self.J, self.W = (a[k] for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"))
        self.F = self.acc(pr["indices"]).reshape(-1, 3)
        self.ibm = self.acc(g["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.joints = g["skins"][0]["joints"]
        v = g["bufferViews"][g["images"][0]["bufferView"]]
        self.tex = np.asarray(Image.open(io.BytesIO(self.bin[v["byteOffset"]:v["byteOffset"] + v["byteLength"]])).convert("RGB")) / 255.
        self.par = {c: i for i, n in enumerate(g["nodes"]) for c in n.get("children", [])}
        self.names = [n["name"] for n in g["nodes"]]
        self.anims = {a["name"]: a for a in g.get("animations", [])}

    def acc(self, i):
        a = self.g["accessors"][i]
        v = self.g["bufferViews"][a["bufferView"]]
        t = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
        c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        r = np.frombuffer(self.bin, t, a["count"] * c, v["byteOffset"] + a.get("byteOffset", 0))
        return r.reshape(-1, c) if c > 1 else r

    def length(self, clip):
        return max(self.acc(s["input"])[-1] for s in self.anims[clip]["samplers"])

    def pose(self, clip=None, t=0.):
        from scipy.spatial.transform import Rotation
        T = {i: np.array(n.get("translation", [0, 0, 0]), float) for i, n in enumerate(self.g["nodes"])}
        Q = {i: np.array([0, 0, 0, 1.]) for i in T}
        S = {i: np.ones(3) for i in T}
        if clip:
            a = self.anims[clip]
            for c in a["channels"]:
                s = a["samplers"][c["sampler"]]
                x, y = self.acc(s["input"]), self.acc(s["output"])
                k = int(np.clip(np.searchsorted(x, t) - 1, 0, len(x) - 2))
                f = np.clip((t - x[k]) / (x[k + 1] - x[k]), 0, 1)
                {"translation": T, "rotation": Q, "scale": S}[c["target"]["path"]][c["target"]["node"]] = y[k] * (1 - f) + y[k + 1] * f
        G = {}

        def world(i):
            if i not in G:
                m = np.eye(4)
                m[:3, :3] = Rotation.from_quat(Q[i]).as_matrix() * S[i]
                m[:3, 3] = T[i]
                G[i] = world(self.par[i]) @ m if i in self.par else m
            return G[i]
        M = np.array([world(j) for j in self.joints]) @ self.ibm
        B = (M[self.J] * self.W[..., None, None]).sum(1)
        P = np.einsum("nij,nj->ni", B[:, :3, :3], self.P) + B[:, :3, 3]
        N = np.einsum("nij,nj->ni", B[:, :3, :3], self.N)
        return P, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
