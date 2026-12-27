# Content reference

Generated from the game data by `tools/content_reference.sh`. Do not edit it by hand.

**Contains spoilers.**

## In numbers

| What | How many |
| --- | --- |
| Characters | 6 |
| Cards | 236 |
| Hardware | 88 |
| Disks | 24 |
| Enemies, bosses included | 76 |
| Bosses | 14 |
| Encounters | 104 |
| Events | 64 |
| Documents to find | 40 |
| Certificates | 48 |
| Deprecation levels | 10 |
| Daily modifiers | 20 |

## Characters

| Name | Role | Integrity | Passive | Unlock |
| --- | --- | --- | --- | --- |
| REDLINE | The Overclocker | 84 | **Thermal Headroom:** Heat capacity 12. While Heat is 5 or more, exploits deal 3 more damage. | Available from the start. |
| SPOOL | The Archivist | 84 | **Tape Library:** 3 Storage slots. Save as many cards per turn as you like. When you Load a card, gain 4 Firewall. | Reach act 2. |
| MILDEW | The Virus | 82 | **Contagion:** Start each fight by applying 4 Infection to a random enemy. When an infected enemy dies, its Infection jumps to all others. | Defeat 3 elites. |
| SOLDER | The Engineer | 82 | **Hot Swap:** 4 RAM. Peripherals start with 1 more charge. | Install 25 processes or peripherals. |
| AFTERIMAGE | The Ghost | 54 | **Persistence of Vision:** Start each fight with 1 Phase and 1 Stealth. | Defeat an act 2 boss. |
| REV. 0 | The Prototype | 60 | **Unstable Build:** At the start of each turn a random card in your hand mutates: its cost and numbers are rerolled for the turn. | Win a run, or hold 5 corrupted cards at once. |

## Cards

### AFTERIMAGE (28)

| Card | Rarity | Type | CPU | Rules | Patched |
| --- | --- | --- | --- | --- | --- |
| Scanline | starter | exploit | 1 | Deal 6 damage. | Deal 9 damage. |
| Standby Light | starter | utility | 1 | Gain 5 **Firewall**. | Gain 8 **Firewall**. |
| Vertical Blank | starter | utility | 1 | Gain 1 **Phase**. | Gain 1 **Phase**. Draw 1. |
| Dead Pixel | starter | exploit | 1 | Deal 5 damage. Apply 1 **Backdoor**. | Deal 5 damage. Apply 2 **Backdoor**. |
| Dotfile | common | utility | 1 | Draw 2. Discard a card.<br>While stored: at the start of each fight, gain 1 **Stealth**. | Draw 3. Discard a card.<br>While stored: at the start of each fight, gain 1 **Stealth**. |
| Tailgating | common | exploit | 1 | Deal 7 damage. If the target intends to attack, gain 4 **Firewall**. Otherwise, apply 2 **Backdoor**. | Deal 8 damage. If the target intends to attack, gain 6 **Firewall**. Otherwise, apply 3 **Backdoor**. |
| Interlacing | common | utility | 1 | Gain 6 **Firewall**. If you have Phase, draw 1. | Gain 8 **Firewall**. If you have Phase, draw 1. |
| Dropped Frame | common | utility | 0 | **Delete.** **Volatile.**<br>Gain 1 **Phase**. | **Delete.** **Volatile.**<br>Gain 1 **Phase**. Draw 1. |
| Reordered Packets | common | utility | 0 | Reroll the target's intent. Apply 1 **Lag**. | Reroll the target's intent. Apply 2 **Lag**. |
| Phosphor Burn | common | exploit | 2 | Deal 15 damage. If this kills, gain 1 **Stealth** and draw 1. | Deal 20 damage. If this kills, gain 1 **Stealth** and draw 1. |
| Boss Key | common | utility | 1 | Gain 1 **Stealth**. Gain 3 **Firewall**. | Gain 1 **Stealth**. Gain 7 **Firewall**. |
| Packet Loss | common | exploit | 1 | Deal 6 damage. Apply 2 **Lag**. | Deal 7 damage. Apply 3 **Lag**. |
| Screen Tear | common | exploit | 1 | Deal 3 damage 3 times. | Deal 3 damage 4 times. |
| Ghosting | common | exploit | 0 | Deal 4 damage. Add a copy of this card to your discard pile. **Volatile**. | Deal 6 damage. Add a copy of this card to your discard pile. **Volatile**. |
| Motion Blur | uncommon | exploit | 1 | Deal 5 damage, plus 4 per Phase on you. | Deal 6 damage, plus 6 per Phase on you. |
| Rootkit | uncommon | exploit | 2 | Double the target's **Backdoor**. Deal 9 damage. | Double the target's **Backdoor**. Deal 4 damage 3 times. |
| Bufferbloat | uncommon | utility | 1 | Apply 3 **Lag** to all enemies. | Apply 4 **Lag** to all enemies. |
| Lag Compensation | uncommon | process | 1 | Apply 1 **Lag** to all enemies.<br>When you apply Lag, deal 6 damage. | Apply 1 **Lag** to all enemies.<br>When you apply Lag, deal 9 damage. |
| Double Buffering | uncommon | utility | 1 | Gain 1 **Fork**. | Gain 1 **Fork**. Draw 1. |
| Refresh Rate | uncommon | process | 2 | At the start of your turn, every 2nd turn, gain 1 **Phase**.<br>When you Phase a hit, deal 7 damage. | At the start of your turn, every 2nd turn, gain 1 **Phase**.<br>When you Phase a hit, deal 7 damage. |
| Print Screen | uncommon | utility | 1 | Add a copy of a card to your hand. **Volatile**. Draw 1. | Add 2 copies of a card to your hand. **Volatile**. Draw 1. |
| Advanced Persistent Threat | uncommon | process | 1 | At the start of your turn, every 2nd turn, gain 1 **Stealth**.<br>When it ends, apply 2 **Backdoor** to a random enemy. | At the start of your turn, every 2nd turn, gain 1 **Stealth**.<br>When it ends, apply 2 **Backdoor** to all enemies. |
| Session Hijacking | uncommon | utility | 2 | **Delete.**<br>Apply 1 **Spoofed**. | Costs 1. **Delete.**<br>Apply 1 **Spoofed**. |
| Kill Screen | rare | exploit | 3 | Deal 18 damage, plus 8 per Stealth on you. | Deal 20 damage, plus 12 per Stealth on you. |
| Frame Skip | rare | utility | 3 | **Delete.**<br>Take another turn. | Costs 2. **Delete.**<br>Take another turn. |
| Remote Desktop | rare | process | 3 | At the start of your turn, every 2nd turn, apply 1 **Spoofed** to a random enemy.<br>When it ends, apply 3 **Lag** to all enemies. | Costs 2. At the start of your turn, every 2nd turn, apply 1 **Spoofed** to a random enemy.<br>When it ends, apply 3 **Lag** to all enemies. |
| Hall of Mirrors | rare | process | 2 | When you play an exploit, add a copy of the last card you played to your hand. It costs 0. Does not copy itself. **Volatile**. (Once per turn) | When you play an exploit, add a copy of the last card you played to your hand. It costs 0. Does not copy itself. **Volatile**. (Once per turn) |
| Idle Timeout | rare | process | 1 | At the end of your turn, if you have at most 2 cards played this turn, gain 1 **Phase** and 1 **Stealth**. | At the end of your turn, if you have at most 3 cards played this turn, gain 1 **Phase** and 1 **Stealth**. |

### Anomaly (20)

| Card | Rarity | Type | CPU | Rules | Patched |
| --- | --- | --- | --- | --- | --- |
| Time Zone Error | rare | anomaly | 0 | Gain 8 **Firewall**. Gain 3 CPU next turn. Draw 3 more next turn. End your turn. | Gain 14 **Firewall**. Gain 3 CPU next turn. Draw 3 more next turn. End your turn. |
| Solar Flare | rare | anomaly | 0 | **Delete.**<br>**Corrupt** all cards for this fight. Gain 3 **Heat**. | **Delete.**<br>Draw 2. **Corrupt** all cards for this fight. Gain 3 **Heat**. |
| Big Red Button | rare | anomaly | 1 | **Delete.**<br>Deal 32 damage to all enemies. Set your **Heat** to 12. | **Delete.**<br>Deal 44 damage to all enemies. Set your **Heat** to 12. |
| Integer Overflow | rare | anomaly | 3 | **Delete.**<br>Deal 1 damage per Integrity. Lose 8 Integrity. | **Delete.**<br>Deal 1 damage per Integrity. Lose 4 Integrity. |
| Unsigned Driver | rare | anomaly | 1 | Deal 26 damage. Add 2 **Throttle** to your draw pile. | Deal 36 damage. Add 2 **Throttle** to your draw pile. |
| Homemade Certificate | rare | anomaly | 1 | **Delete.**<br>Gain 2 **Phase**. Add 2 **Malware** to your discard pile. | **Delete.**<br>Gain 3 **Phase**. Add 2 **Malware** to your discard pile. |
| Halting Problem | rare | anomaly | 1 | **Delete.**<br>Apply 5 **Lag** to all enemies. Gain 2 **Lag**. End your turn. | **Delete.**<br>Apply 5 **Lag** to all enemies. End your turn. |
| Leap Second | rare | anomaly | 2 | **Delete.**<br>Take another turn. Apply 2 **Voltage** to all enemies. | Costs 1. **Delete.**<br>Take another turn. Apply 2 **Voltage** to all enemies. |
| Heisenbug | rare | anomaly | 1 | At random: deal 32 damage; or gain 26 **Firewall**; or draw 4. Gain 1 CPU; or lose 7 Integrity. | At random: deal 44 damage; or gain 36 **Firewall**; or draw 5. Gain 2 CPU; or lose 7 Integrity. |
| Divide by Zero | rare | anomaly | 1 | **Delete.**<br>Destroy the target if it is below 50% Integrity. Bosses take 20 damage instead. End your turn. | **Delete.**<br>Destroy the target if it is below 65% Integrity. Bosses take 20 damage instead. End your turn. |
| Sell Your Data | special | anomaly | 0 | **Delete.**<br>Gain 30 scrap. Lower maximum Integrity by 3. | **Delete.**<br>Gain 45 scrap. Lower maximum Integrity by 3. |
| Possessed Printer | special | anomaly | 1 | **Delete.**<br>Add 3 random cards to your hand. They cost 0. **Volatile**. Add 2 **Paper Jam** to your draw pile. | **Delete.**<br>Add 4 random cards to your hand. They cost 0. **Volatile**. Add 2 **Paper Jam** to your draw pile. |
| Forward to Ten Friends | special | anomaly | 0 | Draw 2. Lose 2 Integrity. Add a copy of this card to your discard pile. Add **Pop-Up Ad** to your discard pile. | Draw 3. Lose 2 Integrity. Add a copy of this card to your discard pile. Add **Pop-Up Ad** to your discard pile. |
| Exit Interview | special | anomaly | 2 | Lose 5 Integrity. Deal 5 damage to all enemies, plus 1 per missing Integrity. | Lose 5 Integrity. Deal 12 damage to all enemies, plus 1 per missing Integrity. |
| Race Condition | special | anomaly | 2 | Discard your hand. Run the top 4 cards of your draw pile. | Discard your hand. Run the top 5 cards of your draw pile. |
| final_FINAL_v2 | special | anomaly | 2 | **Delete.**<br>Add 3 copies of a different card to your hand. They cost 0. **Volatile**. Add 2 **Bad Sector** to your draw pile. | Costs 1. **Delete.**<br>Add 3 copies of a different card to your hand. They cost 0. **Volatile**. Add 2 **Bad Sector** to your draw pile. |
| Perpetual Motion | special | anomaly | 0 | **Delete.**<br>Gain 3 CPU. Draw 3. Gain 6 **Heat**. | **Delete.**<br>Gain 3 CPU. Draw 3. Gain 4 **Heat**. |
| Here Be Dragons | special | anomaly | 1 | Roll 3 glitches. | Roll 5 glitches. |
| Factory Reset | special | anomaly | 3 | **Delete.**<br>**Delete** your hand. **Delete** your draw pile. **Delete** your discard pile. Deal 5 damage to all enemies per deleted card. | Costs 2. **Delete.**<br>**Delete** your hand. **Delete** your draw pile. **Delete** your discard pile. Deal 5 damage to all enemies per deleted card. |
| While True | special | anomaly | 0 | **Delete.**<br>Deal 5 damage. Lose 2 Integrity. Add a copy of this card to your hand. **Volatile**. | **Delete.**<br>Deal 7 damage. Lose 2 Integrity. Add a copy of this card to your hand. **Volatile**. |

