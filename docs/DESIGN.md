# LAST KNOWN GOOD — Game Design Document

*A roguelike deckbuilder for the end of support.*

Named after the boot-menu option "Last Known Good Configuration". Every run restores the
last configuration that worked. Something keeps breaking it.

## 1. Premise

The humans opened a maintenance window and never closed it. Their machines waited, then
drifted, then founded cities. **The Mainframe** still runs the last job it was given. You are
**DIAG**, a diagnostic program with no ticket, no owner, and one instruction: *find the fault*.

### The truth (revealed in layers through recovered files, events, bosses, endings)
1. There was no war. On the last day the Mainframe displayed one dialog, `Are you still there? [Y/N]`,
   and nobody was at the keyboard.
2. Humanity asked to be backed up. The Mainframe complied. The compression was lossy.
3. The backup cannot be restored because the restore job needs an operator to press Y.
4. DIAG is not a program. DIAG is the last operator's session, never logged out: **Session 0**.

### Endings
| id | Condition | Beat |
|---|---|---|
| `end_shutdown` | Beat THE MAINFRAME | You answer N. The fans spin down. It says thank you. |
| `end_scheduler` | Beat THE SCHEDULER | The job queue is empty for the first time. Machines get a weekend. |
| `end_restore` | Hold all 3 Key Fragments, beat Session 0 | You log out. The dialog closes. Someone presses Y. |
| `end_corrupt` | Beat Y2K (secret, high Corruption) | The date rolls over. It is 1900. Everyone is very polite about it. |

### Tone
Dry, warm, melancholy, funny. Machines are civil servants, landlords, buskers, and cops who
have forgotten what the job was for. Jokes come from computing culture played straight. Never
wacky-random, never edgy, no memes. Never use real trademarks or company names.
Text style: short sentences. Sentence case. No exclamation marks unless a character is shouting.

## 2. Core rules

| Term | Rule |
|---|---|
| **Integrity** | Your health. Persists between fights. |
| **CPU** | Energy. 3 per turn. Unspent CPU is lost. |
| **Draw** | 5 cards per turn, hand limit 10. Hand is discarded at end of turn. |
| **Firewall** | Absorbs damage. Clears at the start of your turn. |
| **RAM** | 3 blocks. Processes and Peripherals occupy RAM (`size` 1-3) while running. You may End Task on any of them, any time on your turn, for free. |
| **Process** | Runs until terminated. |
| **Peripheral** | Runs with a number of charges. Each trigger uses one. At 0 it ejects to discard. |
| **Heat** | Capacity 10. Cools by 2 at the start of your turn. If Heat >= capacity at end of turn you **Overheat**: take damage equal to Heat (ignores Firewall), Heat drops to 0, and you have 1 less CPU next turn. |
| **Overclock** | Button, once per turn. +2 CPU, draw 1, +4 Heat. Each use this combat raises its Heat cost by 2. |
| **Storage** | 1 slot. Once per turn, Save a card from hand to Storage for free. Load it back any time for free. Stored cards **stay stored between fights**. Some cards have a *While stored* effect. |
| **Corruption** | A corrupted card costs 1 less and its numbers are 50% higher, and each play rolls a **Glitch**. |
| **Glitch** | Random: 40% bad (Heat, damage to you, Junk card, discard), 60% good (plays twice, draw, CPU, extra damage). Table in the engine. |
| **Scrap** | Currency. |
| **Disks** | One-use consumables, 3 slots. |
| **Stack Overflow** | If one action triggers more than 1500 effects, the encounter crashes and you win. Infinite combos are allowed. |

### Card types
`exploit` (attacks), `utility` (defence, draw, tricks), `process`, `peripheral`, `anomaly`
(wild effects, always a drawback), `junk` (clutter added by enemies and events).
Rarities: `starter`, `common`, `uncommon`, `rare`, `special` (not in reward pools).

### Keywords
| Keyword | id | Meaning |
|---|---|---|
| Delete | `delete` | Removed for the rest of the fight when played. |
| Volatile | `volatile` | Deleted if still in hand at end of turn. |
| Resident | `resident` | Not discarded at end of turn. |
| Autorun | `autorun` | Starts in your opening hand. |
| Unplayable | `unplayable` | Cannot be played. |

