"""legs.py name yaw [split]: middle of each leg of an animal at several heights, to place its joints. split: z between front and hind legs."""
import os
import sys
import numpy as np
sys.path.insert(0, os.getcwd())
from kit.beast import face_front
from kit.sculpt import Sculpt
from kit.sculptfig import BODY

name, yaw, split = sys.argv[1], float(sys.argv[2]), float((sys.argv[3:] or [0])[0])
b = Sculpt("sources/" + name, "body", BODY[2:], lambda c, m, p, q: (c, m * 0))
face_front(b, yaw)
P = np.concatenate([b.P, b.P[b.F].mean(1)])
for y in (.03, .08, .14, .20, .26, .32, .38, .45, .55, .65, .75):
    q = P[np.abs(P[:, 1] - y) < .025]
    row = []
    for z in (1, -1):
        for x in (1, -1):
            m = q[((q[:, 2] - split) * z > 0) & (q[:, 0] * x > 0)]
            row.append("%+.2f %+.2f w%.2f" % (*((m.min(0) + m.max(0)) / 2)[[0, 2]], np.ptp(m[:, 2])) if len(m) else "-")
    print(f"{y:.2f}  fl {row[0]} | fr {row[1]} | hl {row[2]} | hr {row[3]}")
