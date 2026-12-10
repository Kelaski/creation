**New**
- Scrapyard: a co-op mode on the small map. Pick it in the lobby and hold out against growing waves of robots (a standard bot, a fast runner and a tough heavy) that climb walls and bash doors open to reach you. A siren and banner announce each wave, and robots burst into scrap when they go down. Your best wave is saved. Between waves your ammo refills and you can change your loadout.
- The assault rifle has a red dot sight in place of its iron sights. Aiming zooms the same as before.
- When everyone in the lobby is ready, a 5 second countdown starts the match on its own. Un-readying, or someone joining or leaving, stops it.
- Test builds: a separate test client (in its own folder, marked DEV) can try upcoming changes before they ship, and updates itself to each new test build without touching your normal game.
- Damage numbers and name tags can be made bigger or smaller in Settings > Interface.
- Test builds only: you can kill yourself again, with K or the pause menu's button, to change your loadout or respawn.
- Test builds only: stand still for more than 2 seconds and a surprised chess player shows up at the top of your screen until you move again.
- The lobby has a Settings button at the left of the bottom bar, so you can change video, audio and controls before a match without leaving.

**Changed**
- You can now respawn anywhere on the map, inside buildings and on roofs too, always out of sight of any enemy looking your way and far from them. In tag, respawns no longer put you next to your team or the runner, and never within 40 m of the tag.
- UAV is reworked: using it shows every enemy through walls for 5 seconds (robots too in Scrapyard), to you and your team, then it cools down for 15 seconds. The pulses are gone.
- Doors fling open only when you run straight at them, and only once you're close. They snap open fast enough that you never hit them, and running into an open door flings it back the other way.
- Online play is lighter: joining uses about two thirds less upload, hosting about a third less, and the host's game server does its work in about a quarter less time.
- The bat is reworked. Each swing dashes you where you aim (up included), adding speed up to 15 m/s, and hits anyone in a 3 m long, 2 m wide and tall box in front of you for the whole half-second swing. Damage starts at 25 and climbs fast above 12 m/s. Swings come every 1.75 seconds, shown by a bar on the HUD, the gun a bat kill launches does 300 damage, and the bat no longer gives extra health or run speed.
- The Cooldown on Kill passive now resets your ability's whole cooldown on a kill, instead of taking 5 seconds off. That includes kills while Bubble, Hider, UAV or Interlink is still running.
- The assault rifle kills in 4 headshots or 5 body shots (4 or 7 past 25 m), and its magazine holds 35.
- Sharpshooter now doubles headshot damage (was 1.2x), so two assault rifle headshots kill.
- Reload on Kill has no cooldown any more: every kill reloads your gun.
- The assault rifle no longer kicks or shakes on screen when it fires. The view now glides along the recoil pattern instead of snapping on each shot.
- Damage numbers and name tags are 25% bigger by default.
- Invite cards now show for 15 seconds, and a friend you just invited can be invited again after the same 15 seconds.
- The world's light is a little warmer, from day through dusk.
- The assault rifle has a real recoil pattern: it climbs and drifts a little to the side the same way every spray, restarts after a pause, and kicks less when aimed.
- The update prompt shows the full patch notes in a box you can scroll.
- Downloaded builds now unpack into a "creation-auto-update" folder instead of one named after the version, since the game updates itself.
- Experimental: movement grips the ground more. After landing, or when running fast, you can turn sideways or back right away instead of sliding on.
- Experimental: slides steer more, you fall a bit faster than you rise, every landing dips the view a little, and the 22 m/s speed cap now also holds when landing on slopes.
- Experimental: hopping with slide held slides again on each landing, losing a little speed each time; only the first slide gets the boost.

**Fixed**
- Respawning players no longer show for a moment where they died before jumping to their spawn, and your own view no longer sweeps across the map as you respawn.
- Friends-only lobbies now show for your Steam friends even if you hide the game or your game details on Steam.
- Moving along walls online no longer causes tiny hidden corrections many times a second, which cost frames on slower connections.
- A long hitch while a map loads can no longer make the host's server fall behind for the rest of the match.
- Test builds: the server browser and Quick Play no longer call other test-build lobbies a different version, so you can join them again.
- You can no longer spawn inside a wall, a prop or another player: a blocked or taken spawn moves you to free floor next to it, in every mode and on every map.
- Wall runs never start inside buildings on the small map, and a run that follows a wall through a wide doorway ends there. Runs along outside walls under porches and awnings now work.
- The window vault on the small map now knows exactly where the open windows are, so it triggers at them reliably and never at other gaps, and it no longer leaves you stuck on a sill when furniture blocks the way.
- Tracers now start right at the barrel and streak out hitscan-fast with no gaps, so a held trigger no longer shows them detaching from the gun, in your view and in other players' views.
- Quick Play and the game browser now only match players on the same release.
