"""Draws the frames, buttons and ornaments of the menus into assets/ui/menu.

    python3 tools/menu_art/make_menu_art.py

Needs numpy and Pillow. Everything is drawn from shapes, so the colours at the top change the look.
"""
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[2] / "assets/ui/menu"
FINE = 4  # drawn this much larger, then made smaller for smooth edges

NIGHT_TOP, NIGHT_LOW = (44, 24, 66), (20, 14, 40)
RED_TOP, RED_LOW = (150, 38, 48), (92, 18, 38)
GOLD_LIGHT, GOLD, GOLD_DARK = (255, 236, 170), (240, 186, 78), (150, 92, 28)


def gradient(size, *stops):
    """A picture that goes from the first colour at the top to the last at the bottom."""
    width, height = size
    at = np.linspace(0, len(stops) - 1, height)
    rows = np.stack([np.interp(at, range(len(stops)), [s[c] for s in stops]) for c in range(3)], 1)
    return Image.fromarray(np.repeat(rows[:, None], width, 1).astype("uint8"), "RGB")


def gold(size):
    return gradient(size, GOLD_LIGHT, GOLD, GOLD_DARK, GOLD, GOLD_LIGHT, GOLD, GOLD_DARK)


def shrink(mask, pixels):
    """The same shape, smaller by this much on every side."""
    for _ in range(max(1, round(pixels * FINE / 4))):
        mask = mask.filter(ImageFilter.MinFilter(9))
    return mask


def save(picture, name):
    picture = picture.resize([n // FINE for n in picture.size], Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    picture.save(OUT / name)


def petal(draw, centre, angle, inner, outer, width, fill):
    points = []
    for side in (1, -1):
        for i in range(21):
            t = i / 20 if side == 1 else 1 - i / 20
            r = inner + (outer - inner) * t
            across = side * width * sin(pi * t ** 0.75) * (1 - 0.25 * t)
            points.append((centre[0] + r * cos(angle) - across * sin(angle),
                           centre[1] + r * sin(angle) + across * cos(angle)))
    draw.polygon(points, fill=fill)


def ring(draw, centre, radius, width, fill):
    draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius],
                 outline=fill, width=max(1, round(width)))


def mandala_mask(size, centre, radius, petals=16):
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for share, width, turn in ((1.0, 0.125, 0.0), (0.74, 0.1, 0.5), (0.5, 0.075, 0.0)):
        for i in range(petals):
            angle = 2 * pi * (i + turn) / petals
            petal(draw, centre, angle, radius * share * 0.55, radius * share, radius * share * width, 255)
            petal(draw, centre, angle, radius * share * 0.62, radius * share * 0.9,
                  radius * share * width * 0.55, 0)
            petal(draw, centre, angle, radius * share * 0.68, radius * share * 0.8,
                  radius * share * width * 0.25, 255)
        ring(draw, centre, radius * share * 0.56, radius * 0.018, 255)
    for i in range(petals):
        petal(draw, centre, 2 * pi * i / petals, 0, radius * 0.24, radius * 0.035, 255)
    return mask


def panel():
    size = (480 * FINE, 480 * FINE)
    shape = Image.new("L", size, 0)
    ImageDraw.Draw(shape).rounded_rectangle(
        [3 * FINE, 3 * FINE, size[0] - 3 * FINE, size[1] - 3 * FINE], 26 * FINE, fill=255)
    inside = shrink(shape, 7)
    line_out, line_in = shrink(inside, 9), shrink(inside, 11.5)
    picture = Image.new("RGBA", size, (0, 0, 0, 0))
    picture.paste(gold(size), (0, 0), shape)
    fill = gradient(size, NIGHT_TOP, NIGHT_LOW).convert("RGBA")
    fill.putalpha(238)
    picture.paste(fill, (0, 0), inside)
    gold_paint = gradient(size, GOLD_LIGHT, GOLD, GOLD).convert("RGBA")
    picture.paste(gold_paint, (0, 0), ImageChops.subtract(line_out, line_in))
    corners = Image.new("L", size, 0)
    inset = 10 * FINE
    for x in (inset, size[0] - inset):
        for y in (inset, size[1] - inset):
            corners = ImageChops.lighter(corners, mandala_mask(size, (x, y), 84 * FINE))
    corners = ImageChops.multiply(corners, inside)
    dark = Image.new("L", size, 0)
    draw = ImageDraw.Draw(dark)
    for x in (inset, size[0] - inset):
        for y in (inset, size[1] - inset):
            draw.ellipse([x - 86 * FINE, y - 86 * FINE, x + 86 * FINE, y + 86 * FINE], fill=255)
    picture.paste(gradient(size, (70, 26, 60), (52, 18, 52)), (0, 0), ImageChops.multiply(dark, inside))
    picture.paste(gold_paint, (0, 0), corners)
    save(picture, "panel.png")


def cartouche(size, tip):
    """A bar whose ends come to a point, like the frame round a name in an old manuscript."""
    width, height = size
    mask = Image.new("L", size, 0)
    left, right = [], []
    for y in range(height):
        t = abs(2 * y / (height - 1) - 1)
        out = tip * (0.62 * (1 - t ** 6) + 0.38 * max(0.0, 1 - t * 2.6) ** 1.5)
        left.append((tip - out, y))
        right.append((width - 1 - tip + out, y))
    ImageDraw.Draw(mask).polygon(left + right[::-1], fill=255)
    return mask


