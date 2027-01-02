# Ramayan

A side-scrolling fighter in 3D, built in Godot 4.8.

## Play

1. Install Godot 4.8 (the standard version, not .NET) from https://godotengine.org/download/windows/
2. In Godot, choose **Import** and pick `project.godot` in this folder.
3. Press **F5** in the editor to run the game.

Move with W A S D or the arrow keys, jump with Space, attack with J, and use magic with K when the bar under the health is full. Press J repeatedly for a combo. L or Shift dodges: a quick jump the way you point, or backwards, during which nobody can hit you.

## On an Android phone

The app is built with Godot's Android export, set up in `export_presets.cfg`: **Project > Export > Android**, or
`godot --headless --path . --export-debug Android build/ramayan.apk`. Godot needs its Android export templates for this.

The left thumb moves, and the buttons on the right attack, jump, dodge and use magic. The phone's back button pauses a level, and so does going to another app.

To see the phone's screens on a computer: `godot --path . --resolution 1600x720 -- phone`.

## Change things

| To change | Edit |
| --- | --- |
| Every word of the game, and its languages | `config/languages/`, see below |
| Damage, reach and timing of a move | `config/attacks/` |
| Magic: timing and what it does to a boss | `config/magic/`; how it is earned is in `config/balance.json`, and who has which magic in `config/characters/` |
| How magic looks | Its scene in `assets/effects/` |
| Health, speed and jump height | `config/characters/` |
| Attacks that charge forward, shake the ground or fire several shots | `lunge_metres`, `"delivery": "shockwave"` and `projectile_count` in `config/attacks/` |
| What a boss does when badly hurt | `fury` in `config/characters/` |
| Who gives up or flees instead of dying, and who hides until you are near | `on_defeat` and `unseen_beyond_metres` in `config/characters/` |
| How far a long body can be hit in front and behind | `body_metres` in `config/characters/` |
| Gravity, combo timing, knockdown time, how far and how often a hero can dodge, how long texts can be read, what fruit gives and when an enemy drops it, what each difficulty does | `config/balance.json` |
| Playable heroes, the first difficulty and the ending | `config/game.json` |
| Who plays a level in story mode | `story_hero` in its file in `config/levels/` |
| Which enemies appear in a level and where, who helps its boss, and its fruit | `config/levels/` |
| Volume, and the file behind each sound and piece of music | `config/sounds.json`; `music` in `config/levels/` picks the piece |
| The sounds themselves | Put your own file in `assets/audio/`, or change `tools/sounds/make_sounds.py` |
| The spoken lines of the scenes | `assets/audio/voices/` has one file for each line in each language. A line without a file is only shown as text |
| How many enemies fight at the same time, and a title for a wave | `at_once` and `title` of a wave in `config/levels/`; the title's words are in `config/languages/` |
| How a thrown torch, mace or arrow looks | Its scene in `assets/projectiles/` |
| Which levels are played, in order | `config/campaign.json`; a level that is not in it is kept but not played |
| An effect the hero carries, such as a burning tail | `hero_wears` in `config/levels/` |
| What a character rides on, and who is carried along | `mount` in `config/models/` |
| Colour and haze of the scenery | `config/lighting.json` |
| The paintings of a place | Its folder in `assets/environments/`, made by the two scripts in `tools/scenery_paintings/` |
| Where the paintings stand | The place's file in `src/presentation/scenery/`, such as `war_camp_scenery.gd` |
| Keys, and the buttons of a gamepad | `config/controls.json`, `config/gamepad.json` |
| Place, size, colour and picture of the buttons on a phone's screen, and how long it vibrates | `config/touch_controls.json` |
| Size of the menus' buttons and text, and of the text in cutscenes, on a computer and on a phone | `config/screen_sizes.json` |
| How finely the game is drawn on a computer and on a phone; a lower `sharpness` makes a slow phone faster | `config/graphics.json` |
| The 3D model | Put `rama.glb` in `assets/models/`, or change `file` in `config/models/rama.json` |

