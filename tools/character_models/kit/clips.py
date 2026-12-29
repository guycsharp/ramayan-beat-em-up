"""Animation library. A style is a fighting stance plus the moves it uses."""

# Hands: (outward, up, forward) from the shoulder, in arm lengths. Feet: from the hip line, in leg lengths.
FEET = dict(lf=(.14, 0, .38), rf=(.14, 0, -.36), lt=(0, 5), rt=(0, 45))

STANCE = {
    "sword": dict(FEET, hip=(0, -.075, 0), hr=(0, -28, 0), sp=(12, 6, 0), hd=(-6, 24, 0),
                  rh=(.52, -.55, .42), rw=(.28, .06, .95), lh=(.60, -.50, .40), lw=(-.30, .50, .80), re=(.7, -.6, -.3), le=(.8, -.5, -.3)),
    "club": dict(FEET, hip=(0, -.09, 0), hr=(0, -22, 0), sp=(18, 4, 0), hd=(-14, 18, 0),
                 rh=(.62, -.42, .22), rw=(.45, .62, -.65), lh=(.62, -.62, .30), lw=(0, .4, 1), re=(.8, -.4, -.5), le=(.8, -.3, -.5)),
    "spear": dict(FEET, hip=(0, -.09, 0), hr=(0, -26, 0), sp=(12, 4, 0), hd=(-8, 22, 0),
                  rh=(.58, -.60, .20), rw=(.12, .10, .98), lh=(.66, -.55, .30), lw=(0, .4, 1), re=(.8, -.4, -.5), le=(.8, -.3, -.5)),
    "two": dict(FEET, hip=(0, -.09, 0), hr=(0, -34, 0), sp=(14, 6, 0), hd=(-8, 28, 0),
                rh=(.18, -.55, .42), rw=(-.30, .62, .72), lh=(.1, -.3, .6), lw=(-.30, .62, .72), re=(.8, -.4, -.5), le=(.7, -.6, -.1), two=1, off=.34),
    "bow": dict(FEET, hip=(0, -.08, 0), hr=(0, -40, 0), sp=(6, 0, 0), hd=(0, 40, 0),
                rh=(.35, -.66, .30), rw=(0, .3, 1), lh=(.55, -.40, .55), lw=(.25, .92, .25), re=(.8, -.5, -.4), le=(.5, -.8, -.2)),
    "fist": dict(FEET, hip=(0, -.10, 0), hr=(0, -26, 0), sp=(20, 4, 0), hd=(-16, 22, 0),
                 rh=(.42, -.28, .48), rw=(-.7, .5, .3), lh=(.30, -.18, .66), lw=(-.7, .5, .3), re=(.9, -.5, -.2), le=(.9, -.5, -.2)),
    "dual": dict(FEET, hip=(0, -.10, 0), hr=(0, -24, 0), sp=(16, 4, 0), hd=(-10, 20, 0),
                 rh=(.60, -.52, .34), rw=(.22, .26, .95), lh=(.52, -.56, .46), lw=(.16, .10, .98), re=(.8, -.5, -.3), le=(.8, -.5, -.3)),
    "cast": dict(FEET, hip=(0, -.05, 0), hr=(0, -22, 0), sp=(10, 4, 0), hd=(-4, 18, 0),
                 rh=(.50, -.48, .42), rw=(.05, 1, .10), lh=(.40, -.25, .62), lw=(-.6, .6, .4), re=(.8, -.5, -.3), le=(.8, -.6, -.2)),
    "drum": dict(FEET, hip=(0, -.05, 0), hr=(0, -10, 0), sp=(6, 0, 0), hd=(-2, 8, 0), lf=(.14, 0, .20), rf=(.14, 0, -.20),
                 rh=(.34, -.42, .50), rw=(-.75, .1, .5), lh=(.34, -.42, .50), lw=(-.75, .1, .5), re=(.95, .0, -.3), le=(.95, .0, -.3)),
}


def add(base, **kw):
    """Offset a stance value-by-value."""
    out = {}
    for k, d in kw.items():
        out[k] = tuple(a + b for a, b in zip(base[k], d))
    return out


def idle(s, T=2.0, amp=1.0):
    a = amp
    return True, [(0, s), (T * .5, {**s, **add(s, hip=(0, -.016 * a, 0), sp=(3 * a, 0, 0), hd=(-2 * a, 0, 0), rh=(.01, -.035 * a, 0), lh=(.01, -.035 * a, 0))}), (T, s)]


def walk(s, T=.8, stride=.36, lift=.17, bob=.022, lean=6, arms=1.0):
    """Eight-point step cycle built on the stance's upper body."""
    keys = []
    for i in range(9):
        p = i / 8

        def foot(q):
            q %= 1
            if q < .5:
                return stride * (1 - 4 * q), 0., (-12 if q < .06 else 0) + (32 * max(q - .36, 0) / .14)
            w = (q - .5) * 2
            import math
            return stride * (-math.cos(math.pi * w)), lift * math.sin(math.pi * w), 32 * (1 - w) ** 1.5 - 14 * w ** 3
        lz, ly, lp = foot(p)
        rz, ry, rp = foot(p + .5)
        import math
        c, d = math.cos(2 * math.pi * p), math.cos(4 * math.pi * p)
        k = {**s, "lf": (.05, ly, lz), "rf": (.05, ry, rz), "lt": (lp, 5), "rt": (rp, 8)}
        k["hip"] = (0, -.045 - bob * d, 0)
        k["hr"] = (0, s["hr"][1] * .3 - 9 * c, 2.5 * math.sin(2 * math.pi * p))
        k["sp"] = (s["sp"][0] * .5 + lean, s["sp"][1] * .4 + 14 * c, 0)
        k["hd"] = (-lean, s["hd"][1] * .25 - 5 * c, 0)
        k["rh"] = tuple(a + b * arms for a, b in zip(s["rh"], (0, 0, .14 * c)))
        k["lh"] = tuple(a + b * arms for a, b in zip(s["lh"], (0, 0, -.14 * c)))
        keys.append((T * p, k))
    return True, keys


