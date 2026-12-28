# Model requirements

Every character model follows these rules, so that a finished file drops into the game with only a config edit.

## File

- One `.glb` file per character (binary glTF 2.0) with textures embedded.
- The file name is the character id, in lower case with underscores: `rama.glb`, `rakshasa_grunt.glb`.
- It goes in `assets/models/` in the game folder. `config/models/<id>.json` points to it.
- One material and one texture up to 1024 x 1024 where possible.
- Starting budget: up to 15,000 triangles for heroes and bosses, 6,000 for ordinary enemies.

## Size and direction

- 1 unit = 1 metre, Y is up, and all transforms are applied (scale 1, rotation 0).
- The origin is on the ground, between the feet. For Jatayu it is on the ground directly below the body.
- The model faces +Z in the `.glb`. In Blender that means facing -Y, with the exporter's "+Y Up" option on.
- The game turns the model left or right. Do not supply a mirrored version.

## Skeleton

Humanoid characters use one shared skeleton with these bone names, in a T-pose at rest. They are Godot's humanoid names, and Unity can map them to its Humanoid rig:

`Hips, Spine, Chest, UpperChest, Neck, Head`,
`LeftShoulder, LeftUpperArm, LeftLowerArm, LeftHand`,
`LeftUpperLeg, LeftLowerLeg, LeftFoot, LeftToes`, and the same limbs with `Right`.

- Fingers are optional.
- Hand-held weapons are attached to the `RightHand` or `LeftHand` bone and are included in the same file.
- Extra parts (Ravana's and Trishiras's heads, tails, hair, cloth) hang from extra bones below the standard ones.
- Not humanoid, so each has its own skeleton: `jatayu`, `dundubhi`, `kabandha`, `suvannamaccha`, `merfolk`, `maricha_deer`, `wild_beast`, `giant_bat`, `buffalo`, `war_elephant`.

## Animations

Names must match exactly. 30 frames per second, moving on the spot: the game moves the character. The game also sets looping and fits attack speed to the timing in `config/attacks/`.

| Animation | Heroes | Bosses | Ordinary enemies |
| --- | --- | --- | --- |
| `idle` (loops) | yes | yes | yes |
| `walk` (loops) | yes | yes | yes |
| `jump` | yes | - | - |
| `attack_1` | yes | yes | yes |
| `attack_2` | yes | yes | - |
| `attack_3` | yes | - | - |
| `special` | yes | yes | - |
| `hurt` | yes | yes | yes |
| `knocked_down` | yes | yes | yes |
| `get_up` | yes | yes | yes |
| `dead` | yes | yes | yes |

Extra animations:

- `sita`: `dodge`
- `jambavan`: `grab` and `throw`
- `jatayu`: `walk` is forward flight and `idle` is hovering
- `suvannamaccha`, `makaradhwaja`, `merfolk`, `vanara_scout`, `vanara_guard`: `yield` (kneels or bows), in place of `dead`

`knocked_down` ends lying on the ground, `get_up` starts from that pose, and `dead` ends lying still.

## Characters

Heights are starting values in metres.

| Heroes | Height |
| --- | --- |
| `rama` | 1.85 |
| `lakshmana` | 1.80 |
| `hanuman` | 1.95 |
| `sita` | 1.70 |
| `jatayu` | 1.60, wingspan 3.5 |
| `jambavan` | 2.30 |

| Bosses | Level | Height |
| --- | --- | --- |
| `viradha` | 1 | 2.8 |
| `subahu` | 2 | 2.3 |
| `dushana` | 4 | 2.3 |
| `trishiras` | 5 | 2.4, three heads |
| `khara` | 5 | 2.4 |
| `maricha` and `maricha_deer` | 6 | 2.2, and 1.5 as the deer |
| `kabandha` | 7 | 3.0, headless, face in the belly, very long arms |
| `dundubhi` | 8 | 2.6, buffalo |
| `mayavi` | 9 | 2.4 |
| `vali` | 10 | 2.1, vanara |
| `akshayakumara` | 11 | 1.9 |
| `suvannamaccha` | 12 | 1.8, mermaid |
| `dhumraksha` | 13 | 2.3 |
| `vajradamshtra` | 14 | 2.3 |
| `prahasta` | 15 | 2.4 |
| `kumbhakarna` | 16 | 5.0 |
| `atikaya` | 17 | 2.8 |
| `indrajit` | 18 | 2.1 |
| `makaradhwaja` | 19 | 2.0, vanara features |
| `ahiravana` | 19 | 2.3 |
| `mahodara` | 20 | 2.4 |
| `ravana` | 20 | 2.6, ten heads |

| Ordinary enemies | Used in levels |
| --- | --- |
| `rakshasa_grunt` | 1, 2, 3, 7 |
| `rakshasa_archer` | 1, 3, 11, 13, 15, 17 |
| `rakshasa_torch_thrower` | 2, 17 |
| `rakshasa_spearman` | 4 |
| `rakshasa_drummer` | 4 |
| `rakshasa_elite` | 3 (Khara's fourteen), 5, 18 |
| `rakshasa_soldier` | 11, 13, 14, 16, 19, 20 |
| `rakshasa_shield_bearer` | 15 |
| `rakshasa_sorcerer` | 18, 19, 20 |
| `wild_beast` | 6 |
| `giant_bat` | 7 |
| `vanara_scout` | 8 |
| `buffalo` | 8 |
| `cave_demon` | 9 |
| `vanara_guard` | 10 |
| `merfolk` | 12 |
| `war_elephant` | 14 |

Build order: `rama`, `rakshasa_grunt`, `rakshasa_archer` and `viradha` first, because they are all that level 1 needs.

## Design rule

Only public domain sources: the descriptions in the traditional Ramayana and old art. No look, costume or colour scheme may be copied from *The Legend of Hanuman* or any other modern show, film, comic or game. Any downloaded part needs a licence that allows use in a game, recorded beside the file.
