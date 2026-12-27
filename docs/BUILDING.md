# Building and developing

Commands are for macOS or Linux and run from the project folder.

## What you need

| For | You need |
| --- | --- |
| Running, testing, exporting | Godot 4.8 stable, standard edition (not .NET), and its export templates |
| Making models, card pictures and icons again | Blender 5.3, plus Python 3.12 with `numpy` and `pillow` |
| Making music and sounds again | Python 3.12 with `numpy scipy numba soundfile pyloudnorm matplotlib` |

The last two are only for changing the art or the sound. Everything they produce is already in `assets/`.

The scripts in `tools/` look for Godot in `.tools/godot/`, which is not part of the repository. If yours is somewhere
else, say so once per terminal:

```
export GODOT=/path/to/godot
export BLENDER=/path/to/blender
```

## Run

Open `project.godot` in Godot and press *Play*, or:

```
$GODOT --path . --import      # once after cloning, and after adding files
$GODOT --path .
```

## Export

```
tools/build.sh                # Windows, macOS and Linux
tools/build.sh windows        # one of them
```

The results are in `builds/<system>/`, together with the licences and the README. All three can be made on any system.

## Release

Installed games look at the newest release on GitHub, so publishing one offers it to every player.

```
tools/set_version.sh 1.2.0    # then commit
tools/build.sh
tools/package.sh              # signs and notarises the Mac app, writes builds/release/
gh release create v1.2.0 builds/release/LastKnownGood-* --title 1.2.0 --notes "What is new"
```

- The tag has to be `v` and the version. Drafts and pre-releases are not offered.
- The names of the three files are fixed. GitHub works out the checksums that the game compares.
- The Mac app has to be signed by the team named in `src/update/update_installer.gd`, or installed games refuse it.
- A test without questions: start an older exported build with `-- --update-now`.
- The Windows program is not signed, so SmartScreen warns at the first start.

## Test

```
tools/test_all.sh             # everything, several groups at once, without a window
tools/test.sh                 # everything, one group after another
tools/test.sh test_combat     # only files or tests whose name contains this
tools/validate.sh             # all game data: unknown ids, missing fields, impossible numbers
tools/balance.sh 60 0         # bots play 60 runs per machine on level 0, then a table of win rates
tools/play_through.sh "1 2 3" char=spool hp=900 reload=0.1
                              # clicks through whole runs, saving and reloading on the way
```

Pictures of the running game, saved with the given prefix:

```
RES=1280x800 tools/shot.sh fight out/a region=cooling char=spool foes=fan_wraith,pump_monk
tools/shot.sh screen out/shop name=shop char=redline region=motherboard
tools/shot_run.sh out/map name=map
```

Tests and pictures use a scratch profile, never your own saves.

## Where things are

| Folder | Contents |
| --- | --- |
| `data/` | All content as JSON: cards, enemies, encounters, hardware, disks, events, texts |
| `src/core/` | Loading content, saving, settings, profile, sound, controls. The autoloads live here. |
| `src/defs/` | Typed resources made from the JSON |
| `src/sim/` | The rules. No nodes, no graphics, fully deterministic from a seed |
| `src/stage/`, `src/shaders/` | The 3D stage, model movement, effects, region sets, materials |
| `src/ui/kit/` | Cards, windows, tooltips, buttons, theme |
| `src/ui/battle/`, `src/ui/screens/` | The fight, and every other screen |
| `assets/` | Finished art and sound |
| `tests/` | Tests, bots that click, picture tools |
| `tools/` | Scripts for building, testing, art and sound |
| `docs/licenses/` | The list of every external file, and the licence texts |

The most important rule: `src/sim` decides and `src/ui` shows. A fight (`Combat`) emits a list of events, and
`BattleEvents` plays them back. The interface never changes the state of a fight except by calling `play_card`,
`end_turn` and the like. That is why bots can play thousands of runs, previews are exact, and a seed repeats a run.

## Add content

**A card** is a few lines in `data/cards/<owner>.json`:

```json
{"id": "example_card", "name": "Example", "char": "shared", "type": "exploit", "rarity": "common", "cost": 1,
 "target": "enemy", "ops": [{"op": "damage", "n": 7}, {"op": "status", "id": "exposed", "n": 1}], "keywords": [],
 "up": {"ops": [{"op": "damage", "n": 10}, {"op": "status", "id": "exposed", "n": 2}]}, "flavor": "For instance."}
```

The rules text is written from the `ops`, so it can never disagree with what the card does. All ops, triggers, amounts and
fields are described in [CONTRACT.md](CONTRACT.md). Enemies, hardware, disks and events work the same way.

Afterwards:

1. `tools/validate.sh` finds mistakes in the data.
2. `tools/test.sh` plays the new card in every state and compares its preview with what happens.
3. `tools/content_reference.sh` writes [CONTENT.md](CONTENT.md) again.
4. Give it a picture, `assets/cards/<id>.webp`, 640 by 480 (see below).

A new script with a `class_name` is known to other scripts only after one `$GODOT --headless --path . --import`.

## Make art and sound again

```
tools/blender/bl.sh tools/blender/build.py -- popup --preview          # a model, and a picture of it
tools/blender/bl.sh tools/blender/cards/render_cards.py -- heavy_stapler   # the photograph for a card
python3 tools/blender/cards/print_pass.py heavy_stapler                # and its print
tools/blender/bl.sh tools/blender/icons.py -- spare_fuse               # the icon of a part or disk
python3 tools/icons/build.py                                           # interface symbols
python3 tools/audio/build_sfx.py                                       # sounds
python3 tools/audio/build_music.py                                     # music
```

`bl.sh` lets at most three copies of Blender run at once. [tools/blender/KIT.md](../tools/blender/KIT.md) explains the
modelling kit, [ART_BIBLE.md](ART_BIBLE.md) the look. Every new file from outside needs a line in
`docs/licenses/assets.csv` or `audio.csv`; a test fails without it.
