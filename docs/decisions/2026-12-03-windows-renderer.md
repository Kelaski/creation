# Windows renderer — decisions

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Windows rendering driver | Direct3D 12 (keep) | On the RTX 5060 Ti at 2560x1440 it draws the small arena in 1.78 ms a frame vs Vulkan's 2.21 ms (GPU 1.61 vs 1.90 ms; `creation.exe -- --warmup-probe`). Godot's Windows default since 4.6, chosen there for driver stability. | AMD/Intel players report problems, or players often move/reinstall the game |
| First-draw stall | Accepted, hidden under the Loading cover by the map warm-up | D3D12 has no Godot-side pipeline cache; the driver's cache is tied to the game's folder, so a build's first launch in a new folder stalls ~1.8 s. An in-place update keeps it warm (tested: 129 ms after overwriting a warmed build). | an auto-updater that installs to a new folder per version |

## Notes
- Shader baking (export presets `shader_baker/enabled`) did not shorten the stall: shaders were already cached; the time is pipeline creation in the driver. **Turned off (2026-12-10)**: the presets keep it disabled and `tools/release.sh` exports `--headless` again (no Godot window per export).
- Vulkan would keep Godot's own pipeline cache in `user://vulkan/` across folders and builds (tested across folders only).
- OpenGL (Compatibility renderer) was measured too and rejected: 3.46 ms a frame (1% worst 7.30 ms) vs Direct3D 12's 1.78 ms, and a 15.9 s first map draw on a fresh launch (0.39 s after).
