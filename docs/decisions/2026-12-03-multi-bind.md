# Multi-key bindings — decisions

User, 2026-12-03: recommended answer ("2 slots per action").

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Slots | **2 per action** (Primary, Secondary), keyboard or mouse in either | User; covers "Space or mouse wheel to jump" without a long list | someone wants 3+ |
| Editing | Click a slot, then press a key or mouse button (Esc cancels). Right-click or Delete on a slot clears it; Delete while a slot waits clears it too | User | — |
| Clash | The key moves: the other action (or the action's other slot) loses it, and a line under the help names it ("E moved from Ability to Jump."). An action can be left unbound | User; replaces the old swap, which made no sense with two slots | playtests leave people unbound by accident |
| Reset | "Reset bindings" stays and clears the note | User | — |
| Storage | `[bindings] action = "key:69\|mouse:4"`, one entry per slot, empty for a clear slot; only rebound actions are written. An old one-binding file loads into the first slot | Keeps old settings files working | — |
| Code | `GameSettings.slots / bind_slot / clear_slot`; still one InputMap action per action, so nothing that reads input changed | No change for PlayerInput or other readers | — |
