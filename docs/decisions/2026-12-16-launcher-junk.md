# Finds in the launcher's spare chambers — decisions

keter, 2026-12-16: "Since the grenade launcher has 2 extra shots, lets fill them with random items that
would fit in there, and each reload randomizes whats in there". The drum has six chambers, the magazine 4.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Which finds | **All twelve sketched**: soda can, rat, water bottle, maraca, cat, frog, rubber duck, eight ball, corn cob, light bulb, toilet roll, garden gnome | keter | more ideas turn up: add a part to `junk.py` and its name to `WeaponModel.JUNK` |
| How they sit | **Poking out of the drum's back, pushed in and squeezed as it shuts.** Rejected: level with the drum's back all the time | keter ("B") | — |
| What they do | **Just looks**: still 4 grenades, never fired. Rejected: something you can shoot | keter | — |
| When they change | **Only on a whole reload from empty**: the old two fall out with the empties, the new two come on the loader plate. Rejected: on every reload | keter | — |
| Other players | They see the same two. Both are worked out from the player's id and the reload count, so nothing new is sent; someone who joins late sees another pair until that player's next whole reload | follows from "others see what you see" (12-15) | it bothers someone |
| Turn of the drum | **One way only, as before the finds, and it skips their two chambers**: the shot before them turns the drum three chambers on, straight to the next grenade. Rejected (tried the same day): turning the other way on a shot and back while loading | keter: "revert that drum rotating the other wat change, also when shooting have the drum skip over those 2" | the launcher gets 6 shots: the finds then need another place |
| Seen in a reload one at a time | A full drum always rests so that **its first shot is the one that skips**: the chamber fired first lies right before the finds, so they hang at the top as the drum opens. Loading goes in firing order, and the drum turns on to that place again as it shuts | keter: "You dont see them in a tactical reload" | — |
| While the drum is shut | **Out of sight, deep in their chambers**; they slide out as it opens. Rejected: level with the drum's back, where one shows right beside the chamber that fires after a full drum's first shot and looks loaded | keter: "it can land on one of the items being in the chamber" | — |
