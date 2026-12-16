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
| Turn of the drum | **A shot turns the drum the other way than before, and loading one at a time turns it back**, starting at the chamber fired last. The finds then sit in the drum's upper half as the last grenade goes in and after a whole reload, and never come under the barrel. Rejected: the old way round, which left them at the bottom, behind the ammo bar and the hand | keter: "You dont see them in a tactical reload" | the launcher gets 6 shots: the finds then need another place |
