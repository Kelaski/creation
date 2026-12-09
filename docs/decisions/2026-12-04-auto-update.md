# Auto updater and version label — decisions

User, 2026-12-04: "Create an auto updater that checks the github for a new version and prompts the user if they want to update at game launch. Also show the version number in the bottom left of users games."

Builds on `2026-12-03-releases.md` (numbered date tags, `version.txt` in every archive).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What "update" does | **Downloads and installs in place**: this platform's archive from the latest release, unpacked to `user://update/new`, then a helper script (`apply.cmd` on Windows, `apply.sh` on Linux) waits for the game to close, copies the files over the game's folder, starts it again and deletes the download. Rejected: only opening the download page | User asked for an auto updater; a running game can't overwrite its own files, so a helper finishes after it closes | the game ships on Steam (Steam updates it instead) |
| When it asks | **At launch**, from Main, in exported builds with a `version.txt` only. Never in the editor, the checks (no version.txt) or headless servers | **Assumed**: one check a launch, no nagging mid-session | — |
| Which release | GitHub's "latest" release (`api.github.com/repos/Kelaski/creation/releases/latest`), offered if its tag is newer than this build's (numbers compared, so .10 beats .9). Drafts and prereleases are never offered (the dev test client follows dev prereleases instead: `2026-12-09-dev-channel.md`) | — | — |
| The prompt | Its own layer over every screen: "Update available: TAG", "You have TAG", the patch notes (whole, in a scroll box since 2026-12-09; was the first 700 characters), **Update now** / **Later**, then a download bar. Later asks again next launch (nothing remembered) | User (prompt); wording and **no "skip this version"** **assumed** | players want to skip a version |
| Safety | Downloads only from this repo's release URLs (`github.com/Kelaski/creation/releases/download/<tag>/`) over HTTPS; a download without a `version.txt` isn't installed; zip paths with `..` are refused. Requests carry a generic `User-Agent: creation-updater` | — | — |
| Can't install | If there's no build for the platform or the game's folder can't be written (e.g. under Program Files), the button becomes **Open download page** | — | — |
| Failures | No network or GitHub down: no prompt, the game goes on. A failed download or unpack says so in the prompt, with Close | — | — |
| Linux | Unpacks with the system's `tar`; the helper keeps the binary executable. **Not tested on Linux** (no Linux machine here) | — | a Linux machine is available |
| Version label | **Bottom left of every screen**, menus and matches: the release tag (`v2026.12.04.2`), or "dev build" without a version.txt. 12 px, faint, never takes a click (`VersionLabel`) | User | — |
| Test flag | `--update-accept` (after `--`) takes the update without asking, for the end-to-end test | — | — |
