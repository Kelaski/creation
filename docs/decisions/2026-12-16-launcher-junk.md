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
| Turn of the drum | **Like a real revolver: it only ever turns on, one chamber per shot, and rolls on past both finds in one go when it reaches them.** They pass the barrel in sight, are never stopped at and never fired. Shut, they stay in plain sight, level with the drum's back (until 2026-12-18 they sank out of sight at rest; keter: "there is also this issue with the trash becoming invisible in the launcher"). One at a time: it opens as it was, the empties drop, it spins on to the first empty chamber and clicks on after each grenade, once round in all. A whole reload does not turn it. Rejected (all tried the same day): turning backwards, turning to show the finds first, keeping them from ever passing the barrel | keter: "allow the items to be rotated through the chamber, just skipped and not fired" | the launcher gets 6 shots: the finds then need another place |
