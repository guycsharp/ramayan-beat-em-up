"""Figure + clips -> .glb"""
import numpy as np
from scipy.spatial.transform import Rotation
from . import gltf
from .clear import clear
from .surrender import lay
from .worn import carry
from .pose import solve, swing, bake

DEFAULT_PROPS = (("sword", 1.), ("left", 1.), ("arrow", .01), ("draw", 0.), ("take", 0.))


def animate(c, clips, props=DEFAULT_PROPS):
    if hasattr(c, "animate"):  # creatures with their own skeleton
        return c.animate(clips)
    out = {}
    r = c.rig
    for name, (loop, keys) in clips.items():
        G, T, q = solve(r, keys, loop, c.u, c.grip, extra=(*props, *getattr(c, "extra", ())))
        if hasattr(c, "worn"):
            carry(c, G, T, q["take"][:, 0])
        if "string" in c.props:
            i, k = r.index[c.props["string"]], q["draw"][:, 0]
            h = r.index["RightHand"]
            hold = T[:, h] + np.einsum("fij,j->fi", G[:, h], c.grip["Right"] - r.pos[h])
            T[:, i] += (hold - T[:, i]) * np.clip(k, 0, 1)[:, None]
        for bone, a, b, w in getattr(c, "halfway", []):
            i, a, b = r.index[bone], r.index[a], r.index[b]
            v = Rotation.from_matrix(np.einsum("fji,fjk->fik", G[:, a], G[:, b])).as_rotvec() * w
            G[:, i], T[:, i] = np.einsum("fij,fjk->fik", G[:, a], Rotation.from_rotvec(v).as_matrix()), T[:, b]
        if hasattr(c, "after"):  # wings
            c.after(c, G, T, q)
        for bone, pts, axis in getattr(c, "long", []):
            clear(r, G, T, bone, pts, axis)
        if "lay" in q and q["lay"].max() > .5:
            lay(c, G, T, np.clip(q["lay"][:, 0], 0, 1))
        trail = q["trail"][:, 0] if "trail" in q and q["trail"].max() > 0 else None
        swing(r, G, T, loop, c.u, floor=trail is None, trail=trail)
        S = {r.index[b]: np.clip(q[p][:, 0], .01, 1) for p, bs in c.props.items() if p in q for b in ([bs] if isinstance(bs, str) else bs)}
        if "held" in q and q["held"].min() < .5:
            S.update({r.index[d[0]]: np.clip(q["held"][:, 0], .01, 1) for d in c.drops})
        if hasattr(c, "worn"):
            t = (q["take"][:, 0] > .02).astype(float)
            S[r.index["BowCord"]], S[r.index["WornCord"]] = np.clip(t, .01, 1), np.clip(1 - t, .01, 1)
        out[name] = bake(r, G, T, S)
    return out


def export(c, name, clips, path, weights=None):
    if weights:
        m, uv, image = c.finish(weights)
        return gltf.write(path, name, m, c.rig, None, animate(c, clips), uv=uv, image=image)
    m = c.build()
    return gltf.write(path, name, m, c.rig, c.pal.colors, animate(c, clips))
