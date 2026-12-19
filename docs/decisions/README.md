# Decisions index

Every decision file, by area, newest first inside an area. Read the area you are working in before
asking or proposing anything; a later file wins over an earlier one where they differ. Files marked
*(has replaced rows)* say inside which of their rows a later file replaced. Add a new file's line here
in the same commit.

## Project process, releases and testing
- [`2026-12-13-workflow`](2026-12-13-workflow.md): Workflow (sketch first, worktrees, build order); the order itself is in [`docs/roadmap.md`](../roadmap.md)
- [`2026-12-13-testing-standards`](2026-12-13-testing-standards.md): How tests are run
- [`2026-12-13-balance-performance-process`](2026-12-13-balance-performance-process.md): Balance, playtests and the performance target
- [`2026-12-11-license-readme`](2026-12-11-license-readme.md): License and README
- [`2026-12-11-dev-rebuild`](2026-12-11-dev-rebuild.md): Dev branch rebuilt from labeled PRs
- [`2026-12-10-dev-balancing`](2026-12-10-dev-balancing.md): Dev balancing panel
- [`2026-12-09-release-names-and-notes`](2026-12-09-release-names-and-notes.md): Release archive names and scrolling patch notes
- [`2026-12-09-dev-channel`](2026-12-09-dev-channel.md): Dev test channel *(has replaced rows)*
- [`2026-12-06-pc-check-tools`](2026-12-06-pc-check-tools.md): PC-side check tools: two-player visual check and performance check
- [`2026-12-04-auto-update`](2026-12-04-auto-update.md): Auto updater and version label
- [`2026-12-03-releases`](2026-12-03-releases.md): Public repo and releases

## Art direction, style and models
- [`2026-12-18-occlusion-culling`](2026-12-18-occlusion-culling.md): Occlusion culling on the small map (tested, no frame rate gain, left off; no triangle trimming)
- [`2026-12-18-small-map-asset-redo`](2026-12-18-small-map-asset-redo.md): Small map asset redo (one at a time, what stays, versions, accurate lights)
- [`2026-12-19-player-visibility`](2026-12-19-player-visibility.md): Players stand out (rim light, brighter bodies, lime instead of cocoa)
- [`2026-12-18-grenade-blast`](2026-12-18-grenade-blast.md): The grenade's blast (cartoon fireball, almost no smoke)
- [`2026-12-18-motion-trails`](2026-12-18-motion-trails.md): Motion trails on the bat, dash, Warp and grenade (clean ribbon)
- [`2026-12-18-lighting-look`](2026-12-18-lighting-look.md): Lighting look A (saturation and contrast per time of day, Godot 4.8 extras off)
- [`2026-12-13-art-direction`](2026-12-13-art-direction.md): Art direction
- [`2026-12-13-weapon-rebuilds`](2026-12-13-weapon-rebuilds.md): Weapon rebuilds, one at a time (shader, wear, hollow parts)
- [`2026-12-11-selfie-statue`](2026-12-11-selfie-statue.md): Selfie statue
- [`2026-12-10-ak-red-dot`](2026-12-10-ak-red-dot.md): AK red dot sight
- [`2026-12-08-style-kit`](2026-12-08-style-kit.md): Shared Blender style kit
- [`2026-12-08-rifle-action-casings`](2026-12-08-rifle-action-casings.md): Rifle charging handle and casings
- [`2026-12-08-player-animations`](2026-12-08-player-animations.md): Player animations *(has replaced rows)*
- [`2026-12-08-day-night-cycle`](2026-12-08-day-night-cycle.md): Day/night cycle during a round
- [`2026-12-07-player-model-hitboxes`](2026-12-07-player-model-hitboxes.md): Player model and per-part hitboxes (2026-12-07) *(has replaced rows)*
- [`2026-12-06-hider-cloak`](2026-12-06-hider-cloak.md): Hider cloak look
- [`2026-12-06-art-audit`](2026-12-06-art-audit.md): Small-map art audit (glass, skylights, smooth shading)
- [`2026-12-05-ability-effects`](2026-12-05-ability-effects.md): Ability effects (Warp, Phantom, Hider, Interlink) and sound gaps
- [`2026-12-04-ability-models`](2026-12-04-ability-models.md): Ability models
- [`2026-12-03-view-hands`](2026-12-03-view-hands.md): First-person hands
- [`2026-12-03-sprays`](2026-12-03-sprays.md): Sprays
- [`2026-12-03-player-colors`](2026-12-03-player-colors.md): Telling players apart (colors and name tags) *(has replaced rows)*
- [`2026-12-02-weapon-models`](2026-12-02-weapon-models.md): Weapon models
- [`2026-11-26-visual-pass`](2026-11-26-visual-pass.md): Visual pass (sky, time of day, glass, holes, textures)

