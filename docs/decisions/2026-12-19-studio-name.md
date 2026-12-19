# The studio name: ESP Studios

keter, 2026-12-19: "add ESP Studios to the game".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Main menu credit | **"© ESP Studios", small and faint in the bottom right corner**, the twin of the version text bottom left (`VersionLabel.corner_text`). Main menu only. Rejected: a last line in the left column, beside the orange rule under the title, a steel logo plate bottom right | keter picked it from four sketches | there is a studio logo |
| Windows program details | Company "ESP Studios" and copyright "© ESP Studios", written by `tools/stamp_studio.sh` into the release build's copy of the export presets. A build exported by hand from the editor doesn't have them. Rejected: editing `export_presets.cfg` (local to each PC) | Every release gets the name, from any PC | - |
| Linux | Nothing: Linux programs have no company field | - | - |
