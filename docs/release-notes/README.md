# Release notes

- `unreleased.md`: patch notes for the next release. Every merged player-facing change adds one short line under **New**, **Changed** or **Fixed** (US English, written for players, no internal names).
- `<tag>.md`: the notes each release shipped with.

`tools/release.sh publish` uses `unreleased.md` from the commit it builds (unless given another notes file), drops empty sections, saves the notes as `<tag>.md` and resets `unreleased.md`, then pushes that commit to `main` when `main` is still the released commit. The in-game updater shows the whole notes in a scroll box, so keep lines short and most important first.
