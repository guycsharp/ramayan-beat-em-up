"""Stylised heroic figure: big head and hands, chunky limbs. All sizes come from a spec."""
import os
import numpy as np
from .field import Field, rot, SIDES
from . import mesh as _mesh
from .mesh import Mesh, skin, hard, tube, ring, ball, place, lathe
from .rig import Rig

DEFAULTS = dict(
    height=1.85, bulk=1.0, legs=1.0, shoulders=1.0, waist=1.0, belly=0.0, chest=1.0, female=False,
    head=1.0, hand=1.0, race="human", skin="#c98a5a", palm=None, lips=None, iris="#4a2a12", brow="#1c130f",
    sclera="#fbf6ee", angry=0.35, eye=1.0, open_eyes=1.0, mouth="calm", nose=1.0, jaw=1.0, ears="round", neck=1.0, fists=True,
    headless=False, budget=15000,
    only_head=False, lite=False)


class Palette:
    def __init__(self):
        self.colors = []

    def __call__(self, c):
        if c not in self.colors:
            self.colors.append(c)
        assert len(self.colors) <= 64
        return self.colors.index(c)


class Figure:
    """Collects skeleton, soft fields and hard parts for one character."""

    def __init__(self, **spec):
        self.s = {**DEFAULTS, **spec}
        if self.s["budget"] < 8000:
            self.s["lite"] = True
        _mesh.DETAIL[0] = 1.0 if self.s["budget"] > 8000 else .7
        self.pal, self.rig, self.soft, self.hards, self.blockers = Palette(), Rig(), [], [], []
        self.props, self.extras = {}, []

    # --- parts ---------------------------------------------------------
    def add_soft(self, field, box, h, color, soft=.02, then=None, ao=True, share=1.0, hide=None, focus=None):
        """share: this part's portion of the triangles; hide(P): never seen; focus(P): where detail matters."""
        self.soft.append((field, box, h, self.pal(color), soft, then, share, hide, focus))
        if ao:
            self.blockers.append(field)
        return field

    def add(self, shape, color, bone, crease=40, shade=.55):
        """Hard part. bone: a name, a list of chained bones, or a function(P, t) -> weights."""
        P, F, t = shape
        if callable(bone):
            W = bone(P, t)
        elif isinstance(bone, str):
            W = self.rig.one(bone, len(P))
        else:
            W = self.rig.along(bone, t)
        self.hards.append(lambda P=P, F=F, W=W: hard(P, F, self.pal(color), self._wide(W), crease, shade))
        self.pal(color)

    def _wide(self, W):
        """Bones may be added after a part was made."""
        return np.pad(W, ((0, 0), (0, len(self.rig.names) - W.shape[1])))

    def both(self, fn):
        for side, s in SIDES:
            fn(side, s)

    def follow(self, field, soft=.03):
        """Weights copied from the nearest soft body part, for things worn on the skin."""
        return lambda P, t: field.weights(P, self.rig, soft * self.u)

    def build(self):
        """Mesh everything, fitting the triangle budget."""
        hards = [f() for f in self.hards]
        nh = sum(len(m.F) for m in hards)
        if os.environ.get("KIT_VERBOSE"):
            from collections import Counter
            n = Counter()
            for m in hards:
                n[self.pal.colors[int(m.C[0])], len(m.F)] += len(m.F)
            print(n.most_common(14))
        nh += sum(len(m.F) for m, _ in self.extras)
        room = self.s["budget"] * .97 - nh
        assert room > .30 * self.s["budget"], f"hard parts use {nh} triangles"
        total = sum(p[6] for p in self.soft)
        fine = max(.8, min(1.6, (9000 / room) ** .5))
        ms = []
        for field, box, h, col, soft, then, share, hide, focus in self.soft:
            m = skin(field, self.rig, box, h * fine, col, soft, room * share / total, hide, focus)
            ms.append(then(m) or m if then else m)
        if os.environ.get("KIT_VERBOSE"):
            print("hard", nh, "soft", [len(m.F) for m in ms])
        for m, bone in self.extras:
            m.W = self.rig.one(bone, len(m.P))
        mesh = Mesh.join(ms + hards + [m for m, _ in self.extras])
        occ = np.zeros(len(mesh.P))
        for d, w in ((.035, .5), (.08, .3), (.17, .2)):
            d *= self.u
            p = mesh.P + mesh.N * d
            f = np.min([b(p) for b in self.blockers], 0)
            occ += w * np.clip((d - f) / d, 0, 1.4)
        y = mesh.P[:, 1] / self.s["height"]
        mesh.S = np.clip(mesh.S - .42 * occ + .07 * mesh.N[:, 1] + .10 * (np.clip(y, 0, 1) - .55), .02, .98)
        return mesh


