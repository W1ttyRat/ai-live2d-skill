# Phase 1 result: contact sheet harness

Run 2026-12-07 (issue #3) on the psd2live Volt model, SDK 4.0 export (`v3-sdk40`).

Renderer: Cubism Core in headless Edge (`ai-live2d-pet/scripts/contact_sheet.py`). It needs no target app and works for
any exported model. psd2live was not used, so the model is not judged by the tool that built it.

```
python -I ai-live2d-pet/scripts/contact_sheet.py model.model3.json sheet.png --crop 0.2,0,0.6,0.35
```

## Defects listed by hand before the run

Taken from [phase0-psd2live.md](phase0-psd2live.md).

| Defect | On the sheet |
| --- | --- |
| Dark diagonal line on each closed eyelid | Yes: `ParamEyeLOpen 0`, `ParamEyeROpen 0` |
| Frown while closed is only a flat line | Yes: `ParamMouthForm -1` |
| Fragments near ribbons, pigtails and jaw on head turns | Yes: `ParamAngleX` extremes and head combinations |
| Brows heavy and over the bangs | Visible in `default`; "heavier" needs the hand rig's sheet beside it |
| No arm, hand or tear parameters | Not a visual defect; the script prints the parameter count, `audit_moc3.py` lists ids |

## Limits

- The sheet is static poses; physics, motions and popping are in the motion run below.
- Head tiles go to the parameter limits (X 45 here), beyond the app's own limits (X 17, Y 14).
- Needs internet access for Cubism Core and the renderer libraries.

## Physics, motion and expression run

`--motion` on the same model, with the motion files of the 5.0 export (`cli-v3`) passed by `--play`: 833 frames at
20 fps, same result in Edge and Chrome.

- Physics runs: hair, eye bounce, mouth spring and arm swing outputs all moved.
- No sudden jumps, including the fades between motions.
- Dark fragments at jaw and neck show during large head turns, as on the static sheet.
- The seven `.exp3.json` expressions as static tiles: brows break into pieces in angry, sleepy, smile and surprised,
  and gloom shows blush. Both are new defects, not on the hand-made list.

desktop-hub's own movement (its `Live2dMotion` code recorded to motion files by a throwaway script: idle, look,
talk, moods, walk, sleep; 2097 frames): sampled frames show no large fragments within the app's own movement. The
jumps reported are mostly at the start of a mood, where the recording switches without a fade; one is inside
`sad0`. They were not compared with the running app.

Frames were reviewed as samples (every 12th and 30th), not as playback. Not covered: expression fades, part opacity
curves (these motions have none), arm and tear parameters (the model has none), macOS.

## Fixes in Cubism, 2026-12-08

Local `v3-sdk40` model (original kept in `v3-sdk40-backup`), re-exported for SDK 4.0, then `patch_mouth_uv.py`.
Checked on a new sheet; the motion runs were not repeated.

- Eyelid lines: the irises showed through the collapsed eye whites. Iris opacity is now 0 at eye open 0.
- Closed frown: the mouth corners are moved down at mouth form -1.
- Gloom: the blush is now hidden at full gloom.

## To fix later

Small details, set aside by the author on 2026-12-08. Good enough for now.

- [ ] Brows break up: repair the leftover brow pixels in the PSD layers under the brow mesh, then re-import
- [ ] Fragments on large head turns (probably missing art behind hair and jaw, not confirmed)
- [ ] Heavy brows over the bangs
- [ ] Closed frown is subtle
- [ ] No arm or tear parameters (new rigging work)
- [ ] Check half-closed blink, rerun `--motion` and try the fixed model in desktop-hub