def seq(s, *keys, end=True):
    out = [(0, s)]
    for t, d in keys:
        out.append((t, s if d is None else d))
    return False, out


def slash_right(s):
    return seq(s, (.13, dict(hr=(0, -48, 0), sp=(2, -34, -4), hd=(0, 62, 0), rh=(.62, .32, -.25), rw=(.35, .75, -.55), lh=(.25, -.25, .60), hip=(0, -.06, -.04))),
               (.21, dict(hr=(0, 14, 0), sp=(16, 34, 6), hd=(-6, -30, 0), rh=(.05, -.05, .93), rw=(.15, .15, 1), lh=(.55, -.45, -.10), hip=(0, -.10, .09), rt=(28, 20))),
               (.29, dict(hr=(0, 24, 0), sp=(20, 46, 8), hd=(-8, -48, 0), rh=(-.55, -.42, .52), rw=(-.95, -.25, .1))),
               (.36, dict(rh=(-.58, -.46, .45), rw=(-.95, -.35, -.15))),
               (.52, None))


def slash_back(s):
    return seq(s, (.13, dict(hr=(0, 14, 0), sp=(18, 44, 6), hd=(-6, -36, 0), rh=(-.50, -.30, .52), rw=(-.9, -.1, -.2), hip=(0, -.10, .02), rt=(15, 25))),
               (.21, dict(hr=(0, -20, 0), sp=(6, -14, 0), hd=(-4, 30, 0), rh=(.25, .10, .92), rw=(.15, .25, 1), lh=(.35, -.30, .35), hip=(0, -.07, .10))),
               (.29, dict(hr=(0, -40, 0), sp=(-4, -36, -6), hd=(0, 58, 0), rh=(.78, .42, .15), rw=(.75, .65, -.25))),
               (.36, dict(rh=(.80, .45, .05), rw=(.7, .7, -.4))),
               (.52, None))


def overhead(s, T=.75, two=1):
    k = T / .75
    return seq(s, (.10 * k, dict(two=two, sp=(4, -8, 0))),
               (.24 * k, dict(hip=(0, .0, -.05), hr=(-6, -24, 0), sp=(-22, -8, 0), hd=(6, 26, 0), rh=(-.10, .82, .10), rw=(.0, .55, -.85), lh=(-.1, .7, .2) if two else (.55, -.20, .62), lf=(.10, .10, .22), lt=(-8, 5))),
               (.36 * k, dict(hip=(0, -.17, .15), hr=(8, -4, 0), sp=(34, 4, 0), hd=(-24, 0, 0), rh=(-.22, -.10, .88), rw=(0, .05, 1), **({} if two else dict(lh=(.70, -.35, -.40))), lf=(.10, 0, .48), lt=(0, 5), rt=(34, 25))),
               (.43 * k, dict(hip=(0, -.21, .16), sp=(44, 4, 0), rh=(-.22, -.42, .72), rw=(0, -.55, .85))),
               (.54 * k, dict(sp=(45, 4, 0))),
               (.70 * k, dict(two=0)),
               (.80 * k, None))


def bow_shot(s, T=1.2, aim=(0, 0, 0)):
    """Turn side-on, nock, draw, release. Props: sword away, arrow and string in hand."""
    side = dict(hr=(0, -62, 0), sp=(-2, -16, 0), hd=(0, 76, 0), hip=(0, -.10, 0), lf=(.10, 0, .36), rf=(.10, 0, -.36), rt=(0, 80), lt=(0, 10),
                lh=(.92, .06, .38), lw=(.0, 1, .02), le=(.2, -.9, -.4))
    k = T / 1.2
    return seq(s, (.12 * k, dict(sword=.01, rh=(.30, .55, -.35), rw=(0, .8, .3), re=(.8, .4, -.3))),
               (.20 * k, dict(arrow=1)),
               (.38 * k, dict(side, rh=(-.46, .02, .60), rw=(0, .02, 1), re=(.9, .35, -.4))),
               (.42 * k, dict(draw=1)),
               (.70 * k, dict(rh=(.16, .10, .20), re=(.95, .25, -.5), hip=(0, -.12, -.03))),
               (.84 * k, dict(rh=(.17, .10, .19))),
               (.867 * k, dict(draw=0, arrow=.01)),
               (.93 * k, dict(rh=(.55, .15, -.05), hip=(0, -.10, .02))),
               (1.02 * k, dict(sword=.01)),
               (1.10 * k, dict(sword=1)),
               (1.25 * k, None))


def twin_right(s):
    """Twin swords: right sword across, left one held back."""
    return seq(s, (.11, dict(hr=(0, -46, 0), sp=(2, -32, -4), hd=(0, 60, 0), rh=(.66, .34, -.20), rw=(.4, .75, -.5), lh=(.45, -.30, .55), lw=(-.1, .7, .7), hip=(0, -.06, -.04))),
               (.18, dict(hr=(0, 12, 0), sp=(16, 32, 6), hd=(-6, -28, 0), rh=(.05, -.05, .93), rw=(.15, .15, 1), lh=(.66, -.30, -.10), lw=(.5, .7, -.3), hip=(0, -.10, .10), rt=(28, 20))),
               (.25, dict(hr=(0, 22, 0), sp=(20, 42, 8), hd=(-8, -44, 0), rh=(-.50, -.42, .52), rw=(-.95, -.25, .1))),
               (.31, dict(rh=(-.52, -.46, .46), rw=(-.95, -.35, -.1))),
               (.46, None))


