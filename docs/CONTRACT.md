# Technical Contract

The single source of truth shared by engine, content, art, audio and UI. If code and this file
disagree, fix one of them the same day.

Engine: Godot 4.8 at `.tools/godot/Godot.app/Contents/MacOS/Godot`. GDScript, static typing. No addons.

## 1. Layout
```
src/defs/      typed Resource classes (CardDef, EnemyDef, HardwareDef, DiskDef, EventDef, ...)
src/core/      autoloads: Content, Settings, Profile, SaveManager, Audio, Game
src/sim/       pure rules. No Nodes, no autoload access except Content. Headless and deterministic.
src/ui/        kit (widgets, windows, theme), battle, screens
src/stage/     3D battle stage, model rigs, environments, VFX
src/shaders/
data/cards/*.json  data/enemies/*.json  data/hardware/*.json  data/disks/*.json
data/events/*.json data/lore/*.json data/encounters/*.json data/achievements.json data/levels.json
assets/models/{enemies,characters,props,env}/<id>.glb   assets/cards/<card id>.webp
assets/icons/{hardware,disks}/<id>.webp  assets/icons/{status,ui}/<id>.svg  assets/audio/{sfx,music}/  assets/fonts/ assets/textures/
tools/blender/ tools/audio/ tools/sim/   tests/
```
Files stay under 800 lines, functions under 50. Defs are read-only after load. `src/sim` owns mutable
combat state; nobody outside `src/sim` writes to it. UI learns what happened only through events.

Every data file is `{"items":[ ... ]}`. `Content` validates everything at load; `tests/` fails on any
unknown op, status, id, or missing asset.
Textures are imported with mipmaps (`[importer_defaults]` in `project.godot`). Without them small icons look jagged.

## 2. Amounts
Any `n`, `times` or `x` is a number or `{"base":2,"x":1,"per":"heat"}` = base + floor(x * counter).
Optional `"max"`.

Counters: `heat heat_room cpu turn hand_size cards_played exploits_played utilities_played firewall
missing_hp hp ram_used ram_free processes peripherals running draw_size discard_size deleted_size
storage_size infection_total enemies overclocks corrupted_in_hand corrupted_in_deck glitches
hardware_count scrap x_cpu` (CPU spent on an X card) `last_damage` (unblocked damage of the previous
damage op) `last_count` (cards affected by the previous card op) `deck_size cards_drawn
firewall_gained tasks_ended`, plus `self:<status>`, `target:<status>`, `target:firewall`, `target:missing_hp`.

## 3. Ops
Targets: `enemy` (the chosen target; random if none), `all`, `random`, `self`. For enemy moves:
`enemy` = the player, `self` = the mover, `allies` = other enemies, `all_allies` = including itself, `ally` = random other.
Default target: `enemy` for damage and debuffs, `self` for firewall, heal and buffs.