def button(name, top, low, edge, glow=False):
    size = (360 * FINE, 84 * FINE)
    pad = 8 * FINE
    shape = Image.new("L", size, 0)
    shape.paste(cartouche((size[0] - 2 * pad, size[1] - 2 * pad), 34 * FINE), (pad, pad))
    picture = Image.new("RGBA", size, (0, 0, 0, 0))
    halo = shape.filter(ImageFilter.GaussianBlur(3.5 * FINE))
    color = Image.new("RGBA", size, (255, 214, 110, 255) if glow else (8, 4, 16, 255))
    picture.paste(color, (0, 0), halo.point(lambda v: int(v * (0.9 if glow else 0.6))))
    picture.paste(gold(size) if edge is None else Image.new("RGB", size, edge), (0, 0), shape)
    inside = shrink(shape, 3)
    picture.paste(gradient(size, top, low), (0, 0), inside)
    shine = Image.new("L", size, 0)
    ImageDraw.Draw(shine).rectangle([0, 0, size[0], size[1] * 0.46], fill=34)
    picture.paste(Image.new("RGB", size, (255, 255, 255)), (0, 0), ImageChops.multiply(shine, inside))
    inner = ImageChops.subtract(shrink(inside, 3), shrink(inside, 4.2))
    picture.paste(Image.new("RGB", size, (110, 50, 20) if glow else GOLD), (0, 0),
                  inner.point(lambda v: int(v * 0.65)))
    save(picture, name)


def divider():
    size = (560 * FINE, 64 * FINE)
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    middle = (size[0] / 2, size[1] * 0.72)
    for side in (1, -1):
        reach = 270 * FINE * side
        draw.polygon([(middle[0] + 46 * FINE * side, middle[1] - 2.2 * FINE), (middle[0] + reach, middle[1]),
                      (middle[0] + 46 * FINE * side, middle[1] + 2.2 * FINE)], fill=255)
        for i, radius in enumerate((4.5, 3.4, 2.4)):
            x = middle[0] + side * (62 + i * 18) * FINE
            draw.regular_polygon((x, middle[1], radius * 1.7 * FINE), 4, rotation=45, fill=255)
    for angle, length, width in ((-90, 42, 9), (-128, 40, 8), (-52, 40, 8), (-158, 40, 6.5), (-22, 40, 6.5)):
        a = angle * pi / 180
        petal(draw, middle, a, 0, length * FINE, (width + 1.8) * FINE, 0)
        petal(draw, middle, a, 0, length * FINE, width * FINE, 255)
        petal(draw, middle, a, 12 * FINE, length * 0.8 * FINE, width * 0.45 * FINE, 110)
    picture = Image.new("RGBA", size, (0, 0, 0, 0))
    picture.paste(gradient(size, GOLD_LIGHT, GOLD, GOLD_DARK), (0, 0), mask)
    save(picture, "divider.png")


def mandala():
    size = (640 * FINE, 640 * FINE)
    picture = Image.new("RGBA", size, (0, 0, 0, 0))
    picture.paste(gradient(size, GOLD_LIGHT, GOLD), (0, 0),
                  mandala_mask(size, (size[0] / 2, size[1] / 2), 315 * FINE, 24))
    save(picture, "mandala.png")


def slider():
    size = (52 * FINE, 52 * FINE)
    centre = (size[0] / 2, size[1] / 2)
    shape = Image.new("L", size, 0)
    ImageDraw.Draw(shape).ellipse([2 * FINE, 2 * FINE, 50 * FINE, 50 * FINE], fill=255)
    for name, top, low in (("knob.png", RED_TOP, RED_LOW), ("knob_chosen.png", (255, 226, 130), (232, 150, 50))):
        picture = Image.new("RGBA", size, (0, 0, 0, 0))
        picture.paste(gold(size), (0, 0), shape)
        picture.paste(gradient(size, top, low), (0, 0), shrink(shape, 3))
        mask = Image.new("L", size, 0)
        for i in range(8):
            petal(ImageDraw.Draw(mask), centre, 2 * pi * i / 8, 3 * FINE, 18 * FINE, 3.2 * FINE, 255)
        picture.paste(Image.new("RGB", size, (110, 40, 20) if "chosen" in name else GOLD_LIGHT), (0, 0), mask)
        save(picture, name)


def card(name, edge_gold, glow):
    size = (200 * FINE, 200 * FINE)
    pad = 8 * FINE
    shape = Image.new("L", size, 0)
    ImageDraw.Draw(shape).rounded_rectangle([pad, pad, size[0] - pad, size[1] - pad], 18 * FINE, fill=255)
    picture = Image.new("RGBA", size, (0, 0, 0, 0))
    halo = shape.filter(ImageFilter.GaussianBlur(3.5 * FINE))
    picture.paste(Image.new("RGBA", size, (255, 214, 110, 255) if glow else (8, 4, 16, 255)), (0, 0),
                  halo.point(lambda v: int(v * (1.0 if glow else 0.5))))
    picture.paste(gold(size) if edge_gold else Image.new("RGB", size, GOLD_DARK), (0, 0), shape)
    inside = shrink(shape, 6 if glow else 4)
    picture.paste(Image.new("RGBA", size, (0, 0, 0, 0)), (0, 0), inside)
    save(picture, name)


if __name__ == "__main__":
    panel()
    button("button.png", RED_TOP, RED_LOW, None)
    button("button_chosen.png", (255, 230, 140), (236, 158, 56), (120, 52, 22), glow=True)
    divider()
    mandala()
    slider()
    card("card.png", False, False)
    card("card_chosen.png", True, True)
