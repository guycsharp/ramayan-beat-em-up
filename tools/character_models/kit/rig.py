"""Skeleton. Every bone rests unrotated, so pose rotations use the character's own axes."""
import numpy as np


class Rig:
    def __init__(self):
        self.names, self.parent, self.pos, self.index, self.springs = [], [], [], {}, []

    def add(self, name, parent, pos):
        self.index[name] = len(self.names)
        self.names.append(name)
        self.parent.append(-1 if parent is None else self.index[parent])
        self.pos.append(np.asarray(pos, float))
        return name

    def __getitem__(self, name):
        return self.pos[self.index[name]]

    def chain(self, prefix, parent, pts, stiff=.25, damp=.75, gravity=.0):
        """Hanging bones (cloth, hair, tails) that swing by themselves in every animation."""
        names, p = [], parent
        for i, q in enumerate(pts[:-1]):
            p = self.add(f"{prefix}{i + 1}", p, q)
            names.append(p)
        self.springs.append(dict(bones=names, tip=np.asarray(pts[-1], float), stiff=stiff, damp=damp, gravity=gravity))
        return names

    def one(self, name, n):
        W = np.zeros((n, len(self.names)))
        W[:, self.index[name]] = 1
        return W

    def along(self, names, t):
        """Weights sliding along a list of bones as t goes 0..1."""
        W = np.zeros((len(t), len(self.names)))
        x = np.clip(np.asarray(t) * len(names) - .5, 0, len(names) - 1)
        i = np.minimum(x.astype(int), len(names) - 1)
        j = np.minimum(i + 1, len(names) - 1)
        ix = np.array([self.index[n] for n in names])
        r = np.arange(len(t))
        np.add.at(W, (r, ix[i]), 1 - (x - i))
        np.add.at(W, (r, ix[j]), x - i)
        return W
