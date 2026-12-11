# Plan: text or image to a high quality Live2D model

Written 2026-12-07, rewritten 2026-12-10: psd2live rigs, the Cubism Editor is only a fallback.

## Goal
From a text description or a reference image of an original character, produce a rigged, animated Live2D (2.5D) model
that looks consistent and moves naturally. A public Claude skill that anyone can use, proven on desktop-hub (the
author's desktop pet app, the "target app" below).

In this plan, "user" means the person running the skill and "author" means the maintainer of this repo.

- Before generating any image, the skill asks where to generate it: a web tool (for example Gemini or ChatGPT)
  or images the user supplies. The choice is saved in the manifest. Art is not uploaded to a service the user did not
  pick. No local AI models are used.
- Output: `.moc3`, textures, `physics3.json` from psd2live, plus its `.psd2live` project and an editable `.cmo3`.
- Latest psd2live and the latest Cubism Core the target app can use. psd2live writes Cubism 5.0 `.moc3`.
- No Cubism Editor and no PRO or FREE licence is needed for the main path, so the edition caps do not apply to it.
- Not in scope: 3D, a standalone app, copying existing characters.

## Approach
```
text or image -> approved sheet -> part images (list in references/art-generation.md)
  -> split scripts -> layered PSD
  -> psd2live: automatic rig, physics and motions
  -> fixes through psd2live's MCP (art problems go back to the images or PSD, then Reload PSD)
  -> psd2live .moc3 export (check it in phase A: in phase 0 the GUI export had invalid ids) -> automated checks -> preview -> user approval
```
- Art decides quality: generate every part that moves or is hidden as its own image, complete.
- Claude does not drive the Cubism Editor. It works through files and psd2live's MCP.
- Fallback, only for what psd2live cannot fix: the user (or Claude in guide mode) fixes it in the Cubism Editor, after
  all psd2live fixes, because a new psd2live export overwrites Editor changes.
- If psd2live falls short: adapt our layer names and splitting, then report or contribute fixes upstream, or keep a
  GPL fork. Do not copy its code into this MIT repo.

## Quality bar (done when all pass, judged in the target app at real size)

Reference: psd2live's [star-orbit](https://github.com/tsunehimatoi/psd2live/blob/master/docs/imgs/readme/star-orbit.webp)
showcase. It sets the level of finish (clean layers, hair and cloth lagging behind body movement), not the look: the
user picks the character's design and style, and the model must reach that level with it. Yumi (phase B) is below it.
Where the target app cannot play the physics yet, judge motion in psd2live's preview.

1. Same identity as the approved sheet.
2. No gaps, specks, halos or doubled parts at the app's parameter limits, alone and combined (head X/Y/Z, body).
   Head limits may be capped.
3. Blink, mouth open and form and breathing move without popping. Every loose part the design has (hair, cloth,
   ornaments) lags behind head and body movement (X and Y) and settles.
4. Loads in the target app's Cubism runtime.
5. The user approves a short preview recording.

Arms are part of the model. Gesture poses the target app drives (desktop-hub) are painted arms with parameters added
through the MCP (recipe in `references/psd2live-rigging.md`, tried on one character).

## What is known
- Phase 0 (psd2live 3.9.1, [result](phase0-psd2live.md)): go. On the Volt model five defects remained: dark line on the eyelids in a
  blink, flat frown, heavy brows over the bangs, fragments at the head angle limits, unused blush parameter.
- desktop-hub's Cubism Core 5.1.0 loads psd2live's 5.0 `.moc3` (checked 2026-12-10, loading only).
- psd2live's MCP can edit keys, deformers and parameters and render poses, and the edits survive the app's export
  (tried 2026-12-11). The app's own PSD import gives invalid parameter ids; the workaround is in `psd2live-rigging.md`.
- Choppy head turns came from missing hidden art, not mesh density.

## Progress (2026-12-11)
First new character (Yumi, a kyudo archer; images from Gemini, psd2live 3.9.1):
- Phase A done: the app export passes `audit_moc3.py` (moc3 v5) and animates in desktop-hub. 13 image generations,
  1 retry. Token use was not recorded.
- Phase B done: head limits 12/10/20 are in the model, thinking and waving arms work in desktop-hub, the brows no
  longer show through the bangs, and the author approved the motion preview with arms.
- Phase C: a moth girl model is built and packed (13 image generations, 2 of them for arms). The author approved the
  motion preview (2026-12-11); parts and layers were not checkpoint-approved.
- Phase D: skill, README, evals and licence notes updated; plugin install checked in an empty Claude config. Still
  needs real people: a fresh user finishing one model from text and one from an image.

## Phases
Each ends with a user checkpoint. Earlier phases (psd2live test, quality harness, image input, splitting helpers,
first release docs) are done.

| # | Work | Done when |
| --- | --- | --- |
| A | One new character through the whole new pipeline, with the full image list, images made by the author | An export from the psd2live app passes `audit_moc3.py` and animates in the target app; images, retries and token use noted. If not, revisit this plan |
| B | Fix its defects through the MCP, including gesture arms, and record each recipe in `references/psd2live-rigging.md` | The model passes the quality bar |
| C | Second character, from text, images generated through a web tool | Passes the quality bar with the recorded recipes |
| D | Finish the skill update from what A to C taught (`SKILL.md` already names psd2live as the main path); README, evals, licence notes | A fresh user finishes a model from text and one from an image |

## Later feature: animate command
After phase D. A second skill in the same plugin adds to a finished model: first new motions with existing parameters
(`.motion3.json`), then new parameters or art, through psd2live. desktop-hub needs motion file playback first.

## Constraints and risks
- Fully automatic output at this quality bar is not proven. Expect fixes.
- psd2live is a third-party GPL-3.0 project; a new version can change layer names or output.
- Licence terms were checked 2026-12-11 (README, Licence notes). Still open: ownership of psd2live output, Live2D
  runtime terms for `.moc3` files made without the Editor, and whether a desktop pet that loads user models is an
  "expandable application".
- If the Editor fallback is needed: the author's PRO trial ends about mid January 2027.
