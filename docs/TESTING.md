# Testing

What was tested, how to repeat it, what came out, and what nobody has tried yet. All figures were taken on one
computer, a MacBook with an M1 Pro chip.

## Not tested

Read this first.

- **Windows and Linux builds have never been started.** They were exported on a Mac. The macOS app
  itself was started once and shown up to the question at the end of the boot sequence. From all three packages every asset
  was loaded and two fights were played for a turn, without a picture and with the engine of the Mac.
- **Nobody has listened to the audio.** The 66 sounds and 15 pieces of music were built by script and measured
  (level, clipping, loop points), not heard.
- **No physical controller and no Steam Deck.** Controller input was simulated by sending button events to the game.
- **No 4K screen.** The largest real window was 3024x1720. 3840x2160 ran without a picture only.
- **No human playtest.** Balance comes from a simple bot, and nobody has judged fun, difficulty or run length by playing.
- **No other graphics chip.** The claim of 60 frames a second on modest hardware rests on the low setting's margin here.
- **The Windows build is unsigned**, so Windows warns at the first start.

The updater was tried once for real on macOS: a signed 1.0.9 build found release 1.1.0 on GitHub, downloaded and checked it,
swapped itself and started again with a valid signature. The same on Windows and Linux has not been tried; the shell script
that Linux shares with macOS has tests, the PowerShell script for Windows has never been run.

## How to repeat it

| Command | What it does |
| --- | --- |
| `tools/test_all.sh` | All automated tests, several groups at once. A script error counts as a failure. |
| `tools/test.sh [filter]` | One group, or everything one after another. |
| `tools/validate.sh` | Checks all content files against the data format. |
| `tools/play_through.sh "31 32" input=pad` | Plays whole runs through the real screens. `input=key` for the keyboard, nothing for the mouse. |
| `tools/balance.sh 100 0` | 100 bot runs for each machine at level 0. |
| `tools/shot.sh` | Pictures of any screen or fight, see its header. |
| `RES=1920x1080 FRAMES=60000 tools/shot.sh fight /tmp/b "do=run res://tests/bench_fight.gd"` | Frame times in a fight. |

## Automated tests

18 groups with 116,428 checks, all passing on the code of the final builds. They cover the rules, every card in four versions, damage previews, content,
saving, every screen, mouse, keyboard and controller input in a fight, the boot sequence and the buttons of every
desktop program (long lists are sampled).

At the last measurement the tests and six complete runs together called 2,132 of 2,206 functions in `src` (97%). This says that
the code ran, not that every result was checked. Most of what is left belongs to the balance bot.

## Complete runs through the interface

The test player clicks or presses its way from the first map to the report. It gets 900 Integrity so that it survives
to the end: these runs look for crashes and dead ends, not for balance.

- All six machines, levels 0 to 10, with mouse, keyboard and simulated controller, at window sizes from 1280x720 to 3840x2160.
- Six runs shortly before the final build and three on its code all reached the report without a script error. One earlier run got stuck choosing a card to
  remove; keys now move on to the confirm button, and the same run finishes.
- All four endings were clicked through.

## Balance

100 bot runs for each machine at level 0. The bot is greedy and does not plan ahead, so read its win rate as a rough
floor, not as a forecast for people.

| Machine | Wins | Reached act 2 | Reached act 3 |
| --- | --- | --- | --- |
| REDLINE | 11% | 84% | 34% |
| SPOOL | 11% | 69% | 31% |
| MILDEW | 10% | 86% | 41% |
| SOLDER | 5% | 90% | 30% |
| AFTERIMAGE | 17% | 79% | 37% |
| REV. 0 | 25% | 84% | 52% |

At level 5 (60 runs each) the bot won 17% with AFTERIMAGE and REV. 0, 3% with SOLDER, 2% with REDLINE and MILDEW and none with SPOOL.

## Speed

A busy fight in the Black Market.

| Window | Quality | Frames a second | Median | 99% below |
| --- | --- | --- | --- | --- |
| 3024x1720 | high, automatic resolution (71%) | 69 | 14.4 ms | 16.3 ms |
| 3024x1720 | high, full resolution | 46 | 22.0 ms | |
| 3024x1720 | low | 191 | 5.2 ms | |
| 2560x1440 | high, automatic resolution (84%) | 74 | 13.4 ms | 16.2 ms |
| 1920x1080 | high | 100 | 9.9 ms | 13.0 ms |

At 1920x1080 the game used about 500 MB of graphics memory on high and 375 MB on low.

## Known weak spots

- The rank track in the report starts out of view with text at 125%.
- The notice about a new level can appear again if the first win on a level is more than 60 runs back.
- Boss reward cards get small with the largest text.
- SOLDER's arm touches the left edge at 1280x800. Two signs in the scenery stand half behind the player at 16:9.
- Some models are plain or overlap for a moment in an attack, and about 22 card pictures are weaker than the rest.
- Four leftover import notes for renamed sounds (`turn_end_1` and similar) lie in `assets/audio/sfx`. Nothing uses them.
- The engine warns about shared shader values when a region's scenery is put together, without a visible effect.
- The engine reports "resources still in use at exit" when the game closes. No effect on play or saves was seen.
