# Art Bible

## 1. The idea
**Product photography of dead electronics.** Every scene is a tabletop diorama built from late-90s
hardware, shot like a catalogue: one warm tungsten key, one cool window rim, shallow focus, real shadow.
Machines look *handled*: yellowed, sun-faded, stickered, repaired.

What makes a screenshot recognisable at thumbnail size:
1. Beige. Putty and yellowed ABS are the hero colours, not black.
2. Safety orange is the only shouting colour. It means "act here" or "danger".
3. Corruption is **bad printing**: misregistered inks, halftone moire, torn tractor-feed. Never green rain, never RGB neon glitch.

Avoid: purple/cyan neon, rain-slick streets, katakana, hex-grid overlays, glowing circuit lines everywhere,
hooded hackers, chrome lettering, gradient buttons.

## 2. Palette
| Name | Hex | Use |
|---|---|---|
| Putty | `#D8CDB4` | OS chrome, cases |
| Putty light / dark | `#EFE7D2` / `#A69B82` | bevels |
| Yellowed | `#C9A961` | aged ABS, warnings |
| Paper | `#F2EAD6` | card text panel, documents |
| Ink | `#1B1A17` | text, CRT glass |
| Graphite | `#2F3033` | dark plastic |
| Solder mask | `#1F5B46` | PCB, processes |
| Copper / Brass | `#B8693D` / `#B08D4A` | metal, peripherals |
| Safety orange | `#E8632B` | primary action, Heat |
| Oxblood | `#7A2A23` | exploits, damage |
| Steel teal | `#4F7F8C` | utilities, Firewall |
| Phosphor amber | `#FFB347` | CRT text, CPU |
| Phosphor green | `#A7D98A` | healing, Infection only |
| Frost | `#C7D6D8` | cooling region |
| Lavender | `#9A90B5` | dead internet region |
| Misprint magenta | `#C2406F` | Corruption only |

Region key light / fog: motherboard warm 3200K / deep green-black; junkyard low orange dusk / dusty tan;
cooling pale daylight / blue-grey; blackmarket sodium amber pools / brown-black; deadinternet flat overcast
lavender / sepia dither; mainframe white overhead shafts / black, tiny red lamps.

## 3. Material names (the only ones allowed in models)
`putty putty_dark yellowed bone graphite black_glass smoke clear_tint pcb_green pcb_navy copper brass gold_pin
steel dark_steel rust rubber orange oxblood teal paper card_stock ribbon cloth_dark tarp frost ice dust fur keycap
keycap_dark label screen_amber screen_green screen_white led_red led_amber led_green led_white lavender sepia glass
toner magenta`

## 4. Shape language
- Rounded-box industrial design: 90s bevels (6-15 mm at model scale), vents, screw bosses, feet, seams, port cut-outs.
- Every creature starts as a *recognisable device* and gains one animal or human trait. Silhouette first.
- Detail clusters around the face and the working parts; leave calm plastic elsewhere.
- Faces: a screen, a lens, a pair of LEDs, a card slot. Never cartoon eyeballs glued on.
- Character silhouettes: REDLINE = tall leaning tower, open side, big fan. SPOOL = wide, low, reels like shoulders,
  long picker arm. MILDEW = round CRT with drooping growths. SOLDER = tripod bench, lamp head, four arms.
  AFTERIMAGE = thin upright screen, tattered trailing ghost images. REV0 = lopsided bare board frame, mismatched limbs.

## 5. Cards
- Illustration: Blender scene of objects on seamless coloured paper, then a **print pass**: 3 inks, halftone, slight
  misregistration, paper grain. Looks like 1997 shareware boxes and hardware manuals.
- Ink sets: exploit = ink + oxblood + orange. utility = ink + steel teal + putty. process = ink + solder mask + yellowed.
  peripheral = ink + brass + copper. anomaly = magenta + teal + ink, badly misregistered. junk = grey + ink.
- 640x480 webp. One clear subject, off-centre crop, strong shadow, no text except on props.
- Frame: a moulded plastic cartridge with a paper label. Rarity: common = moulded plastic, uncommon = brushed
  steel clip, rare = holographic foil that reacts to tilt.

## 6. Interface: LKG/OS 4.11
- Chunky putty window chrome with 2 px light/dark bevels, dark inset glass for live data, paper for reading.
- Type: **IBM Plex Sans Condensed** for reading, **Departure Mono** for data and titles. Nothing below 18 px at 1080p.
- One orange button per screen. Focus ring is a 3 px dotted ink outline, always visible on controller.
- Motion: windows snap open in 120 ms with a 2-step overshoot; no floaty easing. Everything can be skipped.
- CRT effects only on things that are screens. Text panels are clean. All effects obey the accessibility settings.

## 7. Sound
Relays, drive seeks, dot-matrix heads, key switches, transformer hum, tape transport. Music is slow detuned
FM and tape-worn samples, mechanical percussion, melodies like half-remembered startup sounds.
