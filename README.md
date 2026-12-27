# Last Known Good

*A roguelike deckbuilder for the end of support.*

![A fight in the Black Market](docs/shots/fight.jpg)

The humans opened a maintenance window and never closed it. Their machines waited, then drifted, then founded cities.
You are DIAG, a diagnostic program with one instruction: find the fault.

- Six playable machines, 236 cards, 88 pieces of hardware and 76 enemies, 14 of them bosses
- Run cards as processes in RAM, keep them in Storage, and overclock until something overheats
- A main menu that behaves like an operating system from 1998
- Mouse, keyboard or controller, with options for text size, contrast, motion and flashing

## Download

Get the [latest release](https://github.com/elDoof/last-known-good/releases/latest) for your system:

| System | File | First start |
| --- | --- | --- |
| macOS 13+ (Apple silicon), 11+ (Intel) | `LastKnownGood-macos.zip` | Unpack, move the app to *Applications*, open it. |
| Windows 10+, 64 bit | `LastKnownGood-windows.zip` | Unpack the whole folder and run `LastKnownGood.exe`. It is not signed: choose *More info*, *Run anyway*. |
| Linux, 64 bit x86 | `LastKnownGood-linux.tar.gz` | Unpack and run `./LastKnownGood.x86_64`. |

From then on the game offers new versions by itself. You can turn that off in the control panel.
[Controls, saves and other details](docs/PLAYING.md) · [All the rules](docs/GAMEPLAY.md)

## Build it yourself

Install [Godot 4.8](https://godotengine.org), open `project.godot` and press *Play*.
[docs/BUILDING.md](docs/BUILDING.md) covers tests, exports, releases and adding content.

## Licence

The source is here to read. No licence is granted for the game itself; all rights are reserved. Fonts, textures, props
and sound clips by others keep their own licences, listed in [docs/LICENSES.md](docs/LICENSES.md).