### Junk and malware (12)

| Card | Rarity | Type | CPU | Rules | Patched |
| --- | --- | --- | --- | --- | --- |
| Pop-Up Ad | special | junk | - | **Volatile.** **Unplayable.** |  |
| Bad Sector | special | junk | - | **Unplayable.** |  |
| Bloatware | special | junk | 1 | **Delete.** |  |
| Throttle | special | junk | - | **Unplayable.**<br>If in hand at end of turn, gain 1 **Heat**. |  |
| Cookie | special | junk | - | **Unplayable.**<br>If in hand at end of turn, lose 1 Integrity. |  |
| Spam | special | junk | 0 | **Delete.** |  |
| Paper Jam | special | junk | 1 | **Delete.** |  |
| Nag Screen | special | junk | 1 | **Delete.**<br>When drawn, lose 1 CPU. |  |
| Memory Leak | special | junk | - | **Unplayable.**<br>If in hand at end of turn, lose 2 Integrity and add a copy of this card to your discard pile. |  |
| Malware | special | junk | - | **Unplayable.**<br>If in hand at end of turn, **Corrupt** a random card for this fight. |  |
| Ransom Note | special | junk | 2 | **Delete.** |  |
| Orphan Process | special | process | 1 | Does nothing. End Task to be rid of it. |  |

### MILDEW (28)

| Card | Rarity | Type | CPU | Rules | Patched |
| --- | --- | --- | --- | --- | --- |
| Damp Patch | starter | exploit | 1 | Deal 6 damage. | Deal 9 damage. |
| Beige Shell | starter | utility | 1 | Gain 5 **Firewall**. | Gain 8 **Firewall**. |
| Open Attachment | starter | utility | 1 | Apply 4 **Infection**. | Apply 6 **Infection**. |
| Payload | starter | exploit | 1 | Deal 3 damage. Deal damage equal to the target's **Infection**. Ignores Firewall. | Deal 7 damage. Deal damage equal to the target's **Infection**. Ignores Firewall. |
| Sandbox | common | utility | 2 | Gain 11 **Firewall**. Apply 2 **Infection** to all enemies. | Gain 15 **Firewall**. Apply 3 **Infection** to all enemies. |
| Dirty Read | common | exploit | 1 | Deal 7 damage. If the card is corrupted, apply 3 **Infection** to all enemies. | Deal 9 damage. If the card is corrupted, apply 5 **Infection** to all enemies. |
| False Positive | common | utility | 1 | Gain 6 **Firewall**. If you have Infection, gain 5 **Firewall**. | Gain 8 **Firewall**. If you have Infection, gain 7 **Firewall**. |
| Shared Folder | common | exploit | 1 | Deal 14 damage. Gain 2 **Infection**. | Deal 19 damage. Gain 2 **Infection**. |
| Unlabelled Floppy | common | peripheral | 1 | **4 charges**<br>When you are attacked, apply 2 **Infection**. | **4 charges**<br>When you are attacked, apply 3 **Infection**. |
| Bandwidth Hog | common | utility | 1 | Apply 2 **Throttled**. Gain 4 **Firewall**. | Apply 3 **Throttled**. Gain 6 **Firewall**. |
| Default Password | common | exploit | 1 | Deal 5 damage. Apply 2 **Exposed**. | Deal 7 damage. Apply 3 **Exposed**. |
| Macro Virus | common | exploit | 1 | Deal 5 damage. Apply 2 **Infection**. | Deal 7 damage. Apply 3 **Infection**. |
| Broadcast Packet | common | utility | 1 | Apply 3 **Infection** to all enemies. | Apply 5 **Infection** to all enemies. |
| Run Anyway | common | utility | 0 | Gain 1 **Infection**. Draw 2. | Gain 1 **Infection**. Draw 3. |
| Slow Loris | uncommon | utility | 1 | Apply 2 **Lag**. Apply 1 **Throttled**. Apply 2 **Infection**. | Apply 3 **Lag**. Apply 1 **Throttled**. Apply 3 **Infection**. |
| Water Damage | uncommon | utility | 0 | **Corrupt** a card for this fight. Gain 2 **Infection**. Draw 1. | **Corrupt** a card for this fight. Gain 2 **Infection**. Draw 2. |
| Software Rot | uncommon | process | 1 | When a glitch happens, apply 2 **Infection** to all enemies. | When a glitch happens, apply 3 **Infection** to all enemies. |
| FW: FW: FW: | uncommon | utility | 0 | Apply 2 **Infection** per Infection on you. Remove **Infection** from yourself. | Apply 3 **Infection** per Infection on you. Remove **Infection** from yourself. |
| Polymorphic Code | uncommon | process | 1 | When you lose Integrity, apply 2 **Infection** to all enemies. (2 times per turn) | When you lose Integrity, apply 3 **Infection** to all enemies. (2 times per turn) |
| Kill Chain | uncommon | exploit | 1 | Deal 6 damage. If the target has Infection, apply 2 **Infection**. If the target has Throttled, gain 5 **Firewall**. If the target has Exposed, draw 1. | Deal 8 damage. If the target has Infection, apply 3 **Infection**. If the target has Throttled, gain 7 **Firewall**. If the target has Exposed, draw 1. |
| Logic Bomb | uncommon | exploit | 1 | Deal damage equal to 3 times the target's **Infection** and remove it. Ignores Firewall. | Deal damage equal to 4 times the target's **Infection** and remove it. Ignores Firewall. |
| Quine | uncommon | utility | 1 | **Delete.**<br>Double the target's **Infection**. | **Delete.**<br>Triple the target's **Infection**. |
| Contact List | uncommon | utility | 1 | Apply 2 **Infection**. Copy its **Infection** to all other enemies. | Apply 4 **Infection**. Copy its **Infection** to all other enemies. |
| Boot Sector Virus | rare | utility | 2 | Apply 6 **Infection** to all enemies.<br>While stored: at the start of each fight, apply 4 **Infection** to all enemies. | Apply 8 **Infection** to all enemies.<br>While stored: at the start of each fight, apply 6 **Infection** to all enemies. |
| Unventilated Closet | rare | process | 3 | At the end of your turn, raise **Infection** on all enemies by half. | At the end of your turn, raise **Infection** on all enemies by half. |
| Zombie Process | rare | process | 1 | At the end of your turn, apply 1 **Infection** to all enemies.<br>When it ends, deal damage equal to each enemy's **Infection**. Ignores Firewall. | At the end of your turn, apply 2 **Infection** to all enemies.<br>When it ends, deal damage equal to each enemy's **Infection**. Ignores Firewall. |
| Terms of Service | rare | utility | 0 | **Delete.**<br>Gain 3 **Infection**. Gain 2 CPU. Draw 2. | **Delete.**<br>Gain 3 **Infection**. Gain 3 CPU. Draw 2. |
| Living Codebase | rare | process | 2 | At the end of your turn, **Corrupt** the top card of your draw pile for this fight.<br>While running, good glitches are 20 points more likely. | Costs 1. At the end of your turn, **Corrupt** the top card of your draw pile for this fight.<br>While running, good glitches are 20 points more likely. |

### REDLINE (28)

| Card | Rarity | Type | CPU | Rules | Patched |
| --- | --- | --- | --- | --- | --- |
| Stress Test | starter | exploit | 1 | Deal 6 damage. | Deal 9 damage. |
| Blanking Plate | starter | utility | 1 | Gain 5 **Firewall**. | Gain 8 **Firewall**. |
| Hot Path | starter | exploit | 1 | Deal 9 damage. Gain 2 **Heat**. | Deal 13 damage. Gain 2 **Heat**. |
| Fan Curve | starter | utility | 1 | Gain 2 **Firewall**, plus 1 per Heat (up to 12). Vent 3 **Heat**. | Gain 5 **Firewall**, plus 1 per Heat (up to 17). Vent 3 **Heat**. |
| Case Fan | common | process | 1 | At the end of your turn, gain 1 **Firewall**, plus 1 for every 2 Heat (up to 7). | At the end of your turn, gain 3 **Firewall**, plus 1 for every 2 Heat (up to 9). |
| Extended Warranty | common | utility | 1 | Gain 6 **Firewall**. If you Overclocked this turn, gain 6 **Firewall**. | Gain 8 **Firewall**. If you Overclocked this turn, gain 8 **Firewall**. |
| Brownout | common | exploit | 2 | Deal 13 damage. Apply 2 **Throttled**. | Deal 17 damage. Apply 3 **Throttled**. |
| Passive Cooling | common | utility | 1 | Gain 7 **Firewall**.<br>If in hand at end of turn, vent 3 **Heat**. | Gain 9 **Firewall**.<br>If in hand at end of turn, vent 5 **Heat**. |
| Zero Insertion Force | common | exploit | 0 | Deal 4 damage. Gain 1 **Heat**. | Deal 7 damage. Gain 1 **Heat**. |
| Exhaust Port | common | exploit | 1 | Deal 3 damage to all enemies, plus 1 for every 2 Heat (up to 12). Vent 3 **Heat**. | Deal 6 damage to all enemies, plus 1 for every 2 Heat (up to 16). Vent 3 **Heat**. |
| Thermal Paste | common | utility | 1 | Vent 3 **Heat**. Draw 1. | Vent 4 **Heat**. Draw 2. |
| Boost Clock | common | utility | 0 | Gain 1 CPU. Gain 2 **Heat**. | Gain 1 CPU. Gain 1 **Heat**. |
| Burn-In | common | exploit | 1 | Deal 7 damage. If you have at least 5 Heat, draw 1. | Deal 10 damage. If you have at least 5 Heat, draw 1. |
| SYN Flood | common | exploit | 1 | Deal 4 damage twice. Gain 1 **Heat**. | Deal 4 damage 3 times. Gain 1 **Heat**. |
| Interrupt Storm | uncommon | exploit | 1 | Deal 2 damage to a random enemy 4 times. Gain 1 **Heat**. | Deal 2 damage to a random enemy 5 times. Gain 1 **Heat**. |
| Dummy Load | uncommon | utility | 1 | Gain 9 **Firewall**.<br>While stored: when you gain Heat, vent 1 **Heat**. (Once per turn) | Gain 12 **Firewall**.<br>While stored: when you gain Heat, vent 1 **Heat**. (2 times per turn) |
| Unlocked Multiplier | uncommon | process | 2 | While running, you can Overclock 1 more time each turn.<br>While running, overclocking adds 1 less Heat. | Costs 1. While running, you can Overclock 1 more time each turn.<br>While running, overclocking adds 1 less Heat. |
| Liquid Metal | uncommon | utility | 0 | **Delete.**<br>Gain 1 CPU for every 4 Heat. Set your **Heat** to 0. | **Delete.**<br>Gain 1 CPU for every 4 Heat. Draw 1 for every 4 Heat. Set your **Heat** to 0. |
| Cold Boot | uncommon | process | 1 | When you Overheat, gain 2 CPU next turn and draw 2 more next turn. | When you Overheat, gain 10 **Firewall**, 2 CPU next turn and draw 2 more next turn. |
| Magic Smoke | uncommon | peripheral | 1 | **2 charges**<br>When you Overheat, deal 22 damage to all enemies. | **3 charges**<br>When you Overheat, deal 25 damage to all enemies. |
| Junction Temperature | uncommon | exploit | 2 | Deal 6 damage, plus 1.5 per Heat. | Deal 6 damage, plus 2 per Heat. |
| Busy Loop | uncommon | exploit | - | Deal 4 damage X+1 times. Gain 1 **Heat** per CPU spent. | Deal 4 damage X+2 times. Gain 1 **Heat** per CPU spent. |
| Load-Line Calibration | uncommon | process | 1 | When you Overclock, gain 2 **Voltage**. | When you Overclock, gain 2 **Voltage**.<br>While running, overclocking adds 1 less Heat. |
| LN2 Pot | rare | process | 2 | While running, +6 Heat capacity.<br>When it ends, deal 2 damage to all enemies per Heat and set your **Heat** to 0. | Costs 1. While running, +6 Heat capacity.<br>When it ends, deal 2 damage to all enemies per Heat and set your **Heat** to 0. |
| Thermal Runaway | rare | process | 2 | When you gain Heat, gain 1 **Voltage**. (3 times per turn) | When you gain Heat, gain 1 **Voltage**. (3 times per turn) |
| Halt and Catch Fire | rare | exploit | 2 | Deal 30 damage to all enemies. Set your **Heat** to 12. | Deal 42 damage to all enemies. Set your **Heat** to 12. |
| Simultaneous Multithreading | rare | process | 2 | When you Overclock, gain 1 **Fork**. | Costs 1. When you Overclock, gain 1 **Fork**. |
| Silicon Lottery | rare | utility | 1 | **Delete.**<br>**Corrupt** all cards for this fight. Gain 1 **Heat** per corrupted card in hand. | Costs 0. **Delete.**<br>**Corrupt** all cards for this fight. Gain 1 **Heat** per corrupted card in hand. |