| op | fields | notes |
|---|---|---|
| `damage` | n, times, target, pierce | attack damage, modified by statuses. pierce ignores Firewall |
| `hurt` | n, target, pierce | plain damage, not modified |
| `lose_hp` | n, target | ignores everything |
| `firewall` | n, target | |
| `heal` | n, target | |
| `max_hp` | n | permanent |
| `heat` | n | negative vents |
| `set_heat` | n | |
| `cpu` | n | |
| `cpu_next` | n | next turn |
| `draw` | n | |
| `draw_next` | n | next turn |
| `ram` | n | max RAM, this fight |
| `slots` | n | Storage slots, this fight |
| `status` | id, n, target | n may be negative |
| `multiply_status` | id, x, target | |
| `clear_status` | id or kind (`buff`/`debuff`), target | |
| `spread` | id, target | copy target's stacks of id to all other enemies |
| `detonate` | id, x, target, consume | hurt = stacks * x |
| `discard` | n, mode (`choose`/`random`/`all`), filter | sets last_count |
| `delete` | n, mode, from (`hand`/`draw`/`discard`), filter | sets last_count |
| `retrieve` | from (`discard`/`deleted`/`draw`), n, mode (`choose`/`random`/`top`), to (`hand`/`draw`), filter | |
| `add_card` | card or pool, n, to (`hand`/`draw`/`discard`), upgraded, corrupt, free, volatile | fight-only cards |
| `copy` | what (`choose`/`last_played`/`self`/`random_hand`/`stored`), n, to, free, volatile | |
| `upgrade` | what (`choose`/`random`/`hand`), n | for the fight |
| `corrupt` | what (`self`/`choose`/`random`/`hand`/`draw_top`), n | for the fight |
| `cleanse` | what (as corrupt) | for the fight |
| `cost` | what (`hand`/`random`/`choose`/`drawn`), n, count, until (`turn`/`fight`/`played`) | n = change in cost, count = how many cards (default 1) |
| `play_top` | n | plays top of draw pile at random targets |
| `replay_last` | | replays the last card played before this one |
| `store` | mode (`choose`/`random`), from (`hand`/`discard`) | |
| `run_tasks` | n, kind (`process`/`peripheral`/`any`) | fires every running task's triggers n times, ignoring `every`, `limit` and `if`. Peripherals use a charge |
| `end_tasks` | mode (`choose`/`all`/`random`), then (ops per task ended) | |
| `recharge` | n | all peripherals |
| `install` | card, free_ram | puts a task straight into RAM |
| `mutate` | what (`self`/`random`/`hand`) | reroll cost 0-3 and numbers x0.5-x2 this turn |
| `glitch` | n, good | roll glitches; good = only good ones |
| `scrap` | n | |
| `steal_firewall` | target | |
| `strip_firewall` | target | |
| `scramble` | target | reroll the enemy's intent |
| `execute` | pct, target | kills non-boss below pct Integrity; bosses take 20 hurt instead |
| `random_of` | options: [[ops],[ops]] | |
| `if` | cond, then, else | |
| `repeat` | n, ops | |
| `end_turn` | | |
| `extra_turn` | | once per fight per source |
| Enemy only: `summon` (enemy, n), `steal_scrap` (n), `steal_card`, `lock_card` (n: cards in hand unplayable this turn), `next` (move id), `flee`, `heat` (target enemy), `phase_to` (n) | | |

Filter: `{"type":"exploit"}`, `{"cost":0}`, `{"corrupted":true}`, `{"char":"junk"}`, `{"rarity":"rare"}`.
Pool strings: `exploit utility process peripheral anomaly junk common any zero_cost` (from the current character + shared).

Cond: `{"per":"heat","gte":5}` (also `lte`, `eq`), `{"target_has":"infection"}`, `{"self_has":"stealth"}`,
`{"corrupted":true}`, `{"target_intent":"attack"}`, `{"killed":true}` (previous damage op killed), `{"stored_this_turn":true}`,
`{"overclocked":true}`, `{"chance":0.5}`, `{"not":{...}}`, `{"all_of":[...]}`.

## 4. Triggers
`{"on":"turn_start","ops":[...],"if":{cond},"every":3,"limit":1,"type":"exploit","id":"infection"}`
`every` = every Nth time (counter shown on icon). `limit` = times per turn. `per_fight` = times per fight.
Events: `fight_start turn_start turn_end card_played exploit_hit enemy_killed hit_taken hp_lost
firewall_gained firewall_broken heat_gained heat_vented overheat overclock shuffle card_drawn
card_discarded card_deleted card_retrieved dodge (you Phased a hit) task_started task_ended status_applied status_received card_stored card_loaded
glitch card_corrupted enemy_turn_start` and for enemies also `death ally_death player_card_played phase`.
CPU gained at `fight_start` is on top of the first turn's CPU.
In triggers, `enemy` = the subject of the event if there is one, else random. `trigger_n` counter = the event's amount.

## 5. Passive mods
`{"mod":"cpu","n":1}`. Mods: `cpu ram storage heat_cap cooling draw hand_max damage damage_pct (0.25 = +25%)
first_exploit firewall heat_gain infection (extra per application) charges overclock_cpu overclock_heat
overclock_uses save_uses glitch_good (0.2 = +20 points) corrupt_bonus shop_discount scrap_pct heal_pct card_choices
rest_heal potion_slots max_hp keep_firewall (1 = always) keep_hand cpu_carry`.

