"""Flat weapons made straight from a painting: the outline is cut out and given a bevelled, rounded body."""
import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, maximum_filter
from scipy.spatial import Delaunay
from .sculpt import smooth_normals


class Cutout:
    """Same interface as Sculpt: height 1, base at 0, centred. x is the picture's x, z the thickness."""

    def __init__(self, folder, name, size, thick=.012, bevel=.02, step=.03, detail=.0022):
        im = np.asarray(Image.open(f"{folder}/{name}.png").convert("RGB"))
        mk = (np.asarray(Image.open(f"{folder}/{name}_mask.png").convert("L").resize(im.shape[1::-1])) > 127).astype("u1")
        o = max(im.shape[0] // 160, 3)  # thin lines such as painted bowstrings are dropped
        mk = mk & cv2.dilate(cv2.morphologyEx(mk, cv2.MORPH_OPEN, np.ones((o, o), 'u1')), np.ones((3, 3), 'u1'))
        n, lab, st, _ = cv2.connectedComponentsWithStats(mk)
        mk = (lab == 1 + st[1:, 4].argmax()).astype("u1")
        ys, xs = np.nonzero(mk)
        x0, x1, y0, y1 = xs.min() - 4, xs.max() + 5, ys.min() - 4, ys.max() + 5
        pad = 8
        im = np.pad(im, ((pad, pad), (pad, pad), (0, 0)), "edge")[y0 + pad:y1 + pad, x0 + pad:x1 + pad]
        mk = np.pad(mk, pad)[y0 + pad:y1 + pad, x0 + pad:x1 + pad]
        h, w = mk.shape
        # colours bleed outwards, so no background shows at the rim
        core = cv2.erode(mk, np.ones((5, 5), "u1"))
        ix = distance_transform_edt(core == 0, return_indices=True)[1]
        im = im[ix[0], ix[1]]
        D = distance_transform_edt(mk) / h
        wide = maximum_filter(D, int(.045 * h) | 1)  # half width of the part around each point
        at = lambda a, p: a[p[:, 1].astype(int).clip(0, h - 1), p[:, 0].astype(int).clip(0, w - 1)]
        # outline and inner points
        cs, _ = cv2.findContours(mk, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        rim = []
        for c in cs:
            if len(c) < 30:
                continue
            a = cv2.approxPolyDP(c, detail * h, True)[:, 0].astype(float)
            b = np.roll(a, -1, 0)
            for p, q in zip(a, b):
                gap = np.clip(at(wide, (p + q)[None] / 2)[0] * 1.5, .012, step * 1.3) * h
                k = max(int(np.ceil(np.linalg.norm(q - p) / gap)), 1)
                rim += [p + (q - p) * i / k for i in range(k)]
        rim = np.array(rim)
        g = step * h
        gx, gy = np.meshgrid(np.arange(0, w, g), np.arange(0, h, g))
        gx[1::2] += g / 2
        inner = np.stack([gx.ravel(), gy.ravel()], 1)
        inner = inner[(inner[:, 0] < w) & (inner[:, 1] < h)]
        d = D[inner[:, 1].astype(int), inner[:, 0].astype(int)]
        inner = inner[d > step * .45]
        # ridge points keep thin limbs round
        dil = cv2.dilate(D.astype("f4"), np.ones((5, 5), "u1"))
        ry, rx = np.nonzero((D >= dil - 1e-7) & (D > .003) & (D < step * 1.1))
        ridge = np.zeros((0, 2))
        for p in np.stack([rx, ry], 1).astype(float)[np.argsort(ry)]:
            r = np.clip(at(wide, p[None])[0] * 1.4, .010, step) * h
            if not len(ridge) or np.hypot(*(ridge[-80:] - p).T).min() > r:
                ridge = np.concatenate([ridge, p[None]])
        inner = inner[[np.hypot(*(ridge - p).T).min() > g * .5 if len(ridge) else True for p in inner]]
        pts = np.concatenate([rim, inner, ridge])
        T = Delaunay(pts).simplices
        c = pts[T].mean(1)
        T = T[mk[c[:, 1].astype(int).clip(0, h - 1), c[:, 0].astype(int).clip(0, w - 1)] > 0]
        keep = np.zeros(len(pts), bool)
        keep[T] = True
        first = int(keep[:len(rim)].sum())
        T, pts = (np.cumsum(keep) - 1)[T], pts[keep]
        a, b, e = pts[T[:, 0]], pts[T[:, 1]], pts[T[:, 2]]
        area = (b[:, 0] - a[:, 0]) * (e[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (e[:, 0] - a[:, 0])
        T, area = T[np.abs(area) > 1e-3], area[np.abs(area) > 1e-3]
        T = T.copy()
        T[area > 0] = T[area > 0][:, ::-1]  # picture y points down
        d, r = at(D, pts).copy(), np.maximum(at(wide, pts), .003)
        d[:first] = 0
        t = np.clip(d / np.minimum(bevel, r), 0, 1)
        z = np.minimum(thick, r) * np.sqrt(t * (2 - t))
        P = np.stack([(pts[:, 0] - w / 2) / h, 1 - pts[:, 1] / h, z], 1)
        self.P = np.concatenate([P, P * [1, 1, -1]])
        self.F = np.concatenate([T, T[:, ::-1] + len(P)])
        self.N = smooth_normals(self.P, self.F)
        # the long side of the picture runs along the slot
        W, H = size
        self.size = size
        self.img = np.asarray(Image.fromarray(np.rot90(im)).resize((W, H), Image.LANCZOS), float) / 255
        uv = np.stack([pts[:, 1] / h, 1 - pts[:, 0] / w], 1)
        self.UV = np.concatenate([uv, uv]).clip(.002, .998)
