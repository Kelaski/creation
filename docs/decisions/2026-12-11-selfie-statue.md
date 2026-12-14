# Selfie statue: decisions

keter, 2026-12-11: a statue made from a photo keter sent, "make sure it is super accurate"; both
choices below were recommended and answered with "go with recommendations".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Where it stands | **On the stone plinth in the middle of the small map's roundabout, in place of the top-hat founder.** Medium and large keep the founder. | The map's center, on a plinth that was already there, so no new cover or perch. | the larger maps get their art pass |
| Look | **Faded paint with gray rain streaks, no chips.** It first had chips down to blue-green bronze; after playtesting keter asked to "clean up the random blue patches", so they are gone and the jeans are a clean dark blue denim in one color (keter's ask), not the photo's gray wash. Rejected: bare bronze, which would lose the shirt print, the cap and the jeans. | The colors are what make it recognizable. | keter wants it rougher |
| Mirror | Modeled the way the person really stands, not mirrored as in the selfie: phone in the right hand, print on the left chest. | Lettering reads the right way round. | |
| Size | A tenth over life size, as tall as the founder. | Reads from the streets; the footprint and height stay the same. | |
| How it is built | `assets/source/street/selfie_py/` builds the figure from measured points; `wrecks.py` `selfie_statue()` puts it on the founder's plinth. The photo is not in the repo. | Regenerates like every other street prop. | |
| Brands | **Our own designs in place of the real ones on the photo** (keter: "all 3"): the slides read CLUNKER 404, the cap has a plain green and yellow patch, the shirt print is a lighthouse at sunset over "SOOTY SHORES". Rejected: keeping the real slide brand, the crest and the copied shirt art, a trademark and copyright risk in a public repo and game. | Same colors and layout, so the likeness holds. | |
