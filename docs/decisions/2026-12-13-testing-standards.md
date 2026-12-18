# How tests are run — decisions

keter, 2026-12-13, in the project review ("How tests are run and more. I want absolutely everything
to be covered"). Round 6 answers: "all recommended". Nothing here is built yet.

Where things stood: 119 headless checks and the main net checks run in GitHub Actions on every PR
and on main and dev (`headless-checks.yml`), but nothing made a PR pass before merging; pictures
(art, HUD, menus) were screenshot tools run by hand; the performance probe
(`tests/tools/run_perf_check.sh`) only reported; players' crashes and errors never reached keter.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Enforcing the checks | **GitHub blocks merging a PR into main until its checks pass** (branch protection on main with the headless and net jobs required); docs-only PRs stay exempt. As built: GitHub waits forever for a required check that never starts, so the workflow now runs on every PR and one job, `checks passed`, reports; it passes at once when only docs changed, and it is the only check main requires. Rejected: trusting each thread to look | keter (recommended). Common practice; a red PR can no longer be merged by mistake | the checks become flaky enough to block good PRs |
| Pictures of the HUD and menus | **Compared automatically against approved reference pictures at 1920x1080**, on the PC (needs a graphics card, so not in GitHub Actions). A changed picture is flagged for keter to approve; approving replaces the reference. Rejected: the same for 3D art (lighting changes would flag everything; art stays judged by eye from the shot tools) | keter (recommended) | — |
| Performance | **The small-map probe runs before every release and dev build; more than 10% slower than the last release stops the publish** unless keter says "publish anyway". The baseline is kept per PC. Rejected: a fixed fps target (depends on whose PC runs it) | keter (recommended) | a minimum PC is named: add a fixed floor for it |
| Crash and error reports | **A "Report a problem" button** that saves the log and a short description to a file the player sends to keter. Rejected: automatic reporting to an online service (a third-party account and privacy questions for a game among friends) | keter (recommended) | the game goes to a wider public |

## Kept as it is
- Custom headless check scenes (`tests/headless/`, `tests/tools/run_all_headless.sh`) instead of a test framework: they run the real game code, in parallel, in the cloud and on the PC.
- Net checks only through `tests/tools/run_net_check.sh`; the two-PC Steam match tool run by hand.
- Run only the checks a change touches while working; the full set runs in GitHub Actions.

## Open / deferred
- A launch test of the Linux build (no Linux machine yet; `2026-12-03-releases.md`).
- Long bot matches as a soak test, once the bot PRs are merged.