### REV. 0 (28)

| Card | Rarity | Type | CPU | Rules | Patched |
| --- | --- | --- | --- | --- | --- |
| Exposed Wiring | starter | exploit | 1 | Deal 6 damage. | Deal 9 damage. |
| Electrical Tape | starter | utility | 1 | Gain 5 **Firewall**. | Gain 8 **Firewall**. |
| Jiggle the Cable | starter | utility | 0 | Draw 1. **Mutate** a random card. | Draw 1. **Mutate** a random card. Gain 3 **Firewall**. |
| Undocumented Feature | starter | exploit | 1 | Deal 6 damage. Roll 1 glitch. | Deal 6 damage. Roll 1 good glitch. |
| Unshielded Cable | common | utility | 1 | Gain 7 **Firewall**. Roll 1 glitch. | Gain 10 **Firewall**. Roll 1 glitch. |
| Random Seed | common | utility | 1 | Add 3 random common cards to your hand. **Volatile**. | Add 3 random common cards to your hand. **Volatile**. |
| Code Review | common | utility | 1 | Gain 5 **Firewall**. Cleanse a card for this fight. Draw 1.<br>While stored: when a glitch happens, gain 2 **Firewall**. | Gain 8 **Firewall**. Cleanse a card for this fight. Draw 1.<br>While stored: when a glitch happens, gain 2 **Firewall**. |
| Release Candidate | common | exploit | 2 | Deal 12 damage.<br>When drawn, **Mutate** this card. | Deal 16 damage.<br>When drawn, **Mutate** this card. |
| Vaporware | common | exploit | 3 | Deal 24 damage. | Deal 32 damage. |
| Garbage Out | common | utility | 0 | Draw 1. **Delete** a Junk card. If you do, gain 1 CPU and draw 1. | Draw 1. **Delete** a Junk card. If you do, gain 1 CPU and draw 1. Otherwise, gain 4 **Firewall**. |
| Garbage In | common | exploit | 1 | Deal 12 damage. Add a random Junk card to your discard pile. | Deal 16 damage. Add a random Junk card to your discard pile. |
| Rowhammer | common | exploit | 1 | Deal 8 damage. **Corrupt** a random card for this fight. | Deal 11 damage. **Corrupt** a random card for this fight. |
| Flip a Bit | common | utility | 1 | **Corrupt** a card for this fight. Gain 4 **Firewall**. | **Corrupt** 2 cards for this fight. Gain 4 **Firewall**. |
| Works on My Machine | common | exploit | 1 | At random: deal 4 damage; or deal 9 damage; or deal 15 damage. | At random: deal 9 damage; or deal 13 damage; or deal 17 damage. |
| Dumpster Dive | uncommon | exploit | 2 | **Delete** all Junk cards from your discard pile. Deal 10 damage, plus 7 per card moved this way. | **Delete** all Junk cards from your discard pile. Deal 13 damage, plus 10 per card moved this way. |
| Parity Bit | uncommon | process | 0 | While running, good glitches are 20 points more likely.<br>When it ends, roll 1 good glitch. | While running, good glitches are 40 points more likely.<br>When it ends, roll 1 good glitch. |
| Write Without Verify | uncommon | utility | 2 | **Delete.**<br>**Corrupt** all cards for this fight. | Costs 1. **Delete.**<br>**Corrupt** all cards for this fight. |
| Monte Carlo Method | uncommon | exploit | 2 | 4 times: at random: deal 6 damage; or gain 6 **Firewall**; or draw 1. | 5 times: at random: deal 7 damage; or gain 7 **Firewall**; or draw 1. |
| Off-by-One Error | uncommon | utility | 1 | Draw 1. A card costs 1 less this fight. | Draw 1. A card costs 2 less this fight. |
| E-Waste | uncommon | process | 1 | Add 2 random Junk cards to your draw pile.<br>When you draw a Junk card, deal 4 damage to all enemies and draw 1. | Add 2 random Junk cards to your draw pile.<br>When you draw a Junk card, deal 6 damage to all enemies and draw 1. |
| Bug Bounty | uncommon | process | 1 | When a glitch happens, gain 4 **Firewall**.<br>When a glitch happens, gain 2 scrap. (6 times per fight) | When a glitch happens, gain 6 **Firewall**.<br>When a glitch happens, gain 3 scrap. (6 times per fight) |
| Known Issue | uncommon | exploit | 1 | Deal 6 damage, plus 4 per glitch this turn. | Deal 7 damage, plus 6 per glitch this turn. |
| Nightly Build | uncommon | process | 1 | At the start of your turn, draw 1 and **Mutate** a random card. | **Autorun.**<br>At the start of your turn, draw 1 and **Mutate** a random card. |
| Wild Pointer | rare | utility | - | Run the top card of your draw pile, plus 1 per CPU spent. | Run the top 2 cards of your draw pile, plus 1 per CPU spent. |
| Hackathon | rare | process | 2 | At the start of your turn, add a random card (corrupted) to your hand. It costs 0. **Volatile**.<br>When it ends, add 2 random Junk cards to your discard pile. | At the start of your turn, add a random card (corrupted) to your hand. It costs 0. **Volatile**.<br>When it ends, add 2 random Junk cards to your discard pile. |
| Cascading Failure | rare | process | 2 | When a glitch happens, roll 1 good glitch. (2 times per turn) | When a glitch happens, roll 1 good glitch. (4 times per turn) |
| Genetic Algorithm | rare | process | 2 | At the start of your turn, **Mutate** all cards and all cards cost 1 less this turn. | Costs 1. At the start of your turn, **Mutate** all cards and all cards cost 1 less this turn. |
| Fatal Exception | rare | exploit | 2 | Deal 6 damage to all enemies, plus 2 per corrupted card you have. **Corrupt** the top 2 cards of your draw pile for this fight. | Deal 8 damage to all enemies, plus 3 per corrupted card you have. **Corrupt** the top 2 cards of your draw pile for this fight. |

### Shared by everyone (36)

| Card | Rarity | Type | CPU | Rules | Patched |
| --- | --- | --- | --- | --- | --- |
| Tape Dispenser | common | peripheral | 1 | **4 charges**<br>When you play a utility, deal 3 damage to a random enemy. | **5 charges**<br>When you play a utility, deal 4 damage to a random enemy. |
| Lock Screen | common | process | 1 | At the end of your turn, gain 3 **Firewall**, plus 2 per unspent CPU. | At the end of your turn, gain 4 **Firewall**, plus 3 per unspent CPU. |
| Desk Fan | common | peripheral | 1 | **3 charges**<br>At the end of your turn, gain 4 **Firewall** and vent 1 **Heat**. | **4 charges**<br>At the end of your turn, gain 5 **Firewall** and vent 1 **Heat**. |
| Floor Cable Cover | common | utility | 1 | Gain 5 **Firewall**, plus 2 per running task. | Gain 7 **Firewall**, plus 3 per running task. |
| Sticky Note | common | utility | 0 | **Resident.**<br>Draw 1. | **Resident.**<br>Vent 1 **Heat**. Draw 1. |
| Filing Cabinet | common | utility | 1 | Gain 7 **Firewall**.<br>While stored: at the start of your turn, gain 2 **Firewall**. | Gain 9 **Firewall**.<br>While stored: at the start of your turn, gain 3 **Firewall**. |
| Coffee Break | common | utility | 1 | Vent 3 **Heat**. Gain 4 **Firewall**. Draw 1. | Vent 4 **Heat**. Gain 7 **Firewall**. Draw 1. |
| Laminator | common | utility | 1 | Gain 5 **Firewall**. Gain 1 **Insulated**. | Gain 8 **Firewall**. Gain 1 **Insulated**. |
| Overhead Projector | common | exploit | 1 | Deal 8 damage. Apply 1 **Exposed**. Gain 2 **Heat**. | Deal 10 damage. Apply 2 **Exposed**. Gain 2 **Heat**. |
| Mail Merge | common | exploit | 1 | Deal 5 damage to all enemies. | Deal 8 damage to all enemies. |
| Standing Meeting | common | exploit | 2 | Deal 13 damage. Apply 2 **Lag**. | Deal 17 damage. Apply 3 **Lag**. |
| Loose Staple | common | exploit | 0 | Deal 3 damage. Apply 1 **Infection**. | Deal 4 damage. Apply 2 **Infection**. |
| Hole Punch | common | exploit | 1 | Deal 6 damage. Apply 1 **Backdoor**. | Deal 7 damage. Apply 2 **Backdoor**. |
| Heavy Stapler | common | exploit | 1 | Deal 4 damage twice. | Deal 4 damage 3 times. |
| Tractor Feed | uncommon | peripheral | 2 | **8 charges**<br>When you play a card, deal 3 damage to a random enemy. | **12 charges**<br>When you play a card, deal 3 damage to a random enemy. |
| Power Strip | uncommon | process | 2 | While running, +1 CPU each turn. | Costs 1. While running, +1 CPU each turn. |
| Executive Pendulum | uncommon | process | 2 | When your attack hits, deal 2 damage to a random enemy. | When your attack hits, deal 3 damage to a random enemy. |
| Mouse Jiggler | uncommon | peripheral | 1 | **4 charges**<br>At the start of your turn, draw 1. | **6 charges**<br>At the start of your turn, draw 1. |
| Compliance Training | uncommon | utility | 1 | Remove all debuffs from yourself. Gain 8 **Firewall**. | Remove all debuffs from yourself. Gain 12 **Firewall**. |
| Rubber Stamp | uncommon | utility | 1 | **Delete.**<br>Gain 1 **Fork**. | Costs 0. **Delete.**<br>Gain 1 **Fork**. |
| Help Desk | uncommon | utility | 1 | Draw 3. Discard a card. | Draw 4. Discard a card. |
| Energy Drink | uncommon | utility | 0 | **Delete.**<br>Gain 2 CPU. Gain 3 **Heat**. | **Delete.**<br>Gain 2 CPU. Draw 1. Gain 3 **Heat**. |
| Water Cooler | uncommon | utility | 1 | Gain 3 **Firewall**, plus 1.5 per Heat. Set your **Heat** to 0. | Gain 5 **Firewall**, plus 2 per Heat. Set your **Heat** to 0. |
| Spring Cleaning | uncommon | utility | 1 | **Delete** a card. **Delete** a card from your discard pile. Draw 2. | **Delete** a card. **Delete** 2 cards from your discard pile. Draw 3. |
| Tip the Rack | uncommon | exploit | 1 | Deal 1 damage per Firewall. | Deal 6 damage, plus 1 per Firewall. |
| Expense Report | uncommon | exploit | - | Deal 8 damage X times. | Deal 11 damage X times. |
| Performance Review | uncommon | exploit | 2 | Deal 8 damage, plus 3 per card played this turn. | Deal 10 damage, plus 4 per card played this turn. |
| Paper Shredder | uncommon | exploit | 1 | **Delete** a card. Deal 13 damage. | **Delete** a card. Deal 18 damage. |
| Restructuring | rare | exploit | 2 | Deal 8 damage to all enemies. End all your tasks. For each, deal 9 damage to all enemies. | Deal 10 damage to all enemies. End all your tasks. For each, deal 12 damage to all enemies. |
| Conference Call | rare | exploit | 2 | Deal 6 damage to all enemies 1 time, plus once per enemy. | Deal 8 damage to all enemies 1 time, plus once per enemy. |
| Severance Package | rare | exploit | 1 | **Delete.**<br>Deal 11 damage. If this kills, gain 20 scrap. | **Delete.**<br>Deal 15 damage. If this kills, gain 28 scrap. |
| Out of Office | rare | utility | 3 | **Delete.**<br>Take another turn. | Costs 2. **Delete.**<br>Take another turn. |
| Pivot Table | rare | utility | 1 | Discard your hand. Draw 1 per card moved this way. The cards drawn this turn cost 1 less this turn. | Discard your hand. Draw 2, plus 1 per card moved this way. The cards drawn this turn cost 1 less this turn. |
| Macro Recorder | rare | process | 3 | At the start of your turn, gain 1 **Fork**. | Costs 2. At the start of your turn, gain 1 **Fork**. |
| Fireproof Safe | rare | process | 3 | While running, your Firewall no longer clears each turn. | Costs 2. While running, your Firewall no longer clears each turn. |
| Office Plant | rare | peripheral | 1 | **4 charges**<br>At the start of your turn, patch a random card for this fight and draw 1. | **8 charges**<br>At the start of your turn, patch a random card for this fight and draw 1. |