def twin_left(s):
    """Twin swords: left sword across, body turning back."""
    return seq(s, (.11, dict(hr=(0, 20, 0), sp=(6, 36, 4), hd=(-2, -40, 0), lh=(.66, .34, -.20), lw=(.4, .75, -.5), rh=(.30, -.40, .50), rw=(.2, .6, .7), hip=(0, -.08, .02))),
               (.18, dict(hr=(0, -22, 0), sp=(16, -24, -6), hd=(-6, 38, 0), lh=(.05, -.05, .93), lw=(.15, .15, 1), rh=(.66, -.30, -.10), rw=(.5, .7, -.3), hip=(0, -.11, .12))),
               (.25, dict(hr=(0, -36, 0), sp=(20, -36, -8), hd=(-8, 60, 0), lh=(-.50, -.42, .52), lw=(-.95, -.25, .1))),
               (.31, dict(lh=(-.52, -.46, .46), lw=(-.95, -.35, -.1))),
               (.46, None))


def twin_cross(s):
    """Twin swords: both swing up, then come down together in a cross."""
    return seq(s, (.20, dict(hip=(0, .02, -.05), hr=(-6, -10, 0), sp=(-20, 0, 0), hd=(6, 8, 0), rh=(.50, .74, -.05), lh=(.50, .74, -.05), rw=(.35, .6, -.7), lw=(.35, .6, -.7), lf=(.10, .10, .22), lt=(-8, 5))),
               (.31, dict(hip=(0, -.17, .15), hr=(8, -4, 0), sp=(32, 0, 0), hd=(-24, 4, 0), rh=(.10, -.05, .90), lh=(.10, -.05, .90), rw=(-.25, .15, 1), lw=(-.25, .15, 1), lf=(.10, 0, .48), lt=(0, 5), rt=(34, 25))),
               (.38, dict(hip=(0, -.20, .16), sp=(40, 0, 0), rh=(-.28, -.42, .70), lh=(-.28, -.42, .66), rw=(-.7, -.30, .7), lw=(-.7, -.30, .7))),
               (.48, dict(sp=(41, 0, 0))),
               (.70, None))


def magic(s, T=1.6):
    """Takes the bow off the back, aims forward and up, lets go at .9 s of 1.6, puts the bow back."""
    side = dict(hr=(0, -62, 0), sp=(-6, -16, 0), hd=(-10, 76, 0), hip=(0, -.10, 0), lf=(.10, 0, .36), rf=(.10, 0, -.36), rt=(0, 80), lt=(0, 10),
                lh=(.88, .40, .36), lw=(0, .92, -.40), le=(.2, -.9, -.4))
    reach = dict(hr=(0, -8, 0), sp=(6, 14, 4), hd=(0, -4, 0), hip=(0, -.09, 0), lh=(.42, -.72, -.36), lw=(-.45, .85, .1), le=(.7, -.2, -.7), rh=s["rh"], rw=s["rw"], re=s["re"])
    k = T / 1.6
    return seq(s, (.12 * k, dict(sword=.01)),
               (.18 * k, dict(reach, take=0)),
               (.38 * k, dict(hr=(0, -44, 0), sp=(2, -6, 0), hd=(0, 46, 0), lh=(.92, -.12, .34), lw=(0, 1, 0), rh=(.45, -.72, -.22), rw=(0, .8, .3), re=(.8, .1, -.6), take=1, arrow=.01)),
               (.44 * k, dict(arrow=1)),
               (.56 * k, dict(side, rh=(-.46, .26, .60), rw=(0, .40, .92), re=(.9, .35, -.4), draw=0)),
               (.59 * k, dict(draw=1)),
               (.80 * k, dict(rh=(.16, .06, .20), re=(.95, .25, -.5), hip=(0, -.12, -.03))),
               (.885 * k, dict(rh=(.17, .06, .19))),
               (.915 * k, dict(draw=0, arrow=.01)),
               (.98 * k, dict(rh=(.55, .10, -.05), hip=(0, -.10, .02))),
               (1.08 * k, dict(take=1)),
               (1.34 * k, dict(reach, take=0, lf=s["lf"], rf=s["rf"], lt=s["lt"], rt=s["rt"])),
               (1.42 * k, dict(sword=.01)),
               (1.50 * k, dict(sword=1)),
               (1.60 * k, None))


def jump(s):
    tuck = dict(hip=(0, .02, 0), sp=(16, 4, 0), hd=(-12, 14, 0), lf=(.06, .42, .30), rf=(.06, .26, -.18), lt=(18, 5), rt=(42, 10), rh=(.60, .20, .25), rw=(.2, .9, .2), lh=(.62, .10, .15))
    return seq(s, (.12, dict(hip=(0, -.22, 0), sp=(30, 4, 0), hd=(-18, 14, 0), rh=(.45, -.45, -.35), lh=(.45, -.45, -.35))),
               (.24, dict(hip=(0, .06, 0), sp=(-4, 0, 0), hd=(-6, 10, 0), lf=(.04, .06, .06), rf=(.04, .02, -.10), lt=(48, 5), rt=(50, 8), rh=(.45, .55, .30), lh=(.45, .55, .25))),
               (.42, tuck), (.58, tuck),
               (.70, dict(hip=(0, .02, 0), sp=(8, 4, 0), lf=(.10, .03, .18), rf=(.10, .03, -.18), lt=(26, 5), rt=(30, 25), rh=(.62, .1, .3), lh=(.62, .1, .3))),
               (.80, dict(hip=(0, -.20, 0), sp=(30, 5, 0), hd=(-18, 16, 0), lf=(.10, 0, .26), rf=(.10, 0, -.28), lt=(0, 5), rt=(20, 35), rh=(.6, -.35, .35), lh=(.6, -.35, .35))),
               (1.0, None))


def hurt(s):
    return seq(s, (.07, dict(hip=(0, -.06, -.11), hr=(-10, s["hr"][1] - 8, 0), sp=(-17, -14, 5), hd=(-16, 10, 8), rh=(.68, -.05, .20), lh=(.62, .05, .30), rt=(12, 40))),
               (.17, dict(hip=(0, -.10, -.09), sp=(24, -8, 0), hd=(16, 10, -5), rh=(.4, -.5, .4), lh=(.2, -.2, .55))),
               (.40, None))


