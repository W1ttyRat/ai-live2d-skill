# Phase 0 result: psd2live 3.9.1

Tested 2026-12-07 on the Volt v16 PSD (issue #2). Status: **proposed no-go, waiting for the author's approval.**

## Go criteria

| Criterion | Result |
| --- | --- |
| `.cmo3` opens, saves and reopens in Cubism 5.3 | Pass, after the input workarounds below |
| `.moc3` loads in the target app | Pass with desktop-hub's `loadModel` and Core 5.1.0, in a test page. The full app was not run |
| Blink, mouth, head angles, hair physics need less fixing than a hand rig | Not shown. Defects below, and no fix effort was measured |

## Compared with the shipped Volt hand rig (SDK 4.0 export, same loader and parameter values)

| Area | psd2live |
| --- | --- |
| Blink | Closes, but leaves a dark diagonal line on each eyelid |
| Mouth | Fixed in version 3 (psd2live's own 5.0 export): clean closed line, teeth and tongue, smaller opening. Frown while closed is only a flat line. In the Cubism SDK 4.0 export of version 2 the inside showed the wrong part of the texture; version 3 was not exported as 4.0 |
| Blush | Always visible; `ParamCheek` does not change it |
| Brows | Drawn heavier and over the bangs |
| Head angles | Turns much further than the hand rig, with fragments near ribbons, pigtails and jaw at the app's limits (X 17, Y 14) and worse at 30 |
| Body, breath | No clear defect at the sizes captured |
| Hair physics | Moves. Judged from still frames only, not from motion |
| Arms, hands, tears | None. The app drives arm, hand pose and tear parameters that only the hand rig has |

## Size and FREE caps

80 parameters (cap 30, over), 38 art meshes, 43 warp and 1 rotation deformers (cap 50), one 2048 texture. The limit of
2 parameters per object was not checked. As exported it fits only the PRO path. The shipped hand rig also exceeds the
parameter cap (44).

## Workarounds needed

- Rename layers to psd2live's names (left and right are the character's own), drop alternate poses, trim each layer to
  its pixels, flatten groups (otherwise invalid part IDs).
- Move one side hair layer to the top, otherwise the `.cmo3` is corrupt.
- Replace the skin mouth covers with one closed and one open drawing, otherwise the mouth does not open.
- Draw the closed lip line as one curve, shrink the open drawing to 70%, and fill two small holes in the face layer
  under the lips (these holes are in the v16 PSD itself).
- Export from the command line (the GUI export had invalid IDs), then re-export from Cubism for SDK 4.0.

## Files (local, not in this repo)

`Documents\l2d-test\psd2live\`: `rename_volt.py`, `cli-v3\` (current, 5.0), `cmp_mouth_v3.png`, `cli-v2\` (5.0), `v2-sdk40\` (4.0 and resaved `.cmo3`), captures
`cmp_face.png`, `cmp_angles_app.png`, `cmp_angles_full.png`, `cmp_body.png`, `cmp_hair.png`, `cmp_40_vs_50.png`
(top row hand rig, bottom row psd2live; in the last one top is 4.0, bottom is 5.0), `harness\`.

## If revisited

Worth another look as a first draft for new characters on the PRO path if the blush, eyelid and head-angle fixes in
Cubism prove quick. A re-export from psd2live overwrites such hand fixes.
