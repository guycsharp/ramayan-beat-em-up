"""Checks finished files against the model rules.  python check.py rama ..."""
import json
import os
import sys
import numpy as np
from build import OUT
from kit.gltf import Glb

BONES = "Hips Spine Chest UpperChest Neck Head".split() + [s + b for s in ("Left", "Right") for b in "Shoulder UpperArm LowerArm Hand UpperLeg LowerLeg Foot Toes".split()]
CFG = os.path.join(OUT, "..", "..", "config", "models")
HERO = dict(rama=1.85, lakshmana=1.80, hanuman=1.95, sita=1.70, jatayu=1.60, jambavan=2.30)
BOSS = """viradha subahu dushana trishiras khara maricha kabandha dundubhi mayavi vali akshayakumara suvannamaccha dhumraksha vajradamshtra
prahasta sumali ayomukhi mahanada kalanemi kumbhakarna atikaya indrajit makaradhwaja ahiravana mahodara ravana simhika surasa surpanakha sugriva vibhishana""".split()
OWN = ["jatayu", "suvannamaccha", "merfolk", "giant_bat", "simhika", "surasa", "sea_serpent"]  # wings reach above the head, a fish tail is measured stretched out, sea creatures stand half under water
bad = 0
for n in sys.argv[1:]:
    g = Glb(os.path.join(OUT, n + ".glb"))
    own = os.path.join(CFG, n + ".json")
    c = json.load(open(own if os.path.exists(own) else os.path.join(CFG, "rama.json")))
    if n in HERO:  # rules for heroes that may not have a file in the game yet
        c["stand_in"]["height"] = HERO[n]
        c["animations"]["magic"] = "magic"
    want = list(c["animations"].values())
    limit = 15000 if n in HERO or n in BOSS else 6000
    P = g.pose()[0]
    e = [b for b in BONES if b not in g.names and n != "sea_serpent"] + [a for a in want if a not in g.anims]
    if len(g.F) > limit:
        e.append(f"over {limit} triangles")
    if n not in OWN and abs(P[:, 1].max() / c["stand_in"]["height"] - 1) > .06:
        e.append(f"height {P[:, 1].max():.2f}")
    if abs(np.abs(g.W.sum(1) - 1)).max() > 1e-3 or not np.isfinite(g.P).all():
        e.append("weights")
    low = {}
    for a in g.anims:
        T = g.length(a)
        y = [g.pose(a, t)[0][:, 1].min() for t in np.linspace(0, T, 4)]
        low[a] = round(float(min(y)), 2)
    print(f"{n}: {len(g.F)} triangles, texture {g.tex.shape[1]}, height {P[:, 1].max():.2f}, {len(g.anims)} animations, lowest points {low}", "PROBLEMS " + str(e) if e else "OK")
    bad += len(e)
sys.exit(bool(bad))
