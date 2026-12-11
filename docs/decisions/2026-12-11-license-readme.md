# License and README

User, 2026-12-11: "we need a readme and license so people dont take our fabulous idea" → "lets do recommended for now".

| Question | Decision | Rejected | Revisit if |
|---|---|---|---|
| License | **All rights reserved** proprietary notice in `LICENSE`: viewing (and forking on GitHub, per GitHub's terms) only. No copying, modifying, redistributing or reuse without written permission. Official release builds may be played for personal, non-commercial use. Third-party parts (netfox, GodotSteam, godot-ai, fonts, `.claude/skills`, Godot) keep their own licenses, listed in `LICENSE` | MIT, GPL, Creative Commons: all grant reuse and redistribution. Source-available "look but don't sell": weaker and fuzzier | the user wants contributors or wants to open source it |
| Repo visibility | **Stays public** for now | Private: the auto-updater (`2026-12-04-auto-update.md`) downloads releases from this repo without signing in, so going private needs releases moved first (best option: a public releases-only repo such as `Kelaski/creation-releases`) | the user wants it private |
| README | Player-facing: what the game is, how to download and update, what it's built with, and the license summary. No internal tooling, PC names or workflow details | — | — |

Note: a license protects the code and assets, not the game idea itself.
