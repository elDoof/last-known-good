# How the game works

Exact numbers for every card, part and enemy are in [CONTENT.md](CONTENT.md). This page explains the rules around
them. The last section gives away the endings and is marked.

## A run

1. Pick a machine on the desktop's *Run* program. The first one, REDLINE, is unlocked from the start.
2. Cross three acts. Each act is a network map with branching routes and a boss at the top, and you always see which
   boss it will be. Act 1 is the Motherboard or the Junkyard. After its boss you choose between two of the Cooling
   Chambers, the Black Market and the Dead Internet. Act 3 is the Mainframe.
3. A run takes about 30 to 60 minutes. Losing is normal: discoveries, files, statistics and unlocks stay.

| Stop | What happens |
| --- | --- |
| Fight | Win for scrap, one card out of three, and sometimes a disk or a recovered file. |
| Elite | Harder, with its own rules. Always drops a piece of hardware. The first elite of an act also offers a Key Fragment. You take one or the other. |
| Event | A short scene with choices. What each choice costs and gives is printed on it, unless it says otherwise. |
| Vendor | Cards, hardware, disks, and a shredder that removes one card for good. |
| Maintenance bay | Repair 30% of your Integrity, or patch (upgrade) a card. |
| Cache | A crate with a piece of hardware. |
| Boss | Several phases. One rare card and one boss part to choose. Afterwards 70% of what you are missing is repaired. |

## A turn

You start each turn with 3 CPU and draw 5 cards. Play what you like, then end the turn. Your hand is discarded, enemies
do what the signs above their heads announce, and it is your turn again. The numbers on the signs are final. They
include Voltage, your statuses and help from colleagues who act earlier. While you hold a card over an enemy, its
health bar shows what the card will do, in detail: Firewall, dodges and lethal hits included.

| Term | Rule |
| --- | --- |
| **Integrity** | Your health. At 0 the run ends. It carries over between fights. |
| **CPU** | Pays for cards. Refills to 3 each turn. Unspent CPU is lost. |
| **Firewall** | Blocks damage. Clears at the start of your turn. |
| **RAM** | 3 blocks. Processes and peripherals take up RAM while they run. End any of them on your turn for free; the game asks first. |
| **Heat** | Capacity 10. Cools by 2 at the start of your turn. If it is at or above capacity when your turn ends, you **Overheat**: damage equal to your Heat, ignoring Firewall, then Heat drops to 0 and you have 1 less CPU next turn. |
| **Overclock** | Once per turn: 2 CPU, 1 card, 4 Heat. Each use in the same fight costs 2 Heat more. |
| **Storage** | 1 slot. Once per turn, save a card from your hand and load it later for free. Stored cards stay there between fights, and some work while they are stored. |
| **Corruption** | A corrupted card costs 1 less, its numbers are 50% higher, and every play rolls a **glitch**: 60% helpful, 40% not. |
| **Disks** | Single-use effects. You carry up to 3 and use them in fights at any time on your turn. |
| **Scrap** | Money. |

### Cards

| Type | Does |
| --- | --- |
| Exploit | Attacks. |
| Utility | Defence, drawing, tricks. |
| Process | Keeps running in RAM until you end it. |
| Peripheral | Keeps running in RAM with a limited number of charges. |
| Anomaly | Strong and strange, always with a drawback. |
| Junk | Clutter. Mostly harmful, occasionally fuel. |

**Delete**: gone for this fight. **Volatile**: deleted if still in hand at the end of the turn. **Resident**: stays in hand.
**Autorun**: in your opening hand. **Patch**: upgraded, for good when done outside a fight.

### Statuses

| Good to have | |
| --- | --- |
| Voltage | Attacks deal this much more per hit. |
| Shielding | Cards give this much more Firewall. |
| Phase | The next hit does nothing. One stack per hit. |
| Stealth | Attacks deal half damage to you. Your next exploit deals double and uses 1. Losing Integrity to an attack also removes 1. |
| Retaliate | Attackers take this much damage per hit. |
| Insulated | Firewall does not clear at the start of the turn. Uses 1. |
| Self-Repair | Repairs this much at the end of the round, then falls by 1. |
| Fork | The next card you play runs twice. |
| Overvolt | Gains this much Voltage every turn. |
| Hardened | No single hit can deal more than this. |