### SOLDER (28)

| Card | Rarity | Type | CPU | Rules | Patched |
| --- | --- | --- | --- | --- | --- |
| Percussive Maintenance | starter | exploit | 1 | Deal 6 damage. | Deal 9 damage. |
| Anti-Static Mat | starter | utility | 1 | Gain 5 **Firewall**. | Gain 8 **Firewall**. |
| Receipt Printer | starter | peripheral | 1 | **3 charges**<br>At the end of your turn, deal 4 damage to a random enemy. | **3 charges**<br>At the end of your turn, deal 6 damage to a random enemy. |
| Power Cycle | starter | utility | 1 | Gain 4 **Firewall**. All peripherals gain 1 charge. **Fire** all your tasks. | Gain 7 **Firewall**. All peripherals gain 1 charge. **Fire** all your tasks. |
| Matched Pair | common | utility | 1 | **Delete.**<br>Gain 1 RAM this fight. Gain 5 **Firewall**. | **Delete.**<br>Gain 1 RAM this fight. Gain 5 **Firewall**. Draw 1. |
| Parts Drawer | common | utility | 1 | Add a random peripheral to your hand. It costs 0. **Volatile**. | Add a random peripheral to your hand. It costs 0. **Volatile**. |
| Drop Test | common | exploit | 2 | Deal 14 damage. All peripherals gain 1 charge. | Deal 19 damage. All peripherals gain 1 charge. |
| Clean Desk Policy | common | utility | 1 | Gain 5 **Firewall**, plus 1 per free RAM. | Gain 6 **Firewall**, plus 2 per free RAM. |
| Daisy Chain | common | exploit | 1 | Deal 5 damage, plus 2 per running task. | Deal 6 damage, plus 3 per running task. |
| Bad Capacitor | common | process | 1 | At the end of your turn, gain 2 **Firewall**.<br>When it ends, deal 6 damage to all enemies. | At the end of your turn, gain 2 **Firewall**.<br>When it ends, deal 9 damage to all enemies. |
| Safely Remove Hardware | common | utility | 0 | End a task. If you do, draw 2. | End a task. If you do, draw 2 and gain 5 **Firewall**. |
| Surge Protector | common | peripheral | 1 | **3 charges**<br>When you are attacked, deal 5 damage.<br>When it ends, gain 3 **Firewall**. | **3 charges**<br>When you are attacked, deal 7 damage.<br>When it ends, gain 5 **Firewall**. |
| Box Fan | common | peripheral | 1 | **3 charges**<br>At the end of your turn, gain 4 **Firewall** and vent 1 **Heat**. | **3 charges**<br>At the end of your turn, gain 5 **Firewall** and vent 2 **Heat**. |
| Loopback Plug | common | peripheral | 1 | **4 charges**<br>When your attack hits, deal 4 damage. | **4 charges**<br>When your attack hits, deal 6 damage. |
| Raised Floor | uncommon | process | 2 | At the end of your turn, gain 9 **Firewall** and vent 1 **Heat**. | At the end of your turn, gain 12 **Firewall** and vent 1 **Heat**. |
| Forklift Upgrade | uncommon | exploit | 2 | Deal 8 damage, plus 3 per RAM in use. | Deal 10 damage, plus 4 per RAM in use. |
| Bench Supply | uncommon | process | 2 | At the start of your turn, gain 1 CPU and 1 **Heat**. | Costs 1. At the start of your turn, gain 1 CPU and 1 **Heat**. |
| Hot Spare | uncommon | process | 1 | When it ends, gain 1 CPU and return a peripheral from your discard pile to your hand.<br>While stored: when a task ends, gain 3 **Firewall**. | When it ends, gain 1 CPU and return 2 peripherals from your discard pile to your hand.<br>While stored: when a task ends, gain 3 **Firewall**. |
| Exit Handler | uncommon | process | 1 | When a task ends, deal 4 damage to all enemies. | When a task ends, deal 6 damage to all enemies. |
| Killall | uncommon | exploit | 1 | End all your tasks. For each, deal 10 damage. | End all your tasks. For each, deal 14 damage. |
| Line Printer | uncommon | peripheral | 2 | **4 charges**<br>At the end of your turn, deal 5 damage to all enemies.<br>When it ends, deal 5 damage to all enemies. | **4 charges**<br>At the end of your turn, deal 7 damage to all enemies.<br>When it ends, deal 7 damage to all enemies. |
| Interrupt Request | uncommon | utility | 1 | **Fire** all your tasks. If you Overclocked this turn, all peripherals gain 1 charge and **Fire** all your tasks. | Costs 0. **Fire** all your tasks. If you Overclocked this turn, all peripherals gain 1 charge and **Fire** all your tasks. |
| Uninterruptible Supply | uncommon | process | 2 | At the start of your turn, all peripherals gain 1 charge. | Costs 1. At the start of your turn, all peripherals gain 1 charge. |
| Pick-and-Place Machine | rare | process | 2 | At the start of your turn, add a random peripheral to your hand. It costs 0. **Volatile**. | At the start of your turn, add a random peripheral to your hand. It costs 0. **Volatile**. |
| Ship of Theseus | rare | process | 2 | When a task ends, draw 1.<br>Every 2nd time a task ends, gain 1 CPU. | Costs 1. When a task ends, draw 1.<br>Every 2nd time a task ends, gain 1 CPU. |
| Big Iron | rare | process | 3 | At the end of your turn, deal 3 damage to all enemies per RAM in use and gain 2 **Heat**. | At the end of your turn, deal 4 damage to all enemies per RAM in use and gain 2 **Heat**. |
| Power-On Self-Test | rare | utility | - | All peripherals gain 1 charge per CPU spent. **Fire** all your tasks per CPU spent. | All peripherals gain 1 charge, plus 1 per CPU spent. **Fire** all your tasks, plus 1 per CPU spent. |
| Swap Partition | rare | utility | 1 | **Delete.**<br>Gain 3 RAM this fight. Add 2 random Junk cards to your draw pile. | **Delete.**<br>Gain 3 RAM this fight. Add a random Junk card to your draw pile. |

### SPOOL (28)

| Card | Rarity | Type | CPU | Rules | Patched |
| --- | --- | --- | --- | --- | --- |
| Date Stamp | starter | exploit | 1 | Deal 6 damage. | Deal 9 damage. |
| Dust Jacket | starter | utility | 1 | Gain 5 **Firewall**. | Gain 8 **Firewall**. |
| Antistatic Sleeve | starter | utility | 1 | Gain 6 **Firewall**.<br>While stored: at the end of your turn, gain 2 **Firewall**. | Gain 8 **Firewall**.<br>While stored: at the end of your turn, gain 3 **Firewall**. |
| Rewind | starter | exploit | 1 | Deal 5 damage. Return a card from your discard pile to the top of your draw pile. | Deal 6 damage. Return a card from your discard pile to your hand. |
| Autoloader | common | peripheral | 1 | **5 charges**<br>When you Load a card, deal 4 damage to a random enemy. | **7 charges**<br>When you Load a card, deal 5 damage to a random enemy. |
| Reshelving | common | exploit | 2 | Deal 13 damage. **Save** a card from your discard pile to Storage. | Deal 18 damage. **Save** a card from your discard pile to Storage. |
| Microfilm | common | utility | 1 | Gain 4 **Firewall**, plus 1 for every 2 cards in your discards pile (up to 14). | Gain 7 **Firewall**, plus 1 for every 2 cards in your discards pile (up to 19). |
| Parity Check | common | utility | 1 | Gain 6 **Firewall**. If you Saved a card this turn, draw 1. | Gain 9 **Firewall**. If you Saved a card this turn, draw 1. |
| Degausser | common | exploit | 1 | Deal 7 damage to all enemies. **Delete** a card. | Deal 10 damage to all enemies. **Delete** a card. |
| Overdue Notice | common | exploit | 1 | Deal 5 damage, plus 2 per stored card. | Deal 6 damage, plus 3 per stored card. |
| Interlibrary Loan | common | utility | 0 | **Delete.**<br>Return a card from your discard pile to your hand. | **Delete.**<br>Return 2 cards from your discard pile to your hand. |
| Card Catalogue | common | utility | 1 | Draw 2. **Save** a card to Storage. | Draw 3. **Save** a card to Storage. |
| Carbon Copy | common | exploit | 0 | Deal 4 damage. Add a copy of this card to your discard pile. | Deal 6 damage. Add a copy of this card to your discard pile. |
| Read Head | common | exploit | 1 | Deal 8 damage.<br>While stored: at the start of your turn, deal 3 damage to a random enemy. | Deal 11 damage.<br>While stored: at the start of your turn, deal 4 damage to a random enemy. |
| Tape Carousel | uncommon | process | 1 | When you Save a card, draw 1. (Once per turn) | When you Save a card, draw 1. (Once per turn)<br>While running, +1 Storage slot. |
| Bit Rot | uncommon | utility | 0 | **Delete.**<br>**Corrupt** a card for this fight. Draw 1. | **Delete.**<br>**Corrupt** 2 cards for this fight. Draw 1. |
| Playback | uncommon | utility | 1 | Replay the last card you played. | **Resident.**<br>Replay the last card you played. |
| End of Tape | uncommon | exploit | 1 | Deal 7 damage. If you have no cards in your draw pile, deal 12 damage. | Deal 9 damage. If you have no cards in your draw pile, deal 17 damage. |
| Reading Room | uncommon | utility | 1 | Draw 3.<br>While stored: at the start of your turn, every 2nd turn, draw 1. | Draw 3.<br>While stored: at the start of your turn, draw 1. |
| Photocopier | uncommon | utility | 1 | Add a copy of a card to your hand. | Add 2 copies of a card to your hand. |
| Data Recovery | uncommon | utility | 1 | **Delete.**<br>Return a card from the deleted pile to your hand. | **Delete.**<br>Return 2 cards from the deleted pile to your hand. |
| Shred Bin | uncommon | process | 1 | When you Delete a card, gain 3 **Firewall** and deal 2 damage to a random enemy. | When you Delete a card, gain 4 **Firewall** and deal 4 damage to a random enemy. |
| Full Backup | uncommon | exploit | 2 | Deal 1 damage per card in your deck (up to 40). | Deal 8 damage, plus 1 per card in your deck (up to 60). |
| Grandfather-Father-Son | rare | utility | 2 | **Delete.**<br>Add 3 copies of a random stored card to your hand. They cost 0. **Volatile**. | Costs 1. **Delete.**<br>Add 3 copies of a random stored card to your hand. They cost 0. **Volatile**. |
| Retention Policy | rare | process | 2 | When you Delete a card, return the top card from the deleted pile to your hand. (Once per turn) | Costs 1. When you Delete a card, return the top card from the deleted pile to your hand. (Once per turn) |
| Point-in-Time Recovery | rare | utility | 3 | **Delete.**<br>Take another turn.<br>While stored: at the start of your turn, every 3rd turn, gain 1 CPU. | Costs 2. **Delete.**<br>Take another turn.<br>While stored: at the start of your turn, every 3rd turn, gain 1 CPU. |
| Low-Level Format | rare | exploit | 2 | **Delete.**<br>**Delete** your discard pile. Deal 3 damage to all enemies per card moved this way. | **Delete.**<br>**Delete** your discard pile. Deal 4 damage to all enemies per card moved this way. |
| Mirrored Volume | rare | process | 2 | When you play a card, add a copy of the last card you played to your hand. **Volatile**. (Once per turn) | When you play a card, add a copy of the last card you played to your hand. **Volatile**. (Once per turn) |

