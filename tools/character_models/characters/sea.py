"""People of the sea: a human body above, a fish tail below. Original designs from the traditional descriptions. They glide on their tail."""
import numpy as np
from kit import clips as k
from kit import fishtail
from ._rakshasa import demon, hold, spell

dark = lambda c: c @ [.3, .59, .11]
ax = lambda P: np.abs(P[:, 0])
LEGS = dict(UpperLeg=(.04, .50), LowerLeg=(.04, .30), Foot=(.04, .12), Toes=(.04, .06))  # nothing hangs on them, the game wants the bones


def _swim(clips_, lean=14, bend=0):
    """Walking is gliding: the body leans forward and the tail beats twice. On the ground the arms lie flat, so that sleeves do not hang through it."""
    for n in ("knocked_down", "get_up", "dead"):
        clips_[n] = clips_[n][0], [(t, {**d, "rh": (.90, -.34, .02), "lh": (.86, -.42, .02), "re": (0, 0, -1), "le": (0, 0, -1)} if d and d.get("root", (0,))[0] == -90 else d) for t, d in clips_[n][1]]
    loop, keys = clips_["walk"]
    clips_["walk"] = loop, [(t, {**d, "hr": (lean, 0, 0), "hd": (-lean * .8, *d.get("hd", (0, 0, 0))[1:]), "fin": tuple(v - bend * i / 4 for i, v in enumerate((6, 22, 40, 56, 62))), "wave": 15, "beats": 2}) for t, d in keys]
    return clips_


def _tail_slap(s, T=1.0, hit=.58):
    """Leaps up, leans back and brings the whole tail round in front."""
    return k.seq(s, (.24, dict(hip=(0, -.10, 0), sp=(22, 0, 0), hd=(-10, 0, 0), fin=(-24, -10, 50, 96, 110), wave=0)),
                 (.44, dict(ground=0, rp=(0, .42, -.05), hr=(-22, 0, 0), sp=(6, 0, 0), fin=(20, 30, 40, 40, 40))),
                 (hit, dict(rp=(0, .38, .10), hr=(-52, 0, 0), sp=(26, 0, 0), hd=(20, 0, 0), fin=(-18, -30, -36, -34, -10))),
                 (hit + .10, dict(rp=(0, .30, .12), hr=(-46, 0, 0), fin=(-24, -44, -54, -52, -36))),
                 (.86, dict(ground=1, rp=(0, 0, 0), hr=(0, 0, 0), sp=(12, 0, 0), hd=(0, 0, 0), fin=(-18, 0, 40, 76, 92))), (T, None))


def suvannamaccha():
    """Golden mermaid princess, Hanuman's rival at the bridge and then his friend. attack_1 sends a wave, attack_2 slaps with the tail. Yields."""
    H = 2.10  # stretched out; she stands about 1.9 m tall on her curled tail
    J = dict(Hips=(0, .555), Spine=(0, .59), Chest=(0, .625), UpperChest=(0, .665), Neck=(0, .735), Head=(0, .775), Shoulder=(.045, .705), UpperArm=(.100, .695),
             LowerArm=(.195, .683), Hand=(.300, .677), **LEGS)
    hair = lambda P, c: (dark(c) < .09) & (P[:, 1] > .53) & (ax(P) < .15) & (P[:, 2] < .02)
    c, w = demon("suvannamaccha", H, J, (.335, .675), reach=.225, cuff=.012, ahead=.04,
                 head=lambda P, c: (P[:, 1] > .765) | hair(P, c))
    fishtail.tail(c, .53, .0, .005)
    st = dict(k.STANCE["cast"], hip=(0, 0, 0), rh=(.42, -.42, .52), lh=(.42, -.30, .62), re=(1, -.15, -.1), le=(1, -.15, -.1), wave=7)
    m = k.moves(st, end="yield", lie=.29, idle_time=2.4, step=1.0, attack_1=lambda s: spell(s, .9, .52), attack_2=_tail_slap)
    return c, _swim(m), fishtail.weights(w)


def _lunge(s, T=.9, hit=.45):
    """Draws the trident back and darts forward behind it with a straight arm."""
    return k.seq(s, (.26, dict(rp=(0, 0, -.12), hr=(-4, -50, 0), sp=(6, -14, 0), hd=(0, 58, 0), rh=(.24, -.36, -.30), rw=(-.02, .04, 1), lh=(.35, -.15, .70), fin=(-2, 14, 36, 58, 66))),
                 (hit, dict(rp=(0, 0, .34), hr=(16, 6, 0), sp=(16, 30, 0), hd=(-22, -30, 0), rh=(.02, -.10, .97), rw=(-.02, .02, 1), lh=(.55, -.45, -.35), fin=(2, 14, 28, 42, 48))),
                 (hit + .14, dict(rp=(0, 0, .36), rh=(.02, -.12, .96))), (T, None))


def merfolk():
    """Blue sea warrior with coral crown, shell armour and trident; lives in the sea below the bridge. Yields."""
    H = 1.88  # stretched out; about 1.7 m on the curled tail
    J = dict(Hips=(0, .54), Spine=(0, .575), Chest=(0, .61), UpperChest=(0, .655), Neck=(0, .725), Head=(0, .76), Shoulder=(.045, .69), UpperArm=(.105, .665),
             LowerArm=(.195, .662), Hand=(.295, .660), **LEGS)
    c, w = demon("merfolk", H, J, (.335, .660), reach=.085, cuff=.02,
                 head=lambda P, c: (P[:, 1] > .765) | (P[:, 1] > .74) & (ax(P) < .07) & (P[:, 2] > .04),
                 plates=lambda P, c: (ax(P) > .07) & (ax(P) < .215) & (P[:, 1] > .60) & (c[:, 2] < c[:, 1] * 1.12))
    hold(c, "trident", "Right", 1.75, .42, thick=.025, bevel=.03, step=.05, long=True)
    fishtail.tail(c, .50, .0, .01, thick=-.05)
    st = dict(k.STANCE["spear"], hip=(0, 0, 0), fin=(-12, 2, 24, 48, 60), wave=7)
    m = k.moves(st, end="yield", lie=.20, idle_time=2.0, step=.9, attack_1=_lunge)
    return c, _swim(m, bend=22), fishtail.weights(w)
