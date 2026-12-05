# Entropism balloon-castle art

Procedural night painting for the Entropism post: a clear-cut valley shipping
lumber by hot-air balloon to a floating timber city held up by fire.

    python3 render.py                 # 3200x2000 hand-drawn -> assets/entropism/balloon-castle.jpg (~45 s)
    python3 render.py --style clean   # the underlying render, without paint/ink
    python3 render.py --width 1600 --out preview.png --seed 3 --balloons 5000
    python3 demo.py balloons|fire|lumber|sky|camp|castle [out.png] [--seed N]

Needs numpy, Pillow, scipy. `artkit/` is the reusable toolkit:

| module    | what it gives you |
|-----------|-------------------|
| `core`    | `Canvas` (surface + emission buffers, fire lights nearby surfaces), `Sprite`, `Tile` (supersampled vector drawing), noise, blur, tone mapping |
| `fire`    | `flame`, `jet`, `embers`, `smoke` |
| `balloon` | `balloon(D, Style)`, `envelope_sprite`, `Fleet` (cached variants for swarms), patterns and palettes |
| `lumber`  | `log_end`, `log_side`, `log_pile`, `log_stack`, `log_bundle`, `stump`, `conifer`, `snag`, `planked_quad`, `scaffold` |
| `camp`    | `spar_tree`, `derrick`, `sawmill`, `wigwam_burner`, `donkey_engine`, `launch_tower`, `trestle`, `bonfire_logs`, `tent`, `worker`, `lantern_post` |
| `castle`  | `castle(U)` plus its parts: `tower`, `hall`, `tier`, `pier`, `windows` |
| `swarm`   | pinhole `Camera`, `convoy` (balloons along a 3-D path), `cloud` |
| `sky`     | `night_sky`, `cloud_wisps` |
| `handdrawn` | `stylize` and its passes: `warp`, `paint` (layered brush strokes), `hatch`, `ink`, `highlights`, `paper` — works on any image |
| `scene`   | the composition; layout numbers are in a 1600x1000 design space |

Things worth turning in `scene.py`: `n_balloons`, the castle size/position
(`CX, CY, CU`), `camps`, `heroes`, and the `light`/`bloom` lists in `finish`.
`gen_swarm.py` belongs to the older hand-edited SVG version.
