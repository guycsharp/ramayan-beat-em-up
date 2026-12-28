"""Sculpted parts: load a raw painted mesh, repaint light into its texture, and pack parts into one atlas."""
import io
import json
import struct
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree

ATLAS = 2048


def raw(path):
    d = open(path, "rb").read()
    n = struct.unpack_from("<I", d, 12)[0]
    g, b = json.loads(d[20:20 + n]), d[28 + n:]

    def acc(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        t = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
        c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        return np.frombuffer(b, t, a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)

    def img(i):
        v = g["bufferViews"][g["images"][g["textures"][i]["source"]]["bufferView"]]
        o = v.get("byteOffset", 0)
        return Image.open(io.BytesIO(b[o:o + v["byteLength"]])).convert("RGB")
    p = g["meshes"][0]["primitives"][0]
    a = p["attributes"]
    out = dict(P=acc(a["POSITION"]).astype(float), F=acc(p["indices"]).reshape(-1, 3).astype(int))
    if "TEXCOORD_0" in a:
        out["UV"] = acc(a["TEXCOORD_0"]).astype(float)
        m = g["materials"][0]["pbrMetallicRoughness"]
        out["base"], out["mr"] = img(m["baseColorTexture"]["index"]), img(m["metallicRoughnessTexture"]["index"])
    return out


def smooth_normals(P, F):
    _, k = np.unique(np.round(P, 5), axis=0, return_inverse=True)
    k = k.reshape(-1)
    e = P[F]
    fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])
    n = np.zeros((k.max() + 1, 3))
    for i in range(3):
        np.add.at(n, k[F[:, i]], fn)
    return (n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12))[k]