## Aiming, view and camera
- [`2026-12-16-launcher-junk`](2026-12-16-launcher-junk.md): Random finds in the launcher's two spare chambers
- [`2026-12-19-realistic-ragdolls`](2026-12-19-realistic-ragdolls.md): Ragdolls with fading muscles, pushed where they were hit, one-way elbows, loose hands and feet
- [`2026-12-17-body-animations`](2026-12-17-body-animations.md): Body clips in rounds, ragdoll deaths that explode, the jerk when hit, launcher and bat stances
- [`2026-12-15-animation-redo`](2026-12-15-animation-redo.md): Every gun and body animation redone, others see what you see, draw and inspect *(has replaced rows)*
- [`2026-12-14-view-model-hold`](2026-12-14-view-model-hold.md): How your gun is held, its size on screen, lowering it at a sprint, Weapon FOV 60 to 90
- [`2026-12-14-fov-horizontal`](2026-12-14-fov-horizontal.md): Horizontal field of view and camera effects for speed *(has replaced rows)*
- [`2026-12-13-aiming-view-model-standards`](2026-12-13-aiming-view-model-standards.md): Aiming and view models, closer to common practice *(has replaced rows)*
- [`2026-12-11-crosshair-pixels`](2026-12-11-crosshair-pixels.md): Crosshair on whole pixels, reload ring options
- [`2026-12-09-recoil-pattern`](2026-12-09-recoil-pattern.md): AR recoil pattern
- [`2026-12-04-weapon-sync-glint`](2026-12-04-weapon-sync-glint.md): Weapon swap seen by others, and the sniper glint
- [`2026-12-03-fov`](2026-12-03-fov.md): Field of view *(has replaced rows)*
- [`2026-12-03-crosshair`](2026-12-03-crosshair.md): Crosshair customization

## HUD, menus and settings
- [`2026-12-19-studio-name`](2026-12-19-studio-name.md): The studio name ESP Studios (main menu credit, Windows program details)
- [`2026-12-13-hud-ui-direction`](2026-12-13-hud-ui-direction.md): HUD and menu direction
- [`2026-12-11-ui-scaling-settings`](2026-12-11-ui-scaling-settings.md): Lobby layout, UI scaling and the settings menu
- [`2026-12-11-training-lobby-news`](2026-12-11-training-lobby-news.md): Training, a tidier lobby and the news window
- [`2026-12-10-hud-weapon-tweaks`](2026-12-10-hud-weapon-tweaks.md): Reload ring, scope dot, hand color, sniper trail, Cooldown on Kill
- [`2026-12-08-video-settings`](2026-12-08-video-settings.md): More video settings
- [`2026-12-17-low-night-shadows`](2026-12-17-low-night-shadows.md): Shadow quality Low, moving things cast no shadow at night
- [`2026-12-08-main-menu-play`](2026-12-08-main-menu-play.md): Main menu: one Play button
- [`2026-12-04-menu-polish`](2026-12-04-menu-polish.md): Menu scrolling, US English, debug stats toggle
- [`2026-12-04-hud-sounds-minimap`](2026-12-04-hud-sounds-minimap.md): Duration fill, placeholder sounds, Hider and Bubble on your own screen, minimap *(has replaced rows)*
- [`2026-12-04-death-screen`](2026-12-04-death-screen.md): Death screen
- [`2026-12-03-windows-renderer`](2026-12-03-windows-renderer.md): Windows renderer
- [`2026-12-19-server-unseen`](2026-12-19-server-unseen.md): What the host's server leaves out (bodies posed 30 times a second, no blood or casings, faster bot lookups)
- [`2026-12-19-netfox-parts`](2026-12-19-netfox-parts.md): Why we stay on our netfox, and which newer fixes came over (clock after a freeze)
- [`2026-12-18-godot-4-8-render-thread`](2026-12-18-godot-4-8-render-thread.md): Godot 4.8, and a separate render thread in our own release build
- [`2026-12-03-ui-modern`](2026-12-03-ui-modern.md): Modern UI pass *(has replaced rows)*
- [`2026-12-03-multi-bind`](2026-12-03-multi-bind.md): Multi-key bindings
- [`2026-12-03-menu-restyle`](2026-12-03-menu-restyle.md): HUD and menu restyle
- [`2026-12-03-loadout-screen`](2026-12-03-loadout-screen.md): Loadout screen
- [`2026-12-03-debug-stats`](2026-12-03-debug-stats.md): Debug statistics overlay
- [`2026-12-02-settings-pause`](2026-12-02-settings-pause.md): Settings and pause menu

