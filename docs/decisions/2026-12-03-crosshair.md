# Crosshair customisation — decisions

User, 2026-12-03: recommended answer.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Options | **Style** (cross, dot, circle, cross and dot), **colour**, **opacity**, **arm length**, **thickness**, **gap**, **outline** on/off, **centre dot** on/off, **gap follows weapon spread** on/off | User (Q3) | — |
| Where | A **Crosshair** tab in Settings (after Video), with a live preview on top and a Reset crosshair button | Players see the change without starting a match | — |
| Per weapon | **No**: one crosshair for every weapon | User (Q3) | players ask for per-weapon ones |
| Storage | `GameSettings` statics, saved in `settings.cfg` under `[crosshair]`, like every other setting | One settings store | — |
| Applying | Every change bumps `GameSettings.revision`; the HUD's crosshair redraws when it changes | Changes show at once, even from the pause menu mid-match | — |
| Defaults | The old crosshair: white cross, 9 px arms, 2 px thick, 4 px gap, outline, centre dot, gap follows spread | Nothing changes for players who never open the tab | — |

## Open / deferred
- Share codes (copy/paste a crosshair as text): not asked for.
