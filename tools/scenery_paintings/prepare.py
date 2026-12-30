"""Turns the raw paintings into the pictures the game uses.

Needs numpy and pillow. From the game's folder:
python tools/scenery_paintings/prepare.py assets/environments [PLACE ...]
python tools/scenery_paintings/prepare.py assets/effects magic
python tools/scenery_paintings/prepare.py assets/ui signs
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")


class Place:
    """The pictures of one place, which go into a folder of their own."""

    def __init__(self, cutouts=None, strips=None, faded=(), white=(), skylines=None, walls=None,
                 glows=None, hanging=None, pale=(), tiled=None, clouds=None, cloud_banks=None):
        # Raw picture and the name for each separate thing in it, from left to right.
        self.cutouts = cutouts or {}
        # Paintings laid side by side, blended where they meet. "-" in front mirrors one.
        # Then the width of each, and how much uneven light to take out.
        self.strips = strips or {}
        # Ends of these are faded, so that several can overlap in a row.
        self.faded = faded
        # These have white parts of their own.
        self.white = white
        # Raw pictures of pale things with openings, such as marble. Only pure white is taken out.
        self.pale = pale
        # Like strips, for paintings with an empty sky: only the sky becomes see-through.
        self.skylines = skylines or {}
        # Walls painted running into the distance, made straight. The numbers are the corners of
        # the part to use: left, right, then the top and bottom at the left and at the right.
        self.walls = walls or {}
        # Magic, painted on black. The darker the paint, the more see-through it becomes.
        self.glows = glows or {}
        # Like strips, for things that hang from above, with all the white see-through.
        self.hanging = hanging or {}
        # Floors of bricks. A mirrored copy follows each, so that the bricks join up.
        self.tiled = tiled or {}
        # Like cutouts and strips, for clouds painted on black.
        self.clouds = clouds or {}
        self.cloud_banks = cloud_banks or {}


# Parts of raw pictures that are used as if they were pictures of their own: left, top, right and
# bottom as shares of the whole.
PARTS = {
    "dronagiri_flying": ("dronagiri_lifted_13", (0.0, 0.0, 1.0, 1.0)),
    "sea_near_1": ("sea_high_11", (0.0, 0.35, 1.0, 1.0)),
    "sea_near_2": ("sea_high_12", (0.0, 0.35, 1.0, 1.0)),
    "sea_open": ("sea_2", (0.27, 0.0, 1.0, 1.0)),
    "sea_water": ("sea_2", (0.0, 0.62, 1.0, 1.0)),
    "sea_rocks_a": ("sea_rocks_3", (0.0, 0.0, 0.51, 0.485)),
    "sea_rocks_b": ("sea_rocks_3", (0.51, 0.0, 1.0, 0.485)),
    "sea_rocks_c": ("sea_rocks_4", (0.0, 0.0, 1.0, 0.6)),
    "street": ("path_lanka_4", (0.0, 0.25, 1.0, 0.75)),
    "palace_bays": ("palace_wall_8", (0.0345, 0.0, 0.9635, 1.0)),
    "palace_floor": ("path_palace_3", (0.0, 0.25, 1.0, 0.7)),
    "patala_floor": ("path_patala_3", (0.0, 0.25, 1.0, 0.68)),
    "battle_ground_1": ("path_battle_4", (0.0, 0.16, 1.0, 0.86)),
    "battle_ground_2": ("path_battle_5", (0.0, 0.16, 1.0, 0.86)),
    "snow_ground": ("path_snow_4", (0.0, 0.14, 1.0, 0.84)),
    "far_peaks_low": ("far_peaks_5", (0.0, 0.0, 1.0, 0.79)),
    "sand_1": ("path_sand_3", (0.0, 0.25, 1.0, 0.75)),
    "sand_2": ("path_sand_4", (0.0, 0.25, 1.0, 0.75)),
}
PLACES = {
    "forest": Place(
        cutouts={
            "tree_banyan_1": ["banyan_1"], "tree_banyan_2": ["banyan_2"],
            "tree_sal_1": ["sal_1"], "tree_sal_2": ["sal_2"],
            "tree_young_1": ["flame_tree_1"], "tree_young_2": ["flame_tree_2"],
            "rocks_1": ["boulder", None, None], "rocks_2": ["boulders"],
            "plants_1": ["fern", "bush", "yellow_flowers", "pink_flowers"],
            "far_forest_1": ["far_forest_1"], "far_forest_2": ["far_forest_2"],
            "grass_edge_1": ["grass_1"], "grass_edge_2": ["grass_2"],
        },
        strips={
            "sky": (["sky_2", "sky_1", "-sky_2", "-sky_1"], 1024, 0.0),
            "path": (["path_2", "path_1", "-path_2", "-path_1"], 1024, 0.75),
            "meadow": (["meadow_1", "meadow_2", "-meadow_1", "-meadow_2"], 1024, 0.6),
        },
        faded=("grass_1", "grass_2", "far_forest_2")),
    "hermitage": Place(
        cutouts={
            "hut_hermit_1": ["hut_1"], "hut_hermit_2": ["hut_2"],
            "hut_shelter_1": ["shelter_1"], "hut_shelter_2": ["shelter_2"],
            "fire_altar_1": ["fire_altar"],
            "hermitage_things_1": ["water_pots", "firewood", "fence", "holy_basil"],
        },
        strips={
            "sky": (["sky_night_2", "sky_night_1", "-sky_night_1", "sky_night_1"], 1024, 0.0),
        }),
    "panchavati": Place(
        cutouts={
            "tree_pink_1": ["orchid_tree_1"], "tree_pink_2": ["orchid_tree_2"],
            "tree_golden_1": ["golden_tree_1"], "tree_golden_2": ["golden_tree_2"],
            "hut_rama_2": ["hut"],
            "river_plants_1": ["reeds", "banana", "jasmine", "lotus"],
        },
        strips={},
        white=("jasmine", "lotus"),
        skylines={"river": (["river_1", "-river_1", "river_2", "-river_2"], 1536)}),
    "war_road": Place(
        cutouts={
            "broken_trees_1": [None, "dead_tree_1"], "broken_trees_2": [None, "dead_tree_2"],
            "war_banners_1": ["banner_1", "banner_2", "banner_3"],
            "road_things_1": ["wheel", "log", "stump", "shield"],
            "grass_dry_1": ["grass_1"], "grass_dry_2": ["grass_2"],
        },
        strips={
            "sky": (["sky_dust_1", "sky_dust_2", "-sky_dust_1", "-sky_dust_2"], 1024, 0.0),
            "path": (["path_trampled_1", "path_trampled_2", "-path_trampled_1",
                      "-path_trampled_2"], 1024, 0.75),
            "meadow": (["meadow_dry_1", "meadow_dry_2", "-meadow_dry_1", "-meadow_dry_2"],
                       1024, 0.6),
        },
        faded=("grass_1", "grass_2"),
        white=("shield",)),
    "war_camp": Place(
        cutouts={
            "tents_1": ["tent_1", "tent_2"], "tents_2": [None, "tent_3"],
            "watchtower_1": ["watchtower_1"], "watchtower_2": ["watchtower_2"],
            "bonfire_1": ["bonfire"],
            "camp_things_1": ["weapon_rack", "drum", "crates", "totem"],
        },
        white=("crates",),
        strips={
            "sky": (["sky_red_1", "sky_red_2", "-sky_red_1", "-sky_red_2"], 1024, 0.0),
            "path": (["path_camp_1", "path_camp_2", "-path_camp_1", "-path_camp_2"], 1024, 0.75),
        },
        walls={"palisade": ("palisade_1", (718, 1250, 186, 516, 108, 576))}),
    "dead_forest": Place(
        cutouts={
            "tree_dead_1": ["tree_1"], "tree_dead_2": ["tree_2"],
            "far_dead_forest_1": ["far_forest"],
            "roots_things_11": ["bare_tree", "mossy_rock", "thorn_bush", "standing_stones"],
            "dead_plants_1": ["thorns", "mushrooms", "stump", "fern"],
            "dead_plants_2": [None, None, "log", None],
        },
        strips={
            "sky": (["sky_mist_1", "sky_mist_2", "-sky_mist_1", "-sky_mist_2"], 1024, 0.0),
            "path": (["path_dead_11", "path_dead_12", "-path_dead_11", "-path_dead_12"], 1024, 0.9),
        },
        faded=("far_forest",)),
    "lake_pampa": Place(
        cutouts={
            "hill_rocks_2": ["rocks_1", "rocks_2"],
            "giant_roots_11": ["root_rock_1"], "giant_roots_12": ["root_rock_2"],
        },
        skylines={"lake": (["lake_2", "-lake_2"], 1536)}),
    "cave": Place(
        cutouts={
            "stalagmites_1": ["pillar_1", "pillar_2", "pillar_3"],
            "crystals_1": ["crystal_green", "crystal_purple", "rock", "fallen_shield"],
        },
        strips={
            "wall": (["cave_wall_1", "cave_wall_2", "-cave_wall_2", "-cave_wall_1"], 1024, 0.5),
            "path": (["path_cave_1", "path_cave_2", "-path_cave_1", "-path_cave_2"], 1024, 0.9),
        },
        hanging={"stalactites": (["stalactites_1", "stalactites_2"], 1024)}),
    "kishkindha": Place(
        cutouts={
            "cliff_city_11": ["cliffs_1"], "cliff_city_12": ["cliffs_2"],
            "rock_house_11": ["house_1"], "rock_house_12": ["house_2"], "rock_gate_2": ["gate"],
            "city_things_1": ["fruit_basket", "lamp", "banner", "statue"],
        },
        strips={"path": (["path_stone_3", "-path_stone_3"], 1024, 0.6)}),
    "ashoka_grove": Place(
        cutouts={
            "tree_ashoka_11": ["ashoka_1"], "tree_ashoka_12": ["ashoka_2"],
            "pavilion_11": ["pavilion_1"], "pavilion_13": ["pavilion_2"],
            "garden_things_1": ["fountain", "flower_pot", "peacock_1", "bench"],
            "garden_things_2": [None, None, "peacock_2", None],
            "garden_wall_2": ["wall"],
        },
        white=("fountain", "bench", "wall"),
        pale=("pavilion_11", "pavilion_13"),
        strips={"path": (["path_garden_11", "-path_garden_11"], 1024, 0.6)}),
    "setu": Place(
        cutouts={
            "sea_rocks_a": ["rocks_1"], "sea_rocks_b": ["rocks_2"], "sea_rocks_c": ["rocks_3"],
            "golden_city_13": ["lanka_1"], "golden_city_12": ["lanka_2"],
        },
        faded=("lanka_1", "lanka_2"),
        skylines={"sea": (["sea_open", "-sea_open"], 1536)},
        strips={
            "path": (["path_bridge_3", "path_bridge_4"], 1024, 0.6),
            "water": (["sea_water", "-sea_water"], 1024, 0.6),
        },
        pale=("foam_edge_2",),
        hanging={"waves": (["foam_edge_2", "-foam_edge_2"], 1024)}),
    "open_sea": Place(
        cutouts={
            "mahendra_cliff_12": ["cliff"], "mainaka_11": ["mainaka"],
        },
        strips={
            "sky": (["sky_sea_11", "-sky_sea_11"], 1024, 0.0),
            "water": (["sea_near_1", "sea_near_2", "-sea_near_1", "-sea_near_2"], 1024, 0.8),
            "far": (["sea_high_11", "sea_high_12", "-sea_high_11", "-sea_high_12"], 1024, 0.5),
        }),
    "lanka_beach": Place(
        cutouts={
            "palm_tree_1": ["palm_1"], "palm_tree_2": ["palm_2"],
            "beach_things_1": ["boat_1", "shells_1", "spears_1", "gong_1"],
            "beach_things_2": ["boat_2", "shells_2", "spears_2", "gong_2"],
        },
        white=("shells_1", "shells_2"),
        strips={
            "path": (["path_sand_3", "path_sand_4", "-path_sand_3", "-path_sand_4"], 1024, 0.6),
            "sand": (["sand_1", "sand_2", "-sand_1", "-sand_2"], 1024, 0.6),
        }),
    "lanka": Place(
        cutouts={
            "city_wall_13": ["wall"], "war_flags_11": ["flag_1", "flag_2", "flag_3"],
            "siege_things_1": ["ladder", "catapult", "stones", "shield_1"],
            "siege_things_2": [None, None, None, "shield_2"],
            "great_gate_11": ["gate_1"], "great_gate_12": ["gate_2"],
            "lanka_houses_12": ["house_1", "house_2"], "lanka_houses_11": ["house_3", None],
            "lanka_tower_11": ["tower_1"], "lanka_tower_12": ["tower_2"],
            "burning_houses_13": ["burning_house_1"],
            "burning_houses_14": ["burning_house_2"],
            "rubble_1": ["rubble", "burning_beams", "lion", "burnt_cart"],
            "street_things_1": [None, None, "jars", None],
            "street_things_11": ["street_lamp", "broken_pillar", "stall_1"],
            "street_things_2": [None, "stall_2", None, "pillar"],
        },
        strips={
            "sky_smoke": (["sky_smoke_1", "-sky_smoke_1"], 1024, 0.0),
            "path": (["path_lanka_4", "-path_lanka_4"], 1024, 0.9),
            "street": (["street", "-street"], 1024, 0.9),
        }),
    "nikumbhila": Place(cutouts={
        "shrine_3": ["shrine_1"], "shrine_4": ["shrine_2"],
        "ritual_fire_1": ["fire_1"], "ritual_fire_2": ["fire_2"],
        "grove_things_1": ["trident", "candles", "snake_pillar", "cauldron"],
    }),
    "patala": Place(
        cutouts={
            "patala_pillar_1": ["pillar_1"], "patala_pillar_2": ["pillar_2"],
            "ritual_lamp_1": ["lamp"],
            "patala_things_1": ["snake_1", "crystals", "treasure", "green_fire"],
            "patala_things_2": ["snake_2", None, None, None],
        },
        strips={
            "wall": (["patala_wall_4", "-patala_wall_4"], 1536, 0.6),
            "path": (["path_patala_3", "-path_patala_3"], 1024, 0.8),
            "floor": (["patala_floor", "-patala_floor"], 1024, 0.8),
        }),
    "palace": Place(
        cutouts={
            "palace_bays": ["wall"], "throne_2": ["throne"],
            "palace_pillar_1": ["pillar_1"], "palace_pillar_2": ["pillar_2"],
            "palace_things_1": ["torch", "lion_1", "peacock_vase", "parasol"],
            "palace_things_2": [None, "lion_2", None, None],
        },
        strips={
            "path": (["path_palace_3", "-path_palace_3"], 1024, 0.8),
            "floor": (["palace_floor", "-palace_floor"], 1024, 0.8),
        }),
    "heaven": Place(
        cutouts={
            "heaven_palace_11": ["palace_1"], "heaven_palace_14": ["palace_2"],
            "heaven_tower_1": ["fire_pillar"],
            "heaven_tree_1": ["tree_1"], "heaven_tree_2": ["tree_2"],
            "heaven_rail_1": ["rail"],
            "heaven_things_11": ["lamp", "broken_pillar", "lotus_pot", "banner"],
        },
        white=("broken_pillar", "fire_pillar"),
        pale=("heaven_palace_11", "heaven_palace_14", "heaven_rail_1"),
        strips={
            "sky": (["sky_heaven_1", "sky_heaven_2", "-sky_heaven_1", "-sky_heaven_2"], 1024, 0.0),
        },
        tiled={"path": "path_heaven_8"}),
    "sky": Place(
        clouds={"clouds_near_2": ["cloud_1", "cloud_2", "cloud_3"]},
        cloud_banks={"clouds": (["cloud_bank_1", "cloud_bank_2", "-cloud_bank_1",
                                 "-cloud_bank_2"], 1024)},
        strips={
            "sky": (["sky_high_1", "sky_high_2", "-sky_high_2", "-sky_high_1"], 1024, 0.0),
            "land": (["land_below_1", "land_below_2", "-land_below_1", "-land_below_2"],
                     1024, 0.6),
        }),
    "battlefield": Place(
        cutouts={
            "battle_rocks_1": ["rock_1", "stump_1", "stones_1"],
            "battle_rocks_2": ["rock_2", "stump_2", "stones_2"],
            "battle_things_1": ["chariot_1", "shield_1", "banner_1", "arrows_1"],
            "battle_things_2": ["chariot_2", "shield_2", "banner_2", "arrows_2"],
        },
        strips={
            "sky": (["sky_battle_1", "sky_battle_2", "-sky_battle_1", "-sky_battle_2"], 1024, 0.0),
            "path": (["battle_ground_1", "battle_ground_2", "-battle_ground_1",
                      "-battle_ground_2"], 1024, 0.8),
        }),
    "himalaya": Place(
        cutouts={
            "far_peaks_3": ["peaks_1"], "far_peaks_low": ["peaks_2"],
            "dronagiri_12": ["herb_mountain"], "dronagiri_flying": ["herb_mountain_lifted"],
            "snow_trees_3": ["tree_1", None], "snow_trees_4": ["tree_2", None],
            "snow_hut_11": ["hut_1"], "snow_hut_12": ["hut_2"],
            "snow_things_3": ["rock", "crystal", "herb", "berries"],
        },
        white=("herb_mountain", "tree_1", "tree_2", "hut_1", "hut_2", "rock", "crystal"),
        faded=("peaks_1", "peaks_2"),
        strips={
            "sky": (["sky_himalaya_1", "sky_himalaya_2", "-sky_himalaya_1", "-sky_himalaya_2"],
                    1024, 0.0),
            "path": (["snow_ground", "-snow_ground"], 1024, 0.8),
        }),
    "ayodhya": Place(
        cutouts={
            "ayodhya_palace_13": ["palace_1"], "ayodhya_palace_12": ["palace_2"],
            "ayodhya_street_11": ["house_1", "house_2"], "ayodhya_street_12": ["house_3", "house_4"],
        },
        strips={
            "sky": (["sky_diwali_13", "sky_diwali_14", "-sky_diwali_13", "-sky_diwali_14"], 1024, 0.0),
        },
        hanging={"lamps": (["lamps_row_12"], 1024)},
        tiled={"path": "path_ayodhya_11"}),
    "golden_cave": Place(cutouts={
        "jewel_tree_1": ["tree_1"], "jewel_tree_2": ["tree_2"],
        "jewel_pavilion_11": ["pavilion_1"], "jewel_pavilion_12": ["pavilion_2"],
        "jewel_things_1": ["lotus_1", "crystals_1", "pond_1", "bush_1"],
        "jewel_things_2": ["lotus_2", "crystals_2", "pond_2", "bush_2"],
    }),
    "witch_forest": Place(
        cutouts={
            "strangler_fig_1": ["tree_1"], "strangler_fig_2": ["tree_2"],
            "witch_cave_12": ["cave"],
        }),
    "magic": Place(glows={
        "arrow_fire_2": "arrow_fire", "arrow_water_1": "arrow_water",
        "arrow_wind_1": "arrow_wind", "arrow_light_1": "arrow_light",
        "burst_fire_2": "burst_fire", "burst_water_2": "burst_water",
        "burst_wind_2": "burst_wind", "burst_light_2": "burst_light",
        "burst_smash_1": "burst_smash", "burst_vines_1": "burst_vines",
        "rift_2": "rift", "falling_rock_2": "falling_rock",
        "burst_roar_1": "burst_roar", "burst_feathers_1": "burst_feathers",
        "-brahmastra_14": "brahmastra", "brahmastra_burst_14": "burst_brahmastra",
    }),
    "signs": Place(cutouts={"go_sign_1": ["go"]}),
}
PALE_LIMITS = (246, 14)
OVERLAP = 0.16
FADE = 0.09
# The lowest part of a bank of clouds thins out over this share of its height.
CLOUD_FADE = 0.3
# Below 1 lifts the shadows, like a sunnier day. The sky is bright enough already.
SUNSHINE = 0.8


def sunlit(color):
    """color goes from 0 to 255."""
    bright = 255 * (color / 255) ** SUNSHINE
    grey = bright.mean(axis=2, keepdims=True)
    return np.clip(grey + (bright - grey) * 1.12, 0, 255)


def fade_ends(pixels):
    width = pixels.shape[1]
    from_end = np.minimum(np.arange(width), np.arange(width)[::-1]) / (width * FADE)
    result = pixels.astype(np.float32)
    result[..., 3] *= np.clip(from_end, 0, 1)[None, :]
    return result.astype("u1")


def load(name):
    file, shares = PARTS.get(name.lstrip("-"), (name.lstrip("-"), (0, 0, 1, 1)))
    image = Image.open(os.path.join(RAW, file + ".png")).convert("RGB")
    sides = [round(share * size) for share, size in zip(shares, image.size * 2)]
    image = image.crop(sides)
    return image.transpose(Image.FLIP_LEFT_RIGHT) if name.startswith("-") else image


def without_white(image, lightest=234, softness=70):
    """White becomes see-through, and is taken out of the soft edges."""
    color = np.asarray(image, np.float32)
    alpha = np.clip((lightest - color.min(axis=2)) / softness, 0, 1)[..., None]
    color = np.clip((color - 255 * (1 - alpha)) / np.maximum(alpha, 0.05), 0, 255)
    return np.dstack([sunlit(color), alpha * 255]).astype("u1")


def without_little_white(image):
    return without_white(image, *PALE_LIMITS)


def without_black(image):
    color = np.asarray(image, np.float32)
    alpha = np.clip((color.max(axis=2) - 16) / 90, 0, 1)[..., None]
    color = np.clip(color / np.maximum(alpha, 0.15), 0, 255)
    return np.dstack([color, alpha * 255]).astype("u1")


def separate(pixels, count):
    """Splits things that stand in a row, at the emptiest column between each two."""
    paint = pixels[..., 3].astype(np.float32).sum(axis=0)
    used = np.flatnonzero((pixels[..., 3] > 40).sum(axis=0) > 2)
    slot = (used[-1] - used[0]) / count
    cuts = [0]
    for index in range(1, count):
        start = round(used[0] + (index - 0.45) * slot)
        cuts.append(start + int(np.argmin(paint[start:start + round(0.9 * slot)])))
    for start, end in zip(cuts, cuts[1:] + [pixels.shape[1]]):
        yield trimmed(pixels[:, start:end])


def trimmed(part):
    columns = np.flatnonzero((part[..., 3] > 40).sum(axis=0) > 2)
    part = part[:, max(columns[0] - 2, 0):columns[-1] + 3]
    rows = np.flatnonzero((part[..., 3] > 40).sum(axis=1) > 2)
    return part[max(rows[0] - 2, 0):rows[-1] + 3]


def with_whites(part):
    """Gives back the white inside a thing, such as white flowers. Only the outside stays empty."""
    empty = np.pad((part[..., 3] < 128).astype("u1") * 255, 1, constant_values=255)
    empty = Image.fromarray(empty).copy()
    ImageDraw.floodfill(empty, (0, 0), 100)
    inside = np.asarray(empty)[1:-1, 1:-1] != 100
    alpha = part[..., 3:].astype(np.float32) / 255
    on_white = part[..., :3] * alpha + 255 * (1 - alpha)
    solid = np.dstack([on_white, np.full(inside.shape, 255)]).astype("u1")
    return np.where(inside[..., None], solid, part)


def even_light(color, amount):
    """Takes out light that changes slowly from left to right, so that the joins do not show."""
    columns = color.mean(axis=(0, 2))
    slope = np.poly1d(np.polyfit(np.arange(len(columns)), columns, 3))(np.arange(len(columns)))
    return color * (1 + amount * (columns.mean() / slope - 1))[None, :, None]


def without_sky(image):
    """Makes only the white above the scene see-through, not the white in it."""
    color = np.asarray(image, np.float32)
    pixels = without_white(image)
    in_scene = np.maximum.accumulate(pixels[..., 3] > 230, axis=0)
    solid = np.dstack([sunlit(color), np.full(color.shape[:2], 255)])
    return np.where(in_scene[..., None], solid, pixels).astype(np.float32)


def straight_wall(image, corners):
    left, right, left_top, left_bottom, right_top, right_bottom = corners
    height = right_bottom - right_top
    width = round((right - left) * 1.6)
    quad = [(left, left_top), (right, right_top), (right, right_bottom), (left, left_bottom)]
    target = [(0, 0), (width, 0), (width, height), (0, height)]
    rows, values = [], []
    for (x, y), (from_x, from_y) in zip(target, quad):
        rows += [[x, y, 1, 0, 0, 0, -from_x * x, -from_x * y],
                 [0, 0, 0, x, y, 1, -from_y * x, -from_y * y]]
        values += [from_x, from_y]
    numbers = np.linalg.solve(np.array(rows, float), np.array(values, float))
    return image.transform(
        (width, height), Image.PERSPECTIVE, numbers, Image.BICUBIC, fillcolor="white")


def strip(names, width, evenness):
    images = []
    for name in names:
        image = load(name)
        image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
        color = even_light(np.asarray(image, np.float32), evenness)
        images.append(sunlit(color) if evenness else color)
    return joined(images)


def skyline(names, width, cut_out=without_sky):
    images = []
    for name in names:
        image = load(name)
        size = (width, round(image.height * width / image.width))
        images.append(cut_out(image.resize(size, Image.LANCZOS)).astype(np.float32))
    return joined(images)


def joined(images):
    """Lays pictures of one size in a ring, each blended into the next."""
    width = images[0].shape[1]
    overlap = int(width * OVERLAP)
    step = width - overlap
    total = np.zeros((images[0].shape[0], step * len(images), images[0].shape[2]), np.float32)
    ramp = np.ones(width, np.float32)
    ramp[:overlap] = (np.arange(overlap) + 0.5) / overlap
    ramp[-overlap:] = ramp[:overlap][::-1]
    for index, image in enumerate(images):
        columns = (np.arange(width) + index * step) % total.shape[1]
        total[:, columns] += image * ramp[None, :, None]
    return Image.fromarray(np.clip(total, 0, 255).astype("u1"))


def prepare(place, folder):
    os.makedirs(folder, exist_ok=True)
    for raw, names in place.cutouts.items():
        limits = PALE_LIMITS if raw in place.pale else ()
        for name, part in zip(names, separate(without_white(load(raw), *limits), len(names))):
            if name:
                part = with_whites(part) if name in place.white else part
                part = fade_ends(part) if name in place.faded else part
                Image.fromarray(part).save(os.path.join(folder, name + ".png"))
    for name, settings in place.strips.items():
        strip(*settings).save(os.path.join(folder, name + ".png"))
    for name, raw in place.tiled.items():
        half = np.asarray(load(raw), np.float32)
        half = sunlit(even_light(half, 0.6)).astype("u1")
        Image.fromarray(np.hstack([half, half[:, ::-1]])).save(os.path.join(folder, name + ".png"))
    for name, settings in place.skylines.items():
        skyline(*settings).save(os.path.join(folder, name + ".png"))
    for name, settings in place.hanging.items():
        pale = settings[0][0] in place.pale
        skyline(*settings, cut_out=without_little_white if pale else without_white).save(os.path.join(folder, name + ".png"))
    for raw, names in place.clouds.items():
        for name, part in zip(names, separate(without_black(load(raw)), len(names))):
            if name:
                Image.fromarray(part).save(os.path.join(folder, name + ".png"))
    for name, settings in place.cloud_banks.items():
        bank = np.asarray(skyline(*settings, cut_out=without_black), np.float32).copy()
        from_bottom = np.arange(len(bank))[::-1] / (len(bank) * CLOUD_FADE)
        bank[..., 3] *= np.clip(from_bottom, 0, 1)[:, None]
        Image.fromarray(bank.astype("u1")).save(os.path.join(folder, name + ".png"))
    for raw, name in place.glows.items():
        glow = trimmed(without_black(load(raw.removeprefix("-"))))
        if raw.startswith("-"):
            glow = glow[:, ::-1]
        Image.fromarray(glow).save(os.path.join(folder, name + ".png"))
    for name, (raw, corners) in place.walls.items():
        wall = without_white(straight_wall(load(raw), corners))
        Image.fromarray(wall).save(os.path.join(folder, name + ".png"))


if __name__ == "__main__":
    output = sys.argv[1]
    for place_name in sys.argv[2:] or [name for name in PLACES if name not in ("magic", "signs")]:
        prepare(PLACES[place_name], os.path.join(output, place_name))