def raster(uv, F, attr, w, h):
    """Fill texels with interpolated vertex attributes. Returns (flat texel ids, values)."""
    S = uv * [w, h]
    A, B, C = S[F[:, 0]], S[F[:, 1]], S[F[:, 2]]
    ar = (B[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (C[:, 0] - A[:, 0])
    ok = np.abs(ar) > 1e-9
    F, A, B, C, ar = F[ok], A[ok], B[ok], C[ok], ar[ok]
    T = np.stack([A, B, C])
    lo = np.clip(np.floor(T.min(0) - .5), 0, None).astype(int)
    hi = np.minimum(np.ceil(T.max(0) + .5).astype(int), [w, h])
    bw, bh = hi[:, 0] - lo[:, 0], hi[:, 1] - lo[:, 1]
    n = bw * bh
    f = np.repeat(np.arange(len(F)), n)
    o = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    x, y = lo[f, 0] + o % bw[f], lo[f, 1] + o // bw[f]
    X, Y = x + .5, y + .5
    b = ((X - A[f, 0]) * (C[f, 1] - A[f, 1]) - (Y - A[f, 1]) * (C[f, 0] - A[f, 0])) / ar[f]
    c = ((B[f, 0] - A[f, 0]) * (Y - A[f, 1]) - (B[f, 1] - A[f, 1]) * (X - A[f, 0])) / ar[f]
    k = (b > -.02) & (c > -.02) & (b + c < 1.02)
    f, b, c = f[k], b[k][:, None], c[k][:, None]
    return y[k] * w + x[k], attr[F[f, 0]] * (1 - b - c) + attr[F[f, 1]] * b + attr[F[f, 2]] * c


def ramp(t, stops):
    x = [s[0] for s in stops]
    c = np.array([[int(s[1][i:i + 2], 16) / 255 for i in (1, 3, 5)] for s in stops])
    return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)


GOLD = [(0, "#4a1a0a"), (.16, "#9a4612"), (.32, "#6b2c0a"), (.50, "#c8741a"), (.66, "#f7a921"), (.80, "#ffe48a"), (.88, "#ffc53a"), (1, "#ffdc78")]
STEEL = [(0, "#2c3a58"), (.25, "#6f88ad"), (.40, "#46597f"), (.58, "#9fb8d6"), (.76, "#ffffff"), (.86, "#c4d8ee"), (1, "#f2f8ff")]


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Sculpt:
    """One sculpted part with its texture repainted."""

    def __init__(self, folder, name, size, recolor=None, metal="auto", flat=0., finish=None):
        r = raw(f"{folder}/{name}.glb")
        hi = raw(f"{folder}/{name}_high.glb")
        lo, up = r["P"].min(0), r["P"].max(0)
        self.o, self.k = np.array([(lo[0] + up[0]) / 2, lo[1], (lo[2] + up[2]) / 2]), 1 / (up[1] - lo[1])
        norm = lambda p: (p - self.o) * self.k  # height 1, feet at 0, centred
        self.P, self.F, self.UV, self.size = norm(r["P"]), r["F"], r["UV"], size
        H, HF = norm(hi["P"]), hi["F"]
        HN = smooth_normals(H, HF)
        tree = cKDTree(H)
        # thin cloth: only take normals from the side of the sheet this point is on
        own = smooth_normals(self.P, self.F)
        _, j = tree.query(self.P, k=12, workers=-1)
        N = (HN[j] * ((HN[j] * own[:, None]).sum(-1, keepdims=True) > .1)).sum(1) + own * 1e-3
        self.N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
        # curvature at two scales on the detailed mesh
        cur = 0
        for k, rad, g in ((12, 1, 1.0), (60, 1, .8)):
            d, q = tree.query(H, k=k, workers=-1)
            v = H - H[q].mean(1)
            cur = cur + g * (v * HN).sum(1) / (d[:, -1] + 1e-9)
        w, h = size
        ids, both = raster(self.UV, self.F, np.concatenate([self.P, own], 1), w, h)
        pos, side = both[:, :3], both[:, 3:]
        self.ids, self.pos = ids, pos
        d, q = tree.query(pos, k=8, workers=-1)
        wt = (1 / (d + 1e-5)) ** 2 * ((HN[q] * side[:, None]).sum(-1) > .1) + 1e-6
        wt /= wt.sum(1, keepdims=True)
        n = (HN[q] * wt[..., None]).sum(1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        cv = (cur[q] * wt).sum(1)
        x, y = ids % w, ids // w

        def tex(im):
            return np.asarray(im.resize((w, h), Image.LANCZOS), float)[y, x] / 255
        base, mr = tex(r["base"]), tex(r["mr"])
        ao = np.asarray(Image.open(f"{folder}/{name}_ao.png").convert("L").resize((w, h), Image.BILINEAR), float)[y, x] / 255
        self.mask = {}
        met = mr[:, 2]
        if recolor:
            base, met = recolor(base, met, pos, n)
        # raw colour at each vertex, used to tell hair, skin and cloth apart
        t = np.asarray(r["base"], float) / 255
        q = np.clip((self.UV * [t.shape[1], t.shape[0]]).astype(int), 0, [t.shape[1] - 1, t.shape[0] - 1])
        self.vertex_color = t[q[:, 1], q[:, 0]]
        self.img = np.zeros((h, w, 3))
        col = self.paint(base, met, n, ao, cv, pos, flat)
        if finish:
            col = finish(col, pos, n, H, HF)
        self.img.reshape(-1, 3)[ids] = col
        full = np.zeros(w * h, bool)
        full[ids] = True
        full = full.reshape(h, w)
        _, ix = distance_transform_edt(~full, return_indices=True)
        self.img = self.img[ix[0], ix[1]]

    def paint(self, c, met, n, ao, cv, pos, flat):
        """Hand-painted look: cool shadows, warm light from above, bright edges, banded metal."""
        lum = c @ [.3, .59, .11]
        met = met * (1 - smoothstep(.45, .32, c[:, 1] / (c[:, 0] + .01)) * smoothstep(.2, .35, c[:, 0]))  # red is lacquer or cloth
        ao = np.clip(ao, 0, 1) ** 1.15
        light = n @ (np.array([0, .80, .60]) / 1.0) * .5 + .5
        s = smoothstep(.18, .78, light * (.55 + .45 * ao)) * (.45 + .55 * ao)
        s = s + (1 - s) * (flat(pos) if callable(flat) else flat)
        shadow = np.clip(c * [.50, .46, .66] + (c - lum[:, None]) * .10, 0, 1)
        lit = np.clip(c * 1.10 + (c - lum[:, None]) * .16 + .02, 0, 1)
        out = shadow + (lit - shadow) * s[:, None]
        edge = np.clip(cv - .10, 0, .5)[:, None] * 1.1
        crease = np.clip(-cv - .06, 0, .5)[:, None] * 1.3
        out = out + (1 - out) * edge * .55
        out = out * (1 - crease * [.75, .85, .62])
        # metal: reflections as painted bands
        t = np.clip(n[:, 1] * .42 + .50 + .13 * n[:, 2] + .05 * np.sin(pos[:, 1] * 40 + n[:, 0] * 3), 0, 1)
        gold = (c[:, 0] - c[:, 2] > .16)[:, None]
        m = np.where(gold, ramp(t, GOLD), ramp(t, STEEL))
        detail = np.clip(lum / (np.median(lum[met > .5]) + 1e-6 if (met > .5).any() else 1), .55, 1.25)[:, None]
        m = m * (.62 + .38 * detail) * (.36 + .64 * ao[:, None])
        m = m + (1 - m) * np.clip(edge * 1.5, 0, .75)
        m = m * (1 - crease * [.8, 1.0, 1.1])
        k = smoothstep(.35, .65, met)[:, None]
        return np.clip(out * (1 - k) + m * k, 0, 1)