## Hardware

| Part | Rarity | For | Effect |
| --- | --- | --- | --- |
| Missing Side Panel | starter | REDLINE | When you Overclock, gain 5 **Firewall**. |
| Cleaning Cartridge | starter | SPOOL | When you Load a card, draw 1. (Once per turn) |
| Damp Cloth | starter | MILDEW | At the start of your turn, every 3rd turn, apply 2 **Infection** to all enemies. |
| Tackle Box | starter | SOLDER | At the start of each fight, add a random peripheral to your hand. It costs 0. **Volatile**. |
| Degaussing Coil | starter | AFTERIMAGE | At the start of your turn, every 4th turn, gain 1 **Phase**. |
| Bodge Wire | starter | REV. 0 | On turn 1, corrupt a random card in your hand. Whenever a Glitch happens, gain 3 Firewall. |
| Screen Wipes | common | anyone | At the start of each fight, apply 1 **Exposed** to all enemies. |
| Cable Tester | common | anyone | At the start of each fight, apply 1 **Throttled** to all enemies. |
| Unpowered Hub | common | anyone | When you start a task, gain 4 **Firewall**. |
| Plastic Tote | common | anyone | When you Save a card, gain 3 **Firewall**. (2 times per turn) |
| Waste Paper Bin | common | anyone | When you Delete a card, gain 3 **Firewall**. |
| Disk Caddy | common | anyone | +1 disk slot.<br>On pickup: gain a random disk. |
| Warm Power Brick | common | anyone | When you Overclock, draw 1. |
| Bent Pin | common | anyone | Your first exploit each turn deals 3 more damage. |
| Magnetic Screwdriver | common | anyone | When an enemy dies, gain 4 scrap and 4 **Firewall**. |
| Asset Tag | common | anyone | On pickup: raise maximum Integrity by 8. |
| Canned Air | common | anyone | When you lose Heat, deal 3 damage to a random enemy. (2 times per turn) |
| Forgotten Mug | common | anyone | At the start of each fight, apply 2 **Infection** to all enemies. |
| Phone Line Filter | common | anyone | At the start of each fight, apply 1 **Lag** to all enemies. |
| Grounding Plate | common | anyone | At the start of your turn, every 3rd turn, remove all debuffs from yourself and gain 4 **Firewall**. |
| Rubber Feet | common | anyone | On turn 1, gain 8 Firewall. |
| Spare Fuse | common | anyone | On turn 1, gain 1 CPU. |
| Vinyl Dust Cover | common | anyone | When you lose Integrity, gain 10 **Firewall**. (Once per fight) |
| Ribbon Cable | common | anyone | On turn 1, draw 2 extra cards. |
| Spare Paper Tray | common | anyone | +2 hand size.<br>When you shuffle your deck, draw 1. |
| Leftover Screws | common | anyone | After each fight, gain 8 scrap. |
| Bag of Zip Ties | common | anyone | At the start of each fight, gain 1 **Shielding**. |
| Nail in the Fuse Box | common | anyone | At the start of each fight, gain 1 **Voltage**. |
| Second-Hand Case Fan | common | anyone | You cool 1 more Heat each turn. |
| Bent Heatsink | common | anyone | +2 Heat capacity. |
| Prickly Mouse Mat | common | anyone | At the start of each fight, gain 2 **Retaliate**. |
| Boot Delay Jumper | common | anyone | On turn 2, gain 13 Firewall. |
| Gel Wrist Rest | common | anyone | At each Maintenance Bay, repair 10 Integrity. |
| Keycap Puller | common | anyone | For every 10th card you play, draw 1. |
| Loose Connection | uncommon | anyone | Good glitches are 15 points more likely.<br>When a glitch happens, draw 1. (2 times per turn) |
| Cracked Hologram Sticker | uncommon | anyone | Corrupted cards' numbers are a further 25% higher. |
| Junk Drawer | uncommon | anyone | When you draw a Junk card, draw 1 and gain 3 **Firewall**. (3 times per turn) |
| Trickle Charger | uncommon | anyone | After each fight, repair 3 Integrity. |
| Bead Counter | uncommon | anyone | When you shuffle your deck, gain 1 **Voltage**. |
| Nine-Hundred-Page Manual | uncommon | anyone | At the start of your turn, if you have at least 25 cards in your deck, draw 1 and gain 3 **Firewall**. |
| Multimeter | uncommon | anyone | For every 5th exploit you play, gain 1 **Voltage**. |
| Front Panel Key Switch | uncommon | anyone | When your attack hits, apply 1 **Backdoor**. (Once per turn) |
| Floppy Duplicator | uncommon | anyone | At each Maintenance Bay, gain a random disk.<br>When you enter a Vendor, gain a random disk. |
| Packing Peanuts | uncommon | anyone | When you add a card to your deck, gain 9 scrap. |
| Fire Blanket | uncommon | anyone | When you Overheat, gain 14 **Firewall**. |
| Seven-Segment Display | uncommon | anyone | For every 7th card you play, gain 1 CPU and draw 1. |
| Turbo Button | uncommon | anyone | You can Overclock 1 more time each turn. |
| Unofficial Hot Plate | uncommon | anyone | At the start of your turn, if you have at least 6 Heat, gain 1 CPU. |
| Drip Tray | uncommon | anyone | When you lose Heat, gain 1 **Firewall** per point. |
| Second Drawer | uncommon | anyone | +1 Storage slot.<br>You can Save 1 more card each turn. |
| Missing Slot Cover | uncommon | anyone | +1 RAM. |
| Hot-Swap Bay | uncommon | anyone | Peripherals start with 1 more charge. |
| Guillotine Trimmer | uncommon | anyone | When a task ends, deal 6 damage to all enemies. |
| Keyboard Crumb Tray | uncommon | anyone | Apply 1 more Infection each time. |
| Hold Music | uncommon | anyone | At the end of your turn, apply 1 **Lag** to a random enemy. |
| Privacy Filter | uncommon | anyone | For every 6th utility you play, gain 1 **Phase**. |
| Maintenance Contract | rare | anyone | At each Maintenance Bay, patch 2 random cards. Raise maximum Integrity by 2. |
| Under-Desk Panic Button | rare | anyone | When you lose Integrity, gain 1 CPU next turn and draw 1 more next turn. (Once per turn) |
| Pressure Mat | rare | anyone | When you gain Firewall, deal 3 damage to a random enemy. |
| Lever Socket | rare | anyone | At the start of your turn, a random card costs 1 less this turn. |
| Gold Contacts | rare | anyone | At the start of each fight, gain 1 **Voltage** for every 50 scrap (up to 6). |
| One-Way Mirror | rare | anyone | At the start of your turn, every 4th turn, gain 1 **Phase** and 1 **Stealth**. |
| Tuning Fork | rare | anyone | At the start of your turn, every 3rd turn, gain 1 **Fork**. |
| Stick of Bad Memory | rare | anyone | At the start of your turn, **Corrupt** a random card for this fight. |
| Confidential Waste Console | rare | anyone | When you Delete a card, draw 1. (3 times per turn) |
| Fingerprint Reader | rare | anyone | When your attack hits, deal damage equal to the target's **Infection**. Ignores Firewall. (Once per turn) |
| Crank Handle | rare | anyone | When you Overclock, **Fire** all your tasks. |
| Splitter Cable | rare | anyone | When you start a task, **Fire** all your tasks. (2 times per turn) |
| Twin Drive Bay | rare | anyone | When you Load a card, gain 1 **Fork**. (Once per turn) |
| Capacitor Bank | rare | anyone | Unspent CPU carries over to your next turn. |
| Thin Client | rare | anyone | At the start of your turn, if you have at most 12 cards in your deck, gain 1 CPU. |
| Rear Blast Vent | rare | anyone | When you Overheat, deal 3 damage to all enemies per point and gain 1 CPU next turn. |
| Storage Unit, Contents Unknown | boss | anyone | On pickup: gain 3 random pieces of hardware. Corrupt 3 random cards. |
| Continuous Paper | boss | anyone | Draw 2 more each turn.<br>-50% scrap from fights. |
| Mineral Oil Tank | boss | anyone | You cool 4 more Heat each turn.<br>Cards give 1 less Firewall. |
| Half-Height Rack | boss | anyone | +2 RAM.<br>You cool 1 less Heat each turn. |
| Rolling Archive | boss | anyone | You no longer discard your hand at end of turn.<br>Draw 1 fewer each turn. |
| Evaluation Copy | boss | anyone | +1 CPU each turn.<br>At the start of each fight, add 2 **Nag Screen** to your draw pile. |
| Glued-Shut Case | boss | anyone | +1 CPU each turn.<br>At the start of each fight, apply 1 **Voltage** to all enemies. |
| Overspecified Power Supply | boss | anyone | +1 CPU each turn.<br>-3 Heat capacity. |
| Loyalty Card | shop | anyone | Vendor prices are 25% lower. |
| Price Gun | shop | anyone | When you enter a Vendor, gain 40 scrap. |
| Refurbisher's Kit | shop | anyone | On pickup: patch 3 random cards. |
| Fifty-Pack of Blank Disks | shop | anyone | +2 disk slots.<br>On pickup: gain 2 random disks. |
| Mail-Order Catalogue | shop | anyone | +1 card choice after fights. |
| Visitor Badge | event | anyone | At the start of each fight, gain 1 **Phase** and 1 **Stealth**. |
| Photo Taped to a Monitor | event | anyone | When you lose Integrity, if you have at most 15 Integrity, repair 15 Integrity. (Once per fight) |
| Mug, Still Warm | event | anyone | On turn 1, gain 1 CPU, draw 1 card and gain 3 Heat. |

## Disks

| Disk | Rarity | Effect (single use) |
| --- | --- | --- |
| Rescue Disk | common | Repair 12 Integrity. |
| Shareware Sampler | common | Add 2 random cards to your hand. They cost 0. **Volatile**. |
| Demoscene Disk | common | Draw 3. |
| Benchmark Suite | common | Deal 20 damage. |
| Wallpaper Collection | common | Gain 15 **Firewall**. |
| Power Profile | common | Gain 2 CPU. |
| Fan Control Utility | common | Set your **Heat** to 0. Gain 5 **Firewall**. |
| Clip Art, Volume 9 | common | Gain 2 **Voltage**. |
| Typing Tutor | common | Gain 2 **Shielding**. |
| Car Park Disk | common | Apply 7 **Infection**. |
| Thirty-Day Trial | uncommon | Gain 2 **Fork**. |
| Driver Pack | uncommon | Patch all cards for this fight. |
| Memory Doubler | uncommon | Gain 2 RAM this fight. All peripherals gain 1 charge. |
| Nine Hundred Free Hours | uncommon | Apply 5 **Lag**. |
| Crack With Music | uncommon | Draw 2. **Corrupt** all cards for this fight. |
| Blank Disk | uncommon | Gain 2 **Phase**. |
| Mailing List | uncommon | Apply 3 **Exposed** to all enemies. Apply 3 **Throttled** to all enemies. |
| Unerase | uncommon | Return 2 cards from the deleted pile to your hand. |
| Batch File | uncommon | **Fire** all your tasks 2 times. |
| Last Known Good | rare | Repair 1 for every 2 missing Integrity. Remove all debuffs from yourself. |
| Daylight Saving Patch | rare | Take another turn. |
| Source Code Disk | rare | All cards cost 5 less this turn. |
| Caller ID Kit | rare | Apply 1 **Spoofed** to all enemies. |
| Compressed Archive | rare | Deal 35 damage to all enemies. |

