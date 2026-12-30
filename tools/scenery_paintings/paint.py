"""Paints the raw pictures for the level scenery with the ComfyUI that runs on this computer.

python paint.py                every picture that is not in the raw folder yet
python paint.py name [...]     the named ones, painted again
The address of ComfyUI can be changed with the COMFYUI environment variable.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

SERVER = os.environ.get("COMFYUI", "http://127.0.0.1:8188")
FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
SEEDS = (1, 2)
STYLE = (
    "Premium mobile fantasy game environment art, hand painted digital painting, rich smooth "
    "gradients, saturated colours, high contrast, warm sunlight from the upper left with pale yellow "
    "highlights, deep cool blue-green shadows, crisp painted brush strokes, thin dark outlines, "
    "very detailed professional game art. No people, no animals, no buildings, no text. "
)
CUTOUT = (
    "Isolated on a completely plain flat pure white background, no ground, no cast shadow. "
    "Straight side view. "
)
HUT = STYLE.replace("no buildings, ", "") + CUTOUT
# For walls and distant cities, which are seen straight on. It must come first to have an effect.
FRONT = ("Architectural front elevation, orthographic, flat like a stage backdrop, the same height "
         "from the left edge to the right edge, no perspective, no vanishing point. ")
# Sunlight in the style brings shadows of things outside the picture, which would repeat along a path.
GROUND = STYLE.replace(
    "high contrast, warm sunlight from the upper left with pale yellow highlights, deep cool "
    "blue-green shadows", "flat even overcast light without any shadows")
# The back wall of a hall, repeated along a level.
HALL = FRONT + GROUND.replace("no buildings, ", "") + (
    "The whole picture is filled edge to edge. No sunbeams, no floor, no furniture, no throne, no "
    "white margin. ")

MAGIC = (
    "Premium mobile fantasy game magic effect art, hand painted digital painting, bold stylised "
    "shapes with clear painted edges, saturated luminous colours, bright glowing core, crisp brush "
    "strokes, very detailed. Isolated on a completely plain flat pure black background filling the "
    "rest of the picture. No people, no animals, no ground, no text, no frame. "
)
PICTURES = {
    "sky": (1536, 864, "Premium mobile game background, digital painting. Only a vast luminous sky "
            "filling the whole picture, deep azure blue at the top fading to pale cyan at the bottom, "
            "with large soft fluffy painted cumulus clouds in cream white with pale lavender shadows, "
            "mostly in the lower half. Warm sunlight. No ground, no trees, no people, no text."),
    "far_forest": (1536, 640, STYLE + CUTOUT + "A long unbroken distant tree line of a dense ancient "
                   "Indian forest running from the left edge to the right edge, layered rounded tree "
                   "crowns, hazy blue-green atmospheric colours, soft light mist at the bottom."),
    "tree_banyan": (1152, 1152, STYLE + CUTOUT + "One single complete ancient banyan tree, thick "
                    "twisted trunk with deep carved bark, hanging aerial roots and vines, big spreading "
                    "roots, wide crown of many separate painted leaf clusters, some moss."),
    "tree_sal": (1024, 1216, STYLE + CUTOUT + "One single complete tall leafy forest tree, slightly "
                 "curved strong trunk with carved bark and mossy roots, layered crown of many separate "
                 "painted leaf clusters with gaps between them."),
    "tree_young": (1024, 1152, STYLE + CUTOUT + "One single complete flowering flame-of-the-forest "
                   "tree, forked dark trunk, crown of green leaf clusters with bright orange blossoms."),
    "rocks": (1536, 640, STYLE + CUTOUT + "Three separate large boulders in a row with wide empty "
              "space between them, angular carved cracked grey-blue stone with sharp lit edges, thick "
              "bright green moss on top, small ferns and grass at the base."),
    "plants": (1536, 640, STYLE + CUTOUT + "Four separate forest plants in a row with wide empty space "
               "between them: a lush fern, a round leafy bush, a clump of tall grass with yellow "
               "flowers, a broad-leaved plant with pink flowers."),
    "grass_edge": (1536, 512, STYLE + CUTOUT + "One long low continuous border of lush green grass "
                   "tufts running from the left edge to the right edge, pointed painted blades of "
                   "different heights, a few tiny white and yellow flowers."),
    "path": (1536, 640, STYLE + "Side-scrolling game ground filling the whole picture edge to edge, "
             "seen from slightly above: a wide worn sandy earth path running straight and horizontal "
             "from the left edge to the right edge, warm ochre with painted cracks, pebbles and "
             "patches of light, with a narrow band of green grass along the top edge and along the "
             "bottom edge. No sky, no trees."),
    "meadow": (1536, 640, STYLE + "Only a sunny grassy forest floor filling the whole picture edge to "
               "edge, seen from slightly above, layered painted grass tufts, dappled light and shadow, "
               "a few small flowers and fallen leaves. No sky, no trees, no path."),

    # Level 2, a forest hermitage at night.
    "sky_night": (1536, 864, "Premium mobile game background, digital painting. Only a vast night sky "
                  "filling the whole picture, deep indigo blue at the top fading to luminous teal at "
                  "the bottom, many small soft stars, large soft moonlit painted clouds in blue and "
                  "pale lavender, mostly in the lower half. No moon, no ground, no trees, no people, "
                  "no text."),
    "hut_hermit": (1152, 896, HUT + "One single small round hermit's hut of an ancient Indian forest "
                   "sage, thick layered straw thatch roof, clay walls with simple white painted "
                   "patterns, wooden door frame, warm orange lamp light glowing from the open door."),
    "hut_shelter": (1152, 896, HUT + "One single open prayer shelter of an ancient Indian forest "
                    "hermitage, thatched leaf roof on carved wooden posts, low clay platform, hanging "
                    "marigold garlands and a small glowing brass oil lamp."),
    "fire_altar": (1024, 1024, HUT + "One single low square stepped brick fire altar with a lively "
                   "deep orange and red fire burning in it, brass ritual pots and flowers on its "
                   "steps."),
    "hermitage_things": (1536, 640, HUT + "Four separate things in a row with wide empty space "
                         "between them: a group of round clay water pots, a neat stack of firewood, a "
                         "short piece of low bamboo fence with a vine, a small clay pedestal with a "
                         "holy basil plant."),

    # Level 3, Panchavati beside the river Godavari.
    "river": (1536, 640, STYLE + "Isolated on a completely plain flat pure white sky. A wide calm "
              "turquoise river running straight and horizontal from the left edge to the right edge "
              "with painted sun sparkles and soft reflections, a narrow near bank of grass and reeds "
              "along the bottom, and on the far side a long low line of hazy blue-green wooded hills. "
              "Above the hills only plain white."),
    "tree_pink": (1024, 1152, STYLE + CUTOUT + "One single complete Indian orchid tree in full bloom, "
                  "graceful forked trunk, crown of many separate clusters of bright pink and magenta "
                  "blossoms among fresh green leaves."),
    "tree_golden": (1024, 1152, STYLE + CUTOUT + "One single complete golden shower tree in full "
                    "bloom, slender curved trunk, crown of green leaf clusters with long hanging "
                    "bunches of golden yellow blossoms."),
    "hut_rama": (1152, 896, HUT + "One single beautiful leaf hut of an ancient Indian prince living in "
                 "the forest, broad layered palm leaf roof, neat bamboo and clay walls, small wooden "
                 "porch with steps, marigold garlands over the door, climbing flowers."),
    "river_plants": (1536, 640, STYLE + CUTOUT + "Four separate plants in a row with wide empty space "
                     "between them: a clump of tall river reeds, a small banana plant with broad "
                     "leaves, a bush covered in white jasmine flowers, a clump of pink lotus flowers "
                     "with round leaves."),

    # Level 4, the trampled road to Janasthana.
    "sky_dust": (1536, 864, "Premium mobile game background, digital painting. Only a vast late "
                 "afternoon sky filling the whole picture, soft blue at the top fading to warm golden "
                 "amber at the bottom, large soft painted dusty clouds in peach, gold and mauve, "
                 "mostly in the lower half. No sun, no ground, no trees, no people, no text."),
    "broken_trees": (1536, 1024, STYLE + CUTOUT + "Two separate damaged forest trees with wide empty "
                     "space between them: on the left a tall thick tree trunk snapped and splintered "
                     "halfway up with a few leafy branches left, on the right a bare twisted leaning "
                     "tree with broken branches."),
    "war_banners": (1536, 1024, HUT + "Three separate tall war banners in a row with wide empty space "
                    "between them, each a ragged crimson cloth hanging from a rough wooden pole, black "
                    "border, a simple black pair of curved horns painted on it, tied with rope and "
                    "bones."),
    "road_things": (1536, 640, HUT + "Four separate things in a row with wide empty space between "
                    "them: a broken wooden chariot wheel, a fallen mossy log, a splintered tree stump, "
                    "a round battered bronze shield with two spears stuck in the earth."),
    "path_trampled": (1536, 640, STYLE + "Side-scrolling game ground filling the whole picture edge to "
                      "edge, seen from slightly above: a wide trampled earth road running straight and "
                      "horizontal from the left edge to the right edge, reddish brown with deep wheel "
                      "ruts, footprints, cracks and stones, with a narrow band of torn dry grass along "
                      "the top edge and along the bottom edge. No sky, no trees."),
    "meadow_dry": (1536, 640, STYLE + "Only a dry trampled forest floor filling the whole picture edge "
                   "to edge, seen from slightly above, layered painted tufts of golden and olive "
                   "grass, bare reddish earth patches, scattered twigs. No sky, no trees, no path."),
    "grass_dry": (1536, 512, STYLE + CUTOUT + "One long low continuous border of dry golden and olive "
                  "green grass tufts running from the left edge to the right edge, pointed painted "
                  "blades of different heights."),

    # Level 5, the war camp of Khara at Janasthana.
    "sky_red": (1536, 864, "Premium mobile game background, digital painting. Only a vast stormy sunset "
                "sky filling the whole picture, dark violet at the top fading to glowing crimson and "
                "orange at the bottom, large heavy painted clouds lit red from below, mostly in the "
                "lower half. No sun, no ground, no trees, no people, no text."),
    "tents": (1536, 896, HUT + "Two separate large war tents of demon warriors with wide empty space "
              "between them, patched dark crimson and black hide over curved wooden poles and tusks, "
              "bronze studs, rope and pegs, warm light inside the open flaps."),
    "palisade": (1536, 640, HUT + "One long continuous wall of thick sharpened wooden logs tied with "
                 "rope running from the left edge to the right edge, bronze spikes, a few round "
                 "crimson shields hanging on it."),
    "watchtower": (1024, 1216, HUT + "One single tall rough wooden watchtower on four log legs, ladder, "
                   "small platform with sharpened rails, dark hide roof, crimson pennant."),
    "bonfire": (1024, 1024, HUT + "One single big bonfire, a pile of thick crossed logs in a ring of "
                "stones with tall lively deep orange and red flames."),
    "camp_things": (1536, 640, HUT + "Four separate things in a row with wide empty space between "
                    "them: a wooden rack with spears and curved swords, a big war drum with a hide "
                    "skin and bronze rim, a pile of crates and sacks, a wooden totem pole carved as a "
                    "horned demon face."),
    "path_camp": (1536, 640, STYLE + "Side-scrolling game ground filling the whole picture edge to "
                  "edge, seen from slightly above: wide bare packed earth of a war camp running "
                  "straight and horizontal from the left edge to the right edge, dark reddish brown "
                  "with grey ash, cracks, small glowing embers and stones, with a narrow band of torn "
                  "dry grass along the top edge and along the bottom edge. No sky, no trees."),
    # Level 7, the forest of Kabandha.
    "sky_mist": (1536, 864,
        "Premium mobile game background, digital painting. Only a vast sky filling the "
        "whole picture, dull grey green at the top fading to pale sickly yellow mist at "
        "the bottom, large heavy soft painted clouds, mostly in the lower half. No sun, "
        "no moon, no ground, no trees, no people, no text."),
    "far_dead_forest": (1536, 640, STYLE + CUTOUT +
        "A long unbroken distant line of bare leafless twisted trees running from the "
        "left edge to the right edge, tangled dark branches, hazy grey green colours, "
        "thick pale mist at the bottom."),
    "tree_dead": (1024, 1216, STYLE + CUTOUT +
        "One single complete giant dead tree, thick hollow gnarled trunk with deep "
        "twisted bark, bare clawed branches, hanging grey moss, big crooked roots."),
    "bones": (1536, 640, STYLE + CUTOUT +
        "Four separate things in a row with wide empty space between them: a huge "
        "weathered rib cage half sunk in earth, a giant horned beast skull with moss, a "
        "heap of large old bones, two huge curved tusks standing upright."),
    "dead_plants": (1536, 640, STYLE + CUTOUT +
        "Four separate forest plants in a row with wide empty space between them: a "
        "thorny bare bramble bush, a cluster of tall pale glowing mushrooms, a mossy "
        "hollow log, a dark purple fern."),
    "path_dead": (1536, 640, STYLE +
        "Side-scrolling game ground filling the whole picture edge to edge, seen from "
        "slightly above: a wide damp dark earth path with roots, cracks, puddles and "
        "small bones, grey brown running straight and horizontal from the left edge to "
        "the right edge, with a narrow band of pale withered grass along the top edge "
        "and along the bottom edge. No sky, no trees."),

    # Level 8, Lake Pampa below the hill Rishyamukha.
    "lake": (1536, 768, STYLE +
        "Isolated on a completely plain flat pure white sky. A wide calm sapphire blue "
        "lake covered in pink lotus flowers and round leaves, running straight and "
        "horizontal from the left edge to the right edge, a narrow near bank of reeds "
        "along the bottom, on the far side a rocky green hill with waterfalls and hazy "
        "blue mountains. Above it only plain white."),
    "hill_rocks": (1536, 896, STYLE + CUTOUT +
        "Two separate tall rock formations with wide empty space between them: on the "
        "left a high stack of balanced round granite boulders with ferns, on the right "
        "a mossy cliff block with a small waterfall and flowers."),
    "giant_bones": (1536, 896, STYLE + CUTOUT +
        "One single enormous heap of the old bleached bones of a giant buffalo demon, "
        "huge horned buffalo skull on top, ribs and leg bones, vines and flowers "
        "growing over it."),

    # Level 9, the cave of Mayavi.
    "cave_wall": (1536, 864, STYLE +
        "The whole picture is filled edge to edge with the back wall of a vast deep "
        "natural cavern, layered blue violet rock with ledges, dark tunnels, stone "
        "columns and faint turquoise glowing crystals. Flat straight front view, no "
        "perspective, no floor visible, evenly lit from left to right."),
    "stalagmites": (1536, 768, STYLE + CUTOUT +
        "Three separate groups of tall pointed stalagmites in a row with wide empty "
        "space between them: wet blue grey stone with sharp lit edges, glowing "
        "turquoise crystals at the base."),
    "crystals": (1536, 640, STYLE + CUTOUT +
        "Four separate things in a row with wide empty space between them: a cluster of "
        "big glowing turquoise crystals, a cluster of glowing violet crystals, a round "
        "boulder, a pile of old bones and a rusty shield."),
    "stalactites": (1536, 512, STYLE + CUTOUT +
        "One long continuous row of pointed blue grey rock stalactites hanging down "
        "from the top edge, running from the left edge to the right edge, different "
        "lengths."),
    "path_cave": (1536, 640, STYLE +
        "Side-scrolling game ground filling the whole picture edge to edge, seen from "
        "slightly above: a wide flat cave floor of worn blue grey stone slabs with "
        "cracks, gravel and small glowing pools running straight and horizontal from "
        "the left edge to the right edge, with a narrow band of broken dark rock along "
        "the top edge and along the bottom edge. No sky, no trees."),

    # Level 10, Kishkindha, the city of the vanaras.
    "cliff_city": (1536, 896, FRONT + HUT.replace(CUTOUT, "") +
        "Isolated on a completely plain flat pure white sky. A long row of warm golden "
        "sandstone cliffs running from the left edge to the right edge, with a grand "
        "ancient Indian city of the monkey kingdom carved into them: arched doorways, "
        "balconies, pillars, stairs, hanging gardens, rope bridges and small "
        "waterfalls. Above it only plain white."),
    "rock_house": (1152, 1024, HUT +
        "One single grand house carved out of a sandstone rock, arched doorway with "
        "carved monkey guardians, small dome, balcony with climbing vines, warm light "
        "inside."),
    "rock_gate": (1152, 1152, HUT +
        "One single freestanding ancient carved sandstone gateway arch with two thick "
        "pillars, carved leaves and monkeys, a mace symbol on top, flower garlands."),
    "city_things": (1536, 640, HUT +
        "Four separate things in a row with wide empty space between them: a big basket "
        "full of mangoes and bananas, a tall stone oil lamp pillar with a flame, a "
        "green and gold cloth banner on a pole, a carved stone statue of a sitting "
        "monkey guard."),
    "path_stone": (1536, 640, GROUND +
        "Side-scrolling game ground filling the whole picture edge to edge, seen from "
        "slightly above: a wide street of old worn warm sandstone paving slabs with "
        "cracks and moss running straight and horizontal from the left edge to the "
        "right edge, with a narrow band of short green grass and stone kerbs along the "
        "top edge and along the bottom edge. No sky, no trees."),

    # Level 11, the Ashoka grove of Lanka.
    "tree_ashoka": (1024, 1152, STYLE + CUTOUT +
        "One single complete ashoka tree in full bloom, slender dark trunk, dense crown "
        "of long glossy green leaves with many round clusters of bright red and orange "
        "blossoms."),
    "garden_wall": (1536, 640, FRONT + HUT +
        "One long continuous low palace garden wall of white and gold stone running "
        "from the left edge to the right edge, carved lotus panels, golden pointed "
        "tips, climbing flowers. "),
    "pavilion": (1152, 1024, HUT +
        "One single elegant open garden pavilion of white marble with golden domes, "
        "slender carved pillars, red silk curtains and hanging lamps."),
    "garden_things": (1536, 640, HUT +
        "Four separate things in a row with wide empty space between them: a round "
        "marble fountain with water, a trimmed flowering bush in a golden pot, a golden "
        "peacock statue, a marble bench with flowers."),
    "path_garden": (1536, 640, GROUND +
        "Side-scrolling game ground filling the whole picture edge to edge, seen from "
        "slightly above: a wide garden path of pale cream marble tiles with small "
        "golden inlays and fallen red petals running straight and horizontal from the "
        "left edge to the right edge, with a narrow band of trimmed green lawn along "
        "the top edge and along the bottom edge. No sky, no trees."),

    # Level 12, the Setu, a bridge of stones over the sea.
    "sea": (1536, 768, STYLE +
        "Isolated on a completely plain flat pure white sky. A vast deep blue open "
        "ocean with big rolling painted waves and white foam, running straight and "
        "horizontal from the left edge to the right edge, tiny hazy golden towers of an "
        "island city on the far horizon. Above it only plain white."),
    "sea_rocks": (1536, 768, STYLE + CUTOUT +
        "Three separate groups of big floating rocks in a row with wide empty space "
        "between them: wet grey blue boulders stacked together, white sea foam and "
        "splashing water at the base, green seaweed."),
    "foam_edge": (1536, 512, STYLE + CUTOUT +
        "One long low continuous border of splashing turquoise sea waves with white "
        "foam and drops running from the left edge to the right edge."),
    "path_bridge": (1536, 640, GROUND +
        "Side-scrolling game ground filling the whole picture edge to edge, seen from "
        "slightly above: a wide ancient causeway of big fitted grey stones and boulders "
        "with wet cracks, shells and glowing orange painted ancient symbols on a few "
        "stones running straight and horizontal from the left edge to the right edge, "
        "with a narrow band of wet dark rocks and white sea foam along the top edge and "
        "along the bottom edge. No sky, no trees."),

    # Level 13, the beach of Lanka.
    "golden_city": (1536, 896, FRONT + HUT.replace(CUTOUT, "") +
        "Isolated on a completely plain flat pure white sky. A long low green mountain "
        "running from the left edge to the right edge with a magnificent ancient golden "
        "city on it: many golden towers, domes, spires and high walls in the hazy "
        "distance. Above it only plain white."),
    "palm_tree": (1024, 1216, STYLE + CUTOUT +
        "One single complete tall curved coconut palm tree with big painted green "
        "leaves and coconuts."),
    "beach_things": (1536, 640, HUT +
        "Four separate things in a row with wide empty space between them: an old "
        "wooden boat, a pile of big seashells and starfish, a row of sharpened wooden "
        "stakes, a bronze signal gong on a wooden frame."),
    "path_sand": (1536, 640, GROUND +
        "Side-scrolling game ground filling the whole picture edge to edge, seen from "
        "slightly above: wide golden beach sand with ripples, footprints, shells and "
        "small stones running straight and horizontal from the left edge to the right "
        "edge, with a narrow band of dune grass along the top edge and along the bottom "
        "edge. No sky, no trees."),

    # Level 14, the outer walls of Lanka.
    "city_wall": (1536, 768, FRONT + HUT +
        "One long continuous high fortress wall of golden brown stone blocks running "
        "from the left edge to the right edge, battlements, golden lion reliefs, "
        "crimson banners. "),
    "wall_tower": (1024, 1216, HUT +
        "One single massive round fortress tower of golden brown stone, golden dome, "
        "narrow windows with warm light, crimson pennant."),
    "siege_things": (1536, 896, HUT +
        "Four separate things in a row with wide empty space between them: a tall "
        "wooden siege ladder leaning, a wooden catapult, a pile of round stones, a "
        "broken bronze gate shield with arrows in it."),

    # Levels 15 and 16, the gate and the streets of Lanka.
    "great_gate": (1152, 1216, FRONT + HUT +
        "One single enormous ancient South Indian temple gateway tower, a gopuram: a tall "
        "stepped golden pyramid of many carved tiers with a rounded barrel top and small "
        "golden finials, closed bronze doors with carved demon faces in the middle at the "
        "bottom, crimson banners. No curved pagoda roofs, not Chinese, not Japanese."),
    "lanka_houses": (1536, 1024, HUT +
        "Two separate tall rich houses of ancient golden Lanka with wide empty space "
        "between them: golden domes, carved balconies, dark red walls, glowing orange "
        "windows."),
    "lanka_tower": (1024, 1216, HUT +
        "One single tall slender golden palace tower with many carved tiers, small "
        "balconies and a pointed golden spire."),
    "street_things": (1536, 640, HUT +
        "Four separate things in a row with wide empty space between them: a golden "
        "street lamp with a flame, a market stall with a crimson cloth roof, big "
        "painted clay jars, a broken fallen golden pillar."),
    "path_lanka": (1536, 640, GROUND +
        "Side-scrolling game ground filling the whole picture edge to edge, seen from "
        "slightly above: a wide royal street of dark red and golden paving stones with "
        "fine cracks running straight and horizontal from the left edge to the right "
        "edge, with a narrow band of golden kerb stones along the top edge and along "
        "the bottom edge. No sky, no trees."),

    # Level 17, Lanka burning.
    "sky_smoke": (1536, 864,
        "Premium mobile game background, digital painting. Only a vast sky filling the "
        "whole picture, black violet at the top fading to blazing orange at the bottom, "
        "huge rolling painted clouds of dark smoke lit by fire from below, flying "
        "embers. No sun, no moon, no ground, no trees, no people, no text."),
    "burning_houses": (1536, 1024, HUT +
        "Two separate tall ancient golden houses on fire with wide empty space between "
        "them: dark red walls, broken golden domes, big deep orange and red flames from "
        "the windows and roofs."),
    "rubble": (1536, 640, HUT +
        "Four separate things in a row with wide empty space between them: a heap of "
        "broken golden stones, a burning wooden beam pile with orange flames, a cracked "
        "golden statue head of a lion, a fallen burnt cart."),

    # Level 18, the grove of Nikumbhila.
    "shrine": (1152, 1152, HUT +
        "One single ancient dark stone shrine under roots, carved with horned "
        "guardians, green glowing lamps on its steps, crimson cloth and garlands."),
    "ritual_fire": (1024, 1024, HUT +
        "One single large black stone ritual fire pit with a tall green and orange "
        "magical fire, brass vessels and red flowers around it."),
    "grove_things": (1536, 640, HUT +
        "Four separate things in a row with wide empty space between them: a tall "
        "trident with a red cloth, a ring of small burning clay lamps, a stone pillar "
        "with carved snakes, a stack of black pots."),

    # Level 19, Patala.
    "patala_wall": (1536, 864, HALL +
        "A flat ornamental wall panel pattern: dark emerald and violet carved stone "
        "blocks, evenly spaced pillars wrapped by golden snakes, cobra reliefs with "
        "glowing green gems between them, the same from left to right."),
    "patala_pillar": (1024, 1216, HUT +
        "One single tall thick underground pillar of dark violet stone wrapped by a "
        "carved golden snake, glowing green gems."),
    "ritual_lamp": (1024, 1024, HUT +
        "One single tall ornate brass ritual oil lamp with five bright deep orange "
        "flames, carved snake stem."),
    "patala_things": (1536, 640, HUT +
        "Four separate things in a row with wide empty space between them: a carved "
        "stone snake statue, a cluster of green glowing crystals, a golden treasure "
        "chest full of jewels, a black iron brazier with green fire."),
    "path_patala": (1536, 640, GROUND +
        "Side-scrolling game ground filling the whole picture edge to edge, seen from "
        "slightly above: a wide polished floor of dark violet and emerald stone tiles "
        "with golden snake patterns running straight and horizontal from the left edge "
        "to the right edge, with a narrow band of broken dark crystals along the top "
        "edge and along the bottom edge. No sky, no trees."),

    # Level 20, the throne room of Ravana.
    "palace_wall": (1536, 864, HALL +
        "A flat ornamental wall panel pattern: evenly spaced round golden pillars with "
        "lotus capitals, equal panels of deep crimson cloth between them, a golden "
        "lotus in a golden pointed frame on each, the same from left to right."),
    "throne": (1152, 1152, HUT +
        "One single enormous empty golden throne with a high back of ten carved crowned "
        "demon faces in a wide fan, crimson cushions, jewels, three steps."),
    "palace_pillar": (1024, 1216, HUT +
        "One single tall thick carved golden pillar with jewelled bands, lion base and "
        "lotus top."),
    "palace_things": (1536, 640, HUT +
        "Four separate things in a row with wide empty space between them: a golden "
        "standing lamp with flames, a golden lion statue, a big golden vase with "
        "peacock feathers, a crimson royal parasol on a stand."),
    "path_palace": (1536, 640, GROUND +
        "Side-scrolling game ground filling the whole picture edge to edge, seen from "
        "slightly above: a wide mirror polished palace floor of red and black marble "
        "with golden patterns and a crimson carpet strip running straight and "
        "horizontal from the left edge to the right edge, with a narrow band of golden "
        "border tiles along the top edge and along the bottom edge. No sky, no trees."),

    # Magic.
    "arrow_fire": (1536, 512, MAGIC + "One single long ornate golden arrow flying to the right, "
                   "perfectly horizontal, sharp golden arrowhead at the right, wrapped in swirling "
                   "orange and red flames that stream back to the left in a long tail."),
    "arrow_water": (1536, 512, MAGIC + "One single long ornate silver arrow flying to the right, "
                    "perfectly horizontal, sharp silver arrowhead at the right, wrapped in swirling "
                    "bright turquoise and blue water that streams back to the left in a long tail with "
                    "drops and white foam."),
    "arrow_wind": (1536, 512, MAGIC + "One single long ornate pale jade arrow flying to the right, "
                   "perfectly horizontal, sharp arrowhead at the right, wrapped in spiralling ribbons "
                   "of pale green and white wind that stream back to the left in a long tail with a "
                   "few flying leaves."),
    "arrow_light": (1536, 512, MAGIC + "One single long ornate golden arrow flying to the right, "
                    "perfectly horizontal, sharp golden arrowhead at the right, blazing with golden "
                    "white light and small violet lightning sparks that stream back to the left in a "
                    "long tail."),
    "burst_fire": (1024, 1152, MAGIC + "One single tall roaring pillar of fire rising from the bottom "
                   "of the picture, big curling orange, red and yellow flame tongues, bright yellow "
                   "core, flying embers, wide at the bottom."),
    "burst_water": (1536, 1024, MAGIC + "One single huge towering ocean wave seen from the side, "
                    "rolling to the right and curling over at its top right, bright turquoise and deep "
                    "blue painted water with white foam and flying drops, flat along the bottom edge."),
    "burst_wind": (1024, 1152, MAGIC + "One single tall whirlwind standing upright, narrow at the "
                   "bottom and wide at the top, spiralling ribbons of pale green, white and turquoise "
                   "wind with flying green leaves."),
    "burst_light": (1024, 1152, MAGIC + "One single tall thick bolt of golden white and violet "
                    "lightning striking straight down from the top edge, ending near the bottom in a "
                    "wide round star-shaped flash of golden light with sparks."),
    "burst_smash": (1536, 1024, MAGIC + "One single huge explosion of a ground impact seen from the "
                    "side: big broken slabs and chunks of warm brown stone thrown up in a wide fan, thick "
                    "swirling golden dust clouds, bright golden light at the middle of the bottom edge, "
                    "flat along the bottom edge."),
    "burst_vines": (1024, 1152, MAGIC + "One single tall cluster of thick twisting luminous green "
                    "vines bursting up out of broken brown earth, curling tips, large fresh leaves and "
                    "pink lotus flowers, soft golden light glowing between the stems at the bottom."),
    "rift": (1536, 512, MAGIC + "One single long jagged crack torn open in brown earth, seen from "
             "slightly above, running from left to right, broken raised edges of soil and stone, bright "
             "golden light and small green sprouts glowing out of the opening."),
    "falling_rock": (1024, 1152, MAGIC + "One single massive rough brown mountain boulder with sharp "
                     "lit edges in the lower half of the picture, falling straight down, streaks of "
                     "amber light and dust trailing straight up behind it."),
    "burst_roar": (1152, 1152, MAGIC + "Three concentric round shock wave rings of amber and golden "
                   "light, uneven painted edges, small bright sparks and dust between them, completely "
                   "empty and black in the middle."),
    "burst_feathers": (1024, 1152, MAGIC + "One single tall whirlwind standing upright, narrow at the "
                       "bottom and wide at the top, spiralling ribbons of white and golden wind full of "
                       "many large flying brown and golden eagle feathers."),
    "go_sign": (1536, 768, STYLE + CUTOUT + "One single long ornate golden arrow from an ancient Indian "
                "epic, perfectly horizontal, large sharp leaf shaped golden arrowhead at the right "
                "pointing right, peacock feather fletching at the left. A wide smooth empty saffron "
                "orange silk pennant with a gold embroidered border and lotus corners hangs flat from "
                "the arrow shaft, its cloth completely blank and plain in the middle, small golden "
                "bells along its lower edge."),
}


def workflow(name, seed):
    width, height, text = PICTURES[name]
    return {
        "unet": node("UNETLoader", unet_name="z_image_turbo_int8_convrot.safetensors",
                     weight_dtype="default"),
        "clip": node("CLIPLoader", clip_name="qwen_3_4b_fp4_mixed.safetensors", type="lumina2",
                     device="default"),
        "vae": node("VAELoader", vae_name="ae.safetensors"),
        "model": node("ModelSamplingAuraFlow", model=["unet", 0], shift=3.0),
        "text": node("CLIPTextEncode", text=text, clip=["clip", 0]),
        "zero": node("ConditioningZeroOut", conditioning=["text", 0]),
        "size": node("EmptySD3LatentImage", width=width, height=height, batch_size=1),
        "paint": node("KSampler", model=["model", 0], positive=["text", 0], negative=["zero", 0],
                      latent_image=["size", 0], seed=seed, steps=9, cfg=1.0,
                      sampler_name="res_multistep", scheduler="simple", denoise=1.0),
        "decode": node("VAEDecode", samples=["paint", 0], vae=["vae", 0]),
        "save": node("SaveImage", images=["decode", 0], filename_prefix="scenery_" + name),
    }


def node(kind, **inputs):
    return {"class_type": kind, "inputs": inputs}


def ask(path, data=None):
    body = None if data is None else json.dumps(data).encode()
    request = urllib.request.Request(
        SERVER + path, body, {"Content-Type": "application/json"} if body else {})
    with urllib.request.urlopen(request, timeout=60) as answer:
        return answer.read()


def finish(job, target):
    while True:
        history = json.loads(ask("/history/" + job)).get(job)
        if history:
            break
        time.sleep(1)
    images = history["outputs"].get("save", {}).get("images")
    if not images:
        sys.exit("%s failed: %s" % (target, history["status"]))
    with open(target, "wb") as file:
        file.write(ask("/view?" + urllib.parse.urlencode(images[0])))
    print("painted", target, flush=True)


if __name__ == "__main__":
    os.makedirs(FOLDER, exist_ok=True)
    jobs = []
    for name in sys.argv[1:] or PICTURES:
        for seed in SEEDS:
            target = os.path.join(FOLDER, "%s_%d.png" % (name, seed))
            if os.path.exists(target) and not sys.argv[1:]:
                continue
            job = json.loads(ask("/prompt", {"prompt": workflow(name, seed)}))["prompt_id"]
            jobs.append((job, target))
    for job, target in jobs:
        finish(job, target)