# lying on the back: the whole body is tipped over, limbs relaxed
def _down(d):
    return dict(root=(-90, 0, 0), rp=(0, d, .55), hip=(0, 0, 0), hr=(0, 0, 0), sp=(-2, 0, 0), hd=(22, 14, 0),
                rh=(.80, -.42, -.12), lh=(.74, -.55, -.10), rw=(.25, -.8, .35), lw=(.3, -.9, .3), re=(.3, .5, -.2), le=(.3, .5, -.2),
                lf=(.14, .05, .10), rf=(.18, .01, .0), lt=(28, 22), rt=(32, 26), two=0)


def knocked_down(s, d=.16):
    return seq(s, (.10, dict(hr=(-14, -10, 0), hip=(0, -.02, -.08), sp=(-26, 0, 0), hd=(22, 10, 0), rh=(.7, .3, .4), lh=(.7, .35, .4), lf=(.10, .16, .30), rf=(.10, 0, -.10), lt=(-15, 5))),
               (.26, dict(root=(-48, 0, 0), rp=(0, .30, .10), sp=(14, 0, 0), hd=(24, 6, 0), hip=(0, 0, 0), hr=(0, 0, 0), lf=(.10, .22, .50), rf=(.12, .16, .36), rh=(.75, .30, .45), lh=(.75, .35, .45))),
               (.40, {**_down(d + .02), "sp": (10, 0, 0), "hd": (24, 8, 0), "lf": (.12, .20, .34), "rf": (.14, .14, .24)}),
               (.50, {**_down(d + .06), "lf": (.12, .16, .26), "rf": (.16, .10, .18)}),
               (.64, _down(d)), (.80, _down(d)))


def dead(s, d=.16):
    return seq(s, (.14, dict(hip=(0, -.08, -.08), hr=(-8, -16, 0), sp=(-20, -10, 6), hd=(-20, 10, 10), rh=(.6, -.2, .3), lh=(.1, -.25, .45))),
               (.42, dict(hip=(0, -.24, -.10), hr=(-4, -10, 0), sp=(26, 0, 4), hd=(30, 0, 4), rh=(.35, -.8, .25), lh=(.05, -.3, .4), rw=(.2, -.3, .8), rt=(35, 30))),
               (.68, dict(root=(-46, 0, 0), rp=(0, .22, .12), hip=(0, -.10, 0), hr=(0, 0, 0), sp=(12, 0, 0), hd=(16, 6, 0), lf=(.10, .20, .42), rf=(.12, .12, .30), rh=(.7, .1, .4), lh=(.6, .2, .4))),
               (.86, {**_down(d + .015), "hd": (14, 10, 0), "lf": (.12, .14, .24), "rf": (.16, .08, .16)}),
               (1.05, _down(d)), (1.5, _down(d)))


def get_up(s, d=.16):
    st = _down(d)
    _, k = seq(st, (.18, dict(sp=(26, 0, 0), hd=(26, 0, 0), lf=(.12, .30, .38), rf=(.14, .26, .30), rh=(.55, -.5, .1), lh=(.55, -.5, .1))),
               (.40, dict(root=(-34, 0, 0), rp=(0, .06, .22), hip=(0, -.42, 0), sp=(38, 0, 0), hd=(-4, 0, 0), lf=(.12, .10, .36), rf=(.14, .02, .10), lt=(20, 10), rt=(34, 20), rh=(.6, -.7, -.1), lh=(.6, -.7, -.1), re=(.6, 0, -.8), le=(.6, 0, -.8), rw=(.1, .2, 1), lw=(.1, .2, 1))),
               (.62, dict(root=(0, 0, 0), rp=(0, 0, 0), hip=(0, -.30, 0), hr=(10, -16, 0), sp=(34, 4, 0), hd=(-26, 14, 0), lf=(.10, 0, .30), rf=(.10, 0, -.26), lt=(0, 5), rt=(30, 35), rh=(.45, -.6, .4), lh=(.4, -.6, .4), rw=s["rw"], lw=s["lw"], re=s["re"], le=s["le"])),
               (.90, s))
    return False, k


def common(s, d=.16):
    return dict(idle=idle(s), walk=walk(s), hurt=hurt(s), knocked_down=knocked_down(s, d), get_up=get_up(s, d), dead=dead(s, d))


def yield_(s):
    """Kneels, bows and joins both hands."""
    k = dict(hip=(0, -.40, -.02), hr=(0, 0, 0), sp=(12, 0, 0), hd=(14, 0, 0), lf=(.12, 0, .34), rf=(.10, .02, -.42), lt=(0, 5), rt=(62, 5),
             rh=(-.33, -.42, .48), lh=(-.33, -.42, .48), rw=(-.35, .9, .25), lw=(-.35, .9, .25), re=(.9, -.5, 0), le=(.9, -.5, 0), two=0)
    return seq(s, (.30, dict(hip=(0, -.12, -.04), sp=(20, 0, 0), hd=(12, 0, 0), rh=(.4, -.7, .3), lh=(.4, -.7, .3), rw=(.2, .2, 1), lw=(.2, .2, 1), two=0)),
               (.75, dict(k, sword=.01)), (1.15, dict(k, sp=(30, 0, 0), hd=(26, 0, 0), sword=.01)), (1.6, dict(k, sp=(28, 0, 0), hd=(24, 0, 0), sword=.01)))


def heavy_swing(s, T=.75, off=(.7, -.4, -.35)):
    """Big one-handed sweep with a club or mace. off: where the other hand swings to."""
    k = T / .75
    return seq(s, (.24 * k, dict(hip=(0, -.05, -.08), hr=(0, -52, 0), sp=(-4, -40, -8), hd=(0, 74, 0), rh=(.70, .45, -.35), rw=(.35, .6, -.75), lh=(.45, -.2, .6))),
               (.35 * k, dict(hip=(0, -.14, .12), hr=(0, 16, 0), sp=(26, 38, 8), hd=(-14, -38, 0), rh=(.05, -.10, .92), rw=(.1, .1, 1), lh=off, rt=(30, 20))),
               (.44 * k, dict(sp=(30, 52, 8), hd=(-16, -52, 0), rh=(-.55, -.48, .45), rw=(-1, -.2, .1))),
               (.54 * k, dict(rh=(-.56, -.52, .40), rw=(-1, -.3, -.1))),
               (.80 * k, None))


