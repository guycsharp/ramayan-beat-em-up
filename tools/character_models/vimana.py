"""The Pushpaka Vimana, a model without a skeleton:  python vimana.py [length in metres]
It faces +Z like the characters. The rider's place on the deck is at x = z = 0 and the keel is at y = 0."""
import json
import os
import struct
import sys
import numpy as np
from PIL import Image
from build import HERE, OUT
from kit.gltf import png
from kit.sculpt import raster, raw, smooth_normals


def static(path, name, P, N, UV, F, image):
    """A textured mesh as .glb."""
    bins, views, acc = b"", [], []

    def add(a, kind=None, comp=None, target=None):
        nonlocal bins
        d = a if isinstance(a, bytes) else a.tobytes()
        views.append(dict(buffer=0, byteOffset=len(bins), byteLength=len(d), **({"target": target} if target else {})))
        bins += d + b"\0" * (-len(d) % 4)
        if kind:
            acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=a.size // {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[kind], type=kind,
                            **({"min": a.min(0).tolist(), "max": a.max(0).tolist()} if kind == "VEC3" else {})))
    for a, kind in ((P, "VEC3"), (N, "VEC3"), (UV, "VEC2")):
        add(a.astype("<f4"), kind, 5126, 34962)
    add(F.astype("<u4").reshape(-1), "SCALAR", 5125, 34963)
    add(image)
    g = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=name, mesh=0)],
             meshes=[dict(name=name, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2), indices=3, material=0)])],
             materials=[dict(name=name, doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.8))],
             textures=[dict(source=0)], images=[dict(bufferView=4, mimeType="image/png")], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(bins))])
    j = json.dumps(g).encode()
    j += b" " * (-len(j) % 4)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bins)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bins), b"BIN\0") + bins)


if __name__ == "__main__":
    length = float(sys.argv[1]) if len(sys.argv) > 1 else 7.
    r = raw(os.path.join(HERE, "sources", "vimana", "body.glb"))
    P, F, UV = r["P"].copy(), r["F"], r["UV"]
    if np.ptp(P[:, 0]) > np.ptp(P[:, 2]):  # sculpted with the swan's head to -X
        P = np.c_[P[:, 2], P[:, 1], -P[:, 0]]
    P[:, 0] -= (P[:, 0].min() + P[:, 0].max()) / 2
    P[:, 1] -= P[:, 1].min()
    P *= length / np.ptp(P[:, 2])
    e = P[F]
    fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])
    area = np.linalg.norm(fn, axis=1) / 2
    mid = e.mean(1)
    up = (fn[:, 1] / (2 * area + 1e-12) > .95) & (np.abs(mid[:, 0]) < .06 * length) & (mid[:, 1] < .2 * length)
    h, edge = np.histogram(mid[up, 1], 200, weights=area[up])
    level = edge[h.argmax()]
    deck = up & (np.abs(mid[:, 1] - level) < .012 * length)
    level = np.average(mid[deck, 1], weights=area[deck])
    # colour: the sculpt is flatter than the painting, and the bow has a green floor; make it crimson like the curtains
    im = np.asarray(r["base"].resize((1024, 1024), Image.LANCZOS)) / 255.
    flat = im.reshape(-1, 3).copy()
    lum = flat @ [.3, .59, .11]
    flat = np.clip((lum[:, None] + (flat - lum[:, None]) * 1.02 - .42) * 1.28 + .40, 0, 1) * [1.0, 1.05, .95]
    ao = np.asarray(Image.open(os.path.join(HERE, "sources", "vimana", "body_ao.png")).convert("L").resize((1024, 1024), Image.LANCZOS)).reshape(-1, 1) / 255.
    near = (fn[:, 1] / (2 * area + 1e-12) > .5) & (np.abs(mid[:, 0]) < .13 * length) & (mid[:, 1] < level + .03 * length)
    t, _ = raster(UV, F[near], P, 1024, 1024)
    o = im.reshape(-1, 3)
    green = np.zeros(len(o), bool)
    green[t] = True
    green &= (o[:, 1] > o[:, 0] * 1.15) & (o[:, 1] > o[:, 2] * 1.15)
    flat[green] = (lum[green, None] / max(lum[green].mean(), 1e-3)) * [.50, .10, .11] if green.any() else 0
    flat *= .45 + .55 * ao
    # the middle of the free deck between the swan's neck and the pavilion
    boards = deck & (np.abs(mid[:, 0]) < .04 * length)
    roof = P[(P[:, 1] > level + .16 * length) & (P[:, 2] < 0)][:, 2].max()
    front = mid[boards, 2].max()
    P[:, 2] -= (roof + front) / 2
    static(os.path.join(OUT, "vimana.glb"), "Vimana", P, smooth_normals(P, F), UV, F, png(np.clip(flat, 0, 1).reshape(1024, 1024, 3)))
    print(f"vimana: {len(F)} triangles, deck at {level:.3f} m, free deck {front - roof:.2f} m long, size {np.ptp(P, 0).round(2)}, z {P[:, 2].min():.2f} to {P[:, 2].max():.2f}, red floor {green.sum()} texels")