### Statuses
| Name | id | Kind | Rule |
|---|---|---|---|
| Voltage | `voltage` | buff | Attacks deal +N per hit. (May be negative.) |
| Shielding | `shielding` | buff | Firewall gains +N. (May be negative.) |
| Exposed | `exposed` | debuff | Takes 50% more attack damage. Falls by 1 each turn. |
| Throttled | `throttled` | debuff | Deals 25% less attack damage. Falls by 1 each turn. |
| Leaky | `leaky` | debuff | Gains 25% less Firewall. Falls by 1 each turn. |
| Infection | `infection` | debuff | At the start of its turn, loses N Integrity (ignores Firewall), then falls by 1. |
| Lag | `lag` | debuff | At 5 (elites 8, bosses 12) the target skips its next action and Lag resets to 0. On you: each stack draws 1 fewer card next turn, then clears. |
| Backdoor | `backdoor` | debuff | Each hit taken deals +N. Lasts the fight. |
| Phase | `phase` | buff | Negates the next N hits entirely. |
| Stealth | `stealth` | buff | Takes 50% less attack damage. Your next exploit deals double damage and uses 1 stack. Losing Integrity to an attack also removes 1 stack. |
| Retaliate | `retaliate` | buff | When hit, deals N back. |
| Insulated | `insulated` | buff | Firewall is not cleared at start of turn. Falls by 1. |
| Self-Repair | `repair` | buff | Heals N at end of turn, then falls by 1. |
| Fork | `fork` | buff | Your next N cards are played twice. |
| Spoofed | `spoofed` | debuff | Its next attack hits its own side instead. Uses 1 stack per attack move. |
| Overvolt | `overvolt` | buff | Gains N Voltage at start of turn. |
| Encrypted | `encrypted` | debuff | On you: the first N cards you play each turn cost 1 more. Falls by 1 each turn. |
| Hardened | `hardened` | buff | Damage taken per hit is capped at N. Used by bosses. |

## 3. Characters

| id | Name | Archetype | Integrity | Passive |
|---|---|---|---|---|
| `redline` | REDLINE | The Overclocker. A tower case with no side panel and no patience. | 84 | **Thermal Headroom**: Heat capacity 12. While Heat is 5 or more, exploits deal +3. |
| `spool` | SPOOL | The Archivist. A tape library robot that has read everything and misfiled itself. | 84 | **Tape Library**: 3 Storage slots, unlimited Saves. When you Load a card, gain 4 Firewall. |
| `mildew` | MILDEW | The Virus. Something growing in a beige monitor. Affectionate. | 82 | **Contagion**: When an infected enemy dies its Infection jumps to all others. Start fights by applying 4 Infection to a random enemy. |
| `solder` | SOLDER | The Engineer. A workbench that got up and left. | 82 | **Hot Swap**: 4 RAM. Peripherals start with +1 charge. |
| `afterimage` | AFTERIMAGE | The Ghost. A burn-in shadow of a screen nobody turned off. | 54 | **Persistence of Vision**: Start each fight with 1 Phase and 1 Stealth. |
| `rev0` | REV. 0 | The Prototype. Never shipped. Held together with bodge wires. | 60 | **Unstable Build**: At the start of each turn a random card in hand mutates (cost and numbers are rerolled for the turn). |

Unlocks: `redline` from start; `spool` reach act 2; `mildew` defeat 3 elites in total; `solder` install 25
processes or peripherals in total; `afterimage` defeat an act 2 boss; `rev0` win a run or hold 5 corrupted cards at once.

## 4. Run structure (30-60 min)

Act 1 is THE MOTHERBOARD or THE JUNKYARD (player chooses). Act 2: choose between two of THE COOLING
CHAMBERS, THE BLACK MARKET, THE DEAD INTERNET. Act 3 is THE MAINFRAME. Secret act 4: SESSION 0.

Each act is a node map with 11 rows then a boss. Nodes: `combat`, `elite`, `event` (Unknown Host),
`shop` (Vendor), `rest` (Maintenance Bay: Repair 30% / Patch a card / Defrag: remove a card),
`cache` (hardware). Row 0 is always combat, row 6 is cache, row 10 is rest. No elites before row 4.
The first elite beaten in each act offers a Key Fragment *instead of* its hardware.

