# AR damage, magazine and screen punch — decisions

keter, 2026-12-09: the effects that come with the recoil are too intense; 3 headshots or 6 body shots to kill; magazine of 25.

| Decision | Choice | Revisit when |
|---|---|---|
| Shots to kill (100 health) | **3 head or 5 body** (34 head, 20 body). 2 heads or 4 bodies never kill, Sharpshooter's 1.2x included. keter first asked for 6 body, then lowered it to 5 (2026-12-10) | playtests |
| Past 25 m | **4 head or 7 body** (27, 15). Claude's pick to keep a falloff; keter did not specify it | keter wants no falloff, or another one |
| Magazine | **25** (was 20) | playtests |
| Screen punch | **None** (`WeaponModel.PUNCH` is zero for the AR). keter first asked for less, then after trying it: "just remove the visual recoil". The recoil pattern and its size are unchanged | keter wants some back |

No limb damage: the AR only tells head from body. Juggernaut's extra health and Bubble add shots as before.

Updated 2026-12-10 (`2026-12-10-playtest-tweaks.md`): keter set head damage to **30** (4 headshots kill; two kill with Sharpshooter, now 2.0x) and the magazine to **35**.