## 6. Cards
```json
{"id":"syn_flood","name":"SYN Flood","char":"redline","type":"exploit","rarity":"common","cost":1,
 "target":"enemy","ops":[{"op":"damage","n":4,"times":2},{"op":"heat","n":1}],
 "keywords":[],"up":{"ops":[{"op":"damage","n":4,"times":3},{"op":"heat","n":1}]},"flavor":"Are you there. Are you there."}
```
- `char`: a character id, `shared`, `anomaly`, `junk`. `target`: `enemy` or `none`.
- `cost`: 0-5, `-1` = X, `-2` = unplayable.
- Tasks add `size` (1-3), `triggers`, `mods`, and peripherals `charges`. `on_end` ops fire when the task ends.
- `stored`: triggers active while the card is in Storage. `drawn`: ops when drawn. `held`: ops at end of turn if in hand.
- `up`: shallow overrides. Every non-junk card has one. Upgraded name gets a `+`.
- Rules text is generated from ops by `CardText`, so text is always true. `text` overrides only when the generated line would be unclear, using `{0}`,`{1}` for the numeric amounts in op order.

## 7. Enemies
```json
{"id":"popup","name":"Pop-Up","region":"motherboard","tier":"normal","hp":[18,22],
 "moves":{"nag":{"name":"Nag","ops":[{"op":"damage","n":5}],"say":"Are you sure?"}},
 "ai":{"type":"weighted","weights":{"nag":2,"dup":1},"no_repeat":2,"first":"nag"},
 "triggers":[],"start":[ops],"phases":[{"below":0.5,"say":"...","ops":[],"ai":{...}}],
 "intro":"One line shown on the boss card.","desc":"Database entry."}
```
`tier`: `normal elite boss minion`. ai types: `cycle` (`order`), `weighted`, or `cycle` with `loop_from`.
A move may set `"next":"id"` to force the following move (wind-ups), `"wind_up":true` marks the intent as charging.
Intents are derived from ops: attack (n x times), firewall, buff, debuff, junk, summon, heal, steal, charge, unknown.
Encounters: `{"id","region","pool":"easy|hard|elite|boss","enemies":["popup","popup"],"weight":1}`.

## 8. Hardware, disks
Hardware: `{"id","name","rarity":"starter|common|uncommon|rare|boss|shop|event","char":optional,"mods":[],"triggers":[],
"pickup":[run ops],"on_run":[{"on":"rest|shop|fight_won|card_added|node","ops":[run ops]}],"text":optional,"flavor"}`.
Disks: `{"id","name","rarity","target":"enemy|none","ops":[],"flavor"}`.

## 9. Narrative events
```json
{"id":"lost_ticket","title":"Ticket #4","regions":["any"],"once":true,"req":{},"scene":"terminal",
 "pages":{"start":{"text":"...","choices":[
   {"label":"Close the ticket","hint":"Lose 6 Integrity. Gain a random hardware.","req":{"scrap_gte":20},
    "ops":[{"op":"hp","n":-6},{"op":"hardware","pool":"common"}],"goto":"after"},
   {"label":"Gamble","random":[{"w":50,"ops":[],"goto":"won"},{"w":50,"ops":[],"goto":"lost"}]}]},
  "after":{"text":"...","choices":[{"label":"Leave","goto":"end"}]}}}
```
Run ops: `scrap n`, `hp n`, `hp_pct n`, `max_hp n`, `add_card card|pool n corrupt upgraded`, `remove_card mode n`,
`upgrade_card mode n`, `corrupt_card mode n`, `cleanse_card mode n`, `duplicate_card mode`, `transform_card mode n`
(modes `choose`/`random`), `hardware id|pool`, `lose_hardware`, `disk id|pool`, `card_reward n`, `fight enemies[] reward{scrap,hardware,card}`,
`lore id`, `fragment`, `flag id`.
Req: `scrap_gte hp_pct_lte hp_pct_gte char corrupted_gte flag not_flag hardware deck_gte act act_gte level_gte fragments_gte`.
Hints must state the real cost. `{"hint":"???"}` is allowed only for genuine unknowns.
Scenes: `terminal alley shrine archive machine crowd signal office garden void water door`.

