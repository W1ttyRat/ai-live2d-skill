# psd2live scripts (worked examples)

Worked examples for Volt (the test in [../phase0-psd2live.md](../phase0-psd2live.md)) and Ember. They hold one
character's layer names, pixel coordinates and texture coordinates, so do not run them on another character. Copy the approach and
re-measure.

- `rename_volt.py in.psd out.psd`: renames layers to psd2live's names, drops alternate poses, trims layers, flattens
  groups, moves the hair lock that corrupts the `.cmo3` to the top, swaps the mouth covers for one closed and one open
  drawing, fills two holes in the face layer.
- `patch_mouth_uv.py mouth_uvs.json exported.moc3`: after a Cubism export, writes the open mouth's texture
  coordinates from psd2live's own export. `mouth_uvs.json` holds the bad and good values for the Volt model. For a
  new character, read the good values from psd2live's `.moc3` and the bad ones from the Cubism export.
- `rename_ember.py in.psd out.psd`: the same for Ember's AI-split art, plus the art fixes (eye whites, neck, collar
  behind the braid). It reads `art-src/ai/view-nobraid.jpg` next to the script, so it runs from Ember's folder.