| Bad to have | |
| --- | --- |
| Exposed | Takes 50% more attack damage. Falls by 1 each turn. |
| Throttled | Deals 25% less attack damage. Falls by 1 each turn. |
| Leaky | Gains 25% less Firewall. Falls by 1 each turn. |
| Infection | Loses this much Integrity at the start of its turn, ignoring Firewall, then falls by 1. |
| Lag | On an enemy: at 5 (elites 8, bosses 12) it skips its next action. On you: draw this many fewer cards next turn. |
| Backdoor | Every hit against it deals this much more, for the whole fight. |
| Spoofed | Its next attack hits its own side. |
| Encrypted | The first cards you play each turn cost 1 more, one per stack. Falls by 1 each turn. |

### Breaking the game

Loops and absurd combinations are allowed. If a single action causes more than 1500 effects, the encounter crashes
with a stack overflow, and that counts as a win. Only extra turns have a brake: every card gives one per fight, and
copies made during the fight share one.

## The machines

| | Play style | Unlock |
| --- | --- | --- |
| **REDLINE**, the Overclocker | Lives close to overheating. Capacity 12, and exploits hit harder at 5 Heat or more. | From the start |
| **SPOOL**, the Archivist | Prepares turns in advance. 3 Storage slots, and loading a card gives Firewall. | Reach act 2 |
| **MILDEW**, the Virus | Infects, waits, and lets it spread when something dies. | Defeat 3 elites |
| **SOLDER**, the Engineer | Builds machines in 4 blocks of RAM. Peripherals last longer. | Install 25 processes or peripherals |
| **AFTERIMAGE**, the Ghost | Little Integrity, much evasion. Starts fights with Phase and Stealth. | Defeat an act 2 boss |
| **REV. 0**, the Prototype | One card in hand changes its cost and numbers every turn. | Win a run, or hold 5 corrupted cards at once |

Each has 28 cards of its own. 36 more are shared, and 20 anomalies turn up where they want.

## The regions

| Region | Rule in every fight |
| --- | --- |
| The Motherboard | **Bus Clock:** every 3rd turn, you and all enemies gain 1 Voltage. |
| The Junkyard | When an enemy dies, a random common card appears in your hand. It costs 0 and is Volatile. |
| The Cooling Chambers | You cool 2 more Heat each turn. With 0 Heat at the end of your turn you gain 1 Lag. |
| The Black Market | Enemies carry 50% more scrap. Overclocking also costs 5 scrap. |
| The Dead Internet | At the end of your turn, the top card of your draw pile is corrupted for this fight. |
| The Mainframe | From the 9th card in a turn, each card adds 1 Heat. |

## Longer term

- **Deprecation levels:** winning opens the next of ten difficulty levels. Each adds one rule to all previous ones and
  raises the score.
- **Daily job:** one run per date with the same seed, machine and two modifiers for everybody. The date is counted in
  UTC. Nothing is sent anywhere.
- **Endless mode:** after a win you can choose to keep going. Behind the Mainframe the next loop begins, with stronger
  enemies every time.
- **Unlocks widen the choice, not the numbers:** new machines, recovered files and certificates. No run starts stronger
  because of earlier ones.
- **Programs on the desktop:** *Card index* (everything you have seen), *Recovered files* (the story), *Performance*
  (statistics and past runs), *Certificates* (48 achievements) and more that you may find by clicking.

**Score:** 5 per stop, 25 per elite, 60 per boss, 10 per fight without losing Integrity, 1 per 10 scrap, 3 per corrupted
card, 20 per Key Fragment, 200 per endless loop, 150 for winning. Each Deprecation level adds 10%.

A seed gives the same maps, enemies, rewards and events every time. It is printed in the pause menu and on the report.

---

## Spoilers: endings and secrets

| Ending | How |
| --- | --- |
| Shutdown | Defeat THE MAINFRAME, one of the two final bosses. |
| Long weekend | Defeat THE SCHEDULER, the other one. |
| Restore | Hold all 3 Key Fragments when you defeat either of them. A door opens to Session 0. |
| Rollover | Arrive at the end of act 3 with 8 or more corrupted cards. Another boss is waiting there: Y2K. |

Key Fragments are offered by the first elite of each act, in place of its hardware. Some events can only happen to
certain machines, with certain hardware or with corrupted cards. Two certificates are secret, and one of them is on
the desktop.
