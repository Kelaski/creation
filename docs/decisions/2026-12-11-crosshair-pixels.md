# Crosshair on whole pixels, reload ring options — decisions

User, 2026-12-11: "make the reloading indicator around the crosshair customizable, also crosshair
customization has had some issues with uneven outlines and such so look into fixing that and making
it match with resolution so a crosshair looks the same on every screen."

The cause: the crosshair was laid out in UI units, and one is 1.36 screen pixels at 1080p, 1.61 at
1440p and 2.06 at 4K. Edges fell between pixels (a 1-unit outline came out 1 or 2 pixels wide, side by
side), and since the UI grows slower than the screen, the crosshair got smaller on bigger screens.

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Size | **A share of the screen's height**, rounded to whole pixels (`Crosshair.unit_for`) | Fixed pixels (tiny at 4K); the UI's scale (the bug) | — |
| What a setting of 1 means | **1.36 pixels at 1080p**, what it was: saved crosshairs and share codes keep their size at 1080p. The sliders no longer say "px" | 1 pixel at 1080p (every saved crosshair and code would change or need converting) | — |
| UI scale setting | **Doesn't change the crosshair** any more | Scaling both | players ask |
| Layout | Built out from the middle block in whole pixels, so it is symmetric at any thickness; fill and outline are painted as rects that never overlap, so a faint crosshair has no dark corners | Antialiasing the edges (blurry arms) | — |
| Hit marker, scope lines and dot | **Drawn the same way**, so they stay in proportion to the crosshair | — | — |
| Reload ring options (**assumed** set) | Settings > Crosshair > Reload ring: on / off, fills or empties, distance from the crosshair, thickness, opacity, background, outline, own color. The preview runs a pretend reload | A fixed ring size (a dynamic crosshair would open into it) | the user wants other options |
| Share codes | The ring still isn't in them (old codes keep working) | A longer code | players want to share rings |

Checks: `crosshair_check` (every style, four resolutions); pictures with `tests/tools/crosshair_shots`.
