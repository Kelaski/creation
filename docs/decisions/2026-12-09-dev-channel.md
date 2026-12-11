# Dev test channel — decisions

User, 2026-12-09: "is it possible to make a dev branch like other games do, so i can have things i
want to test with other people pushed and released on there with a separate test client that will
update with it". Shape agreed with the user: GitHub prereleases (a Steam beta branch was rejected:
the game still runs on Valve's shared test app 480). All picks below are the recommended answers
("all recommended", "recommended").

**How the `dev` branch is made was replaced by `2026-12-11-dev-rebuild.md`** (`dev-add` and
`dev-reset` are gone); everything else here stands.

Builds on `2026-12-03-releases.md`, `2026-12-04-auto-update.md` and `2026-12-09-release-names-and-notes.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What a dev build is built from | (Replaced, see `2026-12-11-dev-rebuild.md`.) **A long-lived `dev` branch**: main plus the PRs being tested, merged in with `tools/release.sh dev-add <branch>`. After each live release it is reset to main (`dev-reset`). Rejected: building whatever branch or PR is named each time | How other games run a test branch; several unmerged PRs can be tested together | — |
| Tags | **`dev-v2026.12.10.1`**, GitHub **prereleases**, with their own counter per day. Release title `DEV dev-v… (Dec 10, 14:05)`. Rejected: `v2026.12.10.1-dev` sharing the live counter | A dev build can never be mistaken for a live one | — |
| What testers see | Corner label **"DEV v2026.12.10.1"**; the window title is the game's name plus " DEV" (`The Poop Game DEV`) | — | the game is renamed |
| Dev and live together | **Never in the same lobby**: GameVersion is the tag, so dev builds match only the same dev build | The version gate already works so; a dev build with changed netcode would desync live players | — |
| Dev patch notes | **Written for each dev build from the commits since the last one** (`tools/release.sh dev-notes`), passed to `dev-publish`. `unreleased.md` stays for live releases only. Rejected: a `dev.md` each PR adds to | No per-PR bookkeeping; dev notes are throwaway | — |
| Test client's user data | **Its own folder**: the dev archive carries an `override.cfg` beside the game that sets `application/config/name` to `<name> DEV`, so Godot keeps its data in `app_userdata/<name> DEV` and titles the window so (checked on 4.7.2: an `override.cfg` beside an exported game's binary is read). On its **first launch it copies the live client's top-level user files** (settings and keybinds, loadout, player color, spray, lobby settings, bans) once, never over a file it already has; logs and the updater's folder stay behind (`DevChannel`, run first thing in `Lobby._ready`, the first code that reads user data). Rejected: starting fresh, or sharing one settings file | Testers keep their sensitivity and binds; nothing a dev build writes can break the live client | — |
| First install | **Download `creation-dev-windows.zip` / `creation-dev-linux.tar.gz` from a dev prerelease** and unzip it into its own `creation-dev` folder next to the live one; after that it updates itself. Rejected (for now): a "Switch to dev build" button in the live client | Simple; the live install is never touched | testers find the download step too fiddly |
| What the test client updates to | **Only dev builds**: it lists the repo's releases (`/releases?per_page=30`, since "latest" never names a prerelease) and takes the newest non-draft dev prerelease newer than itself. The live client still asks for "latest" and never takes a prerelease or a dev tag. Rejected: whichever is newer, dev or live | With the alternative a live release would quietly turn the test client into a live one | — |
| When a dev build is published | **Only when the user says so**, like live releases | User's standing rule | — |

## Commands (`tools/release.sh`)
- The branch itself: `tools/dev_branch.sh` (`2026-12-11-dev-rebuild.md`).
- `dev-notes` lists the commits on `dev` since the last dev build.
- `dev-build` builds `origin/dev` without publishing; `dev-publish <notes.md>` rebuilds dev, waits for its checks, builds, tags and creates the prerelease.

## Open / deferred
- Linux test client not launch-tested (no Linux machine), as for live builds.
