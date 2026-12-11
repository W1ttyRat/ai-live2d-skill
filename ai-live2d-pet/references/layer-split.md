# Splitting the sheet into layers

Output: one full-canvas transparent PNG per layer (same size as the canvas, so no offsets), in a layer-name set
Cubism and the rigging notes expect.

## 1. Key the background
`python -I scripts/key_background.py in.jpg out.png --key magenta` (or `green`). Formula: `m = min(R,B) - G`,
alpha = `1 - clip((m-70)/110, 0, 1)`, binary opening to remove speckle, strip a 2 px fringe. Green key uses the
mirror formula `G - max(R,B)`. If an off-shade background (dull pink, not magenta) stays
opaque, lower the thresholds (for example `--lo 15 --hi 45`): set `--hi` just under the background's own
`min(R,B) - G` and check the result on a contrasting colour. Glitch bars or specks on the outline: rebuild rows along the edge slope (symmetric art:
mirror pixels). Do not inpaint every key-coloured pixel, it smears the glow rim.

## 2. Write the split script (measurements only, helpers in `scripts/split_lib.py`)
`sys.path.insert(0, "<skill>/scripts"); from split_lib import *`. Only the numbers are per character; the logic is shared:
`Splitter(sheet).take(name, mask)` (first claim wins), `poly`, `ellipse`, `hull`, `Splitter.diag(path)`, `smear`,
`hair_back_blob`, `dilate_into`, `match_channels`, `fit_affine` + `warp`, `key_by_distance`, `despill`.
- Re-measure the crop box and each region on a downscaled preview (for example a 2000-px-wide frame with `S =
  width/2000`) or polygons read off 2x crops. Draw masks by colour regions, polygons or both.
- Apply masks in priority order with `take(name, mask)`. Write `sp.diag(path)` (coloured by layer) and inspect it.
- Fill hidden parts so rigging can move things apart: `smear(rgba, known, region, blur)` (nearest colour + blur) for face under bangs and eye
  holes, neck behind the collar, legs under skirt, `hair_back` (`hair_back_blob`, about 0.75x the hair colour), jacket under
  each sleeve. Prefer a separate AI part image (art-generation.md) over smears when quality matters.
- Eyes: lash = darkest, iris = most saturated, eyewhite = pale near the iris plus convex hull. Blink uses drawn `lid_L/R`
  layers (skin patch plus lash curve). `mouth_open` is a drawn ellipse unless an AI part image exists.
- `dilate_into` structural layers ~3 px into real neighbours to avoid seams. A light line at jacket/skirt means extend the
  skirt under the jacket. Split sleeves along a seam and fill the jacket under them.

## 3. Layer names (keep)
`hair_back, hair_tail_L/R, boots, socks, legs, neck, skirt, jacket, shirt_tie, hands, arm_L/R, face, mouth,
mouth_open, eyewhite_L/R, iris_L/R, lash_L/R, lid_L/R, brows_L/R, hair_front, ribbons_L/R, misc`.
Richer upgrade (needs PRO past the FREE caps): `upper_arm, forearm, hand` per side, `face` under bangs, hair
front in 3 locks plus `hair_side_L/R`, `hair_back` in 2, tails in 2 segments, `highlight`, `teeth`, `tongue`,
`torso`, front/back jacket panels, skirt in 2 layers.

The painted split (section 6) replaces some of these names with finer ones; use its names there.

Groups (become PSD groups, then Cubism parts): `P_Face, P_EyeL, P_EyeR, P_BrowL, P_BrowR, P_Mouth`.
**Left/right trap:** Cubism "L" is the character's left, which is the image right. Put `*_R` layers in `P_EyeL` and
`P_BrowL`.

**For psd2live (the main path)** the first run takes one state of everything: one closed and one open mouth drawing (no
skin covers or separate lip lines), open lashes and closed lashes only (no half-closed lashes, no `lid_*`), the resting
arms and no tears. Keep the other states as separate files; renaming and gesture arms are in `psd2live-rigging.md`. The
lid, cover and all-states layers described below are for the Cubism Editor fallback.

## 4. Walk and seated variants
- Walk (3/4, mirrored to face right): about 7 layers. Near and far leg as own layers (boot in the leg layer), thighs
  filled under, tails or pigtails a bottom layer. Compare figure width left and right of the feet against the standing
  model (share of height): too wide and the runtime shrinks it, making it jump in size on the first step.
- Seated: tails, two legs, skirt (own layer in front of legs), torso, head, mouth, two lids. Paint the drawn ledge in
  the key colour before keying. Legs may foreshorten: re-mesh after shorter art.

## 5. Write the .ora and check
`python -I scripts/write_ora.py layers.json out.ora` (see script header for the JSON). Then
`python -I scripts/composite_preview.py out.ora --bg "#7f7f7f"` and compare with the sheet, also with front
layers hidden (`--hide hair_front,face`). Fix before exporting the PSD.

## 6. Painted hidden areas (instead of smears)
Smears are fine for a first rig. Where hair hangs behind clothing (a ponytail behind a shawl), take the covered part
from the generated hair image; a flat fill showed on the moth girl. For quality, replace them with part images (`art-generation.md`) and leave the
segmentation of the visible sheet unchanged, so the character stays the same.
- **Align** each piece to the sheet with `fit_affine` + `warp` on hand-measured landmarks (iris centres, chin tip, mouth
  centre; for legs: sock top, sole, knee width), read off 4-6x crops with a pixel grid. Re-measure per generation.
- **Colour:** (`match_channels`) match generated pieces to the sheet per channel (mean and std) over the pixels visible in both. When the
  generated design differs from the sheet, take only its tone and blend it with the flat fill.
- **Key:** despill and borrow the 2 px edge colours from inside. If the background came out a muted green, key by
  colour distance from it (`key_by_distance`, `despill`) instead of `G - max(R,B)`.
- **Face:** `face` is skin only; `eyewhite_*` and `iris_*` complete (inpaint the highlights out of the iris).
- **Eyes per side:** `lash_open/half/closed_*` and `lid_half/closed_*`. All states stay visible in the file; the rig
  fades them. **Mouth:** oversized `mouth_inside`, `mouth_cover_upper/lower` (skin copies of the face over it),
  `mouth_lip_upper/lower`.
- **Arms:** `upper_arm_*`, `forearm_*` (cut at the elbow with an overlap, about 25 px on one character), `hand_*` with
  the wrist carried under the cuff. Painted pose arms are their own layers (`arm_wave_*`, `arm_think_*`,
  `arm_point_*`), left visible in the file like the eye states; preview the resting pose with `--hide`. Fit their length and sleeve width to the sheet arm or they look pasted on.
- **Strands:** tails in 2 segments and front hair in 3 locks, 10-20 px overlap.
- **Check composites** beyond the plain one: eyes open/half/closed and mouth open; arms out and in (what sleeve
  overlaps uncover); legs with skirt and jacket hidden. Trim hair or cloth fill that only the arms hid, or it shows
  when an arm is swapped out.
