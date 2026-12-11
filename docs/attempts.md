# Attempts to improve model quality

What has been tried, what came of it, and what is still open. Recipes live in
[psd2live-rigging.md](../ai-live2d-pet/references/psd2live-rigging.md); the target is in [PLAN.md](PLAN.md).

## Phase 0: psd2live on the Volt model (2026-12)
psd2live rigged it well enough to go on ([result](phase0-psd2live.md)). Left over: a dark line on the eyelids in a
blink, a flat frown, heavy brows over the bangs, fragments at the head angle limits, an unused blush parameter.

## Yumi, first full character (2026-12)
Kyudo archer, images from Gemini (13 generations, 1 retry), psd2live 3.9.1.

| Attempt | Result |
| --- | --- |
| Automatic rig, exported from the psd2live app | Passes `audit_moc3.py`, animates in desktop-hub |
| Hair bends and pendulum physics added through the MCP | In the export; the sway on screen is small |
| Head limits 12/10/20 written into the model | Done |
| Painted gesture arms (think, wave) | Work in desktop-hub |
| Brows kept under the bangs | Fixed |

## Yumi compared with star-orbit (2026-12-11)
Judged by eye from 8 preview frames against one frame of the showcase.

- Less art detail and fewer loose parts (short tied-up hair, one plain hakama).
- No cloth physics: hakama, sleeves and ribbon stay still. The body barely moves.
- One frame shows a see-through patch on the chest guard, probably from the arm crossfade. Not investigated.
- The preview is only 400x533, so check at full size before changing art.

## Yumi cloth and hair simulation (2026-12-11)
| Attempt | Result |
| --- | --- |
| Simulation on hakama, sleeves, ribbon and ponytail, default materials | Bakes and exports; the audit needs `rename_sim_params.py`. Hakama swings to its limits and the hem breaks up |
| Hakama stiffer, output gain 0.5 | Leftover hem pieces: the split had put the hem edge on the footwear layer. Fixed in the split, PSD reloaded |
| Sleeves and ribbon | Move only a little in the preview |
| Neck left of the chin in every app export | Cause: `face.neck`; turned off |
| Flat head turn | Face turn strength 1.25, depth 130, perspective 30; more depth, no new gaps seen |
| Eyes move together when looking up | Face `look` 100 to 30; spacing changes 2 px instead of 13 |
| Chest see-through patch | Cause: the arm crossfade. Fixed by swapping the arms between 0.48 and 0.52 |

## Not tried yet
- A character with more loose parts, each generated separately (second character, phase C).
- Playing `physics3.json` in desktop-hub ([desktop-hub#54](https://github.com/W1ttyRat/desktop-hub/issues/54)).