## Movement
- [`2026-12-11-no-forward-needed`](2026-12-11-no-forward-needed.md): Movement without holding forward
- [`2026-12-11-manual-wallrun`](2026-12-11-manual-wallrun.md): Manual wall runs
- [`2026-12-10-direct-run-doors`](2026-12-10-direct-run-doors.md): Doors fling only on a direct run
- [`2026-12-09-grippy-ground`](2026-12-09-grippy-ground.md): Grippy ground movement (experimental)
- [`2026-12-08-window-vault`](2026-12-08-window-vault.md): Window vault *(has replaced rows)*
- [`2026-12-05-stairs-slide-as-slopes`](2026-12-05-stairs-slide-as-slopes.md): Sliding up stairs works like a slope (2026-12-05)
- [`2026-12-05-speed-cap-sniper-headshot`](2026-12-05-speed-cap-sniper-headshot.md): Speed cap 20 m/s and lethal sniper headshots (2026-12-05)
- [`2026-12-05-faster-doors`](2026-12-05-faster-doors.md): Faster doors that fling open
- [`2026-12-01-playtest-movement`](2026-12-01-playtest-movement.md): Playtest movement fixes (2026-12-01)
- [`2026-11-11-player-movement`](2026-11-11-player-movement.md): Player movement

## Combat, weapons and abilities
- [`2026-12-19-quick-melee`](2026-12-19-quick-melee.md): Quick melee with every weapon (V; Inspect moves to Y)
- [`2026-12-10-playtest-tweaks`](2026-12-10-playtest-tweaks.md): Playtest tweaks: bat, AR, Sharpshooter, UAV, Reload on Kill
- [`2026-12-10-bat-rework`](2026-12-10-bat-rework.md): Bat rework
- [`2026-12-09-cooldown-on-kill`](2026-12-09-cooldown-on-kill.md): Cooldown on Kill
- [`2026-12-09-ak-balance`](2026-12-09-ak-balance.md): AR damage, magazine and screen punch
- [`2026-11-11-combat`](2026-11-11-combat.md): Combat and remaining abilities

## Game modes and match flow
- [`2026-12-10-spawn-anywhere`](2026-12-10-spawn-anywhere.md): Spawn anywhere
- [`2026-12-09-spawn-clearance`](2026-12-09-spawn-clearance.md): Spawn clearance
- [`2026-12-08-tag-runner-highlight`](2026-12-08-tag-runner-highlight.md): Tag runner wall highlight and team tint
- [`2026-12-07-scrapyard-mode`](2026-12-07-scrapyard-mode.md): Scrapyard (robot wave survival)
- [`2026-12-05-runner-heartbeat`](2026-12-05-runner-heartbeat.md): Runner heartbeat
- [`2026-12-05-indoor-markers`](2026-12-05-indoor-markers.md): Indoor spawns and tag spots
- [`2026-12-05-ffa-spawn-sight`](2026-12-05-ffa-spawn-sight.md): Free-for-all spawn line of sight
- [`2026-12-04-tag-lobby`](2026-12-04-tag-lobby.md): Tag lobby teams, game name, settings layout
- [`2026-12-03-ffa-match-flow`](2026-12-03-ffa-match-flow.md): Free-for-all match flow
- [`2026-11-12-tag-mode`](2026-11-12-tag-mode.md): Tag mode

