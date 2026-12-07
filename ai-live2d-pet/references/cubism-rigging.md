# Cubism rigging recipe (standing model)

Values are starting points from earlier characters; tune by eye. Editor 5.3 UI labels; the official external API cannot
edit meshes, deformers or keys, so these steps are manual (guide mode) or driven by computer control (`computer-use.md`).

## Setup
1. ctrl+o the PSD, "Create new model from PSD file". Select all, ArtMesh, Automatic mesh generation, outside interval
   ~40 (35 for a small character), margin 8-10, inside interval 60 where used. Confirm.
2. Auto Generation of Deformer. Expand the tree and fix wrong parents (Remove ArtMesh, select the right deformer, Add to
   deformer hierarchy). Face parts must end under Face Rotation (else the face stays still while hair moves). Hands and
   both arms under Breath (else they lag or double). Sleeves under Breath; halo or other accessories out of Face Warp,
   into Face Rotation. Check each Deformer field in the Inspector after reparenting; ctrl+z undo is not obvious.
3. Skip "Generate Face Deformer". "Generate Face Motion" finds the warps. Raise levels (default 10 is too weak):
   Angle X face 14 / eye 18 / mouth 18, Angle Y 12 / 15 / 15 (max 25).

## Keys and parameters
- **Hair:** a Hair Warp over hair (or front hair and side locks), keyed on Angle X/Y: box-select a grid, drag one purple
  point, then Modeling > Parameter > Synthesize corners (ctrl+4). Typical warps: Hair, Tail (Hair Side), Lock (Hair Front).
- **Blink:** lid layers under the Eye warps, opacity 100 at EyeOpen 0 and 0 at 1; lash, iris, eyewhite fade to 0. Key the
  meshes, not the eye warps, when the FREE edition already uses their 2 parameters. After a re-import, new layers land in
  a `<psd> (Correspo...)` part: mesh them, set Deformer, then in the texture atlas double-click and Automatic layout.
- **Irises:** Clipping ID to the eye whites; ctrl+d on a selected iris creates its Eyeball warp, keyed on Eyeball X/Y.
- **Breath:** 2 keys, lift the top edge a little. **Body Z:** 3 keys, move the top grid row. **Angle Z** on Face Rotation.
- **Mouth Open:** `mouth_open` under the Mouth warp, draw order 600, opacity 0 at 0 and 100 at 1. Mouth Form +1 = smile
  (flip vertically with the box handle). Brow L/R Y on the Eyebrow Position warps.
- Arms on Breath; Hair Move Front/Side (hair), Hair Move Back (coat tails, sleeves). Lids, mouth, brows (arrow keys) and
  hair can be keyed directly on meshes.
- Re-import with "Replace [old .psd]" keeps rig and keys (Yes to deleting the unused image). Re-meshing a keyed mesh
  keeps keys. Force a re-mesh by changing an interval and back, then Automatic layout in the atlas.
- Limits of a front rig: the head outline cannot turn; hidden areas are smears. Cap turns where artifacts appear
  (example: Angle X/Y at 17/14, Angle Z small, since tails uncover jagged hair at ~8 degrees).

## Walking model (second, 3/4)
About 7 layers, no auto deformers. Per leg: warp "Leg Step", then a rotation "Hip" as parent. It appears in the wrong
place: set the warp's Deformer to Root, drag the rotation to the hip (status bar shows PSD pixels), set Deformer back.
- `ParamWalk` -1/0/1: positive angle is clockwise; +1 = far leg -16, near +16; -1 opposite.
- `ParamStep` -1/0/1: box-select the two lower bezier rows, Up arrow ~12 times (far leg at +1, near at -1). Arrows move
  the whole selection; dragging a green point moves only it.
- Head rotation at the neck (Angle Z +-30 -> +-15 deg), Breath warp over head and torso, lids as above.
- Head Tilt: create with one lid selected, set back to Root, drag the pivot to the neck, then set the Deformer of head,
  lids and tails together.
- Leg masks: everything below a hand-traced hem, then give the hem outline back to the torso (else a loose line).
- Before rigging, record hip and neck pivots in PSD pixels per character; never reuse another's.

## Seated model
Deformers by hand: Breath (torso, Head Tilt) > Head Tilt (tails, Head Turn) > Head Turn (head, mouth, lids); one Leg
Swing warp per leg. Head Tilt about +-6 deg at Angle Z +-30. Head Turn (Angle X/Y): move only the middle column, ctrl+4.
`ParamLegSwing` -1/0/1: box-select the two lower rows, arrows, then the bottom row again.

## Traps
- Opacity field stays grey until the slider is exactly on a key: type the value into the parameter field.
- Before each box-drag select another part, then the warp again: a drag starting on old selection handles moves or flips
  the selection, visible only when the key is reopened.
- Dragging the centre of an unselected warp moves the whole warp: box-select points.
- "Add parameter" inserts after the selected row.
- Plan every parameter beyond the standard 27 against the edition cap before adding it (FREE: 30).

## Richer standing rig (PRO, past the FREE caps)
Proven on one character (about 40 parameters). Save under a new name after each block (`name_g1.cmo3`, `_g2`, ...).
Keep the existing parameter IDs: the app writes them by name.
- **Hierarchy:** Breath on top, then a Body Rotation (pivot at the belt) and Body Warp over torso, arms, neck and Face
  Rotation. Legs and skirt stay outside so the feet stay planted.
- **Eyelid:** keys 0 / 0.5 / 1 on EyeOpen, swap open, half and closed lash and lid meshes by opacity, and also squash
  the eye warp about the eye centre (about 0.85 at 0.5, 0.7 at 0) so it deforms, not only fades. If a double lash
  shows, narrow the crossfade (extra keys at 0.25 / 0.75).
- **Mouth:** all mouth layers in one warp. Open: inside appears by 0.25, lower lip and cover move down, upper up a
  little. Form -1/0/+1 moves the corners. Synthesize corners, then check the 3x3 grid and with the head turned.
- **Body:** `ParamBodyAngleX` (twist), `Y` (lean), optional custom lean / weight shift.
- **Arms:** a painted arm per gesture, one 0..1 parameter each (`ParamArmWaveL`, `ParamArmThinkL`, ...): its opacity
  goes 0 to 100 while a warp over the resting arm goes 100 to 0. Key a forearm swing for a wave. The app should switch
  quickly: during a crossfade both arms show ghosted.
- **Expressions:** `ParamCheek` (blush), `ParamBrowLAngle/RAngle`, `ParamBrowLForm/RForm`, `ParamEyeLSmile/RSmile`,
  custom `ParamTear`. Key only what the app will write; the rest never show.
- **Physics:** outputs `ParamHairFront/Side/Back`, plus own parameters and chains for ribbons and coat if they should
  swing; inputs Angle X/Z and Body Angle X/Z. Paint what is behind anything that now swings.

## More traps
- Tiny strokes (brows, lip lines) get empty meshes from auto mesh and degenerate warps. Mesh them by hand, move them
  to a sound warp, Modeling > Edit Form > Revert to Original on each keyform, then redo the atlas Automatic layout.
- Layers sharing a draw order with overlapping art (walk legs) can look wrong: give each its own draw order.
- Eye warp names can end up crossed against layer sides and parameters: go by the layer name and verify with a wink.
