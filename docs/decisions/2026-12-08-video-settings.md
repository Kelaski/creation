# More video settings — decisions

User, 2026-12-08: "Add some more video settings." Grilled with recommended answers; keter: "recommended".
Builds on `2026-12-02-settings-pause.md` (Video tab) and `2026-12-02-lobby-stutter-linux-settings.md` (frame cap slider).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Added settings | **Anti-aliasing, upscaler, window mode + monitor, brightness, glow, ambient occlusion (SSAO)** | Largest gains in looks and performance; SSAO adds depth to the cartoony buildings | — |
| Left out | **Render distance** (fog sets the view distance; changing it changes fairness) and an **"Ultra" tier** (SDFGI, SSIL, SSR, FSR 2 as native AA). DLSS / ray tracing need NVIDIA's Godot fork, which would put netfox, GodotSteam and D3D12 at risk | User skipped Ultra | the game is done and a high-end tier is wanted |
| Anti-aliasing options | Off, FXAA, SMAA, MSAA 2x + FXAA, MSAA 4x + FXAA, TAA. **Default MSAA 2x + FXAA** | Clean edges with little blur; TAA softens and smears fast motion | — |
| Upscaler | Bilinear (default), AMD FSR 1, AMD FSR 2. FSR 2 turns TAA off (it is temporal already) | Sharper than bilinear when render scale is under 100% | — |
| Window mode | **Windowed, Borderless fullscreen, Exclusive fullscreen** replaces the Fullscreen toggle; an old file's Fullscreen loads as Borderless. **Monitor**: Automatic (default) or a screen | — | — |
| Quality preset | **Low / Medium / High / Custom** sets shadows, AA, SSAO and glow. Low: low shadows, FXAA, no SSAO, no glow. **Medium (default)**: medium shadows, MSAA 2x + FXAA, low SSAO, glow. High: high shadows, MSAA 4x + FXAA, high SSAO, glow. Any other combination shows Custom; it is derived from the values, not stored | Fewer clicks on weaker PCs | — |
| Gameplay edge | **No setting gives one**: shadows keep Low as their floor (no Off), no fog toggle, brightness capped at 80-120% (applied after tone mapping, so the time of day still reads) | Fairness | players ask for more range |
| Where it applies | `VideoQuality` (ui/settings/video_quality.gd) sets the root viewport and every WorldEnvironment in group `graphics_env` (the arena's TimeOfDay joins it). Render-only, outside rollback | — | — |

## Menu wording (keter, 2026-12-08: "keep settings and wording similar to how people are familiar with")
Display mode (Windowed / Borderless windowed / Fullscreen = exclusive), Monitor, V-Sync, Frame rate limit (0 = unlimited),
Graphics preset, Shadow quality, Anti-aliasing, Ambient occlusion, Bloom (Godot's glow), Render scale, Upscaling (Off / AMD FSR 1.0 /
AMD FSR 2.2), Brightness. Setting keys in `settings.cfg` are unchanged.

## Open / deferred
- The minimap camera's own Environment does not take these settings (it is a flat overhead view).