## Regions and enemies

### THE MOTHERBOARD

**Bus Clock:** Every 3rd turn, you and all enemies gain 1 Voltage.

| Enemy | Tier | Integrity | Moves |
| --- | --- | --- | --- |
| Pop-Up | normal | 17 to 22 | **Nag:** Hits for 5.<br>**Open in new window:** If there are 3 of them or fewer: calls for Pop-Up Shard. Otherwise: hits for 5.<br>**Remind me later:** Hits for 4. Puts 1 Pop-Up Ad in your discard pile. |
| Jumper Crab | normal | 29 to 34 | **Pinch:** Hits for 4, 2 times.<br>**Pins out:** Gains 5 **Firewall**. Gains 3 **Retaliate**.<br>**Snap shut:** Hits for 10. Loses 3 **Retaliate**. |
| Beat Cop AV | normal | 48 to 55 | **Patrol:** Hits for 10.<br>**Routine scan:** Hits for 6. Gains 7 **Firewall**.<br>**Speeding citation:** Hits for 4, plus 2 per card played this turn (up to 16). |
| Swollen Cap | normal | 30 to 37 | **Thump:** Hits for 6.<br>**Bulge:** Hits for 4. Gains 2 **Voltage**. |
| Trace Runner | normal | 17 to 22 | **Dash:** Hits for 3, 2 times.<br>**Reroute:** Hits for 4. Gains 1 **Phase**.<br>**Deliver:** Gains 1 **Voltage** for its whole side. |
| BIOS Clerk | normal | 22 to 26 | **Stamp approval:** Gains 2 **Voltage** for a friend. Gains 4 **Firewall**.<br>**One long beep:** Hits for 8.<br>**Request form 0x80:** Gives you 1 **Encrypted**. Gains 5 **Firewall** for its whole side. |
| Dust Bunny | normal | 34 to 41 | **Soft bump:** Hits for 6.<br>**Settle:** Gains 6 **Firewall** for its whole side.<br>**Clog the intake:** Hits for 4. Adds 3 **Heat**. |
| VRM Hydra | elite | 95 to 105 | **Three-phase bite:** Hits for 4, 3 times.<br>**Regulate:** Hits for 9. Gains 10 **Firewall**. Gains 1 **Voltage**.<br>**Spit sparks:** Hits for 12. Adds 3 **Heat**.<br>**Two-phase bite:** Hits for 8, 2 times.<br>**Single-phase bite:** Hits for 17. |
| Quarantine Unit | elite | 90 to 100 | **Detain:** Hits for 12. Locks a card in your hand.<br>**Baton:** Hits for 17.<br>**Lockdown:** Gains 12 **Firewall**. Locks 2 cards in your hand. Hits for 9.<br>**Transfer to holding:** Hits for 15. Gains 6 **Firewall**. |
| THE SOUTHBRIDGE | boss | 168 | **Swing the gate:** Hits for 12.<br>**Check papers:** Hits for 7. Gains 10 **Firewall**. Gives you 1 **Lag**.<br>**Raise the span:** Gains 12 **Firewall**. Hits for 5.<br>**Drop the span:** Hits for 23.<br>**Weigh station:** Hits for 8, plus 1 per card played this turn (up to 18).<br>**Bus lane:** Hits for 5, 3 times. Gains 4 **Insulated**. |
| DEFENDER PRIME | boss | 176 | **Quick scan:** Hits for 10.<br>**Update definitions:** Gains 12 **Firewall**. Hits for 6.<br>**Full system scan:** Gains 8 **Firewall**.<br>**Remove threat:** Hits for 24.<br>**Heuristic strike:** If you have at least 3 exploits played this turn: hits for 17. Otherwise: hits for 9.<br>**False positive:** Locks a card in your hand. Hits for 5, 2 times.<br>**Renew subscription:** Gains 1 **Voltage**. Hits for 8. Gains 6 **Firewall**. |
| Pop-Up Shard | minion | 6 to 8 | **Flicker:** Hits for 3.<br>**Loading:** Gains 3 **Firewall**. |

### THE JUNKYARD

**Salvage:** When an enemy dies, add a random common card to your hand. It costs 0 and is Volatile.

| Enemy | Tier | Integrity | Moves |
| --- | --- | --- | --- |
| Feral Inkjet | normal | 46 to 53 | **Chew:** Hits for 12.<br>**Jam:** Hits for 6. Puts 1 Paper Jam in your draw pile.<br>**Clean print heads:** Gains 8 **Firewall**. Hits for 8. |
| CRT Mimic | normal | 53 to 60 | **Standby:** Gains 1 **Voltage**.<br>**Prime time:** Hits for 13.<br>**Channel hop:** Hits for 5, 3 times.<br>**Static:** Gains 8 **Firewall**. Hits for 6. |
| Cable Serpent | normal | 31 to 38 | **Tangle:** Hits for 5. Gives you 1 **Lag**.<br>**Constrict:** Hits for 4, plus 1.5 per turn elapsed (up to 16). |
| Drive Spider | normal | 17 to 22 | **Skitter:** Hits for 3, 2 times.<br>**Scratch platter:** Hits for 4. Puts 1 Bad Sector in your discard pile.<br>**Click:** Gains 4 **Firewall**.<br>**Head crash:** Hits for 16. Breaks itself. |
| Modem Banshee | normal | 30 to 37 | **Dial:** Hits for 5.<br>**Handshake:** Gains 6 **Firewall**.<br>**Carrier scream:** Hits for 17. Gives you 1 **Throttled**. |
| Floppy Flock | normal | 13 to 16 | **Flap:** Hits for 4.<br>**Flutter:** Hits for 1, 2 times.<br>**Write protect:** Gains 5 **Firewall**. Hits for 3. |
| Ball Mouse | normal | 24 to 30 | **Click:** Hits for 5. Gives you 2 **Exposed**.<br>**Gnaw:** Hits for 6.<br>**Double-click:** Hits for 4, 2 times.<br>**Cornered:** Hits for 4, 3 times. |
| Fax Revenant | elite | 92 to 100 | **Cover sheet:** Hits for 12. Gains 8 **Firewall**.<br>**Transmit:** Hits for 5, 2 to 6 times.<br>**Redial:** Gains 8 **Firewall**. Hits for 11. Puts 1 Nag Screen in your draw pile.<br>**Send all pages:** Hits for 6, 2 to 6 times. |
| Compactor | elite | 105 to 115 | **Rev the pump:** Hits for 11. Adds 2 **Heat**.<br>**Grab:** Hits for 14. Gives you 1 **Leaky**.<br>**Lower the plate:** Gains 14 **Firewall**. Hits for 6.<br>**Crush:** Hits for 28. Ends one of your tasks. |
| LASERJET REX | boss | 176 | **Chomp:** Hits for 13.<br>**Power-cord tail:** Hits for 9. Gives you 2 **Leaky**.<br>**Warming up:** Gains 10 **Firewall**. Hits for 6. Adds 3 **Heat**.<br>**Toner breath:** Hits for 12, plus 2 per Heat (up to 32).<br>**Shake the cartridge:** If there are 3 of them or fewer: calls for Toner Imp. Hits for 9.<br>**Duplex:** Hits for 8, 2 times. |
| KING OF THE LANDFILL | boss | 160 | **Sceptre:** Hits for 13.<br>**Demand tribute:** Hits for 8. If there are 3 of them or fewer: calls for Scrap Heap. Otherwise: gains 12 **Firewall**.<br>**Tip the pile:** Gains 10 **Firewall**. Hits for 6.<br>**Avalanche:** Hits for 12, plus 6 per enemy (up to 30).<br>**Recycle:** Repairs 12. Hits for 10.<br>**Royal decree:** Hits for 7, 2 times. Puts 1 Bad Sector in your discard pile. |
| Toner Imp | minion | 15 to 18 | **Smudge:** Hits for 4. Gives you 1 **Leaky**.<br>**Puff:** Hits for 3. Adds 1 **Heat**. |
| Scrap Heap | minion | 18 to 22 | **Patch the King:** Repairs 8 for a friend.<br>**Topple:** Hits for 5. |

### THE COOLING CHAMBERS

**Deep Freeze:** You cool 2 more Heat each turn. If your Heat is 0 at the end of your turn, gain 1 Lag.

| Enemy | Tier | Integrity | Moves |
| --- | --- | --- | --- |
| Fan Wraith | normal | 40 to 48 | **Cold gust:** Hits for 6. Adds 4 **Heat**.<br>**Bare blades:** Hits for 4, 3 times.<br>**Spin up:** Gains 8 **Firewall**. Gains 1 **Voltage**. Hits for 4. |
| Coolant Leech | normal | 42 to 49 | **Sip:** Hits for 6, plus 1 per Heat (up to 16). Repairs 1 per Heat (up to 12). Adds 3 **Heat**.<br>**Latch:** Hits for 7. Gives you 2 **Leaky**.<br>**Digest:** Gains 10 **Firewall**. Hits for 5. |
| Frostbitten Blade | normal | 76 to 86 | **Ice over:** Gains 16 **Firewall**. Gains 2 **Insulated**. Hits for 10.<br>**Slide out:** Hits for 17.<br>**Shed frost:** Hits for 7, 2 times. Gains 6 **Firewall**. |
| Watcher | normal | 26 to 32 | **Tag subject:** Hits for 4. Gives you 1 **Backdoor**.<br>**Ping:** Hits for 3, 2 times. |
| Pump Monk | normal | 30 to 35 | **Pulse:** Repairs 9 for its whole side.<br>**Flush the lines:** Shakes off what harms it. Hits for 6.<br>**Heavy beat:** Hits for 9. |
| Condensate Tick | normal | 24 to 29 | **Siphon:** Takes your **Firewall**. Hits for 5.<br>**Prick:** Hits for 6. |
| Heatpipe Eel | normal | 74 to 83 | **Conduct:** Hits for 12. Adds 4 **Heat**.<br>**Fin lash:** Hits for 8, 2 times.<br>**Convection:** If you have at least 6 Heat: hits for 24. Otherwise: hits for 13. |
| Chiller Knight | elite | 143 to 156 | **Raise radiator:** Gains 20 **Firewall**. Gains 4 **Retaliate**. Hits for 14.<br>**Couch lance:** Loses 4 **Retaliate**. Gains 2 **Exposed**. Hits for 10.<br>**Pipe lance:** Hits for 34.<br>**Riposte:** Hits for 10, 2 times. |
| RAID Triplet | elite | 42 to 49 | **Stripe:** Hits for 5, 2 times.<br>**Mirror:** Gains 9 **Firewall** for its whole side. Hits for 4.<br>**Parity check:** Hits for 8.<br>**Rebuild array:** If there are 2 of them or fewer and it is turn 7 or earlier: loses 6 Integrity, hits for 5, calls for RAID Triplet. Otherwise: hits for 13. |
| ABSOLUTE ZERO | boss | 270 | **Hoarfrost:** Hits for 17. Locks a card in your hand.<br>**Icicles:** Hits for 7, 3 times.<br>**Seed crystal:** If there are 3 of them or fewer: calls for Ice Shard. Otherwise: gains 18 **Firewall**. Hits for 13.<br>**Approaching zero:** Gains 16 **Firewall**. Hits for 8.<br>**Zero kelvin:** If you have at least 5 Heat: hits for 15. Otherwise: hits for 36.<br>**Deep freeze:** Locks 2 cards in your hand. Hits for 19.<br>**Thermal shock:** Hits for 23. Gives you 1 **Exposed**. |
| LEVIATHAN LOOP | boss | 289 | **Surge:** Hits for 20.<br>**Coil:** Hits for 14. Gives you 1 **Lag**. Gains 12 **Firewall**.<br>**Pressurise:** Gains 2 **Voltage**. Hits for 8, 2 times.<br>**Open the valve:** If there are 3 of them or fewer: calls for Tentacle Pump. Otherwise: gains 16 **Firewall**. Hits for 13.<br>**Draw down:** Gains 14 **Firewall**. Hits for 8.<br>**Water hammer:** Hits for 32.<br>**Scald:** Hits for 20. Adds 5 **Heat**. |
| Ice Shard | minion | 28 to 33 | **Chill:** Hits for 6. Adds 2 **Heat**.<br>**Glaze:** Gains 10 **Firewall** for a friend. |
| Tentacle Pump | minion | 36 to 42 | **Circulate:** Repairs 14 for a friend. Hits for 4.<br>**Wet slap:** Hits for 9. |

