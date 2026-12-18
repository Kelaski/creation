# Godot 4.8, and a separate render thread in our own build

keter, 2026-12-18: 200 fps on their PC isn't enough; "if we patch it out i think we should update to 4.8".

| Topic | Decision | Why |
|---|---|---|
| Engine | **Godot 4.8** for everyone: editors, checks, releases | Patching an engine we are about to leave is wasted work |
| Render thread | **On in the Windows release build only**, set by `tools/release.sh` | The game is CPU-bound; drawing on its own thread gave about 50% more fps. Godot's editor can't use it |
| Engine fixes | **Our own release template**: official 4.8 plus two fixes (`tools/engine/patches`), built by `tools/engine/build.sh` | Without 126394 the game can freeze for good, without 125324 text uploads race the renderer. 126394 is merged for Godot 4.9 |
| Rejected: the official engine with the render thread on | Not shipped | The freeze is confirmed on 4.7.2 and 4.8 |
| Rejected: a patched editor on every PC | Not needed | Only a running release uses the setting |

- No template on the PC that builds the release: it uses the official engine and draws on the main thread.
- Linux stays on the official engine for now.
- Drop the patches and the template once the official version has both fixes.
- `--render-thread separate` after the Godot executable turns it on for a test run.
- Godot 4.8 toggles fullscreen on Alt+Enter by itself.
