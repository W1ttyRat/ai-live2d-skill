---
name: ai-live2d-pet
description: Turn an original, AI-generated character into a rigged Live2D model (.moc3 + textures) for a desktop pet, VTuber-style avatar or app mascot, using only AI art and psd2live (Cubism Editor only as a fallback, Krita optional). Covers the whole pipeline - prompting image generators for a clean flat-background character sheet, splitting it into named layers with hidden parts filled in, layered .ora/.psd (script or Krita), Cubism rigging with psd2live or Cubism (meshes, deformers, parameters), standing/walk/sit models, and runtime export. Use this whenever the user mentions Live2D, Cubism, moc3, rigging a 2D character, desktop pet or mascot art, turning a generated character into layers, PSD layer splitting for animation, or making an animated character without hiring an artist, even if they do not name Live2D explicitly.
---

# AI art to Live2D desktop pet

Pipeline (the Cubism rigging fallback made three original characters; the psd2live path has made two, see `docs/PLAN.md` in the repo):

```
character sheet (AI, flat key background)
  -> keyed + split into named layers, hidden parts filled   (scripts/, references/layer-split.md)
  -> .ora with groups -> .psd (export_psd.py or Krita)      (references/krita-psd.md)
  -> psd2live: automatic rig, fixes through its MCP         (references/psd2live-rigging.md)
  -> psd2live moc3 + textures export, polish checklist      (references/psd2live-rigging.md)
     fallback only: Cubism Editor                           (references/cubism-rigging.md, export-runtime.md)
```

Read only the reference for the stage you are in. Start with `references/landscape.md` if the user asks what
tools exist or whether to do this by hand at all.

## Token discipline (always on, details in `references/token-budget.md`)
- **Quiet:** no step-by-step narration. Speak only at checkpoints, blockers, permission asks and phase ends.
- **Few screenshots:** batch actions, verify once per group, prefer text reads, use zoom or low scale. Show the user
  images only at checkpoints, as one contact sheet.
- **One session per phase:** art, then layers/Krita, then rig, then export. At each phase end save `stage`, `notes` and
  `next` in the manifest and tell the user to start a new session and resume from the manifest.

## End-to-end flow (when the user gives just an idea)
1. Create the project folder and `manifest.json` (`scripts/init_project.py`, `references/project-state.md`). On a
   returning session read the manifest and continue from its `stage`.
2. Before any image, ask where it comes from (once; skip if the manifest already has `image_tool`, but ask
   again if it is `local`) and save the answer (`references/image-source.md`): a web tool or the user's own images. If the user brings a
   picture, follow that file first. Turn the idea into prompts. For a web tool, run them through a browser
   (`references/browser-generation.md`). Default browser: Claude in Chrome (it can upload the sheet as a reference).
   The built-in pane cannot upload files, so it is only a fallback.
3. **Checkpoint 1, sheet:** show candidates, the user picks one. **Checkpoint 2, parts:** show the part images, the user
   approves or lists redos. Ask permission before each download batch.
4. Key and split into layers (paint hidden areas from part images), write the `.ora`, **Checkpoint 3, layer preview:** show it, the user approves.
5. Export the `.psd`, then rig, fix and export with psd2live (`references/psd2live-rigging.md`; if psd2live or its MCP
   server is not set up yet, start with its "Setup" section). Check poses with
   `view_render_poses` or `contact_sheet.py`, not desktop screenshots.
Never mark a checkpoint done without the user's own approval, and never go past one on your own.

## First, settle these with the user (one short question each, skip what is already known)
1. **Originality.** Only original characters. Never put an existing character, artist, game or app name in a prompt
   and never reuse parts of Live2D sample models. Say so once; it is the reason the user chose AI art.
2. **Mode** (only for Krita or the Cubism fallback). *Guide mode* (default): you prepare files, scripts and exact steps,
   the user clicks. *Drive mode*: you operate Krita and Cubism through computer control (`references/computer-use.md`). Offer both; drive
   mode is slower and fragile, so recommend it only for repetitive GUI steps.
