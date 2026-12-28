"""Every important moment from the game's side camera, facing right (top) and left.  python sideview.py out.png name"""
import os
import sys
import numpy as np
from build import OUT
from kit.gltf import Glb
from kit.render import shot, sheet

out, name = sys.argv[1:3]
g = Glb(os.path.join(OUT, name + ".glb"))
when = [("idle", 0), ("walk", .1), ("walk", .5)] + [(a, f) for a in g.anims if a.startswith("attack") for f in (.25, .5)] + [("knocked_down", 1), ("get_up", .5)]
span = g.P[:, 1].max() * 1.75
im = [shot(g, a, f * g.length(a), y, 8, size=(250, 270), span=span, ss=1) for y in (-90, 90) for a, f in when]
sheet(im, len(when)).save(out)
