"""Scenery pieces for the new places of the 24 levels, painted into tools/scenery_paintings/raw.  python scenery24.py [name ...]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../../scenery_paintings"); os.environ["COMFYUI"] = "http://127.0.0.1:8199"; sys.dont_write_bytecode = True
import paint as p
C = p.STYLE + p.CUTOUT; B = p.STYLE.replace("no buildings, ", "") + p.CUTOUT
NIGHT = lambda t: t.replace("warm sunlight from the upper left with pale yellow highlights", "cool blue night light from the upper left with pale blue highlights") + "No moon. "
SKY = "Premium mobile game background, digital painting. Only a vast %s filling the whole picture, %s. No ground, no trees, no people, no birds, no text."
GROUND = p.GROUND + "Side-scrolling game ground filling the whole picture edge to edge, seen from slightly above: %s, running straight and horizontal from the left edge to the right edge, evenly lit everywhere. No sky, no trees."
APART = " in a row with wide empty space between them: "
P = {
# level 1, the war in heaven
"sky_heaven": (1536, 864, SKY % ("sky above the clouds in heaven", "violet blue at the top fading to rose and gold at the bottom, huge soft painted cumulus clouds in cream, pink and peach in the lower half, a few dark red storm clouds with one thin violet lightning")),
"heaven_palace": (1536, 896, B + "One single floating heavenly palace of ancient India on a thick bank of rose and peach coloured clouds: white marble pillars, three round golden domes with tall golden finials, carved golden arches, a small rainbow coloured waterfall falling from the clouds."),
"heaven_tower": (896, 1216, B + "One single tall slender white marble and gold tower of ancient India standing on a bank of rose coloured clouds, burning at the top with thick stylised orange flames and dark red smoke, cracked walls."),
"heaven_tree": (1024, 1088, C + "One single complete heavenly wish granting tree with a smooth golden trunk, crown of many separate clusters of coral pink blossoms, hanging strings of pearls and small jewels."),
"heaven_things": (1536, 640, B + "Four separate objects, each one alone with nothing under it, no floor, no plinth, no platform" + APART + "a golden oil lamp on a tall stand, a broken carved marble pillar with gold bands, a large golden pot with pink lotus flowers, a fallen golden victory banner with a crimson cloth."),
"heaven_rail": (1536, 512, B + "One long low straight carved marble balustrade with golden posts and pale rose veins running from the left edge to the right edge, seen exactly from the front."),
"path_heaven": (1536, 640, "Flat game texture seen exactly from straight above, orthographic, no perspective, no vanishing point. " + p.GROUND + "Rows of large rectangular polished marble slabs in running bond like brickwork, pale rose and cream, all lines exactly horizontal or vertical, thin gold lines between the slabs, a few fine cracks, evenly lit everywhere, filling the whole picture edge to edge."),
# level 8, the fight in the air
"sky_high": (1536, 864, SKY % ("sky high above the clouds in golden late afternoon", "deep azure blue at the top fading to warm peach and gold at the bottom, towering soft painted cumulus clouds in cream, peach and lavender in the lower half")),
"clouds_near": (1536, 640, "Premium mobile fantasy game art, hand painted digital painting. Three separate soft fluffy painted cumulus clouds in a row with wide empty space between them, cream and peach with lavender shadows, soft rounded edges. Isolated on a completely plain flat pure black background. No ground, no people, no birds, no text."),
"cloud_bank": (1536, 640, "Premium mobile fantasy game art, hand painted digital painting. One long continuous low bank of soft fluffy painted clouds running from the left edge to the right edge along the bottom half, cream and peach with lavender shadows. The upper half is completely plain flat pure black background. No ground, no people, no birds, no text."),
"land_below": (1536, 640, p.STYLE + "A wide endless wild jungle landscape of ancient India seen from very high up in the air, filling the whole picture edge to edge, dark green forest, low hills and one silver winding river, soft haze. No sky, no clouds, no fields, no roads."),
# level 20, the battlefield
"sky_battle": (1536, 864, SKY % ("dusty orange red sunset sky", "deep crimson at the top fading to glowing amber at the bottom, long torn painted clouds in dark red and orange, dust haze")),
"path_battle": (1536, 640, GROUND % "plain flat trampled dry ochre earth with a few shallow footprints, small cracks, a few pebbles and small tufts of dry grass"),
"battle_things": (1536, 640, B + "Four separate things left on an ancient Indian battlefield" + APART + "a broken wooden war chariot without horses with two spoked wheels, a round bronze shield leaning on a planted spear, a torn crimson banner on a pole, a bundle of arrows stuck in a small mound of earth."),
"battle_rocks": (1536, 640, C + "Three separate things" + APART + "a big thrown boulder half sunk in the earth with cracks around it, an uprooted broken tree lying on its side with its roots in the air, a pile of brown rocks."),
# level 21, Sanjivani mountain
"sky_himalaya": (1536, 864, SKY % ("deep blue Himalayan night sky", "dark indigo at the top fading to luminous blue at the bottom, many big soft stars, a soft green and violet curtain of light, thin moonlit clouds")),
"far_peaks": (1536, 640, NIGHT(C) + "A long unbroken row of steep distant Himalayan mountains running from the left edge to the right edge, dark slate blue rock with light blue snow on top, thin mist at the bottom."),
"herb_mountain": (1280, 1024, NIGHT(C) + "One single great steep mountain, dark slate blue rock with light blue snow ledges, many small magical healing herbs glowing bright golden green growing on all its ledges."),
"snow_trees": (1536, 1024, NIGHT(C) + "Two separate tall deodar cedar trees in a row with wide empty space between them, dark blue green needles, branches loaded with light blue snow."),
"snow_hut": (1152, 896, NIGHT(B) + "One single small stone hermitage hut of a Himalayan hermit, thick light blue snow on the wooden roof, saffron coloured door curtain, warm orange lamp light in the window."),
"snow_things": (1536, 640, NIGHT(C) + "Four separate things of a snowy mountain" + APART + "a big slate blue boulder with light blue snow on top, a cluster of clear blue ice crystals, a magical herb with golden green glowing leaves and flowers, a small frozen bush with red berries."),
"path_snow": (1536, 640, GROUND % "a plain flat field of packed light blue snow with a few soft shallow footprints, faint wind ripples and a few small dark pebbles"),
# level 12, the bear's cave
"jewel_tree": (1152, 1152, C + "One single complete magical tree of pure shining gold with a twisted golden trunk, crown of many separate clusters of golden leaves, ruby red and emerald green jewels hanging like fruit."),
"jewel_pavilion": (1152, 1024, B + "One single small ancient Indian golden pavilion with a round dome, carved golden pillars, three steps, set with rubies and emeralds."),
"jewel_things": (1536, 640, C + "Four separate things of a magical cave" + APART + "a big golden lotus flower with green leaves, a cluster of tall glowing turquoise crystals, a small round stone basin with glowing turquoise water, a golden bush with ruby berries."),
# level 9, Ayomukhi's forest
"witch_cave": (1408, 1024, C + "One single big mossy dark grey rock cliff with a large black cave mouth in the middle, hanging roots and ferns, bones in front of the entrance."),
"strangler_fig": (1152, 1152, C + "One single complete giant ancient strangler fig tree, very thick twisted dark trunk of many woven roots, hanging aerial roots, dense dark green crown, thorny vines."),
}
if __name__ == "__main__":
    SEEDS = [int(x) for x in os.environ.get("SEEDS", "1 2").split()]; p.PICTURES.update(P); jobs = []
    for n in sys.argv[1:] or P:
        for s in SEEDS:
            jobs.append((json.loads(p.ask("/prompt", {"prompt": p.workflow(n, s)}))["prompt_id"], os.path.join(p.FOLDER, f"{n}_{s}.png")))
    for j, f in jobs: p.finish(j, f); print(os.path.basename(f), flush=True)
