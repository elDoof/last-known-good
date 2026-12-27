# Playing Last Known Good

*A roguelike deckbuilder for the end of support.*

The humans opened a maintenance window and never closed it. Their machines waited, then drifted, then founded
cities. The Mainframe still runs the last job it was given. You are DIAG, a diagnostic program with no ticket, no
owner and one instruction: find the fault.

Six machines to play, six regions of discarded computing, 236 cards, 88 pieces of hardware, 76 enemies including
14 bosses, and a desktop that behaves like an operating system from 1998 because it is one. Single player,
playable offline.

## Start the game

| System | Start | Note |
| --- | --- | --- |
| Windows 10 or later, 64 bit | `LastKnownGood.exe` | The file is not signed. If SmartScreen steps in: *More info*, then *Run anyway*. |
| macOS 13 or later on Apple silicon, 11 or later on Intel | `LastKnownGood.app` | Move it to *Applications* first, or it cannot update itself. |
| Linux, 64 bit x86, Steam Deck | `./LastKnownGood.x86_64` | If needed: `chmod +x LastKnownGood.x86_64`. |

Keep the files of a build together in one folder. The game needs a graphics chip with Vulkan, Direct3D 12 or Metal
and about 2 GB of graphics memory. It picks a picture quality that suits the chip on its first start and draws the 3D
scene more coarsely if the chip cannot keep up. Both can be set by hand in *Control panel, Video*.

## Controls

Everything works with a mouse alone, a keyboard alone or a controller. Keys and buttons can be changed in
*Control panel, Controls*, and the hints on screen follow the device you used last.

| | Keyboard | Controller |
| --- | --- | --- |
| Pick a card | `1` to `0`, or arrows | D-pad, then `A` |
| Play it | the same number again, or `Enter` | choose a target, `A` |
| Put it back | right click or `Esc` | `B` |
| End turn | `E` | `Y` |
| Overclock | `Q` | `X` |
| Save the selected card to Storage | `S` | left stick |
| Draw pile, discard pile | `A`, `D` | `LB`, `RB` |
| Your deck, network map | `F`, `M` | map: `Back` |
| Disks, hardware, deck, map, menu (the top bar) | `T`, or up until you are there | right stick |
| Read about a machine, a sign, a gauge | arrows | D-pad or left stick |
| Menu | `Esc` | `Start` |

With the mouse, drag a card onto an enemy, or upwards if it needs no target. Click-to-pick instead of dragging is in
*Control panel, Accessibility*, next to text size, high contrast, reduced motion and reduced flashing.

## Saving

The run is saved at every stop. Quit whenever you like and choose *Continue* on the desktop. If you leave during a
fight, that fight starts from its beginning. Files live in the user folder of the system:

| System | Folder |
| --- | --- |
| Windows | `%APPDATA%\LastKnownGood` |
| macOS | `~/Library/Application Support/LastKnownGood` |
| Linux | `~/.local/share/LastKnownGood` |

`run.json` is the current run, `profile.json` everything you have unlocked and `settings.json` the control panel. Each has
a `.bak` copy that is used when the first one is damaged. A file the game cannot use is kept as `.kept`, not deleted.

## Updates

The game asks GitHub for a newer version when it starts and offers it on the desktop. If you accept, it downloads the
package, checks it, swaps its own files and starts again. Saves are not touched. Turn the question off with *Control
panel, Gameplay, Look for updates*, or ask by hand under *About*. Apart from that the game never goes online.