## Online play, lobbies and netcode
- [`2026-12-13-online-audio-standards`](2026-12-13-online-audio-standards.md): Online play, Steam and audio against common practice
- [`2026-12-10-friends-lobbies`](2026-12-10-friends-lobbies.md): Friends-only lobbies that show whatever the host's Steam privacy
- [`2026-12-09-netcode-audit`](2026-12-09-netcode-audit.md): Netcode audit: packed inputs, one pack per tick
- [`2026-12-09-lobby-auto-start`](2026-12-09-lobby-auto-start.md): Lobby auto-start
- [`2026-12-08-lobby-invites`](2026-12-08-lobby-invites.md): Friends' lobbies in the browser, in-game invites
- [`2026-12-08-bans-quickplay-parties`](2026-12-08-bans-quickplay-parties.md): Ban lists, quick play, parties
- [`2026-12-03-steam-sending`](2026-12-03-steam-sending.md): How the server sends over Steam *(has replaced rows)*
- [`2026-12-03-lobby-ready`](2026-12-03-lobby-ready.md): Lobby ready-up
- [`2026-12-02-tickrate-128`](2026-12-02-tickrate-128.md): 128 Hz ticks, smooth remote players, lagging players
- [`2026-12-02-local-server`](2026-12-02-local-server.md): Game server as a separate process on the host's PC: prototype *(has replaced rows)*
- [`2026-12-02-lobby-stutter-linux-settings`](2026-12-02-lobby-stutter-linux-settings.md): Lobby stutter, launcher stats, Linux, settings number boxes
- [`2026-11-12-steam-networking`](2026-11-12-steam-networking.md): Steam networking and lobbies

## Audio
- [`2026-12-04-audio-balance`](2026-12-04-audio-balance.md): Audio balance

## Maps and buildings
- [`2026-12-19-hitboxes`](2026-12-19-hitboxes.md): Hitboxes (bullets hit what is drawn, players hit simple shapes)
- [`2026-12-10-town-square-roundabout`](2026-12-10-town-square-roundabout.md): Town square roundabout
- [`2026-12-10-small-map-redesign`](2026-12-10-small-map-redesign.md): Small map total redesign
- [`2026-12-10-small-map-ground`](2026-12-10-small-map-ground.md): Small map ground
- [`2026-12-09-labeled-rooms-windows`](2026-12-09-labeled-rooms-windows.md): Labeled rooms and windows
- [`2026-12-19-two-maps`](2026-12-19-two-maps.md): Two maps: the large one removed, medium renamed large
- [`2026-12-07-medium-large-cities`](2026-12-07-medium-large-cities.md): Medium and large cities *(has replaced rows)*
- [`2026-12-01-size-doors-windows`](2026-12-01-size-doors-windows.md): Player size, doors and window mix
- [`2026-11-26-ground-park-fence`](2026-11-26-ground-park-fence.md): Ground, park, doors and fence
- [`2026-11-18-building-models`](2026-11-18-building-models.md): Building models *(has replaced rows)*
- [`2026-11-16-edge-billboards`](2026-11-16-edge-billboards.md): Edge billboards and welcome signs
- [`2026-11-16-border-fence`](2026-11-16-border-fence.md): Border fence, roads past the border, border wall-ride
- [`2026-11-15-city-streets`](2026-11-15-city-streets.md): City streets, park and street props
- [`2026-11-15-city-only`](2026-11-15-city-only.md): Drop Cover, match TagRush's real map area *(has replaced rows)*
- [`2026-11-14-tagrush-scale`](2026-11-14-tagrush-scale.md): Match TagRush's scale
- [`2026-11-13-set-maps`](2026-11-13-set-maps.md): Set maps (circular arenas) *(has replaced rows)*
- [`2026-11-13-city-buildings`](2026-11-13-city-buildings.md): City buildings (set-maps redesign) *(has replaced rows)*
