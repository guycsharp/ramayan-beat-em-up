"""Playable heroes. Original designs based on the traditional descriptions."""
import numpy as np
from kit import clips
from kit.field import rot
from kit.mesh import tube, place
from kit.sculpt import Sculpt, smoothstep
from kit.sculptfig import SculptFigure, BODY, limb
from kit.cutout import Cutout
from kit.finish import painter
from kit.weapons import arrow, bowstring
from .rama_look import SRC, recolor

# joints as fractions of total height
JOINTS = dict(Hips=(0, .34, .03), Spine=(0, .385, .03), Chest=(0, .44, .03), UpperChest=(0, .50, .025), Neck=(0, .585, .015), Head=(0, .625, .015),
              Shoulder=(.045, .555, .02), UpperArm=(.125, .550, .03), LowerArm=(.237, .545, .03), Hand=(.355, .545, .035),
              UpperLeg=(.065, .30, .025), LowerLeg=(.107, .178, .025), Foot=(.137, .062, .0), Toes=(.145, .025, .075))


def _weights(P, c):
    """Which bones move which part of Rama's body."""
    r = c.rig
    W = np.zeros((len(P), len(r.names)))
    s, y, z = P[:, 0], P[:, 1], P[:, 2]
    x = np.abs(s)

    def put(bone, w):
        W[:, r.index[bone]] += w
    dark = c.part.vertex_color
    hairy = (dark[:, 2] > dark[:, 0] + .08) & (dark @ [.3, .59, .11] < .36)
    head = np.maximum(smoothstep(.600, .625, y) * (x < .30), (hairy & (y > .53) & (x < .22) & ((z < .0) | (y > .58))).astype(float))
    rest = 1 - head
    # hair at the back and the topknot swing on their own bones
    loose = head * hairy * smoothstep(.70, .58, y) * smoothstep(-.03, -.09, z)
    top = head * smoothstep(.885, .91, y) * (x < .11) * (np.abs(z - .015) < .11)
    put("Head", head - loose - top)
    put("Topknot1", top)
    put("Hair1", loose * smoothstep(.57, .64, y))
    put("Hair2", loose * (1 - smoothstep(.57, .64, y)))
    # arms, with the shoulder guards riding between shoulder and arm
    arm = rest * smoothstep(.095, .15, x) * smoothstep(.44, .475, y)
    ua, la, ha = limb(x, [.237, .357], .018)
    # shoulder guards stay rigid and turn half-way with the arm
    round_arm = np.hypot(y - .548, z - .03)
    plate = (rest > .5) & (x > .078) & (x < .215) & ((y > .588) | ((round_arm > .050) & (y > .505) & (np.abs(z - .03) > .046)) | ((y > .572) & (x < .15)))
    c.rigid = {"LeftGuard": (plate & (s > 0)).astype(float), "RightGuard": (plate & (s < 0)).astype(float)}
    for side, k in (("Left", 1), ("Right", -1)):
        m = arm * (s * k > 0)
        put(side + "UpperArm", m * ua)
        put(side + "LowerArm", m * la)
        put(side + "Hand", m * ha)
    body = rest - arm
    low = smoothstep(.395, .355, y)
    a, b, d = limb(y, [.445, .50], .025)
    neck = smoothstep(.575, .60, y) * (x < .07)
    put("Neck", body * neck)
    t = body * (1 - neck) * (1 - low)
    put("Spine", t * a)
    put("Chest", t * b)
    put("UpperChest", t * d)
    # skirt, front sash and legs
    low = body * low
    sash = low * (x < .062) * (z > .095) * (y > .17) * (y < .372) * smoothstep(.375, .36, y)
    sash = sash * (dark[:, 0] > dark[:, 2] + .05)
    i = np.clip((.36 - y) / .15 * 3 - .5, 0, 2)
    for n in range(3):
        put(f"Sash{n + 1}", sash * np.clip(1 - np.abs(i - n), 0, 1))
    low = low - sash
    red = (dark[:, 0] > 2.2 * dark[:, 1])
    skirt = (y > .262) & (red | (np.hypot(x, z - .03) > .088 + .28 * (.36 - y)))
    leg = np.where(skirt, .50 * smoothstep(.36, .27, y), smoothstep(.335, .245, y))
    put("Hips", low * (1 - leg))
    ul, ll, ft = limb(-y, [-.182, -.066], .014)
    toe = ft * smoothstep(.07, .10, z)
    for side, k in (("Left", 1), ("Right", -1)):
        m = low * leg * smoothstep(-.014, .014, s * k)
        put(side + "UpperLeg", m * ul)
        put(side + "LowerLeg", m * ll)
        put(side + "Foot", m * (ft - toe))
        put(side + "Toes", m * toe)
    return np.maximum(W, 0) + 1e-9


def arms_flat(pos):
    """Arms turn away from the painted light, so they get less of it."""
    return .55 * smoothstep(.19, .24, np.abs(pos[:, 0])) * (pos[:, 1] > .42)


def rama():
    H = 1.85
    c = SculptFigure(Sculpt(SRC, "body", BODY[2:], recolor, finish=painter(SRC), flat=arms_flat), H, JOINTS, (.402, .543, .038))
    X = lambda *p: np.array(p) * H
    r = c.rig
    r.chain("Sash", "Hips", [X(0, .362, .135), X(0, .31, .14), X(0, .26, .15), X(0, .20, .155)], stiff=.16, gravity=.001)
    r.chain("Hair", "Head", [X(0, .68, -.07), X(0, .60, -.10), X(0, .53, -.13)], stiff=.22, damp=.7)
    r.chain("Topknot", "Head", [X(0, .895, .015), X(0, .99, .015)], stiff=.25, damp=.72)
    for side in ("Left", "Right"):
        c.guard(side + "Guard", (side + "Shoulder", side + "UpperArm"), .5)
    # sword
    r.add("Sword", "RightHand", c.grip["Right"])
    c.props["sword"] = "Sword"
    L = 1.10
    s = Cutout(SRC, "sword", (640, 448), thick=.017, bevel=.022)
    R = c.held("Right")
    c.attach(s, R, c.grip["Right"] - R @ [0, .150 * L, 0], [L * 1.55, L, L], "Sword")
    # bow; painted with its string side at +X, which must face the archer
    L = 1.22
    b = Cutout(SRC, "bow", (640, 448), thick=.016, bevel=.02)
    R = c.held("Left") @ rot(0, 180, 0)
    mid = b.P[np.abs(b.P[:, 1] - .5) < .03][:, 0].mean()
    c.attach(b, R, c.grip["Left"] - R @ [mid * L * 1.25, .5 * L, 0], [L * 1.25, L, L * 1.25], "LeftHand")
    bowstring(c, b, L, 1.25, mid)
    arrow(c, length=.62, fire=True)
    # quiver on the right hip
    q = Sculpt(SRC, "quiver", (640, 448), flat=.15)
    c.attach(q, rot(-24, 0, 16), X(-.105, .255, -.045), np.array([.60, .56, .60]), "Hips")
    return c, clips.sword_and_bow(lie=.36), _weights
