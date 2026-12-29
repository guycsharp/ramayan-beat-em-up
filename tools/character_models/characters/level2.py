"""The hermitage at night: torch thrower and Subahu. Original designs from the traditional descriptions."""
import numpy as np
from kit import clips as k
from kit.surrender import surrender
from kit.turned import Turned
from ._rakshasa import demon, hold, retime

dark = lambda c: c @ [.3, .59, .11]


def rakshasa_torch_thrower():
    """Fire raider with hair like a flame; the torch leaves his hand while the game draws it flying."""
    J = dict(Hips=(0, .36), Spine=(0, .42), Chest=(0, .48), UpperChest=(0, .54), Neck=(0, .62), Head=(0, .65), Shoulder=(.05, .585), UpperArm=(.130, .568),
             LowerArm=(.225, .535), Hand=(.318, .508), UpperLeg=(.08, .32), LowerLeg=(.125, .18), Foot=(.145, .075), Toes=(.170, .022))
    c, w = demon("rakshasa_torch_thrower", 1.8, J, (.365, .488), reach=.085, cuff=.03,
                 head=lambda P, c: (P[:, 1] > .665) | (P[:, 1] > .628) & (np.abs(P[:, 0]) < .10) & (P[:, 2] > .055),
                 cloth=lambda P, c: (P[:, 1] > .285) & (P[:, 1] < .44) | (P[:, 1] < .32) & (P[:, 1] > .15) & (P[:, 2] < -.07) & (np.abs(P[:, 0]) < .07),
                 sash=lambda P, c: (np.abs(P[:, 0]) < .056) & (P[:, 2] > .10) & (P[:, 1] < .33) & (P[:, 1] > .16), hem=.17)
    c.rig.add("Torch", "RightHand", c.grip["Right"])
    c.props["sword"] = "Torch"
    hold(c, "torch", "Right", .95, .22, wide=1.0, thick=.05, bevel=.06, bone="Torch")
    return c, surrender(c, k.moves("club", lie=.36, attack_1=lambda s: retime(k.throw(s, .978), (.29, .36), (.42, .55), (.56, .68)))), w


def _fire_throw(s):
    """Subahu keeps his club in the right hand and throws fire with the left; it leaves the hand at .70 s."""
    return k.seq(s, (.30, dict(hip=(0, -.10, -.06), hr=(0, -6, 0), sp=(10, 14, 0), hd=(-10, -6, 0), lh=(.30, -.50, -.10), lw=(0, .3, .9))),
                 (.52, dict(hip=(0, -.05, -.10), hr=(0, 8, 0), sp=(-16, 34, 0), hd=(6, -36, 0), lh=(.55, .55, -.45), lw=(.1, .8, -.6), rh=(.66, -.30, .30), rw=(.5, .7, -.3))),
                 (.70, dict(hip=(0, -.14, .14), hr=(0, -34, 0), sp=(22, -26, 0), hd=(-12, 54, 0), lh=(.08, .28, .92), lw=(0, .5, .85), rh=(.72, -.45, -.20), rw=(.6, .4, -.8), rt=(32, 30))),
                 (.84, dict(sp=(32, -36, 0), hd=(-16, 62, 0), lh=(-.25, -.40, .72), lw=(-.4, -.2, .9))),
                 (1.2, None))


def subahu():
    """Chieftain who defiles the fire altars: bronze shoulders, great horns and a club full of embers."""
    J = dict(Hips=(0, .385), Spine=(0, .45), Chest=(0, .51), UpperChest=(0, .57), Neck=(0, .66), Head=(0, .695), Shoulder=(.07, .64), UpperArm=(.185, .620),
             LowerArm=(.275, .515), Hand=(.343, .442), UpperLeg=(.085, .32), LowerLeg=(.135, .17), Foot=(.145, .070), Toes=(.170, .022))
    c, w = demon("subahu", 2.3, J, (.376, .408), reach=.115, cuff=.035,
                    head=lambda P, c: (P[:, 1] > .725) | (dark(c) < .08) & (P[:, 1] > .69) & (np.abs(P[:, 0]) < .16) | (P[:, 1] > .645) & (np.abs(P[:, 0]) < .135) & (P[:, 2] > .078) | (dark(c) < .13) & (P[:, 1] > .59) & (np.abs(P[:, 0]) < .10) & ((P[:, 2] > .05) | (P[:, 1] > .66)),
                    cloth=lambda P, c: (P[:, 1] > .255) & (P[:, 1] < .46) | (P[:, 1] < .32) & (P[:, 1] > .15) & (P[:, 2] < -.10) & (np.abs(P[:, 0]) < .08),
                    sash=lambda P, c: (np.abs(P[:, 0]) < .062) & (P[:, 2] > .085) & (P[:, 1] < .35) & (P[:, 1] > .13), hem=.14,
                    plates=lambda P, c: (c[:, 0] < c[:, 1] * 2.1) & (np.abs(P[:, 0]) > .100) & (np.abs(P[:, 0]) < .295) & (P[:, 1] > .555))
    hold(c, "club", "Right", 1.65, .16, long=True, make=Turned)
    return c, surrender(c, k.moves("club", lie=.40, step=.95, idle_time=2.3, attack_1=lambda s: retime(k.heavy_swing(s, .89), (.42, .50), (.55, .66)), attack_2=_fire_throw)), w
