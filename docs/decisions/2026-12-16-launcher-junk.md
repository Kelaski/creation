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
| Turn of the drum | **The finds never pass through the top chamber, the one that fires.** A full drum starts at the grenade right after them and fires the four in a row, one way, as before; after the last shot it stays put, and is turned back to the first while it hangs open. Rejected (all tried the same day): turning the other way on a shot; a shot that turns past both finds | keter: "revert that drum rotating the other wat change", then "dont allow those items to enter the top chamber, as it looks like theyre being fired" | the launcher gets 6 shots: the finds then need another place |
| Seen in a reload one at a time | **At the top as the drum opens**, then it is spun round to the first empty chamber as the hand comes with a grenade; the empties are filled in the order they were fired | keter: "You dont see them in a tactical reload" | — |
| While the drum is shut | **Out of sight, deep in their chambers**; they slide out as it opens. Rejected: level with the drum's back, where the one beside the chamber that fires looks loaded | keter: "it can land on one of the items being in the chamber" | — |