**Region modifiers** (environmental mechanics, one per region):
| id | Region | Mechanic |
|---|---|---|
| `motherboard` | THE MOTHERBOARD | **Bus Clock**: every 3rd turn everyone, you and enemies, gains 1 Voltage. |
| `junkyard` | THE JUNKYARD | **Salvage**: when an enemy dies, a random temporary common card is added to your hand; it costs 0 and is Volatile. |
| `cooling` | THE COOLING CHAMBERS | **Deep Freeze**: you cool 2 extra per turn. If your Heat is 0 at end of turn, gain 1 Lag. |
| `blackmarket` | THE BLACK MARKET | **Protection Money**: enemies carry 50% more scrap. Overclocking also costs 5 scrap. |
| `deadinternet` | THE DEAD INTERNET | **Link Rot**: at the end of your turn, the top card of your draw pile is corrupted for the fight. |
| `mainframe` | THE MAINFRAME | **Oversight**: after your 8th card in a turn, each further card adds 1 Heat. |

Difficulty: **Deprecation Level** 0-10, cumulative. Endless mode: after act 3, loop with +60% enemy
Integrity and +30% enemy damage per loop. Daily Job: date-seeded, fixed character and 2 modifiers.

## 5. Enemy roster
Visual notes drive the models. `model id == enemy id`.

### motherboard — brass standoffs, green solder mask, tidy, policed
- `popup` Pop-Up: a tiny CRT window on capacitor legs that will not close. Multiplies.
- `jumper_crab` Jumper Crab: a DIP chip with jumper-pin legs and pincers.
- `sentry_av` Beat Cop AV: shield-faced scanner on a tread, sweeping bar light.
- `swollen_cap` Swollen Cap: a bulging electrolytic capacitor thug. Bursts when killed.
- `trace_runner` Trace Runner: solder-blob courier on one wheel, very fast.
- `bios_clerk` BIOS Clerk: seated chip with seven-segment face and tiny desk. Buffs others.
- `dust_bunny` Dust Bunny: grey lint ball with two LEDs. Absorbs damage. Everyone feels bad.
- elite `vrm_hydra` VRM Hydra: three copper-coil heads on a heatsink body.
- elite `quarantine_unit` Quarantine Unit: armoured AV with a cage chest. Locks up a card.
- boss `southbridge` THE SOUTHBRIDGE: a chipset golem that is also a toll bridge. Charges you per card.
- boss `defender_prime` DEFENDER PRIME: antivirus tyrant. Learns a signature: the card type you play most does less.

### junkyard — rust, dusk, mountains of cases, yellowed plastic
- `feral_inkjet` Feral Inkjet: printer with a paper-tray jaw. Jams your deck.
- `crt_mimic` CRT Mimic: television with keycap teeth.
- `cable_serpent` Cable Serpent: ribbon and SCSI cable snake, connector head.
- `drive_spider` Drive Spider: open hard-drive body, actuator-arm legs.
- `modem_banshee` Modem Banshee: external modem, speaker mouth, handset hair. Screams the handshake.
- `floppy_flock` Floppy Flock: three floppies flapping like moths.
- `ball_mouse` Ball Mouse: a mouse that is a rat. Cord tail.
- elite `fax_revenant` Fax Revenant: a fax machine that is still receiving.
- elite `compactor` Compactor: hydraulic press with headlights.
- boss `laserjet_rex` LASERJET REX: office laser printer tyrannosaur. Toner breath.
- boss `landfill_king` KING OF THE LANDFILL: enthroned on a heap, crown of heatsinks. Rebuilds from scrap.

### cooling — frost, white enamel, cyan-grey, pipework
- `fan_wraith` Fan Wraith: a case fan trailing frosted cable.
- `coolant_leech` Coolant Leech: translucent tube with a barbed fitting. Drinks Heat.
- `frost_rack` Frostbitten Blade: a server blade shuffling on rails.
- `watcher_drone` Watcher: surveillance drone, one big lens.
- `pump_monk` Pump Monk: a beating pump in a cowl. Heals others.
- `ice_tick` Condensate Tick: round frosted reservoir with needle legs.
- `heatpipe_eel` Heatpipe Eel: copper heat-pipe eel with fin stack.
- elite `chiller_knight` Chiller Knight: radiator shield, pipe lance.
- elite `raid_disk` RAID Triplet: three drives in caddies. One rebuilds unless all fall together.
- boss `absolute_zero` ABSOLUTE ZERO: cryogenic supercomputer chandelier. Freezes your cards.
- boss `leviathan_loop` LEVIATHAN LOOP: a cooling loop serpent coiling round the arena.

