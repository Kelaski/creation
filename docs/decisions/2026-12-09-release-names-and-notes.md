# Release archive names and scrolling patch notes — decisions

User, 2026-12-09: "change the release folders themselves to just say auto update instead of the release version, but keep github showing the versions. also make the patch notes in game scrollable."

Builds on `2026-12-03-releases.md` and `2026-12-04-auto-update.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Folder and archive names | **`creation-auto-update`** for the archive's top folder, and `creation-auto-update-windows.zip` / `creation-auto-update-linux.tar.gz` for the downloads (Windows' Extract All names its folder after the zip, so the zip name changes too). Rejected: keeping the version in the file names | The game updates itself in place, so a folder named after the version it was first downloaded at goes stale | — |
| What keeps the version | The GitHub release tag and title (`v2026.12.10.1 (Dec 10, 14:05)`), `version.txt` in the build and the in-game corner label | User: "keep github showing the versions" | — |
| Older builds | Still update: the updater matches a download by its `-windows.zip` / `-linux.tar.gz` ending under the release's own `releases/download/<tag>/` URL and drops the archive's top folder, whatever its name | — | — |
| Exact name | `creation-auto-update` **assumed** from "just say auto update" (lowercase, no spaces, like the old names) | — | the user wants other wording |
| Patch notes in the prompt | **Whole notes**, Markdown bold marks dropped, in a box as tall as the text up to 320 px (or 45% of a short window), then it scrolls; never sideways. "You have TAG." stays above the box. Rejected: a longer character cut | User asked for scrolling; nothing is lost | — |