def thrust(s, T=.6):
    k = T / .6
    return seq(s, (.18 * k, dict(hip=(0, -.10, -.10), hr=(0, -58, 0), sp=(8, -14, 0), hd=(0, 66, 0), rh=(.20, -.42, -.20), rw=(-.02, .06, 1), off=.42)),
               (.28 * k, dict(hip=(0, -.17, .18), hr=(0, -30, 0), sp=(22, 10, 0), hd=(-10, 22, 0), rh=(-.02, -.32, .70), rw=(-.02, .04, 1), off=.36, lf=(.14, 0, .62), rt=(26, 45))),
               (.38 * k, dict(rh=(-.02, -.32, .72))),
               (.64 * k, None))


def two_sweep(s, T=.8):
    k = T / .8
    return seq(s, (.24 * k, dict(hip=(0, -.08, -.05), hr=(0, -60, 0), sp=(4, -36, 0), hd=(0, 86, 0), rh=(.50, -.05, .05), rw=(.70, .30, -.6), off=.28)),
               (.37 * k, dict(hip=(0, -.16, .10), hr=(0, 10, 0), sp=(22, 26, 0), hd=(-10, -26, 0), rh=(.02, -.35, .70), rw=(.1, .02, 1), rt=(28, 25))),
               (.47 * k, dict(hr=(0, 24, 0), sp=(24, 46, 0), hd=(-12, -50, 0), rh=(-.45, -.40, .48), rw=(-1, .0, .15))),
               (.56 * k, dict(rw=(-1, .05, -.1))),
               (.86 * k, None))


def claw(s, side="r", T=.5):
    k = T / .5
    o = "l" if side == "r" else "r"
    d = 1 if side == "r" else -1
    return seq(s, (.13 * k, {"hip": (0, -.08, -.04), "hr": (0, -14 - 28 * d, 0), "sp": (4, -30 * d, 0), "hd": (0, 20 + 48 * d, 0), side + "h": (.72, .42, -.05), side + "w": (.1, .8, -.6), o + "h": (.3, -.35, .5)}),
               (.21 * k, {"hip": (0, -.14, .12), "hr": (0, -10 + 24 * d, 0), "sp": (26, 34 * d, 0), "hd": (-16, 10 - 48 * d, 0), side + "h": (.0, .0, .96), side + "w": (-.7, .6, .4), "rt": (26, 30)}),
               (.29 * k, {side + "h": (-.50, -.48, .52), side + "w": (-.9, .1, .1), "sp": (32, 44 * d, 0)}),
               (.52 * k, None))


def slam(s, T=1.1):
    """Both fists (or weapon) into the ground: shockwave."""
    k = T / 1.1
    return seq(s, (.18 * k, dict(hip=(0, -.20, 0), sp=(26, 0, 0), hr=(0, 0, 0), hd=(-10, 0, 0), rh=(.4, -.6, -.1), lh=(.4, -.6, -.1))),
               (.40 * k, dict(hip=(0, .05, 0), hr=(-8, 0, 0), sp=(-26, 0, 0), hd=(6, 0, 0), rh=(.12, .92, .10), lh=(.12, .92, .10), rw=(-.2, .5, -.8), lw=(-.2, .5, -.8), lt=(24, 10), rt=(24, 20), lf=(.2, .06, .10), rf=(.2, .06, -.10))),
               (.52 * k, dict(hip=(0, -.34, .08), hr=(18, 0, 0), sp=(56, 0, 0), hd=(-34, 0, 0), rh=(.02, -.42, .80), lh=(.02, -.42, .80), rw=(-.3, -.35, .9), lw=(-.3, -.35, .9), lt=(0, 20), rt=(0, 30), lf=(.26, 0, .24), rf=(.26, 0, -.20))),
               (.74 * k, dict(hip=(0, -.33, .08))),
               (1.15 * k, None))


def roar(s, T=1.4):
    """Chest out, arms wide: power-up, summon or fear."""
    k = T / 1.4
    big = dict(hip=(0, -.12, 0), hr=(0, -10, 0), sp=(-22, 0, 0), hd=(-20, 8, 0), rh=(.86, .10, .18), lh=(.86, .10, .18), rw=(.3, .9, .1), lw=(.3, .9, .1), re=(.2, -1, -.3), le=(.2, -1, -.3), two=0, lf=(.26, 0, .26), rf=(.26, 0, -.24))
    out = [(.28 * k, dict(hip=(0, -.24, 0), sp=(36, 0, 0), hd=(14, 0, 0), rh=(-.05, -.35, .45), lh=(-.05, -.35, .45), two=0)), (.52 * k, big)]
    for i in range(4):
        out.append(((.62 + .13 * i) * k, dict(hd=(-20 - 3 * (i % 2), 8 + (6 if i % 2 else -6), 0), rh=(.86, .13 if i % 2 else .08, .18), lh=(.86, .08 if i % 2 else .13, .18))))
    return seq(s, *out, (1.5 * k, None))


def cast(s, T=1.1):
    k = T / 1.1
    return seq(s, (.34 * k, dict(hip=(0, -.02, -.06), hr=(0, -34, 0), sp=(-14, -12, 0), hd=(-6, 40, 0), rh=(.45, .60, .05), rw=(.1, 1, -.15), lh=(.20, .30, .25), lw=(-.5, .8, 0))),
               (.48 * k, dict(hip=(0, -.12, .10), hr=(0, -8, 0), sp=(20, 6, 0), hd=(-10, 4, 0), rh=(.10, .05, .82), rw=(.0, .35, .95), lh=(.10, .0, .92), lw=(-.4, .9, .1), rt=(24, 35))),
               (.75 * k, dict(rh=(.10, .07, .84), lh=(.10, .03, .94))),
               (1.15 * k, None))


