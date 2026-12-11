# Dev branch rebuilt from labeled PRs — decisions

User, 2026-12-11: "ignoring my rules, how should the dev version be handled", "sure" to the proposal
of a rebuilt branch, then "all recommended" to the four open questions. Replaces how the `dev`
branch is made in `2026-12-09-dev-channel.md`; tags, the test client and its data stay as they are.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What `dev` is | **Rebuilt from scratch: main plus every open PR labeled `on-dev`**, lowest number first, by `tools/dev_branch.sh`. Threads never merge into or push to `dev`; the next rebuild would drop it. Rejected: the long-lived, hand-merged `dev` | Three threads merging at once raced each other and had to keep syncing main; a rebuilt branch can't drift, and a merged PR leaves by itself | — |
| Who decides what is on it | **The user, per PR** (unchanged): "merge dev" = `dev_branch.sh on <pr>`, "take it off dev" = `off <pr>` | Controls what testers get | — |
| When it rebuilds | **On "merge dev" / "take it off dev", and right before a dev build.** Rejected: on every push | No constant rebuilds while threads work | — |
| New commits on a PR that is on dev | **Go in at the next rebuild.** Rejected: freezing the PR at the approved commit | Fixes reach testers | half-done work keeps reaching testers |
| Two PRs conflict in code | **Fixed once, and the fix is saved and reused** by later rebuilds on any PC (git rerere, kept on the `dev-fixes` branch). A new conflict stops the rebuild and leaves `dev` as it was. Rejected: fixing it in one of the PRs | That PR would carry the other's code and couldn't go to main alone | — |
| Checks | **The GitHub checks run on `dev`; `dev-publish` waits for them and stops if they fail**, unless the user says "publish anyway" (`--anyway`). The branch itself updates either way. Rejected: a hard block | Testers don't get a broken build by accident | — |
| When a dev build is published | **Only when the user says so** (unchanged) | User's standing rule | — |

## How it works
- `tests/tools/check_times.txt` merges as a union (`.gitattributes`): both sides' lines are kept, so it never conflicts.
- A clash in `unreleased.md` never stops a rebuild: dev builds have notes of their own.
- A PR stacked on another PR only goes on dev together with the one below it.
- PRs that break each other without a conflict (one changes a function another calls): edit any file in the clone after a finished rebuild and run `fix`. The edits are kept as one patch per file (`extra/` on `dev-fixes`) and applied at the end of every rebuild; one that no longer fits is left out with a warning.
- A conflict without text (a deleted or binary file, such as a `.glb` two PRs regenerate) can't be saved; one of the PRs has to change.
- `dev-notes` finds the last dev build by its tag's date: no dev tag is in a rebuilt branch's past.
- `tests/tools/test_dev_branch.sh` tests all of this on a throwaway repo.
