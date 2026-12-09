# Phase 0 result: psd2live 3.9.1

Tested 2026-12-07 on the Volt v16 PSD (issue #2). Status: **go, decided by the author**, who judges the current model better than their earlier ones.

## Go criteria

| Criterion | Result |
| --- | --- |
| `.cmo3` opens, saves and reopens in Cubism 5.3 | Pass, after the input workarounds below |
| `.moc3` loads in the target app | Pass. The SDK 4.0 file ran as the desktop pet in a copy of desktop-hub |
| Blink, mouth, head angles, hair physics need less fixing than a hand rig | Accepted on the author's judgement. Fix effort was not measured, and the defects below remain |

## Compared with the shipped Volt hand rig (SDK 4.0 export, same loader and parameter values)

| Area | psd2live |
| --- | --- |
| Blink | Closes, but leaves a dark diagonal line on each eyelid |
| Mouth | Fixed in the third test export: clean closed line, teeth and tongue. A Cubism export needs `patch_mouth_uv.py` afterwards, because Cubism takes the open mouth's texture coordinates from the closed shape. Frown while closed is only a flat line |
| Blush | Fixed by hand in Cubism: the unused `ParamCheek` blend shape was replaced with a normal parameter that keys blush opacity 0 to 100. A new psd2live export loses this |
| Brows | Drawn heavier and over the bangs |
| Head angles | Turns much further than the hand rig, with fragments near ribbons, pigtails and jaw at the app's limits (X 17, Y 14) and worse at 30 |
| Body, breath | No clear defect at the sizes captured |
| Hair physics | Swings and settles in an animation beside the hand rig; small fragments at pigtails and jaw at the turn limits |
| Arms, hands, tears | None. The app drives arm, hand pose and tear parameters that only the hand rig has |

## Size and FREE caps

80 parameters (cap 30, over), 38 art meshes, 43 warp and 1 rotation deformers (cap 50), one 2048 texture. The limit of
2 parameters per object was not checked, as FREE is no longer the target. As exported it fits only the PRO path. The
shipped hand rig also exceeds the parameter cap (44).

## Workarounds needed

- Rename layers to psd2live's names (left and right are the character's own), drop alternate poses, trim each layer to
  its pixels, flatten groups (otherwise invalid part IDs).
- Move one side hair layer to the top, otherwise the `.cmo3` is corrupt.
- Replace the skin mouth covers with one closed and one open drawing, otherwise the mouth does not open.
- Draw the closed lip line as one curve, shrink the open drawing to 70%, and fill two small holes in the face layer
  under the lips (these holes are in the v16 PSD itself).
- Export from the command line (the GUI export had invalid IDs), fix `ParamCheek` in Cubism, re-export from Cubism for
  SDK 4.0, then run `patch_mouth_uv.py`.

## Files (local, not in this repo)

`rename_volt.py`, `patch_mouth_uv.py` and `mouth_uvs.json` are copied to [phase0-scripts](phase0-scripts/). The rest is in `Documents\l2d-test\psd2live\`: `v3-sdk40\` (current),
`cmp_v3_sdk40.png`, `hair_motion.gif`, `cli-v3\` (5.0), `cmp_mouth_v3.png`, `cli-v2\` (5.0), `v2-sdk40\`, captures
`cmp_face.png`, `cmp_angles_app.png`, `cmp_angles_full.png`, `cmp_body.png`, `cmp_hair.png`, `cmp_40_vs_50.png`
(top row hand rig, bottom row psd2live; in the last one top is 4.0, bottom is 5.0), `harness\`.

## Next steps

Use psd2live as the first draft on the PRO path, then fix blush, eyelids and head angles in Cubism. A re-export from
psd2live overwrites such hand fixes.