class Humanoid(Figure):
    def __init__(self, **spec):
        super().__init__(**spec)
        s = self.s
        self.u = u = s["height"] / 1.85
        self.b = b = s["bulk"]
        w = s["shoulders"]
        r = self.rig
        X = lambda x, y, z: np.array([x, y, z]) * u
        self.X = X
        r.add("Hips", None, X(0, .82, 0))
        r.add("Spine", "Hips", X(0, .93, 0))
        r.add("Chest", "Spine", X(0, 1.05, -.01))
        r.add("UpperChest", "Chest", X(0, 1.18, -.02))
        if not s["headless"]:
            r.add("Neck", "UpperChest", X(0, 1.37, -.02))
            r.add("Head", "Neck", X(0, 1.45, -.01))
        for side, k in SIDES:
            sx = .20 * w
            r.add(side + "Shoulder", "UpperChest", X(k * .05, 1.32, -.02))
            r.add(side + "UpperArm", side + "Shoulder", X(k * sx, 1.31, -.02))
            r.add(side + "LowerArm", side + "UpperArm", X(k * (sx + .23), 1.31, -.02))
            r.add(side + "Hand", side + "LowerArm", X(k * (sx + .45), 1.31, -.02))
        for side, k in SIDES:
            r.add(side + "UpperLeg", "Hips", X(k * .105 * (.6 + .4 * w), .79, 0))
            r.add(side + "LowerLeg", side + "UpperLeg", X(k * .125 * (.6 + .4 * w), .44, .01))
            r.add(side + "Foot", side + "LowerLeg", X(k * .135 * (.6 + .4 * w), .105, -.02))
            r.add(side + "Toes", side + "Foot", X(k * .145 * (.6 + .4 * w), .035, .11))
        self.sx, self.lx = .20 * w, .12 * (.6 + .4 * w)
        self.palm = s["palm"] or s["skin"]
        if s["only_head"]:
            self.body = None
        else:
            self._torso()
            self._feet()
            self._hands()
        if not s["headless"]:
            self.hc, self.hs = X(0, 1.635, .0), u * s["head"]
            self.hc[1] = 1.44 * u + .195 * self.hs
            self._head()

    # point in head space -> world
    def h(self, x, y, z):
        return self.hc + np.array([x, y, z]) * self.hs

    def _torso(self):
        s, u, b, X, w = self.s, self.u, self.b, self.X, self.s["shoulders"]
        sx, lx, L = self.sx, self.lx, s["legs"]
        c, wa, B = s["chest"], s["waist"], s["belly"]
        f = self.body = Field()
        E = lambda bone, p, r, k=.05, op="+", r3=None: f.ell(bone, X(*p), np.array(r) * u, k * u, op, r3)
        K = lambda bone, p, q, ra, rb, k=.05: f.cap(bone, X(*p), X(*q), ra * u, rb * u, k * u)
        E("Hips", (0, .81, 0), (.155 * wa ** .5 * (1.08 if s["female"] else 1), .105, .115))
        E("Spine", (0, .95, 0), (.125 * wa, .12, .095 * wa), .07)
        E("Chest", (0, 1.10, -.01), (.165 * c * w ** .5, .15, .125 * c), .06)
        E("UpperChest", (0, 1.23, -.02), (.185 * w * c ** .5, .115, .12 * c), .05)
        if B:
            E("Spine", (0, .95, .05 + .05 * B), (.15 + .07 * B, .15 + .05 * B, .09 + .11 * B), .07)
        if s["female"]:
            f.ell("UpperChest", X(.07, 1.175, .075), np.array([.068, .066, .062]) * u, .035 * u)
            f.ell("UpperChest", X(-.07, 1.175, .075), np.array([.068, .066, .062]) * u, .035 * u)
        else:
            for k in (1, -1):
                f.ell("UpperChest", X(k * .082 * w, 1.225, .062 * c), np.array([.112 * w, .072, .056 * c]) * u, .022 * u, r3=rot(0, k * 14, -k * 12))
                if B < .3:
                    for y, r in ((1.105, .036), (1.035, .036), (.965, .038)):
                        E("Spine", (k * .042, y, .083 * wa), (.045, r, .03), .014)
                E("Chest", (k * .135 * w, 1.13, -.05), (.06 * b, .13, .07), .04)
        K("Left" + "Shoulder", (.05, 1.36, -.03), (sx - .02, 1.34, -.03), .055 * b, .05 * b)
        K("Right" + "Shoulder", (-.05, 1.36, -.03), (-sx + .02, 1.34, -.03), .055 * b, .05 * b)
        nk = s["neck"]
        if not s["headless"]:
            K("Neck", (0, 1.32, -.025), (0, 1.47, -.005), .078 * nk, .068 * nk, .05)
        # arms
        E("*UpperArm", (sx + .015, 1.32, -.02), (.095 * b, .088 * b, .088 * b), .035)
        K("*UpperArm", (sx, 1.31, -.02), (sx + .22, 1.31, -.02), .06 * b, .052 * b, .03)
        E("*UpperArm", (sx + .13, 1.32, .012), (.085, .052 * b, .05 * b), .02)
        E("*UpperArm", (sx + .12, 1.305, -.055), (.095, .05 * b, .045 * b), .02)
        K("*LowerArm", (sx + .23, 1.31, -.02), (sx + .45, 1.31, -.02), .054 * b, .042 * b ** .7, .03)
        E("*LowerArm", (sx + .305, 1.312, -.015), (.105, .062 * b, .066 * b), .025)
        # legs
        E("*UpperLeg", (.085, .77, -.055), (.095, .10, .085), .05)
        K("*UpperLeg", (lx, .77, 0), (lx + .012, .46, .012), .105 * L, .072 * L, .04)
        E("*UpperLeg", (lx + .012, .64, .035), (.085 * L, .15, .075 * L), .03)
        K("*LowerLeg", (lx + .012, .44, .01), (lx + .02, .12, -.015), .068 * L, .05 * L ** .7, .03)
        E("*LowerLeg", (lx + .02, .445, .045), (.05 * L, .05, .04 * L), .02)
        E("*LowerLeg", (lx + .018, .33, -.035), (.072 * L, .11, .068 * L), .025)
        x = (sx + .50) * u
        self.add_soft(f, ((-x, .07 * u, -.32 * u), (x, 1.50 * u, (.32 + .2 * B) * u)), .026 * u, s["skin"], .022 * u,
                      then=lambda m: self.finish_body(m), share=2.2, hide=lambda P: self.hidden(P))

    def hidden(self, P):
        """Skin covered by clothes."""
        return np.zeros(len(P), bool)

    def finish_body(self, m):
        for fn in getattr(self, "body_paint", []):
            fn(m)
        return m

    def _feet(self):
        u, X, lx, L = self.u, self.X, self.lx + .02, self.s["legs"] ** .6
        f = self.feet = Field()
        for side, k in SIDES:
            P = lambda x, y, z: X(k * (lx + x), y, z)
            f.cap(side + "LowerLeg", P(0, .20, -.018), P(0, .11, -.018), .054 * L * u, .05 * L * u)
            f.ell(side + "Foot", P(0, .05, -.045), np.array([.05, .05, .055]) * L * u, .04 * u)
            f.cap(side + "Foot", P(0, .085, -.01), P(.012, .045, .10), .05 * L * u, .042 * L * u, .04 * u)
            for i, (x, z, r) in enumerate(((-.03, .185, .03), (.008, .185, .023), (.037, .172, .021), (.062, .15, .019))):
                f.cap(side + "Toes", P(.012 + x * .8, .035, .11), P(.012 + x, .022, z), .03 * u, r * u, .012 * u)
        f.disp.append(lambda p: np.where(p[:, 1] < 0, p[:, 1] * 3, 0))
        a = (lx + .14) * u
        self.add_soft(f, ((-a, -.03 * u, -.15 * u), (a, .185 * u, .26 * u)), .0195 * u, self.s["skin"], .02 * u, share=.9)

    def _hands(self):
        """Closed fists hold weapons along the rest pose's forward axis."""
        u, X, hh = self.u, self.X, self.s["hand"]
        f = self.hands = Field()
        wx = self.sx + .45
        self.grip = {}
        for side, k in SIDES:
            P = lambda x, y, z: X(k * (wx + x * hh), 1.31 + y * hh, -.02 + z * hh)
            r = u * hh
            f.cap(side + "LowerArm", X(k * (wx - .04), 1.31, -.02), X(k * wx, 1.31, -.02), .043 * self.b ** .7 * u, .042 * u, 0)
            f.ell(side + "Hand", P(.055, .0, 0), np.array([.07, .042, .068]) * r, .03 * u)
            for i in range(4):
                z = .052 - i * .034
                q = (.0215, .023, .022, .019)[i] * r
                if self.s["fists"]:
                    pts = [(.09, .002, z), (.142, -.018, z), (.138, -.066, z), (.088, -.074, z)]
                else:
                    pts = [(.09, .0, z), (.145, -.008, z * 1.25), (.19, -.03, z * 1.35)]
                f.chain(side + "Hand", [P(*p) for p in pts], [q] * len(pts), .009 * u)
            th = [(.03, -.015, .055), (.07, -.055, .075), (.118, -.088, .055)] if self.s["fists"] else [(.03, -.01, .055), (.07, -.03, .095), (.11, -.045, .11)]
            f.chain(side + "Hand", [P(*p) for p in th], np.array([.029, .025, .021]) * r, .012 * u)
            self.grip[side] = P(.098, -.036, 0) if self.s["fists"] else P(.11, -.05, 0)
        lo = X(wx - .03, 1.31 - .13 * hh, -.02 - .10 * hh)
        hi = X(wx + .23 * hh, 1.31 + .06 * hh, -.02 + .14 * hh)
        for side, k in SIDES:
            a, b = (lo, hi) if k > 0 else (np.array([-hi[0], lo[1], lo[2]]), np.array([-lo[0], hi[1], hi[2]]))
            self.add_soft(f, (a, b), .0165 * u * hh, self.s["skin"], .015 * u, ao=k > 0, share=.75)

    def held(self, side):
        """Local weapon space (+Y along the weapon, +X towards the knuckles) -> rest pose."""
        k = 1.0 if side == "Left" else -1.0
        return np.array([[k, 0, 0], [0, 0, -k], [0, 1, 0]])

    def weapon(self, shape, color, side="Right", bone=None, crease=40, shade=.55):
        self.add(place(shape, self.held(side), self.grip[side], self.u), color, bone or side + "Hand", crease, shade)

    # --- head ----------------------------------------------------------
    def _head(self):
        s, hs, h = self.s, self.hs, self.h
        race = s["race"]
        f = self.head = Field()
        E = lambda p, r, k=.04, op="+": f.ell("Head", h(*p), np.array(r) * hs, k * hs, op)
        K = lambda p, q, a, b, k=.03: f.cap("Head", h(*p), h(*q), a * hs, b * hs, k * hs)
        M = lambda fn: [fn(k) for k in (1, -1)]
        jw = s["jaw"]
        E((0, .055, -.02), (.155, .148, .165))
        E((0, -.055, .025), (.125, .13, .125))
        eye_y, eye_x = .0, .062
        if race in ("human", "rakshasa"):
            M(lambda k: K((k * .085 * jw, -.115, .015), (k * .025 * jw, -.165, .085), .045 * jw, .036 * jw))
            if s["female"]:
                E((0, -.16, .09), (.03, .028, .03))
            M(lambda k: E((k * .075, -.055, .085), (.046, .042, .046), .03))
            M(lambda k: K((k * .112, .052 + .01 * s["angry"], .092), (k * .022, .046 - .02 * s["angry"], .137), .02, .023 if race == "human" else .032, .03))
            f.ell("Head", h(.062, -.002, .155), np.array([.054, .041, .052]) * hs, .02 * hs, "-")
            f.ell("Head", h(-.062, -.002, .155), np.array([.054, .041, .052]) * hs, .02 * hs, "-")
            n = s["nose"]
            K((0, .025, .128), (0, -.045, .165), .015, .019 * n, .02)
            E((0, -.052, .166), (.021 * n, .018, .02), .012)
            M(lambda k: E((k * .02 * n, -.056, .15), (.015 * n, .013, .017), .01))
            if s["mouth"] == "calm":
                full = 1.0 if s["female"] else .72
                M(lambda k: K((0, -.095, .143), (k * .044, -.088, .126), .0095 * full, .004, .008))
                M(lambda k: K((0, -.109, .138), (k * .034, -.099, .126), .011 * full, .005, .008))
            else:
                E((0, -.105, .152), (.062, .03, .035), .012, "-")
                M(lambda k: K((0, -.074, .15), (k * .06, -.085, .12), .012, .012, .012))
                M(lambda k: K((0, -.137, .135), (k * .055, -.118, .115), .014, .012, .012))
        elif race == "vanara":
            E((0, -.075, .10), (.085, .065, .075), .03)
            E((0, -.135, .06), (.075, .045, .07), .03)
            M(lambda k: E((k * .10, -.05, .05), (.055, .06, .06), .03))
            M(lambda k: K((k * .105, .058, .092), (k * .02, .045 - .015 * s["angry"], .135), .024, .026, .03))
            f.ell("Head", h(.06, .0, .155), np.array([.052, .041, .052]) * hs, .02 * hs, "-")
            f.ell("Head", h(-.06, .0, .155), np.array([.052, .041, .052]) * hs, .02 * hs, "-")
            E((0, -.035, .165), (.028, .018, .022), .02)
            M(lambda k: E((k * .012, -.04, .188), (.007, .006, .01), .006, "-"))
            M(lambda k: K((0, -.092, .180), (k * .05, -.082, .145), .008, .005, .010))
            M(lambda k: K((0, -.112, .170), (k * .042, -.10, .140), .011, .006, .010))
        elif race == "bear":
            eye_y, eye_x = .025, .066
            E((0, .02, -.02), (.185, .165, .175), .05)
            E((0, -.055, .13), (.075, .062, .10), .035)
            E((0, -.10, .11), (.062, .035, .085), .02)
            M(lambda k: E((k * .11, -.06, .03), (.075, .085, .08), .04))
            M(lambda k: K((k * .10, .072, .10), (k * .03, .062, .135), .022, .024, .03))
            f.ell("Head", h(.066, .025, .17), np.array([.048, .04, .055]) * hs, .02 * hs, "-")
            f.ell("Head", h(-.066, .025, .17), np.array([.048, .04, .055]) * hs, .02 * hs, "-")
        er = s["ears"]
        if er == "round":
            M(lambda k: E((k * .152, -.015, -.01), (.022, .048, .034), .01))
            M(lambda k: E((k * .168, -.012, .0), (.012, .03, .018), .008, "-"))
        elif er == "point":
            M(lambda k: K((k * .145, -.02, -.01), (k * .225, .055, -.055), .035, .008, .012))
        elif er == "vanara":
            M(lambda k: E((k * .165, .0, -.015), (.022, .055, .045), .01))
            M(lambda k: E((k * .18, .0, .002), (.012, .035, .025), .008, "-"))
        elif er == "bear":
            M(lambda k: E((k * .135, .165, -.02), (.055, .055, .025), .015))
            M(lambda k: E((k * .135, .168, .008), (.032, .032, .016), .01, "-"))
        f.cap("Neck", self.X(0, 1.38, -.02), self.X(0, 1.5, -.005), .07 * self.s["neck"] * self.u, .064 * self.s["neck"] * self.u, .03 * self.u)
        self.face_paint = []

        def finish(m):
            for fn in self.face_paint:
                fn(m)
            return m
        box = (h(-.26, -.24, -.23), h(.26, .25, .27))
        self.add_soft(f, box, .0112 * hs, s["skin"], .02 * hs, then=finish, share=3.0,
                      hide=lambda P: self.covered(P), focus=lambda P: 1 + 14 * (((P - self.hc)[:, 2] > .07 * hs) & ((P - self.hc)[:, 1] < .12 * hs)))
        self.eye = (eye_x, eye_y)
        self._eyes(eye_x, eye_y)
        if s["lips"]:
            ly, lw = (-.1, .046) if race == "human" or race == "rakshasa" else (-.1, .048)

            def lips(P):
                q = (P - self.hc) / hs
                return np.where(q[:, 2] > .09, 1 - (q[:, 0] / lw) ** 2 - ((q[:, 1] - ly - 5 * q[:, 0] ** 2) / (.0165 if s["female"] else .0125)) ** 2, -1)
            if s["mouth"] == "calm":
                self.face_paint.append(lambda m: m.paint(lips, self.pal(s["lips"])))
        if s["mouth"] != "calm":
            self._snarl()

    def covered(self, P):
        """Scalp under hair or a helmet."""
        return np.zeros(len(P), bool)

    def _eyes(self, ex, ey):
        s, h, hs, e = self.s, self.h, self.hs, self.s["eye"]
        z = {"human": .118, "rakshasa": .118, "vanara": .114, "bear": .132}[s["race"]]
        rx, ry, rz = np.array([.047, .036 * s["open_eyes"], .034]) * e
        for k in (1, -1):
            def on_eye(x, y, lift, k=k):
                """Point on the eyeball at an offset from its centre."""
                T = rot(0, k * 12, k * 7)
                q = np.array([x, y, 0.])
                d = np.sqrt(np.clip(1 - (x / rx) ** 2 - (y / ry) ** 2, .02, 1))
                q[2] = rz * d + lift
                return h(*(T @ q + [k * ex, ey, z]))

            def disc(cx, cy, r, lift, color, n, shade):
                n = min(n, 7) if s["lite"] else n
                a = 2 * np.pi * np.arange(n) / n
                lim = ry * .96
                pts = [on_eye(cx, cy, lift + r * .16)] + [on_eye(cx + r * np.cos(t), np.clip(cy + r * np.sin(t), -lim, lim * .9), lift) for t in a]
                self.add((np.array(pts), np.array([(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]), np.zeros(n + 1)), color, "Head", 180, shade)
            P, F, t = ball((0, 0, 0), np.array([rx, ry, rz]), 6 if s["lite"] else 12)
            P = P @ rot(0, k * 12, k * 7).T + [k * ex, ey, z]
            self.add((self.hc + P * hs, F, t), s["sclera"], "Head", 180, .62)
            look = -k * .007 * e
            disc(look, -.001, .0235 * e, .0012, s["brow"], 12, .4)
            disc(look, -.001, .0205 * e, .0024, s["iris"], 12, .72)
            disc(look, -.001, .0105 * e, .0036, "#120a0a", 9, .3)
            disc(look - .008 * e, .010 * e, .0055 * e, .0050, "#ffffff", 6, .95)
            oe, an = s["open_eyes"], s["angry"]
            # upper lid line and brow
            a = np.linspace(-1, 1, 5 if s["lite"] else 7)
            lid = [h(k * (ex + .047 * e * x), ey + (.036 * oe * (1 - abs(x) ** 2.2) + .006 * x - .002) * e + .002, z + .034 * e * np.sqrt(max(1 - (x * .93) ** 2, 0)) * .93 + .004 - .014 * max(x, 0) ** 2) for x in a]
            self.add(tube(lid, np.interp(a, np.linspace(-1, 1, 7), [.002, .0055, .007, .0075, .0075, .0065, .002]) * hs * e, 3 if s["lite"] else 5), s["brow"], "Head", 180, .4)
            b0 = {"human": .150, "rakshasa": .157, "vanara": .150, "bear": .155}[s["race"]]
            by = ey + .062 * e
            br = [h(k * (.02 + .10 * x), by - .024 * an * (1 - x) + .016 * np.sin(np.pi * min(x * 1.15, 1)) - .012 * x, b0 + .004 - .055 * x ** 2) for x in np.linspace(0, 1, 6)]
            thick = .55 if s["female"] else 1.0
            self.add(tube(br, np.array([.007, .0115, .0115, .010, .0075, .003]) * hs * thick, 3 if s["lite"] else 5), s["brow"], "Head", 180, .45)

    def _snarl(self):
        """Open mouth with teeth and tusks."""
        h, hs = self.h, self.hs
        self.add(ball(h(0, -.105, .118), np.array([.056, .028, .02]) * hs, 10), "#4a0f14", "Head", shade=.4)
        for k in (1, -1):
            for x in (.009, .026):
                self.add(ball(h(k * x, -.088, .142 - x * .25), np.array([.009, .0095, .006]) * hs, 6), "#fff6dc", "Head", shade=.75)
                self.add(ball(h(k * x, -.121, .134 - x * .25), np.array([.009, .008, .006]) * hs, 6), "#fff6dc", "Head", shade=.7)
            if self.s["mouth"] == "tusks":
                p = [h(k * .044, -.128, .125), h(k * .050, -.10, .142), h(k * .053, -.068, .142)]
                self.add(tube(p, np.array([.013, .011, .001]) * hs, 6), "#fff0c8", "Head", 180, .7)
            else:
                p = [h(k * .042, -.082, .13), h(k * .044, -.10, .142), h(k * .043, -.125, .143)]
                self.add(tube(p, np.array([.010, .008, .001]) * hs, 6), "#fff6dc", "Head", 180, .7)