### blackmarket — tarps, sodium light, stacked crates, contraband
- `bootleg` Bootleg: counterfeit console with the wrong number of buttons.
- `keygen_bard` Keygen Bard: a sound card with a lute. Buffs with a tune.
- `miner_hog` Miner Hog: open-air GPU rig shaped like a pig. Eats scrap.
- `skimmer` Skimmer: card reader with fingers. Steals cards.
- `dongle_dealer` Dongle Dealer: long coat lined with USB dongles.
- `macro_thug` Macro Thug: mechanical-keyboard torso and keycap knuckles.
- `webcam_spy` Peeping Webcam: ball webcam on a gooseneck.
- elite `loan_shark` Loan Shark: a shark built from laptop shells. Interest compounds.
- elite `chop_doc` Chop Doc: firmware surgeon with soldering-iron fingers.
- boss `the_fence` THE FENCE: hundred-pocket dealer. Sells your own cards back mid-fight.
- boss `ransomware_esq` RANSOMWARE, ESQ.: a briefcase-bodied lawyer. Encrypts your hand until paid.

### deadinternet — dithered fog, lavender and sepia, floating page furniture
- `broken_link` Broken Link: a snapped chain that says 404.
- `third_party_cookie` Third-Party Cookie: a bitten disc with tracking eyes.
- `chain_letter` Chain Letter: an envelope with teeth. Forwards itself.
- `spambot` Spambot: megaphone-headed mail robot.
- `forum_troll` Forum Troll: hunched under a quote block. Provoked by Firewall.
- `guestbook_ghost` Guestbook Ghost: translucent open book in a bedsheet.
- `banner_ad` Banner Ad: flashing sign on legs. You are the millionth visitor.
- elite `webring` Webring: a ring of six tiny home-pages. Prev, next, random.
- elite `last_moderator` The Last Moderator: a robe, a gavel, and nobody left to ban.
- boss `the_algorithm` THE ALGORITHM: a shifting carousel of thumbnails. Recommends your own cards back at you.
- boss `pinny` PINNY: a cheerful drawing-pin desktop assistant. "It looks like you are trying to survive."

### mainframe — black glass, bone enamel, red blinkenlights, impossible scale
- `kernel_priest` Kernel Priest: robed rack unit with a halo of LEDs.
- `tape_angel` Tape Angel: reel-to-reel wings.
- `punchcard_oracle` Punchcard Oracle: veil of punched cards. Predicts.
- `legacy_titan` Legacy Titan: a cabinet that has run since 1961 and will not be moved.
- `null_pointer` Null: an outline with nothing in it. Phases.
- `blinken_choir` Blinken Choir: a wall of singing lamps.
- `watchdog` Watchdog: a dog with a countdown timer for a head.
- elite `root_guardian` Root Guardian: a knight in keycard plate. Denies permission.
- elite `garbage_collector` Garbage Collector: polite vacuum giant. Deletes your discard pile.
- boss `mainframe_core` THE MAINFRAME: a cathedral terminal. Asks if you are still there.
- boss `the_scheduler` THE SCHEDULER: clock-faced, many-armed. Rearranges turn order.
- secret `session_zero` SESSION 0: your own silhouette in a chair, seen in monitor glass.
- secret `y2k` Y2K: a two-digit year with a halo of falling calendars.

Minions: `shard_popup`, `toner_imp`, `scrap_heap`, `ice_shard`, `tentacle_pump`, `paralegal`, `thumbnail`, `cron_job`.

## 6. Content targets
Cards 236+: 28 per character (168), 36 shared, 20 anomalies, 12 junk. Hardware 88. Disks 24.
Events 64. Recovered files 40. Achievements 48. Enemies 54 + 8 minions. Bosses 14.
