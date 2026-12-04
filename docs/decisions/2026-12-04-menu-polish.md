# Menu scrolling, US English, debug stats toggle — decisions

User, 2026-12-04: "Make the scroll wheel not interact with menu sliders, as it makes an issue when scrolling through the menus. We are also using US English only. Lastly, make the debug stats a menu toggle which is off by default."

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Wheel over a slider | **Scrolls the page and never changes the value**: sliders ignore the wheel (`Slider.scrollable = false`). A number box drops its focus on a wheel event (otherwise a focused box steps its value), so the wheel scrolls the page there too | User | — |
| Spelling | **US English everywhere**: game text, code names, comments, docs, tests ("Center on you", "Color", "YOUR COLOR", meters, gray). No settings keys changed, so saved settings still load | User | — |
| Kept British | Mesh names inside the Blender generator scripts (`assets/source/**/*.py` strings, e.g. "kerb", "tyre"): they name exported meshes that the import scripts map, so renaming them needs a regeneration in Blender. Their comments are US English | Changing them without regenerating would break the models | the next regeneration of those props |
| Debug stats | Off by default, a setting with F3 as its shortcut (`2026-12-03-debug-stats.md`) | User | — |