With the game window in front, F5 reloads the config files without a restart. A mistake in a file is shown on screen with the file and field to fix. A new model file needs a restart.

`docs/model-requirements.md` lists what a model file must contain.

## Languages

Each file in `config/languages/` is one language. The name of the file is the code of the language, such as `hi` for Hindi and `ta` for Tamil. To add one:

1. Copy `en.json` to a file with the new code, such as `bn.json` for Bengali.
2. Write the language's own name after `name` and its English name after `english_name`, and translate the texts. Leave words in braces, such as `{name}`, as they are. A text that is left out is shown in English.
3. The game's fonts have the letters of English, Hindi and Marathi. For other letters, put a font in `assets/fonts/` and name it after `font`, as in `ta.json`.
4. Put the spoken lines of the scenes in `assets/audio/voices/` in a folder with the same code, one file for each line, named like those in `en`.

The new language is then, in the order of its `english_name`, in the list that the game shows at its first start and under **Settings**. The tests check that no word or letter is missing.

## Built so far

- **All 25 levels,** in the order of the story, from the war of the gods and demons to Ravana's last battle, each with its own boss fight. The way forward closes during a fight and opens when it is won. Fruit on the path gives back health, and a fallen enemy drops some when the hero is nearly beaten. Whoever falls goes on after the last fight they won.
- **Six heroes:** Rama and Lakshmana (swords, magic arrows), Hanuman (mace, giant form), Sita (thrown daggers, vines), Jambavan (paws, grabs and throws, falling rocks) and Jatayu (claws and kicks, feather storm).
- **Two ways to play:** in story mode each level has its own hero, and the game remembers how far you are. In free play you choose the level and the hero, who stays until you choose another, after a fall or in the pause menu.
- **Touch buttons:** under **Settings**, **Controls**, their size and places can be changed, also for left-handed play.
- **Comfort:** under **Settings**, the shaking of the screen can be turned off and the text made larger. The health bar pulses when little is left, arrows point to enemies outside the screen, and nothing that was won is lost without a question.
- **Gamepad:** works beside the keys, and its buttons are in `config/gamepad.json`.
- **Other keys:** the player can change them under **Settings**, **Controls**. Those changes go before the config files.
- **Practice:** the first level begins with each move once, for a player who has not done it before.
- **Stars:** each level gives up to three: for winning, for never falling, and for having half of the health left. The list of levels shows the best result.
- **Four languages:** English, French, Hindi and Tamil, chosen at the first start.
- **Four difficulties:** very easy, easy, normal and hard. In very easy, a beginner who only walks and strikes wins every level.
- **Menus:** language, difficulty and sound are in the start menu. Escape pauses a level.
- **Phones:** a stick and buttons are drawn on the screen of a device with touch.
- **Sound:** effects for every attack, hit and magic, and seven pieces of music. A script makes all of it, so no recording of anyone else is used.
- **Stand-ins:** enemies without a model of their own borrow another one in a different colour. In `config/models/`, `file`, `scale` and `hue_shift_degrees` say which.

Progress is kept in `progress.json` in the game's user folder (in Godot: **Project > Open User Data Folder**). Delete it to start afresh.

## Code

| Folder | Holds |
| --- | --- |
| `src/app` | Start-up and wiring |
| `src/core` | Plain game rules and data types |
| `src/config` | Reading and checking the config files |
| `src/actors` | Characters and their states |
| `src/control` | Player input and enemy AI |
| `src/levels` | Waves, bosses, winning and losing |
| `src/presentation` | Models, camera, scenery, sound, touch controls and on-screen text |
| `tests` | Automated tests |

Run the tests with `godot --headless --path . --script res://tests/run_tests.gd`. Names of test files after `--`, such as `-- level_test`, run only those.

`godot --headless --path . --script res://tests/playing/run_all.gd` starts the whole game and plays it: the menus, a gamepad, all 25 levels, the same levels as a clumsy beginner in very easy, and every page in every language. One of them alone: `godot --headless --fixed-fps 60 --path . --script res://tests/playing/play_level.gd -- 3`.