def throw(s, T=.8):
    """Overarm throw; the held object is hidden once it leaves the hand."""
    k = T / .8
    return seq(s, (.26 * k, dict(hip=(0, -.06, -.10), hr=(0, -58, 0), sp=(-14, -26, 0), hd=(4, 80, 0), rh=(.55, .52, -.50), rw=(.1, .7, -.7), lh=(.25, .10, .80), lf=(.12, .10, .40))),
               (.38 * k, dict(hip=(0, -.12, .14), hr=(0, 6, 0), sp=(24, 28, 0), hd=(-12, -30, 0), rh=(.10, .35, .85), rw=(0, .4, .9), lh=(.5, -.5, -.2), lf=(.12, 0, .52), rt=(32, 25))),
               (.41 * k, dict(sword=.01)),
               (.50 * k, dict(sp=(36, 38, 0), rh=(-.35, -.45, .62))),
               (.78 * k, dict(s, sword=.01)), (.82 * k, dict(s, sword=1)), (.90 * k, None))


def spin(s, T=1.0):
    """Full turning sweep."""
    k = T / 1.0
    out = dict(hip=(0, -.14, 0), sp=(14, 0, 0), hd=(-8, 0, 0), rh=(.92, -.05, .20), lh=(.92, -.05, .20), rw=(.9, .0, .5), lw=(.9, .0, .5), lf=(.24, 0, .12), rf=(.24, 0, -.12), two=0)
    return seq(s, (.18 * k, dict(out, root=(0, 40, 0), sp=(14, 24, 0))), (.34 * k, dict(root=(0, -100, 0), sp=(14, -16, 0))), (.50 * k, dict(root=(0, -240, 0))), (.66 * k, dict(root=(0, -350, 0))), (.74 * k, dict(root=(0, -360, 0))),
               (1.02 * k, dict(s, root=(0, -360, 0))))


def leap_slam(s, T=1.2):
    k = T / 1.2
    return seq(s, (.18 * k, dict(hip=(0, -.26, 0), sp=(34, 0, 0), rh=(.4, -.5, -.4), lh=(.4, -.5, -.4), two=0)),
               (.42 * k, dict(hip=(0, .10, 0), rp=(0, .42, 0), sp=(-24, 0, 0), hd=(0, 10, 0), rh=(.05, .88, .05), rw=(-.1, .5, -.85), lh=(.25, .75, .25), lf=(.12, .35, .20), rf=(.12, .22, -.30), lt=(30, 5), rt=(50, 10))),
               (.56 * k, dict(hip=(0, -.32, .06), rp=(0, 0, 0), sp=(48, 0, 0), hd=(-30, 0, 0), rh=(-.10, -.35, .85), rw=(0, -.30, .95), lh=(.75, -.2, -.35), lf=(.20, 0, .42), rf=(.20, 0, -.30), lt=(0, 10), rt=(30, 25))),
               (.82 * k, dict(hip=(0, -.31, .06))),
               (1.25 * k, None))


def drum_beat(s, T=.8, loop=False):
    hi, lo = (.34, -.10, .48), (.10, -.52, .46)
    ks = []
    for i in range(5):
        a, b = (hi, lo) if i % 2 == 0 else (lo, hi)
        ks.append((T * (.1 + .18 * i), dict(rh=a, lh=b, rw=(-.6, .6, .5) if a is hi else (-.9, -.3, .3), lw=(-.6, .6, .5) if b is hi else (-.9, -.3, .3), hip=(0, -.05 - .02 * (i % 2), 0), sp=(8, 8 if i % 2 else -8, 0))))
    return seq(s, *ks, (T, None))


def dodge(s):
    """Quick back-step."""
    return seq(s, (.08, dict(hip=(0, -.18, .02), sp=(28, 0, 0))),
               (.22, dict(hip=(0, -.05, -.06), sp=(20, -20, 0), hd=(-8, 34, 0), lf=(.08, .16, .36), rf=(.08, .10, -.20), lt=(10, 5), rt=(40, 20), rh=(.5, -.2, .4), lh=(.6, -.1, .4))),
               (.36, dict(hip=(0, -.22, -.04), sp=(32, -10, 0), hd=(-18, 26, 0), lf=(.12, 0, .46), rf=(.12, 0, -.30), lt=(-6, 5), rt=(20, 40))),
               (.55, None))


def grab(s):
    hold = dict(hip=(0, -.10, .06), hr=(0, 0, 0), sp=(12, 0, 0), hd=(-6, 0, 0), rh=(-.12, -.05, .80), lh=(-.12, -.05, .80), rw=(-.35, .9, .2), lw=(-.35, .9, .2))
    return seq(s, (.14, dict(hip=(0, -.12, -.04), hr=(0, 0, 0), sp=(4, 0, 0), hd=(-4, 0, 0), rh=(.75, .05, .55), lh=(.75, .05, .55), rw=(.1, .9, .2), lw=(.1, .9, .2))),
               (.26, dict(hold, sp=(28, 0, 0))), (.40, hold), (.60, hold))


def hurl(s):
    return seq(s, (.01, dict(hip=(0, -.10, .06), hr=(0, 0, 0), sp=(12, 0, 0), hd=(-6, 0, 0), rh=(-.12, -.05, .80), lh=(-.12, -.05, .80), rw=(-.35, .9, .2), lw=(-.35, .9, .2))),
               (.26, dict(hip=(0, -.02, -.06), sp=(-24, 0, 0), hd=(8, 0, 0), rh=(.10, .85, -.10), lh=(.10, .85, -.10))),
               (.40, dict(hip=(0, -.16, .14), sp=(34, 0, 0), hd=(-20, 0, 0), rh=(.05, .15, .95), lh=(.05, .15, .95), rt=(30, 30))),
               (.52, dict(sp=(40, 0, 0), rh=(.2, -.35, .75), lh=(.2, -.35, .75))),
               (.85, None))


