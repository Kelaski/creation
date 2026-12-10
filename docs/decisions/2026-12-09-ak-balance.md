# AR damage, magazine and screen punch — decisions

keter, 2026-12-09: the effects that come with the recoil are too intense; 3 headshots or 6 body shots to kill; magazine of 25.

| Decision | Choice | Revisit when |
|---|---|---|
| Shots to kill (100 health) | **3 head or 6 body** (34 head, 17 body). 2 heads or 5 bodies never kill, Sharpshooter's 1.2x included | playtests |
| Past 25 m | **4 head or 8 body** (27, 13). Claude's pick to keep a falloff; keter did not specify it | keter wants no falloff, or another one |
| Magazine | **25** (was 20) | playtests |
| Screen punch | **Less than half as strong** (`WeaponModel.PUNCH`: hip 3 cm back, 0.8 degrees up, 0.7 roll; aimed 2.2 cm, 0.5, 0.2). The recoil pattern and its size are unchanged | playtests |

No limb damage: the AR only tells head from body. Juggernaut's extra health and Bubble add shots as before.
