# Release notes

- `unreleased.md`: patch notes for the next release, written once at release time from the "## Release notes" sections of the merged PRs. Branches never edit it. Each player-facing change has one short line there under **New**, **Changed** or **Fixed** (US English, written for players, no internal names).
- `<tag>.md`: the notes each release shipped with.

`tools/release.sh publish` uses `unreleased.md` from the commit it builds (unless given another notes file), drops empty sections, saves the notes as `<tag>.md` and resets `unreleased.md`, then pushes that commit to `main` when `main` is still the released commit. The in-game updater shows the whole notes in a scroll box, so keep lines short and most important first.