# --- complete move sets ------------------------------------------------
def moves(stance, end="dead", lie=.16, idle_time=2.0, step=.8, **attacks):
    """Stance name (or a stance) + clip functions, for example attack_1=thrust."""
    s = stance if isinstance(stance, dict) else STANCE[stance]
    c = dict(common(s, lie), idle=idle(s, idle_time), walk=walk(s, step))
    c.update({k: f(s) for k, f in attacks.items()})
    if end == "yield":
        del c["dead"]
        c["yield"] = yield_(s)
    return c


def sword_and_magic(stance="sword", lie=.16, **moves_):
    """Bow on the back; special is the old name of magic, kept until the game has changed over."""
    a = dict(jump=jump, attack_1=slash_right, attack_2=slash_back, attack_3=lambda s: overhead(s, two=0), magic=magic, special=magic)
    return moves(stance, lie=lie, **{**a, **moves_})


# --- Hanuman ------------------------------------------------------------
def giant_smash(s, T=2.2):
    """Gathers himself, swells up with chest out (.35 to .95 s, the game makes him grow), lifts the mace in both hands and smashes the ground at 1.4 s."""
    k = T / 2.2
    big = dict(hip=(0, -.05, 0), hr=(0, -10, 0), sp=(-20, 0, 0), hd=(-14, 8, 0), rh=(.84, .20, .20), rw=(.35, .9, .1), lh=(.84, .10, .20), lw=(.3, .9, .1), re=(.2, -1, -.3), le=(.2, -1, -.3), lf=(.24, 0, .24), rf=(.24, 0, -.24), rt=(0, 30), two=0)
    return seq(s, (.30 * k, dict(hip=(0, -.28, 0), hr=(0, -8, 0), sp=(36, 0, 0), hd=(8, 0, 0), rh=(.10, -.45, .50), rw=(.1, .5, .8), lh=(-.05, -.40, .50), lw=(-.4, .8, .3), lf=(.20, 0, .26), rf=(.20, 0, -.24))),
               (.62 * k, big), (.78 * k, dict(sp=(-24, 0, 0), hd=(-18, 3, 0))), (.94 * k, dict(sp=(-21, 0, 0), hd=(-15, 10, 0))),
               (1.20 * k, dict(hip=(0, .02, -.05), hr=(-6, -4, 0), sp=(-24, 0, 0), hd=(6, 4, 0), rh=(-.06, .90, .06), rw=(0, .55, -.85), lh=(-.1, .8, .1), two=1, lf=(.18, .16, .30), lt=(-10, 8))),
               (1.36 * k, dict(hip=(0, -.24, .14), hr=(12, 0, 0), sp=(44, 0, 0), hd=(-28, 0, 0), rh=(-.20, -.25, .85), rw=(0, -.10, 1), lf=(.22, 0, .50), lt=(0, 10), rt=(30, 30))),
               (1.42 * k, dict(hip=(0, -.32, .15), sp=(52, 0, 0), rh=(-.20, -.45, .72), rw=(0, -.35, .94))),
               (1.72 * k, dict(sp=(51, 0, 0))),
               (1.95 * k, dict(two=0)),
               (2.20 * k, None))


def mace_upswing(s, T=.7):
    """Backhand swing that rises from low left to high right."""
    k = T / .7
    return seq(s, (.18 * k, dict(hr=(0, 16, 0), sp=(24, 44, 6), hd=(-10, -38, 0), rh=(-.42, -.55, .42), rw=(-.85, -.35, .1), lh=(.6, -.5, -.2), hip=(0, -.16, .02), rt=(20, 25))),
               (.29 * k, dict(hr=(0, -20, 0), sp=(6, -10, 0), hd=(-6, 28, 0), rh=(.15, .05, .94), rw=(.1, .25, 1), lh=(.45, -.45, .30), hip=(0, -.07, .12))),
               (.38 * k, dict(hr=(0, -42, 0), sp=(-8, -34, -6), hd=(0, 56, 0), rh=(.70, .60, .18), rw=(.55, .8, -.2))),
               (.46 * k, dict(rh=(.72, .62, .08), rw=(.5, .8, -.4))),
               (.72 * k, None))


# --- Sita ----------------------------------------------------------------
STANCE["dagger"] = dict(FEET, hip=(0, -.08, 0), hr=(0, -26, 0), sp=(12, 4, 0), hd=(-6, 22, 0),
                        rh=(.52, -.35, .32), rw=(.05, .55, .85), lh=(.36, -.30, .62), lw=(-.15, .60, .80), re=(.8, -.6, -.3), le=(.8, -.6, -.2))


def mirrored(d):
    """The same pose with left and right exchanged (feet stay)."""
    out = {}
    for k, v in d.items():
        if k in ("hr", "sp", "hd"):
            v = (v[0], -v[1], -v[2])
        elif k in ("rh", "rw", "re", "lh", "lw", "le"):
            k = ("l" if k[0] == "r" else "r") + k[1]
        elif k in ("sword", "left"):
            k = "left" if k == "sword" else "sword"
        out[k] = v
    return out


def _dagger_throw():
    return [(.11, dict(hip=(0, -.06, -.06), hr=(0, -44, 0), sp=(-4, -26, -4), hd=(2, 62, 0), rh=(.60, .48, -.32), rw=(.1, .75, -.6), lh=(.30, -.10, .72))),
            (.19, dict(hip=(0, -.11, .11), hr=(0, 4, 0), sp=(18, 26, 4), hd=(-10, -22, 0), rh=(.06, .16, .95), rw=(0, .25, 1), lh=(.55, -.45, .0), sword=1)),
            (.215, dict(sword=.01)),
            (.28, dict(sp=(24, 34, 4), hd=(-12, -30, 0), rh=(-.28, -.30, .78), rw=(-.3, -.3, .9), sword=.01))]


def throw_right(s):
    """Lets go at .20 s; a new dagger is in the hand at .36 s."""
    return seq(s, *_dagger_throw(), (.34, dict(s, sword=.01)), (.38, dict(s, sword=1)), (.44, None))


