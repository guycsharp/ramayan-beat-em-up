"""Pictures from finished .glb files:  python preview.py out.png views|clip:<name>|clips rama [span]"""
import os
import sys
import numpy as np
from build import OUT
from kit.gltf import Glb
from kit.render import shot, sheet

if __name__ == "__main__":
    out, mode, name = sys.argv[1:4]
    g = Glb(os.path.join(OUT, name + ".glb"))
    span = float(sys.argv[4]) if len(sys.argv) > 4 else (g.P[:, 1].max()) * 1.25
    if mode == "views":
        im = [shot(g, "idle", 0, y, span=span, size=(520, 640)) for y in (0, 40, 90, 180)]
        sheet(im, 4).save(out)
    elif mode.startswith("hero:"):
        # hero:idle@0,attack_1@.21  -> large poses side by side
        im = []
        for item in mode[5:].split(","):
            n, t = item.split("@")
            im.append(shot(g, n, float(t), -52, 6, span=span * 1.12, size=(760, 820)))
        sheet(im, len(im)).save(out)
    elif mode == "face":
        y = [i for i, n in enumerate(g.names) if n == "Head"][0]
        c = g.pose()[0]
        top = c[:, 1].max()
        im = [shot(g, None, 0, a, span=span * .36, center=(0, float(sys.argv[5]) if len(sys.argv) > 5 else top * .86, 0), size=(520, 520)) for a in (0, 40, 90)]
        sheet(im, 3).save(out)
    else:
        names = list(g.anims) if mode == "clips" else mode.split(":")[1].split(",")
        im = []
        for n in names:
            for t in np.linspace(0, g.length(n), 8):
                im.append(shot(g, n, t, 60, span=span * 1.35, size=(230, 230) if mode == "clips" else (330, 330), ss=2))
        sheet(im, 8).save(out)
