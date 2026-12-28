# Painted style settings (from Ram's approved preview, 28 Dec 2026)

Files: `meadow.png` is the sky and grass (1216 x 816, painted by a local image model, original scene). `ram_painted.png` is the target look.
In the game folder: `tools/character_models/portrait.py` (outlines, overlap shadow) and `kit/render.py` (light).

## Light on characters (character textures already hold painted light and shadow)
Colours are linear multipliers on the texture. Directions are in camera space, x right, y up, z towards the camera.
- Ambient, cool: (0.50, 0.53, 0.74)
- Key, warm, soft wrap: direction (-0.45, 0.70, 0.55), strength = clamp(dot * 0.6 + 0.4), colour (0.92, 0.80, 0.50)
- Rim, warm, from upper left and slightly behind: direction (-0.75, 0.55, 0.10), strength = dot^2 * (1 - facing)^1.2, colour (1.0, 0.93, 0.72) * (0.25 + 0.9 * texture)
- No specular: highlights are painted.

## Outlines
- Outer line: 0.006 m wide on a 1.85 m hero when large, 0.009 m at game size. Colour (0.10, 0.05, 0.09) in sRGB, a very dark plum.
- Inner line where one part is more than 0.035 m in front of another: same colour, 85% strength.
- Soft shadow beside those overlaps: up to 38% darker, about 0.036 m wide, slightly warm.

## Ground contact
Soft dark green ellipse, sRGB (20, 50, 25), 55% strength, about 0.55 m half width and 0.09 m half height.

## Background
Azure sky fading to pale cyan at the horizon, soft white clouds, fresh yellow-green grass, no outlines and lower contrast than the characters so they stand out.