def throw_left(s):
    k = [(t, mirrored(d)) for t, d in _dagger_throw()]
    k[0][1].update(hr=(0, 6, 0), sp=(2, 34, 4), hd=(0, -26, 0))
    k[1][1].update(hr=(0, -34, 0), sp=(18, -22, -4), hd=(-10, 50, 0))
    k[3][1].update(sp=(24, -30, -4), hd=(-12, 58, 0))
    return seq(s, *k, (.34, dict(s, left=.01)), (.38, dict(s, left=1)), (.44, None))


def throw_both(s):
    """A small hop back, then both daggers at .36 s."""
    a = dict(rh=(.52, .62, -.28), lh=(.52, .62, -.28), rw=(.1, .7, -.7), lw=(.1, .7, -.7))
    b = dict(rh=(.12, .12, .94), lh=(.12, .12, .94), rw=(0, .2, 1), lw=(0, .2, 1))
    return seq(s, (.12, dict(hip=(0, -.18, -.02), sp=(22, 0, 0), hr=(0, -10, 0), hd=(-10, 10, 0), rh=(.45, -.50, -.10), lh=(.45, -.50, -.10))),
               (.26, dict(a, hip=(0, .0, -.07), hr=(-6, -4, 0), sp=(-22, 0, 0), hd=(8, 4, 0), lf=(.12, .14, .34), lt=(-8, 5))),
               (.35, dict(b, hip=(0, -.16, .16), hr=(6, 0, 0), sp=(28, 0, 0), hd=(-20, 0, 0), lf=(.12, 0, .54), lt=(0, 5), rt=(34, 25), sword=1, left=1)),
               (.375, dict(sword=.01, left=.01)),
               (.46, dict(sp=(36, 0, 0), rh=(.30, -.30, .75), lh=(.30, -.30, .75), rw=(.1, -.3, 1), lw=(.1, -.3, 1))),
               (.60, dict(s, sword=.01, left=.01)), (.65, dict(s, sword=1, left=1)), (.74, None))


def earth_call(s, T=1.9):
    """Both palms on the ground at .62 s (it opens), arms rise to 1.15 s (vines come up), fists pull down at 1.42 s."""
    k = T / 1.9
    flat, up, off = dict(rw=(-.2, .3, 1), lw=(-.2, .3, 1)), dict(rw=(.1, 1, .1), lw=(.1, 1, .1)), dict(sword=.01, left=.01)
    return seq(s, (.10 * k, off),
               (.28 * k, dict(up, hip=(0, -.02, -.02), hr=(0, 0, 0), sp=(-14, 0, 0), hd=(-10, 0, 0), rh=(.40, .85, .10), lh=(.40, .85, .10))),
               (.62 * k, dict(flat, hip=(0, -.44, .04), hr=(10, 0, 0), sp=(46, 0, 0), hd=(-26, 0, 0), rh=(.22, -.72, .52), lh=(.22, -.72, .52), lf=(.16, 0, .36), rf=(.12, .02, -.40), rt=(55, 10))),
               (.80 * k, dict(hip=(0, -.45, .04), sp=(47, 0, 0))),
               (1.15 * k, dict(up, hip=(0, -.05, 0), hr=(0, 0, 0), sp=(-12, 0, 0), hd=(-8, 0, 0), rh=(.62, .62, .32), lh=(.62, .62, .32), rf=(.14, 0, -.36), rt=(10, 30))),
               (1.25 * k, dict(sp=(-14, 0, 0), rh=(.62, .68, .28), lh=(.62, .68, .28))),
               (1.42 * k, dict(hip=(0, -.18, .04), sp=(26, 0, 0), hd=(-18, 0, 0), rh=(.40, -.35, .55), lh=(.40, -.35, .55), rw=(-.2, .2, 1), lw=(-.2, .2, 1))),
               (1.60 * k, off), (1.72 * k, dict(s, sword=1, left=1)), (1.90 * k, None))


# --- Jambavan --------------------------------------------------------------
def roar_stomp(s, T=2.2):
    """Roars from .35 to 1.05 s, lifts a leg and stamps at 1.40 s; rocks fall after that."""
    k = T / 2.2
    big = dict(hip=(0, -.08, -.02), hr=(0, -8, 0), sp=(-18, 0, 0), hd=(-18, 6, 0), rh=(.84, -.05, .30), lh=(.84, -.05, .30), rw=(.2, .8, .5), lw=(.2, .8, .5), re=(.3, -1, -.3), le=(.3, -1, -.3), lf=(.18, 0, .22), rf=(.18, 0, -.20), rt=(0, 25))
    ks = [(.24 * k, dict(hip=(0, -.20, 0), hr=(0, -8, 0), sp=(32, 0, 0), hd=(10, 0, 0), rh=(.15, -.45, .50), lh=(.15, -.45, .50), lf=(.18, 0, .22), rf=(.18, 0, -.20))), (.42 * k, big)]
    ks += [((.54 + .12 * i) * k, dict(hd=(-20 - 4 * (i % 2), 9 if i % 2 else -5, 0), sp=(-19 - 2 * (i % 2), 0, 0), rh=(.84, -.02 if i % 2 else -.08, .30), lh=(.84, -.08 if i % 2 else -.02, .30))) for i in range(5)]
    return seq(s, *ks,
               (1.22 * k, dict(hip=(0, .0, -.04), sp=(-10, 0, 5), hd=(-6, 0, 0), rh=(.70, .50, .05), lh=(.70, .45, .05), lf=(.14, .46, .42), lt=(-10, 8))),
               (1.40 * k, dict(hip=(0, -.22, .08), sp=(34, 0, 0), hd=(-24, 0, 0), rh=(.45, -.45, .45), lh=(.45, -.45, .45), lf=(.18, 0, .36), lt=(0, 8), rt=(20, 28))),
               (1.46 * k, dict(hip=(0, -.26, .08), sp=(38, 0, 0))),
               (1.80 * k, dict(sp=(36, 0, 0))), (2.20 * k, None))