## 10. Lore, achievements
Lore: `{"id","title","kind":"email|log|readme|chat|memo|audio","from","date":"1999-12-31","body","source":"event|boss|elite|random"}`.
Achievements: `{"id","name","desc","stat":"runs_won","gte":1,"hidden":false}` or `"flag":"stack_overflow"`.
Stats: `runs runs_won deaths fights elites bosses cards_played damage max_hit overheats overclocks tasks_started
glitches cards_corrupted cards_stored cards_deleted scrap_earned lore_found cards_seen hardware_seen enemies_seen events_seen
infection_applied hits_phased turns fastest_win max_level endless_loops daily_runs perfect_fights won_<char> beat_<boss id>`.

## 11. Simulation API (`src/sim/combat.gd`, class `Combat`)
```
Combat.new(run: RunState, enemy_ids: Array, seed_value: int)      start()
play_card(uid, target_uid := -1)  can_play(uid) -> String ("" = yes, else reason)
overclock()  can_overclock() -> String   save_card(uid)  load_card(uid)  end_task(uid)
use_disk(slot, target_uid := -1)  resolve_choice(uids: Array)  end_turn()
take_events() -> Array[Dictionary]     preview(uid, target_uid) -> {damage, lost, dodged, lethal}
intent_of(enemy) -> Array of {kind, n, times, name}
phase: "player" "choice" "won" "lost"    choice: {prompt, uids, min, max, zone}
player, enemies, hand, draw_pile, discard_pile, deleted_pile, tasks, storage
cpu cpu_max heat heat_cap ram_max turn
```
Events are dictionaries with `t`. All units are referenced by `uid`; the player is uid 0.
```
turn {side,turn} · draw {uid} · play {uid,target} · discard {uid} · delete {uid} · shuffle · hand_add {uid,from}
pile_add {uid,to} · attack {src,dst,name} · damage {src,dst,n,blocked,hp,fw,kind} · dodge {dst} · heal {dst,n,hp}
firewall {dst,n,fw} · status {dst,id,n,total} · heat {n,total} · overheat {n} · overclock {cost} · cpu {total}
install {uid} · task_fire {uid} · charge {uid,left} · task_end {uid,reason} · store {uid} · load {uid}
hardware {id} · glitch {uid,id,good,text} · corrupt {uid} · death {dst} · spawn {dst,id} · move {src,id,name,say}
phase {src,n,say} · lag {dst} · intent {src} · choice · scrap {n} · region {id} · overflow · win · lose
```
- **Previews are promises.** `CardPreview.of(combat, inst, target)` says what a card does to one enemy: `damage` dealt, `lost`
  Integrity after Firewall, `dodged` hits, `lethal`. `Intents.of(combat, enemy)` says what an enemy will do, looking ahead through
  the enemies that act before it. `tests/test_preview.gd` plays every damaging card and every enemy move and compares.
  An op that changes damage has to be known to both.
- `WhatIf` lets a preview borrow fields of a unit and gives them back afterwards. Looking never changes a fight.
- A dead enemy does not finish its move and does not enter its next phase. Its death triggers still work.
- A card can give one extra turn per fight. Copies made during the fight share it. Disks are not limited.
- `RunFlow` decides the order of a run and `RunOps` carries out event and part effects. Screens and bots both use them.
- A fight is saved when it begins and when it is decided, never in between.

## 12. Models
glTF, metres, Y up, facing +Z after export, origin at floor centre. Normal 1.4-2.0 m tall, elite 2.2-2.8, boss 3.5-5,
characters 1.8. Under 25k triangles (boss 60k). Materials are **names only**: Godot swaps them for shared
materials from `src/stage/stage_materials.gd`. Allowed names are listed in ART_BIBLE section 3.
Animated parts are separate objects whose names start with: `body head jaw eye arm_L arm_R leg_ fan reel
tail_ antenna screen lamp float_ orbit_ cable_ prop_`. Origins sit at the joint. `ModelRig` animates them by the first word of
the name. Parts may be nested. A `prop_` part turns slowly, except these, which have a job: `prop_needle` shows Heat, `prop_barrier`
lifts during an action, `prop_second` and `prop_minute` are clock hands, `prop_key` winds. Empties called `fx_cast` and `fx_hit` mark
where effects start and land. Vertex colours carry baked shading.
Godot looks at `screen*` meshes for the face shader (UV 0-1 across the glass).
