# Rigging path: psd2live, fixes through its MCP

The main path for every model (Phase 0: go on psd2live 3.9.1, see `docs/phase0-psd2live.md`). psd2live is GPL-3.0:
run it, never copy its code into this repo. It turns the layered PSD into a rig (meshes, deformers, 80 parameters,
physics, `.moc3`, `.cmo3`) and is also the editor for fixing it, so no Cubism Editor or licence is needed. The manual
recipe in `cubism-rigging.md` is the fallback, only for what psd2live cannot fix.

## Setup (once per machine)
- The user installs psd2live from its [releases page](https://github.com/tsunehimatoi/psd2live/releases) (tried on
  3.9.1, Windows; the packages bundle Java). Ask before downloading it for them.
- MCP: with the app open, the server listens on `http://127.0.0.1:23871/mcp` and needs the token from Settings -> MCP.
  The user adds it themselves, so the token never enters the chat or the repo, then starts a new session:
  `claude mcp add --transport http psd2live http://127.0.0.1:23871/mcp --header "Authorization: Bearer <token>"`

## Steps
1. **Prepare the PSD** (the workarounds that Phase 0 needed; each failed without it):
   - Rename layers to psd2live's names (left and right are the character's own). Check its layer spec first.
   - Keep every alternate state out of the first run, because psd2live cannot switch them and draws them all at once:
     pose arms, extra hand shapes (fist, pointing), half-closed lashes, lid layers and tears. The closed lashes stay,
     as `eye close`. Gesture arm layers go into the PSD only for step 3's import. Trim each layer to its pixels, flatten groups (groups give invalid part IDs).
   - Move one side hair layer to the top of the stack (else the `.cmo3` is corrupt).
   - Mouth: one closed and one open drawing, not skin covers. Closed lip line as one curve, open drawing at 70%.
   - Fill holes in the face layer under the lips (`check_psd.py` does not detect them, so look at the layer itself).
   - Hidden art for turns: see the section below; psd2live cannot invent art that the PSD lacks.
   - If a closed mouth shows a double line, turn off psd2live's `mouthOutlineEnabled` (reported by others on 3.4.2,
     not checked here).
   - Remove faint leftover alpha: psd2live meshes it as solid, which shows as a coloured block.
   - Worked examples: `docs/phase0-scripts/rename_volt.py` (hand-made Volt) and `rename_ember.py` (AI-split Ember:
     eye white fill, neck extension, mouth redraw; names and coordinates are re-measured per character). `docs/` is in
     the [repo](https://github.com/W1ttyRat/ai-live2d-skill/tree/main/docs/phase0-scripts), not in a copied skill folder.
   - Name maps (`-l` / `-r` suffixes with the character's own sides). Both: `hair_back` to `back hair`, `hair_side` to
     `front hair 4`, `iris` to `irides`, `brows` to `eyebrow`.
     Volt: `hair_front_a/b/c` to `front hair 1/2/3`, `hair_tail` to `back hair 1/2`, `leg` to `legwear`,
     `upper_arm/forearm/hand` to `handwear 1/2/3`, `lash_open` to `eyelash`, `lash_closed` to `eye close`, `ribbon` to
     `headwear`.
     Ember: `hair_front` to `front hair 1`, `hair_tail` to `back hair 1`, `lash` to `eyelash`, `sleeve/hand` to
     `handwear 1/2`, `jacket/shirt` to `topwear 1/2`, `bow` to `neckwear`, `skirt` to `bottomwear`, `legs/socks` to
     `legwear 1/2`, `boots` to `footwear`.
2. **Test run from the command line**, to find PSD problems before editing (tried on 3.9.1):
   `PSD2Live.exe --input character.psd --output out`. Run step 5's audit and `contact_sheet.py` on the output, and
   record the psd2live version in the manifest. `--help` lists the options (`--head-strength`, `--mesh-spacing`).
3. **Open the project in psd2live** and save it as `.psd2live`: import the same prepared PSD in the desktop app, or
   through MCP (`project` tool, `import_psd`, then `save_as`). The test run does not make a project. Before any other
   edit, follow the invalid parameter ids recipe below (it imports with `modifiers: minimal`), and have the gesture arm
   layers already in this PSD: importing again later loses manual edits.
4. **Fix through the MCP** (section below), in this order: blush, eyelids (iris opacity 0 at eye open 0), mouth corners
   at form -1, brows, hidden-part art, gesture arms if the target app drives them, and head angle limits last (see
   "Recipes").
5. **Export the `.moc3`** (Cubism 5.0, the default) and the `.cmo3` from psd2live. Run
   `python -I scripts/audit_moc3.py <model>.moc3`. If it prints BAD IDS or cannot read the file, stop and tell the
   user: the choice is the test run's output (no MCP fixes) or the Cubism Editor fallback. Check
   that the target app's Cubism Core loads moc version 5 (Core 5.1.0 does). Export from the app after edits works.
6. **Run the polish checklist below.** Failures go back to step 4, art problems to the images or PSD.

## Fix through the MCP
psd2live's MCP server changes deformers, meshes, keyforms and parameters, and renders poses itself. Tried on 3.9.1
with one character (Yumi, 2026-12-11); edits survive "export model" from the app.
- Open the desktop app first (see "Setup"; the server is on by default). Keep the default slim toolset.
- Read with `workspace_overview` / `workspace_inspect` (text), edit with `keyform_apply`, `rig_deform` and the
  `parameter` tools, and check with `view_render_poses` (1 to 9 poses on one labelled sheet, no desktop screenshot).
- Head turns too strong: lower `rigTuning` through `settings_update` and render again, instead of only capping the
  app's angles.
- Gesture arms: each painted arm is its own layer, in the PSD from step 3 (a new import loses edits), with one 0 to 1
  parameter per arm, named as the target app expects, that crossfades it with the resting arm (`cubism-rigging.md`,
  "Arms").
- One layer that must be both in front of and behind another (collar around the neck, braid or accessory around hair):
  right-click it -> "Depth Split", pick the middle part, then erase from the front copy what belongs behind. The back
  copy keeps all pixels and the two are glued, so no art has to be cut beforehand.
- Hair, braid or tail that sways wrongly: the Swing tool builds the sway on one part, with the pivot at the real root,
  and has a pendulum setting for physics.
- Newer psd2live version on an existing project: "Model -> Update Generated Results" keeps manual edits; preview it
  first.
- Changed art: "Model -> Reload PSD" updates the textures and keeps the rig. Save the project first.

## Recipes (tried on 3.9.1)
Calls are `tool` then its `op`. Every edit needs the current `state` from `workspace_overview`, a `project_id` and a
new `request_id`. Jobs wait at most 30000 ms (`wait_ms`). A rejected geometry edit lists its reason under
`diagnostics`. `view` `render_poses` takes `poses` as bare parameter maps and a `viewport` in canvas pixels (read the
canvas size from the overview; a wrong rectangle renders blank).

- **Invalid parameter ids after the app's own PSD import.** The command-line run writes `ParamHair...` ids, but a
  project made with `import_psd` generates hair chain, simulation and swing parameters named `modifier:...`, which
  `audit_moc3.py` rejects. `modifiers: minimal` drops the simulation ones only. The swing tool ignores the parameter
  ids it is given. Do not use `import_cmo3` on the command-line `.cmo3` either: its ids are valid but the open mouth's
  texture is scrambled. What worked, in this order:
  1. `project` `import_psd` with `modifiers: minimal`.
  2. `modifier` `stack`, then `remove` the `hair` entry.
  3. `modifier` `add` `hair/legacy` (version 1, `config` `{"scaffold": "<rig.scaffold id>"}`, `targets` the hair and
     ribbon meshes).
  4. `author_axis` once for each of `ParamHairFront`, `ParamHairSide`, `ParamHairBack`: `mirror: true`, one shape at
     value 1 on the matching hair warp, operation `arc` (`root` `[0.5, 0.05]`, `tip` `[0.5, 1]`, `root_pin` 0.2, 3 to 5
     degrees). Bending the hair meshes instead was rejected as invalid topology.
  5. `modifier` `add` `physics` for each: `targets` that warp, `config` with `id`, `name`, `inputs` (AngleX, AngleY,
     AngleZ, BodyAngleX, BodyAngleY, BodyAngleZ; the two Y inputs are not tried yet), `outputs` and `segments`.
     `author_physics` refuses generated parameters as inputs.
- **Gesture arms** (think, wave; Yumi, shown in desktop-hub). Generate each posed arm alone, shoulder to fingertips,
  on the key colour with the sheet attached. Scale it by hand and forearm length (the generator draws it larger,
  about 1.7x here). Think: shift the forearm so the elbow stays in the cuff and the finger reaches the chin; put the
  layer above the face. Wave: place sleeve and forearm below `topwear`, so the flat shoulder edge is hidden, as two
  layers with skin painted on under the cuff. Name them `handwear N-*` with numbers the resting arm layers do not use
  (2 and 3 on Yumi). psd2live numbers the mesh ids
  of same-tag layers in its own order (`ArtMeshHandwearL` was layer `handwear 3-l` on the moth), so look each id up by
  its name (`workspace_inspect` `target`). After import: `parameter` `create`
  (`ParamArmThinkL`, `ParamArmWaveR`, 0 to 1; `ParamHandR`, -1 to 1), `keyform_apply` `set` `opacity` 0 and 1 on the
  gesture meshes and 1 and 0 on the resting arm they replace, plus keys at 0.48 (still resting) and 0.52 (swapped): a
  long crossfade leaves both arms half transparent and the chest shows through. Then `rig_deform` `rotate` (+-10 degrees, `pivot`
  normalised to the mesh bounds, at the elbow) on the forearm at `ParamHandR` -1 and 1. `author_axis` with
  `mirror: true` reported success for this rotation but did not move the mesh. desktop-hub's wave pose drives
  `ParamArmWaveR` and `ParamHandR`; the thinking state drives `ParamArmThinkL`.
- **Hair and cloth motion (simulation)** (Yumi: hakama, sleeves, ribbon, ponytail). The simulation moves each mesh
  from weights, then bakes to `ParamSim...` parameters and pendulums that the export carries.
  1. Paint pins: `vertex_group_paint` through `workspace_call` (it is not a tool of its own), `kind: "pin"`,
     `action: "gradient"` with weight 1 at `from` and 0 at `to`. Pin 1 follows the body (waistband, hair roots), 0 swings
     freely. On a sleeve that shares its mesh with the arm, pin everything (a gradient below the mesh), then
     `brush` `subtract` 0.7 on the outer hem corner only.
  2. `simulation` `put` with `id`, `kind` (`cloth` or `hair`), `targets` (mesh ids) and `material_preset` (`cotton`,
     `silk`, `hair`). Head and body inputs are filled in. Then `simulation` `bake`. Not `model_apply_preset`.
  3. A long skirt swung to its limits and its hem broke apart at the defaults. What held: `material` `goal` 0.4 and
     `damping` 2.5, `exaggeration` 1.0, `outputs` `gain` 0.5, then bake again. `compare` metrics did not show this;
     look at the preview.
  4. After every export run `python -I scripts/rename_sim_params.py <export folder>`: an app-imported project exports
     these parameters as `modifier:...`, which `audit_moc3.py` rejects, and renaming through `outputs` `id` had no
     effect. Then audit.
  5. Preview with `contact_sheet.py --motion` and look at the frames of the widest swing: art hidden under the cloth
     (here the tops of the socks) can show. The
     split must give the cloth layer its whole edge, lines included (a hem strip left on the feet layer stayed put and
     looked torn off), and the layer under it a plain extension up behind the cloth. After fixing art use `project`
     `reload_psd`, then bake each simulation again.
- **Brows (or lashes) show through the bangs.** psd2live does this on purpose with copies drawn over the hair. Turn it
  off: `modifier` `stack` gives the ids, then `enable` with `enabled: false` on `brow.see-through` (lashes:
  `eye.see-through`). `settings_update` refuses `seeThroughBrows` on a project with a modifier stack.
- **Neck shifted sideways in the export** (Yumi, app-imported project). The app view shows the neck centred, the
  exported `.moc3` pulls it left of the chin. Turning off `face.neck` fixed it (`modifier` `enable`, `enabled: false`).
  Check the export, not the app view.
- **Head looks flat when turning.** Small head limits leave little parallax. `modifier` `update` the `face/fitted`
  entry (`type`, `id` and its whole `config` from `modifier` `stack`): `strength` 1.25, `values` `depth` 130 and
  `perspective` 30 held on Yumi; `strength` 1.4 with `depth` 150 and `nodDepth` 50 opened a gap under the hair bow.
  The same strength pulls the
  eyes together when looking up: set `values` `look` to 30 (default 100), which stopped it on Yumi.
  `settings_update` refuses `headStrength` on a project with a modifier stack. Do this before the head limits.
- **Knees cross on a body nod down** (moth girl, `ParamBodyAngleY` -10). The generated `Legs` warp pinches the legs
  together; splitting `legwear` per side does not help. `keyform_apply` `reset` on that warp with `along`
  `["ParamBodyAngleY"]` for every key at Y -10 (each X and `ParamProportion` value). The legs then hold still there.
- **A half blink looks jagged** (moth girl, heavy lashes). Give the `eyelash` layer the upper lid only, then cut over to
  the closed lash: `keyform_apply` `set` `opacity` on the `ParamEyeLOpen` keys 0, 0.06, 0.55, 0.6 (lash, eye white
  and iris 0, 0, 0, 1; `EyeClose` 1, 1, 1, 0), same for the right eye.
- **Legs look cut off when the body moves.** The skirt layer carried thigh pixels below its hem. Cut the skirt along
  the hem edge itself and fill the thighs under it in the tone just below the hem.
- **Head angle limits in the model.** `parameter` `update` with `min` and `max` on `ParamAngleX/Y/Z`. The export clamps
  and the rig stays the same inside the limits, so no byte patching is needed. Do this **last**: with narrowed limits,
  later geometry edits fail ("Geometry cannot be evaluated"), because the keys at 45 and 30 degrees are out of range.
- **Reimport replaces the project.** It loses manual edits, so keep the calls in a script and replay them.
- **Check the export, not only the app view.** Run `audit_moc3.py` and `contact_sheet.py` (also `--motion`) on it.

## Target app (desktop-hub character pack)
Zip `character.json` (`format` 1, `name`, `persona`, `voice`, `motion.gains`, `models.stand`), the `.moc3` and the
texture, then Mascot, Look, "Import zip...". A pack does not load `physics3.json`: the app moves `ParamHair*` itself,
so those exact ids must exist. Set `motion.arms: true` only when the arm parameters exist.

## Cubism Editor fallback
Only for what psd2live cannot fix, after all psd2live fixes: open the exported `.cmo3`, save, close and reopen it, then
fix it there. A new psd2live export overwrites those changes, so from then on edit only in Cubism ("Replace
[old .psd]" for changed art, `cubism-rigging.md`) and back up the `.cmo3` after each block. Exporting from Cubism for an
older runtime (SDK 4.0) breaks the open mouth's texture coordinates; fix them with
`docs/phase0-scripts/patch_mouth_uv.py` and a per-character `mouth_uvs.json` (bad values from the Cubism export, good
ones from psd2live's own `.moc3`). No script extracts them: load each `.moc3` in Cubism Core and copy the open mouth
mesh's vertex UVs (`drawables.vertexUvs`) into `bad` and `good`.

## Hidden art for head turns (what made Ember choppy)
Measured on Ember (AI-split art): finer psd2live meshes (`--mesh-spacing 24`) changed nothing, so choppy turns come from
missing art, not from mesh density. psd2live turns parts as depth layers and shows whatever is behind them. Before
running it, check the PSD for each of these (the first two are scripted in `rename_ember.py`):
- **Eye whites solid under the iris.** psd2live clips each iris to its eye white; a hole in the white where the iris
  sits makes the iris vanish. Fill the white under the iris and any enclosed hole.
- **Eye whites carry no skin.** A skin patch on the eye-white layer squashes into a smudge when the eye closes. Cut the
  layer to the eye opening, fill it flat white and repaint the face around it as plain skin (`rename_ember.py`).
- **Neck runs up behind the jaw.** A neck that starts at the chin shows back hair through the gap when the head tilts up.
  Extend it up inside the face outline with its own top colour. Run it well up behind the jaw and leave spare skin under
  the collar, or a tilt opens a gap (Yumi).
- **Back hair stays behind the face and the front hair** in the layer order.
- **Back hair is a depth layer.** psd2live shifts it against the head as the head turns, so a flat back hair shows as a
  brown dome at the extreme angles (X 45, Y 30). Pulling its outline in by 16 px and widening the neck behind the jaw
  were tried on Ember and did not remove it (the neck widening added visible patches), so do not rely on art for the
  extremes: cap the head angles. Inside the caps the dome is gone.
- **Body art behind the braid.** If the braid hid the collar and shoulder, a tilt shows grey there. Generate the sheet
  again with the braid behind the back (`art-generation.md`), check it lines up with the sheet, and fill the hidden
  jacket pixels from it, plus a still copy of the neck base under the collar opening (`rename_ember.py`). Worked on
  Ember. Mirroring the other side of the body into the hole looked worse.
- **Covered edges of hair pieces, braids and sleeves are drawn, not cut.** Hair pieces end where the head hid them; at
  a tilt that edge shows as a chopped end. Paint 20 to 40 px past the covered edge, and put body art behind a braid.
- **Check by turning, not at rest.** Run `contact_sheet.py` face crop and look at X, Y and Z at the cap and at the
  extreme; the scripted `--motion` preview drives head, body X and Y, blink, mouth and breath to their full ranges (head 45/30/30), so judge a preview
  made on a copy with the ranges patched to the caps (Ember: X 12, Y 10, Z 20), or it shows poses no app will use.

**Next character: generate turned and tilted art.** Parallax of front art cannot invent the hidden sides. Ask the image
model for the same character turned about 20 degrees left and right and tilted about 15 degrees left and right (same
framing, flat key background), plus the back hair and neck from those angles. Use them as reference to paint the covered
edges, back hair and neck-behind-braid, or as extra poses to crossfade, so the extremes can be shipped instead of capped.
Shipping the caps in the model itself (moc3 parameter min/max, Ember: AngleX 12, Y 10, Z 20) makes any app clamp;
see "Head angle limits in the model" under "Recipes".

Even with this, set a head cap in the app and run the polish checklist; it reduces choppy turns, it does not remove
the need to check them.

## Polish checklist
Run in order, at the real display size, in the target app. Any failure goes back to step 4. A hand-rigged FREE model
is held to these checks only as far as the caps allow.

1. Layers and parents: face parts move with the head, arms and sleeves with the body, no stray parts.
2. `audit_moc3.py` on the export: no BAD IDS, parameter ids match what the app writes, moc3 version loads.
3. `contact_sheet.py` on the export: no gaps, specks, halos or doubled parts at any parameter min and max.
4. Head turns: X, Y, Z alone and combined at the app's own limits, no fragments at hair, ribbons, jaw or neck.
   Cap the limits where artifacts start.
5. Blink: full and half closed, no dark line on the lid, no iris showing through.
6. Mouth: open 0 to 1 and form -1, 0, +1 alone and with the head turned, no teeth or tongue outside the lips.
7. Brows and expressions: every `.exp3.json` and each blush or other effect parameter in its own tile, no pieces or
   leaks.
8. Motion: `contact_sheet.py --motion` with physics. Hair, breath and fades move without popping. Every loose part
   (hair, cloth, ornaments) lags behind head and body movement (X and Y) and settles; if the target app cannot play the
   physics, judge this in psd2live's preview.
9. If the target app uses gestures: each one reads at mascot size; both arm layers do not ghost during the crossfade.
10. Identity: side by side with the approved sheet; same face, colours and proportions.
11. Loads in the target app's Cubism runtime.
12. Short preview recording; the user approves it.

Record the outcome per item in the manifest `notes` (pass, fail with fix, or accepted defect with the reason).

## FREE variant (reduced)
psd2live's output (80 parameters, 38 meshes, 43 warps) is over the FREE parameter cap, so a FREE Editor cannot open it for edits.
If the user must finish a model in a FREE Editor, rig by hand with `cubism-rigging.md` (standing model: about 28 meshes, 25 deformers, 27 parameters), and use psd2live's
export only as a reference for names and keyform values. Stay inside the caps in `export-runtime.md`: 30 parameters,
2 per object, 100 meshes, 50 deformers, one 2048 texture. Keep the standard parameters (head X/Y/Z, body, eye open,
mouth open and form, brows, breath) and drop the extras first: gesture arms, tears, blush, eye smiles, extra physics
chains. Run the polish checklist with these differences: item 9 is skipped, items 3 to 8 cover only the parameters
that exist, and the manifest `notes` say which were dropped for the caps.