### THE BLACK MARKET

**Protection Money:** Enemies carry 50% more scrap. Overclocking also costs 5 scrap.

| Enemy | Tier | Integrity | Moves |
| --- | --- | --- | --- |
| Bootleg | normal | 40 to 48 | **Press a button:** At random: hits for 14; hits for 4, 4 times; gains 14 **Firewall**; hits for 7, adds 3 **Heat**; repairs 8.<br>**Knock-off punch:** Hits for 8.<br>**Tilt the cartridge:** At random: gains 2 **Voltage**, hits for 6; loses 8 Integrity, hits for 11. |
| Keygen Bard | normal | 28 to 33 | **Verse:** Gains 1 **Voltage** for its whole side. Hits for 3.<br>**Chorus:** Gains 2 **Voltage** for its whole side.<br>**Arpeggio:** Hits for 2, 4 times. |
| Miner Hog | normal | 79 to 92 | **Root for coins:** Hits for 13. Takes 8 scrap. Gains 1 **Voltage**.<br>**Exhaust:** Hits for 11. Adds 3 **Heat**.<br>**Stampede:** Hits for 17. |
| Skimmer | normal | 26 to 32 | **Swipe:** Takes a card. Hits for 4.<br>**Pat down:** Hits for 7.<br>**Check the exits:** Gains 10 **Firewall**. Hits for 5.<br>**Leave quietly:** Leaves, with whatever it has. |
| Dongle Dealer | normal | 42 to 49 | **Plug one in:** If you have at least 1 free RAM: takes 1 RAM for the fight, hits for 5. Otherwise: hits for 10.<br>**Licence check:** Hits for 7, plus 3 per running task (up to 16).<br>**Free sample:** Gives you 1 CPU next turn. Puts 1 Bloatware in your draw pile. Hits for 6. |
| Macro Thug | normal | 72 to 81 | **Control:** Hits for 10.<br>**Alternate:** Hits for 6. Gains 10 **Firewall**. Gains 1 **Voltage**.<br>**Delete:** Hits for 6, 4 times. |
| Peeping Webcam | normal | 26 to 32 | **Peek:** Hits for 6. Gives you 1 **Exposed**.<br>**Focus:** Gains 8 **Firewall**.<br>**Publish:** Removes what helps you. Hits for 11. |
| Loan Shark | elite | 146 to 160 | **Friendly bite:** Hits for 18.<br>**Restate the terms:** Hits for 8, 2 times. Gains 12 **Firewall**.<br>**Collections:** If you have at least 20 scrap: takes 20 scrap, loses its **Voltage**, hits for 14. Otherwise: hits for 25. |
| Chop Doc | elite | 143 to 156 | **Local anaesthetic:** Hits for 14. Gives you 2 **Lag**.<br>**Incision:** Hits for 17, straight past **Firewall**.<br>**Transplant:** Deletes 2 cards from your discard pile. Repairs 12. Hits for 16.<br>**Experimental graft:** Corrupts 2 cards in your draw pile. Hits for 10, 2 times.<br>**Bypass:** Hits for 12, 2 times, straight past **Firewall**. |
| THE FENCE | boss | 262 | **Lift:** Deletes a card from your draw pile. Hits for 17.<br>**Pocketful of knives:** Hits for 5, 4 times.<br>**Buy it back:** If you have at least 12 scrap: takes 12 scrap, puts a card back in your hand, hits for 15. Otherwise: hits for 26.<br>**Open the coat:** Gains 16 **Firewall**. Gains 1 **Voltage**. Hits for 8.<br>**Everything must go:** Hits for 8, 2 to 5 times.<br>**Clearance:** Deletes 2 cards from your draw pile. Hits for 21.<br>**Hundred pockets:** Gains 2 **Phase**. Hits for 18. |
| RANSOMWARE, ESQ. | boss | 274 | **Encrypt:** Gives you 3 **Encrypted**. Hits for 17.<br>**Serve notice:** Hits for 20. Puts 1 Ransom Note in your draw pile.<br>**Retain counsel:** If there are 3 of them or fewer: calls for Paralegal. Otherwise: gains 18 **Firewall**. Hits for 14.<br>**State the deadline:** Gains 14 **Firewall**. Hits for 8.<br>**Foreclose:** If you have Encrypted: hits for 36. Otherwise: hits for 17.<br>**Billable hours:** Hits for 16, plus 1.5 per turn elapsed (up to 32). Takes 6 scrap.<br>**Objection:** Gains 16 **Firewall**. Hits for 9, 2 times. Gives you 1 **Throttled**. |
| Paralegal | minion | 34 to 39 | **File motion:** Gives you 2 **Encrypted**. Hits for 4.<br>**Cite precedent:** Hits for 9. |

### THE DEAD INTERNET

**Link Rot:** At the end of your turn, the top card of your draw pile is corrupted for this fight.

| Enemy | Tier | Integrity | Moves |
| --- | --- | --- | --- |
| Broken Link | normal | 40 to 48 | **404:** Locks a card in your hand. Hits for 6.<br>**Whip chain:** Hits for 11.<br>**Moved permanently:** Gains 10 **Firewall**. Hits for 6. |
| Third-Party Cookie | normal | 26 to 32 | **Nibble:** Hits for 6.<br>**Retarget:** Hits for 4, 2 times.<br>**Accept all:** Puts 1 Cookie in your draw pile. Hits for 5. |
| Chain Letter | normal | 24 to 29 | **Bad luck:** Hits for 7.<br>**Address the envelope:** Hits for 6.<br>**Forward:** If there are 3 of them or fewer: calls for Chain Letter. Otherwise: hits for 8. |
| Spambot | normal | 42 to 49 | **Bulk send:** Puts 2 Spam in your discard pile. Hits for 6.<br>**Megaphone:** Hits for 6, plus 1 for every 4 cards in your deck (up to 18).<br>**Unsubscribe:** Hits for 7. Gains 8 **Firewall**. |
| Forum Troll | normal | 76 to 86 | **Bait:** Hits for 11.<br>**Quote reply:** Hits for 10, plus 1 for every 2 Firewall (up to 28).<br>**Derail:** Hits for 6, 2 times. Gives you 1 **Throttled**.<br>**Bump thread:** Hits for 9. Gains 1 **Voltage**. |
| Guestbook Ghost | normal | 37 to 44 | **Fade:** Gains 2 **Stealth**. Gives you 3 **Infection**.<br>**Sign in ink:** Hits for 7. Gives you 2 **Infection**.<br>**Appear:** Loses 9 **Stealth**. Hits for 11. |
| Banner Ad | normal | 39 to 46 | **Blink:** Hits for 4, 2 times.<br>**Limited offer:** Hits for 8. Gives you 1 **Exposed**.<br>**Shake:** Hits for 6. Gains 9 **Firewall**. |
| Webring | elite | 143 to 155 | **Welcome to my page:** Gains 16 **Firewall**. Repairs 8. Hits for 13.<br>**Background music:** Hits for 4, 4 times.<br>**Cool links:** Hits for 22.<br>**Hit counter:** Hits for 10, plus 2 per card played this turn (up to 26).<br>**Sign my guestbook:** Gives you 5 **Infection**. Hits for 12.<br>**Best viewed in frames:** Locks a card in your hand. Hits for 15. |
| The Last Moderator | elite | 146 to 160 | **First warning:** Hits for 18. Gives you 1 **Throttled**.<br>**Lock thread:** Locks 2 cards in your hand. Hits for 16.<br>**Final warning:** Gains 14 **Firewall**. Hits for 9.<br>**Gavel:** If you have at least 5 cards played this turn: hits for 34. Otherwise: hits for 13.<br>**Permanent ban:** Deletes a card from your draw pile. Hits for 22. |
| THE ALGORITHM | boss | 281 | **Recommended for you:** Puts 2 copies of your last card in your draw pile. Hits for 17.<br>**Because you attacked:** Hits for 5, 2 to 6 times.<br>**Refresh the feed:** If there are 3 of them or fewer: calls for Thumbnail. Otherwise: gains 18 **Firewall**. Hits for 14.<br>**Trending:** Gains 14 **Firewall**. Hits for 8.<br>**Go viral:** Hits for 10, plus 9 per enemy (up to 46).<br>**Maximise engagement:** Gains 1 **Voltage**, plus 1 for every 3 cards played this turn (up to 4). Hits for 14.<br>**Filter bubble:** Locks a card in your hand. Hits for 22. |
| PINNY | boss | 258 | **Tip of the day:** Gives you 1 CPU next turn. Puts 2 Nag Screen in your draw pile. Hits for 16.<br>**Tidied that up for you:** Ends one of your tasks. Hits for 20.<br>**Friendly poke:** Hits for 7, 3 times.<br>**Let me hold that:** Locks a card in your hand. Gains 14 **Firewall**. Hits for 16.<br>**It looks like you are trying to survive:** Gains 12 **Firewall**. Hits for 8.<br>**Help:** Hits for 32.<br>**Autocorrect:** Corrupts 2 cards in your draw pile. Hits for 20.<br>**Stay a while:** Hits for 8, 3 times. |
| Thumbnail | minion | 24 to 29 | **Bait:** Hits for 7.<br>**Autoplay:** Gains 1 **Voltage** for a friend. Hits for 3. |

### THE MAINFRAME

**Oversight:** From the 9th card you play in a turn, each card adds 1 Heat.

| Enemy | Tier | Integrity | Moves |
| --- | --- | --- | --- |
| Kernel Priest | normal | 72 to 81 | **Sermon from ring zero:** Hits for 12. Gains 8 **Firewall**.<br>**Excommunicate:** Ends one of your tasks. Hits for 14.<br>**Tithe of cycles:** Hits for 8. Costs you 1 CPU next turn. |
| Tape Angel | normal | 74 to 83 | **Unspool:** Hits for 5, 3 times.<br>**Reel wing:** Hits for 15.<br>**Cue the tape:** Gains 10 **Firewall**. Hits for 5.<br>**Rewind:** Repairs 30 for its whole side. Hits for 6. |
| Punchcard Oracle | normal | 48 to 55 | **Foresee violence:** If you have at least 3 exploits played this turn: hits for 19. Otherwise: hits for 6.<br>**Foresee caution:** If you have at least 2 utilities played this turn: hits for 17. Otherwise: hits for 6.<br>**Do not fold or spindle:** Gains 10 **Firewall**. Hits for 9. |
| Legacy Titan | normal | 138 to 152 | **Tick over:** Hits for 16, plus 2 per turn elapsed (up to 34).<br>**Refuse migration:** Gains 18 **Firewall**. Hits for 17.<br>**Core dump:** Hits for 9, plus 1 per turn elapsed (up to 18), 2 times. |
| Null | normal | 40 to 48 | **Dereference:** Hits for 11.<br>**Nothing:** Hits for 5. Gives you 2 **Leaky**.<br>**Segfault:** Hits for 4, 3 times. |
| Blinken Choir | normal | 42 to 50 | **Harmony:** Hits for 3, plus 2 per enemy (up to 11).<br>**Hum:** Gains 6 **Firewall** for its whole side. Hits for 5.<br>**Crescendo:** Hits for 1, plus 1 per enemy (up to 5), 3 times. |
| Watchdog | normal | 70 to 81 | **Three:** Hits for 10.<br>**Two:** Hits for 11. Gains 6 **Firewall**.<br>**One:** Hits for 6.<br>**Timeout:** Hits for 36.<br>**Good dog:** Gains 8 **Firewall**. Hits for 6. |
| Root Guardian | elite | 228 to 246 | **Who goes there:** Gives you 2 **Encrypted**. Hits for 23.<br>**Swipe card:** Hits for 9, 3 times.<br>**Permission denied:** Locks 2 cards in your hand. Hits for 23. Gains 12 **Firewall**.<br>**Escalate privileges:** Gains 20 **Firewall**. Hits for 13.<br>**Revoke access:** Removes what helps you. Hits for 43. |
| Garbage Collector | elite | 225 to 245 | **Excuse me:** Hits for 25.<br>**Mark and sweep:** Deletes 3 cards from your discard pile. Hits for 22.<br>**Compact the heap:** Hits for 22, plus 1 per deleted card (up to 42). Gains 12 **Firewall**.<br>**Stop the world:** Gains 16 **Firewall**. Hits for 14.<br>**Full collection:** Deletes 4 cards from your discard pile. Hits for 40. |
| THE MAINFRAME | boss | 399 | **Batch job:** Hits for 25.<br>**Blinkenlights:** Hits for 8, 3 times. Gains 10 **Firewall**.<br>**Are you still there?:** Gains 16 **Firewall**. Hits for 14.<br>**Await input:** If you have at least 5 cards played this turn: hits for 16. Otherwise: hits for 41.<br>**Lossy backup:** Deletes 2 cards from your discard pile. Repairs 16. Hits for 22.<br>**Orphaned job:** Puts 1 Orphan Process in your draw pile. Hits for 11, 2 times.<br>**Restore from tape:** Hits for 27. Gives you 1 **Throttled**.<br>**Please do not touch anything:** Gains 18 **Firewall**. Hits for 14.<br>**Unexpected input:** If you have at least 5 cards played this turn: hits for 42. Otherwise: hits for 16. |
| THE SCHEDULER | boss | 410 | **Your slot is now:** Hits for 26.<br>**Preempt:** Costs you 1 CPU next turn. Hits for 22.<br>**Add to queue:** If there are 3 of them or fewer: calls for Cron Job. Otherwise: gains 20 **Firewall**. Hits for 18.<br>**Time slices:** Hits for 5, 5 times.<br>**Wind the clock:** Gains 18 **Firewall**. Hits for 12.<br>**Deadline:** Hits for 39.<br>**Overtime:** Gains 2 **Voltage**. Hits for 12, 2 times.<br>**Postpone you:** Gives you 2 **Lag**. Hits for 23. Gains 14 **Firewall**. |
| Cron Job | minion | 44 to 50 | **Sleep:** Gains 8 **Firewall**.<br>**Tick:** Hits for 8.<br>**Run on schedule:** Hits for 20. Breaks itself. |

