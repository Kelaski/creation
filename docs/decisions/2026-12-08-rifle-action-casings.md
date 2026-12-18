# Rifle charging handle and casings — decisions

User, 2026-12-08: "what if when shooting the slider cocked back and ejected the casings, like a real AK, and you had to also use it to reload". Answers: "all recommended except 2 lets have them both the same for now but increase reload time to 2.2s".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| While shooting | The charging handle snaps back and home on **every shot**, within the time between shots, also on the last round before an automatic reload | User | — |
| Handle in the reload | **Automatic**: from empty, the new magazine goes in, then the hand pulls the handle; with rounds left, only the magazine is swapped. Rejected: a key press of its own (slows a fast shooter down), pulling it on every reload | User (recommended) | — |
| Reload time | **2.2 s for both** (was 2.1 s, `weapons/ar.tres`). Rejected for now: a longer empty reload | User (custom) | playtests want running dry to cost more |
| Who sees casings | **Everyone**, from any player's rifle. They bounce, then fade after a few seconds, with a cap on how many exist at once (`Casings` exports: the oldest goes first) | User (recommended) | the frame rate suffers, or the cap shows in big fights |
| Throw direction | **Not forward** (user, 2026-12-08: "i dont think the bullets should just fling foward when ejecting"): out to the right, up a little and slightly back, then they fall (`Casings.throw_velocity`). Rejected: forward and right, as a real AK | User; the exact angle is ours | — |
| How far | **Near the gun** (user, 2026-12-08: "casing seem to eject very far from the gun when shooting from the hip"): your own start where the gun is in the world, not where the Weapon FOV draws it, and come to rest about 1.5 m away at most (was 3). Rejected: starting at the drawn port (at world FOV 120 and Weapon FOV 60 that is far out to the side, off screen) | User; the distance is ours | — |
| Which guns | **The rifle first**; another gun joins by adding its casing's exit point to `WeaponModel.EJECT` | User (recommended) | the look is approved: sniper (on the bolt). The shotgun joined on the pump, `2026-12-15-animation-redo.md` |
| Rollback | Render-only: started by `PlayerEvents.fired` in `Effects`, nothing is sent or rolled back, and casings never block players or shots | Project rule | — |
| Pattern | One `MultiMesh` pool moved by hand, with a short ray for each flying casing. Rejected: `RigidBody3D` casings (physics bodies in the game's space for something only seen) and GPU particles (they can't bounce off the map without a collider for every building) | Cheap: one draw call, and casings at rest cost no rays | — |

## Hip hold

User, 2026-12-08: "the view model is tilted very high". The rifle is held level at the hip (the other guns 3 degrees muzzle up), and its magazine no longer counts when a low Weapon FOV slides the gun up to keep it on screen (`ViewModel._middle`). All of it stays below the crosshair at every Weapon FOV (`view_model_clear_check`).

## Punch per shot

User, 2026-12-08: "Have the shooting feel a bit more impactful, like having the gun punch back a little into the player, like the finals akm".

- Each shot slams the rifle straight back at once, then it eases home before the next (`WeaponModel.PUNCH`): 4.5 cm and 1.4 degrees up at the hip, 3.5 cm and 0.9 degrees aimed, with a small random roll. It was 0.7 cm and 3.8 degrees at the hip: a muzzle flip.
- From the footage in creation-reference (`weapons/akm/games/the-finals`), read by eye: nearly all travel, hardly any rise, most of the way home in about 0.15 s; aimed, the rear sight looks about 1.5 times as wide at the peak. Ours comes home in 0.1 s, as it fires every 0.105 s.
- Only drawn: the aim's recoil and the spread are unchanged. The other guns keep the old kick.
