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