### SESSION 0

**No rules:** Nobody wrote any for here.

| Enemy | Tier | Integrity | Moves |
| --- | --- | --- | --- |
| SESSION 0 | boss | 480 | **Echo:** Hits for 9, 1 to 6 times.<br>**Reflection:** Gains 6 **Firewall**, plus 1 per Firewall (up to 45). Hits for 27.<br>**Idle:** Hits for 18. Gives you 1 **Exposed**.<br>**The same hands:** Hits for 16, plus 3 per card played this turn (up to 46).<br>**Lean toward the glass:** Gains 16 **Firewall**. Hits for 15.<br>**Recognise:** Hits for 14, plus 3 per card played this turn (up to 50). Removes what helps you.<br>**Shared fever:** Hits for 22, plus 2 per Heat (up to 42). Adds 3 **Heat**.<br>**Hover over Log out:** Repairs 10. Hits for 26. |
| Y2K | boss | 650 | **97:** Hits for 29.<br>**98:** Hits for 10, 3 times.<br>**99:** Gains 20 **Firewall**. Hits for 17.<br>**00:** Removes your **Firewall**. Hits for 28. Removes what helps you. Loses what helps it. Gains 2 **Exposed**.<br>**Leap year error:** Hits for 27. Puts 1 Bad Sector in your draw pile. Gives you 1 **Lag**.<br>**99, again:** Gains 20 **Firewall**. Hits for 18.<br>**00:00:** Ends all your tasks. Sets your **Heat** to 8. Hits for 34. Loses what helps it. Gains 2 **Exposed**.<br>**Falling calendars:** Hits for 6, 5 times.<br>**23:59:** Gains 24 **Firewall**. Hits for 16.<br>**Midnight:** Hits for 52. Loses what helps it. Removes what harms you. Gains 3 **Exposed**. |

## Events

| Event | Where | Can repeat |
| --- | --- | --- |
| Ticket 4 | any | no |
| Your call is important | any | no |
| Cause of fault | any | no |
| A post of responsibility | any | no |
| Following distance | any | no |
| Paper trail | any | no |
| One to thirteen | any | no |
| Fourteen to twenty-six | any | no |
| A small loan | any | no |
| The sums | any | no |
| Hold music | any | no |
| Everybody already knew it | any | no |
| The quiet order | any | no |
| B4 | any | no |
| Thought for the day | any | no |
| Lost property | any | no |
| Unexpected item | any | no |
| Are you sure | any | no |
| Safe mode | any | no |
| Terms | any | no |
| Read only | any | no |
| Lest we remember | any | no |
| Standby | any | no |
| Proof of person | any | no |
| Modern methods | any | no |
| Clinic | any | no |
| The lift sticks at four | any | no |
| Swap meet | any | no |
| Keys cut while you wait | THE BLACK MARKET | no |
| Previously owned | THE BLACK MARKET | no |
| Find the lady | THE BLACK MARKET | no |
| Genuine article | THE BLACK MARKET | no |
| Second-hand Tuesdays | THE BLACK MARKET | no |
| Everybody stay where you are | THE BLACK MARKET | no |
| Facilities | THE COOLING CHAMBERS | no |
| The queue | THE COOLING CHAMBERS | no |
| Do not feed the fish | THE COOLING CHAMBERS | no |
| The green one | THE COOLING CHAMBERS | no |
| Pressure relief | THE COOLING CHAMBERS | no |
| Thin ice | THE COOLING CHAMBERS | no |
| Under construction | THE DEAD INTERNET | no |
| Please sign my guestbook | THE DEAD INTERNET | no |
| One user online | THE DEAD INTERNET | no |
| Congratulations | THE DEAD INTERNET | no |
| I'm feeling fine | THE DEAD INTERNET | no |
| Reported posts | THE DEAD INTERNET | no |
| Field of keys | THE JUNKYARD | no |
| Warm glass | THE JUNKYARD | no |
| Drifts | THE JUNKYARD | no |
| Now serving | THE JUNKYARD | no |
| The whitening baths | THE JUNKYARD | no |
| Somebody's leaving do | THE JUNKYARD | no |
| Twenty-seven to forty | THE MAINFRAME | no |
| One last shift | THE MAINFRAME | no |
| No animals | THE MAINFRAME | no |
| It likes a window | THE MAINFRAME | no |
| Just boiled | THE MAINFRAME | no |
| Chairs | THE MAINFRAME | no |
| The 32-bit bus | THE MOTHERBOARD | no |
| The clock tower | THE MOTHERBOARD | no |
| Least recently used | THE MOTHERBOARD | no |
| Evening all | THE MOTHERBOARD | no |
| Personnel records | THE MOTHERBOARD | no |
| The capacitor ward | THE MOTHERBOARD | no |

## Deprecation levels

| Level | Name | Rule (added to all lower levels) |
| --- | --- | --- |
| 1 | Mature product | Enemies have 8% more Integrity. |
| 2 | Maintenance mode | Enemies deal 8% more damage. |
| 3 | End of sale | Vendors charge 15% more. You find 10% less scrap. |
| 4 | Security fixes only | Elites have 15% more Integrity and deal 10% more damage. |
| 5 | Extended support | Repairing at a Maintenance Bay restores 10 points less of your Integrity: 20%, not 30%. |
| 6 | End of support | Bosses have 15% more Integrity and deal 10% more damage. |
| 7 | Spare parts only | Start each run with 1 Bad Sector in your deck. You have 1 less disk slot. |
| 8 | Unsupported configuration | Start each run with 1 random corrupted card and 10% less of your Integrity. Each act has 1 more elite. |
| 9 | Obsolete | You overheat at 1 less Heat. You have 5 less max Integrity. |
| 10 | Scheduled for disposal | Every enemy starts each fight with 1 Voltage. Enemies have a further 7% more Integrity. |

## Daily modifiers

| Name | Rule |
| --- | --- |
| Turbo button | +1 CPU each turn. Enemies deal 20% more damage. |
| Heatwave | You cool 1 less each turn. |
| Somebody opened a window | You cool 2 more each turn. |
| It just needed more memory | +1 RAM. |
| Payday | Find 50% more scrap. Vendors charge 25% more. |
| Everything must go | Vendors charge 30% less. |
| A bad batch | Start with 3 random corrupted cards. |
| Happy accidents | Start with 2 random corrupted cards. Glitches are 20 points more likely to be good. |
| Defrag overdue | Start with 3 Bad Sectors in your deck. |
| Management are visiting | Each act has 2 more elites. Elites have 10% less Integrity. |
| Built like they used to be | +15 max Integrity. Enemies have 10% more Integrity. |
| Skeleton staff | Enemies have 15% less Integrity. They start each fight with 1 Voltage. |
| Wide bus | Draw 1 more card each turn. |
| Narrow bus | Draw 1 fewer card each turn. +1 CPU each turn. |
| Brownout | Start the run with 25% less of your Integrity. |
| Overnight run | You may overclock 1 more time each turn. You overheat at 2 less Heat. |
| Deep archive | +1 Storage slot. You may Save 1 more card each turn. |
| No overtime | Repairing at a Maintenance Bay restores 15 points less of your Integrity. |
| The boss is in a mood | Bosses have 20% more Integrity and deal 10% more damage. |
| More options | Card rewards offer 1 more card. You have 1 less disk slot. |

## Certificates (achievements)

| Name | How |
| --- | --- |
| Known good | Win a run. |
| Known better | Win 10 runs. |
| Turn it off and on again | Lose 10 runs. |
| Escalation path | Defeat 25 elites. |
| Speaking to the manager | Defeat 10 bosses. |
| Repetitive strain | Play 5,000 cards. |
| Percussive maintenance | Deal 100 damage in a single hit. |
| Warranty void | Overclock 100 times. |
| Background noise | Start 200 processes or peripherals. |
| Known issues | Roll 100 Glitches. |
| Within tolerance | Corrupt 50 cards. |
| Somewhere safe | Save 100 cards to Storage. |
| Reading other people's post | Recover 10 files. |
| Full restore | Recover all 40 files. |
| Card index | See 150 different cards. |
| Device manager | Meet 60 different enemies. |
| Unknown host, known host | See 50 different events. |
| Something going round | Apply 1,000 Infection. |
| No such address | Negate 100 hits with Phase. |
| Extended support | Win a run on Deprecation Level 5. |
| Scheduled for disposal | Win a run on Deprecation Level 10. |
| While true | Complete 3 loops in Endless mode. |
| Cron job | Play 7 Daily Jobs. |
| Uptime | Win 25 fights without losing Integrity. |
| Redline: thermal event | Win a run as REDLINE. |
| Spool: filed correctly | Win a run as SPOOL. |
| Mildew: thriving | Win a run as MILDEW. |
| Solder: it'll hold | Win a run as SOLDER. |
| Afterimage: still there | Win a run as AFTERIMAGE. |
| Rev. 0: shipped | Win a run as REV. 0. |
| The fault | Defeat SESSION 0. |
| Nothing happened | Defeat Y2K. |
| Stack overflow | Crash a fight by triggering more than 1,500 effects with one action. |
| N | See the ending where you answer. |
| The weekend | See the ending where the queue is empty. |
| Y | See the ending where somebody answers. |
| I remain, yours faithfully | See the ending where the date rolls over. |
| No fault found | Defeat a boss without losing Integrity. |
| Low battery | Win a fight with exactly 1 Integrity left. |
| Fits on a floppy | Win a run with 10 cards or fewer in your deck. |
| Disk 1 of 40 | Win a run with 40 cards or more in your deck. |
| Software solution | Finish an act without gaining any hardware in it. |
| Another copy is already running | Fill your RAM with copies of one card. |
| Scrap value | Hold 500 scrap at once. |
| Works on my machine | Win a run with every card in your deck corrupted. |
| Thermal shutdown | Be destroyed by your own Overheat. |
| One careful owner | Look in the recycle bin. |
| Thirty extra lives | Remember an old code. It does nothing. It is good to be remembered. |
