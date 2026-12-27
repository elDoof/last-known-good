# Textures

Tileable 1024 px PBR sets, grime masks, one noise texture and one environment panorama per region.
Sources and licences for every file: `docs/licenses/assets.csv`.

## How to use a set

Each set has three files:

| File | Contents | Godot slot |
|---|---|---|
| `<name>_albedo.webp` | base colour, sRGB (`source_color` in a shader) | `albedo_texture` |
| `<name>_normal.webp` | OpenGL (Y up) normal, linear (`hint_normal`). Stored as RG only once imported | `normal_texture` |
| `<name>_orm.webp` | R = occlusion, G = roughness, B = metallic, linear | `ORMMaterial3D.orm_texture` |

- In a custom shader, rebuild normal Z from RG, or use `NORMAL_MAP`. Blue is empty after import.
- Tested triplanar with `uv1_triplanar = true` and `uv1_scale` 1.5 on a 0.5 m object.
- "Tint" sets have a light grey albedo. Multiply by the palette colour from ART_BIBLE section 2.
- The `.import` files are part of the asset: VRAM compression, mipmaps and normal-map mode are set there.
  Godot's defaults leave mipmaps off, which shimmers. Do not delete them.

## Sets

| Set | Tint | For material names | Notes |
|---|---|---|---|
| `plastic` | yes | putty, putty_dark, yellowed, bone, graphite, keycap, keycap_dark, orange, oxblood, teal | Fine moulded grain, patchy roughness from handling. The default. |
| `plastic_worn` | yes | same, for flat smooth parts | Smooth, faint scratches, glossier. |
| `painted_metal` | yes | chipped enamel panels | White enamel with large chips to rust. Chips are obvious when tiled, so keep the scale low. |
| `painted_metal_scratched` | yes | crates, tool chests, cabinets | Heavily scratched paint, bare metal shows in the metallic channel. |
| `rusty_enamel` | no | junkyard panels | Off-white paint going orange. |
| `brushed_steel` | no | steel | Horizontal brushing. |
| `dark_steel` | no | dark_steel | Oily, dark, faint pitting. |
| `rust` | no | rust | Rough, almost no metallic. |
| `copper` | no | copper | Soft polish with fine scratches. |
| `brass` | no | brass, gold_pin | Tarnished, colour set to the art bible brass. |
| `rubber` | no | rubber, ribbon | Blue-black, fine speckle. |
| `paper` | no | paper, label, card_stock | Nearly flat. |
| `paper_crumpled` | no | notes, wrapping, dead internet debris | |
| `cardboard` | no | boxes | Faint corrugation. |
| `frost` | no | frost | Crusted, pale blue-white. |
| `ice` | no | ice | Cracked, dark, glossy. Use with some transparency. |
| `tarp` | yes | tarp | Coarse weave. |
| `cloth` | yes | cloth_dark, fur base | Fine dense cloth. |
| `dust` | yes | dust, fur | Matted fleece; reads as felted lint. |
| `concrete` | no | floors | Smooth worn factory floor. |
| `wood_bench` | no | workbench | Dark worn table top. |
| `pcb` | no | pcb_green | Pads, vias, traces, silkscreen. Pads are metallic. |
| `pcb_navy_albedo` | no | pcb_navy | Albedo only. Use it with `pcb_normal` and `pcb_orm`. |

## Masks

Greyscale, linear, white = more of the effect. Blend into roughness first, albedo second.

| File | For |
|---|---|
| `mask_scratches` | bold random scratches |
| `mask_scratches_fine` | hairline scratches on glass and gloss plastic |
| `mask_brushed` | horizontal scuffing |
| `mask_fingerprints` | glass and black plastic. Ridge detail is visible close up |
| `mask_smudge` | water spots and greasy blotches |
| `mask_grunge` | general dirt and yellowing variation |
| `mask_streaks` | vertical grime runs |
| `mask_lint` | hairs, crumbs and dust flecks |

`blue_noise_128.png`: void-and-cluster blue noise, 128 px, tileable, flat histogram, lossless with no mipmaps.
For dithering, halftone and fog banding. Sample with nearest filtering and repeat on.

## Environments

`env_<region id>.hdr`, 1024x512 equirectangular, for a `PanoramaSkyMaterial` used as ambient and reflection.
All six are set to roughly the same brightness (mean luminance about 0.5) with hot lamps capped, so small lights
do not sparkle in reflections. They fill and reflect; the scene still needs its own key light and shadow.
Hide the panorama itself behind a backdrop or fog: it is too low in resolution to look at.

| File | Character |
|---|---|
| `env_motherboard.hdr` | warm timber workshop |
| `env_junkyard.hdr` | heavy cloud with a low sunset |
| `env_cooling.hdr` | pale blue overcast factory yard |
| `env_blackmarket.hdr` | sodium-lit street at night |
| `env_deadinternet.hdr` | flat grey cloud, no ground features. Neutral, so add the lavender with fog or grading |
| `env_mainframe.hdr` | black photo studio with a few hard lamps |
