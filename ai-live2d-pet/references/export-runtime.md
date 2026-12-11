# Export and licensing

The main path exports from psd2live (`psd2live-rigging.md`). The limits and export steps below are for the Cubism
Editor fallback; the licence points about publishing with the Cubism SDK apply to both.

## Cubism edition limits (observed on Editor 5.3 FREE; re-check on live2d.com)
- Max 2 parameters per object, 1 texture (2048x2048), 30 parameters (3 of them blend shapes), 100 meshes,
  50 deformers, 30 parts, 9x9 warp divisions. Start with
  "Start as FREE version". Past the caps the file cannot be saved or exported. Typical finished stand model: 28 meshes,
  25 deformers, 27 parameters; walk and seated models are far smaller.
- PRO has no such caps; there is a time-limited trial (the user starts it; confirm it was not used before) and
  paid months. Edits past the caps need PRO, files exported during a licence stay usable.
- Licence: FREE commercial use is limited to general users and small businesses (sales under 10 million yen per year);
  larger organisations need PRO. Trial use is for evaluation, not commercial. Publishing with the Cubism SDK needs
  an SDK Release License and a fee for larger businesses; individuals and small businesses are exempt, except for
  "expandable applications" (avatar or streaming apps that take any number of models; a pet that loads user models may
  count), which need Live2D's review and a special publication agreement before release, whatever the publisher's size;
  the Expandable page says free apps are generally not approved. Checked 2026-12-11, confirm current terms on
  live2d.com before shipping.
- psd2live models: Live2D's pages do not mention `.moc3` files made without the Editor, and psd2live does not state who
  owns its output. Tell the user these are open questions (README of the repo, "Licence notes").
- Never copy parts from Live2D sample models.

## Export (Cubism Editor fallback)
1. Texture Atlas > Edit, new 2048x2048, Automatic layout (before the first export).
2. File > Export For Runtime > moc3, **Export Version = SDK 4.0 / Cubism 4.0**. The 5.3 default writes moc3 v6 which a
   Core 5.1.0 runtime rejects ("Core unsupport later than moc3 ver 5"). Use the oldest version your runtime accepts.
   Confirm overwrite prompts. Cubism opens Explorer after each export.
3. Copy `<name>.moc3` and `<name>.2048/texture_00.png` into the app's model folder (walk and seated models: use
   hyphenated names, e.g. `mychar-walk.moc3`),
   plus `<name>.physics3.json` if the model has physics. Restart the app or dev server after swapping model files, a
   reload can mix old and new.
4. `python -I scripts/audit_moc3.py path/to/model.moc3` to check counts and parameter ids (moc3 3 to 5).
   `python -I scripts/contact_sheet.py path/to/model.model3.json sheet.png` renders every parameter limit and the head
   and body combinations into one PNG; read it for gaps, specks and doubled parts (`--crop 0.2,0,0.6,0.35` zooms on
   the head). It needs Edge or Chrome, internet access and a `.model3.json`; these tiles are static. Add `--motion`
   (needs Pillow) for an animated WebP with physics and motion files, and watch it for popping and fragments.
5. Texture clean-up: stray pixels at the atlas edge or overlapping layers show as specks at runtime. Clear them by
   hand-listed boxes in atlas pixels, only on that model's atlas, and recheck after any layout change.
6. Physics (`physics3.json`) is authored in the editor; confirm the runtime loads it before spending time on it. The
   app must then stop writing the physics output parameters (it overwrites the result) and must write the physics
   inputs before the physics step. In `pixi-live2d-display`, physics runs before `beforeModelUpdate`, so values set
   there arrive too late for it.

## Pet-runtime handoff (out of scope)
The result is a plain `.moc3` + textures that any Live2D runtime loads. Wiring a model into an always-on-top pet
window is a separate topic; define the app's own manifest (names of the stand/walk/sit models, parameter id mapping
such as `ParamMouthForm` -> the model's id, seat height for the seated model).
