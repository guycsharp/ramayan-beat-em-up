"""Small software renderer for preview pictures. It draws from the finished .glb."""
import numpy as np
from PIL import Image


def shot(glb, clip=None, t=0., yaw=35, pitch=8, size=(500, 600), span=2.3, center=None, ss=2, bg=((.60, .66, .74), (.86, .84, .80)), buffers=False):
    P, N = glb.pose(clip, t)
    w, h = size[0] * ss, size[1] * ss
    a, b = np.radians(-yaw), np.radians(pitch)
    Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    V = Rx @ Ry
    c = np.array([0, span * .42, 0]) if center is None else np.asarray(center, float)
    s = h / span
    proj = lambda p: (lambda q: np.stack([w / 2 + q[:, 0] * s, h / 2 - q[:, 1] * s, q[:, 2]], 1))((p - c) @ V.T)
    yy = np.linspace(0, 1, h)[:, None, None]
    img = np.broadcast_to(np.array(bg[0]) * (1 - yy) + np.array(bg[1]) * yy, (h, w, 3)).copy()
    # soft ground shadow
    g = P.copy()
    g[:, 1] = 0
    q = proj(g)
    H, _, _ = np.histogram2d(q[:, 1], q[:, 0], bins=(h // 8, w // 8), range=((0, h), (0, w)))
    from scipy.ndimage import gaussian_filter, zoom
    sh = gaussian_filter((H > 0).astype(float), 1.8)
    sh = zoom(sh, (h / sh.shape[0], w / sh.shape[1]), order=1)[:h, :w]
    img *= 1 - .5 * np.clip(sh, 0, 1)[..., None]
    S = proj(P)
    F = glb.F
    A, B, C = S[F[:, 0]], S[F[:, 1]], S[F[:, 2]]
    ar = (B[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (C[:, 0] - A[:, 0])
    vis = ar < -1e-9
    F, A, B, C, ar = F[vis], A[vis], B[vis], C[vis], ar[vis]
    T3 = np.stack([A, B, C])
    x0 = np.clip(np.ceil(T3[..., 0].min(0) - .5), 0, w).astype(int)
    x1 = np.clip(np.floor(T3[..., 0].max(0) - .5) + 1, 0, w).astype(int)
    y0 = np.clip(np.ceil(T3[..., 1].min(0) - .5), 0, h).astype(int)
    y1 = np.clip(np.floor(T3[..., 1].max(0) - .5) + 1, 0, h).astype(int)
    bw, bh = np.maximum(x1 - x0, 0), np.maximum(y1 - y0, 0)
    n = bw * bh
    f = np.repeat(np.arange(len(F)), n)
    o = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    px, py = x0[f] + o % np.maximum(bw[f], 1), y0[f] + o // np.maximum(bw[f], 1)
    X, Y = px + .5, py + .5
    wb = ((X - A[f, 0]) * (C[f, 1] - A[f, 1]) - (Y - A[f, 1]) * (C[f, 0] - A[f, 0])) / ar[f]
    wc = ((B[f, 0] - A[f, 0]) * (Y - A[f, 1]) - (B[f, 1] - A[f, 1]) * (X - A[f, 0])) / ar[f]
    wa = 1 - wb - wc
    k = (wa >= -1e-6) & (wb >= -1e-6) & (wc >= -1e-6)
    f, px, py, L = f[k], px[k], py[k], np.stack([wa[k], wb[k], wc[k]], 1)
    z = L[:, 0] * A[f, 2] + L[:, 1] * B[f, 2] + L[:, 2] * C[f, 2]
    pix = py * w + px
    o = np.lexsort((-z, pix))
    first = np.r_[True, pix[o][1:] != pix[o][:-1]]
    o = o[first]
    f, L, pix = f[o], L[o][..., None], pix[o]
    nn = (N[F[f]] * L).sum(1)
    nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
    uv = (glb.UV[F[f]] * L).sum(1)
    th, tw = glb.tex.shape[:2]
    base = glb.tex[np.clip((uv[:, 1] * th).astype(int), 0, th - 1), np.clip((uv[:, 0] * tw).astype(int), 0, tw - 1)] ** 2.2
    vn = nn @ V.T
    nrm = lambda v: np.array(v) / np.linalg.norm(v)
    key = np.clip(vn @ nrm([-.5, .65, .6]), 0, 1)[:, None]
    fill = np.clip(vn @ nrm([.8, .1, .5]), 0, 1)[:, None]
    rim = (np.clip(1 - vn[:, 2], 0, 1) ** 3 * np.clip(vn[:, 1] * .5 + .6, 0, 1))[:, None]
    hv = np.clip(vn @ nrm([-.27, .36, .89]), 0, 1)[:, None] ** 30
    if buffers:
        # painted look: the texture already holds the light, so only a soft warm key, cool fill and bright rim are added
        side = np.clip(vn @ nrm([-.75, .55, .1]), 0, 1)[:, None] ** 2 * (1 - vn[:, 2:3].clip(0, 1)) ** 1.2
        wrap = np.clip(vn @ nrm([-.45, .7, .55]) * .6 + .4, 0, 1)[:, None]
        col = base * ([.50, .53, .74] + wrap * np.array([.92, .80, .50])) + side * np.array([1., .93, .72]) * (.25 + .9 * base)
        rgb, dep, nor = np.zeros((h * w, 3)), np.full(h * w, -9.), np.zeros((h * w, 3))
        rgb[pix], nor[pix] = np.clip(col, 0, 1) ** (1 / 2.2), vn
        dep[pix] = (L[:, 0, 0] * S[F[f, 0], 2] + L[:, 1, 0] * S[F[f, 1], 2] + L[:, 2, 0] * S[F[f, 2], 2])
        return rgb.reshape(h, w, 3), dep.reshape(h, w), nor.reshape(h, w, 3), h / span
    col = base * (key * [1.25, 1.16, 1.0] + fill * [.22, .26, .36] + [.30, .31, .36]) + rim * [.16, .17, .2] * (base + .15) + hv * .06
    out = img.reshape(-1, 3)
    out[pix] = np.clip(col, 0, 1) ** (1 / 2.2)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype("u1"))
    return im.resize(size, Image.LANCZOS)


def sheet(images, cols):
    w, h = images[0].size
    out = Image.new("RGB", (w * cols, h * -(-len(images) // cols)))
    for i, m in enumerate(images):
        out.paste(m, (i % cols * w, i // cols * h))
    return out
