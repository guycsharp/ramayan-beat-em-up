"""Shared starting point for demons, so each one only states what is different."""
from kit.body import Humanoid
from kit.wardrobe import *
from kit.features import *
from kit.weapons import *


def demon(skin, **kw):
    return Humanoid(**{**dict(race="rakshasa", skin=skin, ears="point", mouth="tusks", angry=1.0, open_eyes=.86, nose=1.5, jaw=1.2, iris="#e8331c", sclera="#ffe9a0",
                              shoulders=1.12, bulk=1.15, head=1.1, hand=1.15, brow="#1a1014", legs=1.0), **kw})


def grunt_base(skin, hair, cloth, trim, **kw):
    """Ordinary enemy: light gear within a 6,000 triangle budget."""
    c = demon(skin, **{**dict(budget=6000), **kw})
    dhoti(c, cloth, trim, hem=.40, folds=.009)
    belt_light(c, trim)
    if hair:
        wild_hair(c, hair, 9, .15, .062)
        bald_cover(c, hair)
    return c


def belt_light(c, color="#8b8f98"):
    p = band(c, [c.body, c.cloth], c.X(0, .872, .02 * c.s["belly"]), np.eye(3), .16 * c.u, .13 * c.u, .026 * c.u, color, "Hips", .008 * c.u, 14)
    f = p[p[:, 2].argmax()]
    c.add(ball(f + np.array([0, 0, .008]) * c.u, np.array([.05, .046, .024]) * c.u, 8), BONE, "Hips")


def royal(c, cloth, border, armour, trim=GOLD, gem="#d42a3a", scales=None, sash="#e0392f"):
    """Lanka nobility: breastplate, layered shoulders, bracers, sash."""
    dhoti(c, cloth, border)
    cuirass(c, armour, trim, scales=scales, gem=gem)
    belt(c, trim, gem)
    pauldron(c, armour, trim, gem)
    bracer(c, armour, trim)
    anklets(c, trim, double=False)
    X = c.X
    B = c.s["belly"]
    cloth_strip(c, "Sash", "Hips", [X(.0, .87, .15 + .12 * B), X(.0, .74, .19 + .12 * B), X(.0, .60, .205 + .08 * B), X(.0, .45, .205 + .05 * B)], sash, .055, border=trim)
