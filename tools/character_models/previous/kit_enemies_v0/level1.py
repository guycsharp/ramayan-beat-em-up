"""Dandaka Forest: grunts, archers and Viradha."""
from kit import clips as k
from ._rakshasa import *


def rakshasa_grunt():
    c = grunt_base("#7fae3a", "#2a1a1a", "#8a4a26", "#5a2c18", belly=.35, bulk=1.12)
    horns(c, size=.8, rings=0)
    bracer(c, "#6a4a30", "#8b8f98")
    club(c, n=2)
    return c, k.moves("club", attack_1=k.heavy_swing)


def rakshasa_archer():
    c = grunt_base("#d08a3c", "#3a1410", "#4f6b2c", "#2f3d1c", bulk=1.0, shoulders=1.02, waist=.9, legs=.92)
    cross_strap(c, "#5a3018", .024)
    quiver(c, "#5a3a22", "#8b8f98", "#7fae3a", "#f4efe2")
    bow(c, color="#4a2c1c", trim=BONE)
    arrow(c, feather="#7fae3a")
    return c, k.moves("bow", attack_1=lambda s: k.bow_shot(s, 1.1))


def viradha():
    """Huge forest demon: sunken eyes, great belly, tiger skin and an iron trident."""
    c = demon("#c4622d", height=2.8, belly=1.0, bulk=1.3, shoulders=1.22, legs=1.12, head=1.0, hand=1.2, eye=.86, iris="#ffd23a", sclera="#ffb347", nose=1.9)
    dhoti(c, "#f08a24", "#fff0d0", hem=.42, folds=.010)
    stripes(c, "cloth", "#2a1712")
    belt(c, "#6a4a30", BONE)
    wild_hair(c, "#1f1512", 13, .20, .06)
    bald_cover(c, "#1f1512")
    beard(c, "#1f1512", .13, 7)
    horns(c, size=1.15)
    skull_string(c, 5, .042)
    armband(c, "UpperArm", .12, .072, "#8b8f98")
    bracer(c, "#6a4a30", "#8b8f98")
    anklets(c, BONE, double=False)
    earrings(c, BONE, .03, x=.165)
    spear(c, "trident", 1.75, .62, color="#4b4f58", head="#9aa4b2", tassel="#d42a3a", s=1.35)
    return c, k.moves("two", lie=.20, step=1.0, idle_time=2.4, attack_1=k.thrust, attack_2=k.two_sweep, special=k.slam)
