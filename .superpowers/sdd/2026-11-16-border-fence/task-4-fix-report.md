# Task 4 fix wave report
Status: DONE. Items 1-5 implemented via godot-ai MCP.
1. arena_contract_check asserts border.segments == StreetLayout.BORDER_SIDES; ArenaBorder.rebuild push_warns on mismatch.
2. street_props_check: X width tolerance 2% for fence_panel and gate.
3. docs/notes/2026-combat-feel-check.md: motor wall-run entry added.
4. arena_border.gd: `len` renamed `chord`.
5. arena_contract_check: 720 dirs x 6 heights ray check (follow mask MASK_FULL & ~L_PLAYER & ~L_SKY); 4320/4320 rays hit Border first in small, medium, large.
Tests: run_headless.sh arena_contract_check, street_props_check, border_wallrun_check, city_streets_check all RESULT: PASS. Editor suite: 40/40 passed.