3. **Cubism edition** (only if the Cubism fallback is needed). psd2live needs no licence. For the fallback ask, do not
   assume: PRO needs a paid or trial licence; FREE has hard caps that psd2live's output exceeds (see
   `export-runtime.md`). Save `cubism_edition` (`pro` or `free`) in the manifest. If
   the user asks to rig in Cubism, still say first that psd2live does it without a licence (a FREE Editor cannot open
   its rig for edits), then follow their choice.
4. **Which models.** A front-facing standing model is the finished result. Walk and seated models are optional extras for
   a pet that moves around or perches; each is a separate, simpler rig.
5. **Image source.** Web tool (Gemini, ChatGPT; see the terms warning in `browser-generation.md`) or user-supplied images. Never upload art to a service the
   user did not pick (hosted demos included).

## Principles that save the most time
- **Art quality decides everything downstream.** A calm front pose, thick clean outline, flat cel shading, arms and
  hair clear of the torso, no glow or glitch effects, one flat key-coloured background. Rigging cannot fix a busy
  silhouette; regenerate instead.
- **Ask the image model for parts, not just a sheet.** Hidden areas (face under bangs, eye whites, mouth interior,
  hands, neck behind collar) are the weak point. Request them as separate images with identical framing.
- **Hidden art decides how turns look.** The rig only moves what is drawn. Ask for hair pieces and braids drawn
  past where they are covered and a neck that runs up under the jaw, and expect to cap the head angles (psd2live's depth
  layers show back hair at the extremes); check the PSD before psd2live (`psd2live-rigging.md`, section on hidden art for head turns).
- **Paint gestures, do not rotate flat arms.** Rotating arm layers at shoulder and elbow does not read as a gesture.
  Generate a separate painted arm per pose and crossfade to it (`psd2live-rigging.md`, "Recipes").
  In the Cubism fallback each one costs a parameter (FREE has only about 3 spare past the standard 27).
- **Judge at the size it will be shown.** Small brow bends and eye smiles vanish on a mascot; check in the target app,
  not only in the Editor, before keying more subtle shapes.
- **Re-measure every character.** Crop boxes, regions and pivot coordinates never transfer between characters.
- **Keep layer names stable** (list in `layer-split.md`); the rigging notes and helper scripts rely on them.
- **Verify before rigging**: composite layers over a coloured background, with and without the
  front layers, and compare against the sheet. Cheap here, expensive after rigging.
- **Rig the minimum that reads well first** (head angle, blink, mouth open, breath), then add. Every extra
  parameter costs hand-keying time.
- **Back up the hand-made files** (`.psd2live`, `.cmo3`, `.psd`, source art). A rig cannot be regenerated from the sheet.

## Bundled scripts (Python, needs Pillow, numpy, scipy, plus opencv-python for `split_lib.py`; run with `python -I`)
- `scripts/init_project.py`: create the character folder, `.gitignore` and starting `manifest.json`.
- `scripts/key_background.py`: flat magenta or green key to transparent PNG, with despeckle and fringe strip.
- `scripts/split_lib.py`: helpers for the per-character split script (`Splitter.take`, polygon masks, `smear`, colour
  match, landmark affine fit, key by distance, despill).
- `scripts/write_ora.py`: folder of full-canvas layer PNGs + a small JSON order/groups file -> `.ora`.
- `scripts/export_psd.py`: `.ora` -> layered 8-bit PSD with groups, faint edge halos cleaned (needs psd-tools).
- `scripts/check_psd.py`: validate a PSD before rigging: depth, mode, duplicate or empty layers, masks, halos
  (needs psd-tools).
- `scripts/composite_preview.py`: composite layers over a chosen colour to check a split.
- `scripts/audit_moc3.py`: print parts, deformers, meshes and parameters of exported `.moc3` files and flag FREE caps
  (moc3 3 to 5; also flags invalid parameter ids).

The per-character *split script* is a short file of measurements (polygons, landmarks, colour thresholds) that calls
`split_lib.py`; see `layer-split.md`. Do not copy another character's numbers.

## When something fails
Check "Recipes" in `psd2live-rigging.md` and the "traps" sections at the end of `cubism-rigging.md`, `computer-use.md` and `art-generation.md` first;
most failures seen so far (Gemini refusals, wrong parent deformers, moc3 version rejected by the runtime,
opacity field stuck grey, second Cubism instance) are listed there with the fix.
