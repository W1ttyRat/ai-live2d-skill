# Project folder and manifest

Create one folder per character with `python -I scripts/init_project.py <folder> <name>`. Keep it out of any
repo unless the user wants it committed: art, `.psd` and `.cmo3` are large and hand-made, so add a `.gitignore`
and tell the user to back the folder up.

```
<name>/
  manifest.json
  art-src/ai/        approved generated images (sheet, parts)
  art-src/layers/    keyed and split full-canvas PNG layers, .ora, preview
  rig/               .psd per iteration, .cmo3 (new name after each rigging block)
  export/            .moc3, texture_00.png
```

`manifest.json` is the resume point. Update it after every stage; on a new session read it first and continue
from `stage`.

```json
{
  "name": "mochi",
  "idea": "original fox-eared girl, mint scarf, amber eyes",
  "originality_confirmed": true,
  "browser": "chrome",
  "image_tool": "gemini",
  "rights_confirmed": false,
  "mode": "guide",
  "cubism_edition": "free",
  "models": ["stand"],
  "key_colour": "magenta",
  "stage": "sheet",
  "images": [{"file": "art-src/ai/sheet-1.jpg", "kind": "sheet", "approved": true, "prompt": "...", "notes": ""}],
  "checkpoints": {"sheet": false, "parts": false, "layers": false},
  "rig": {"parameters": 0, "meshes": 0, "deformers": 0},
  "notes": "pivots in PSD px, mesh settings, traps hit, deformer decisions",
  "next": "one concrete sentence for the next session"
}
```
End each phase in its own session (`token-budget.md`): write `notes` and `next` so the next session needs nothing else.
`cubism_edition` is `free` or `pro`; the script writes `free`, so ask the user and overwrite it. `image_tool` is `gemini`, `chatgpt` or `user`, and empty until the user has chosen. `rights_confirmed` is explained in `image-source.md`. `browser` only matters for the web tools.
`stage` is one of: `idea, sheet, parts, split, krita, rig, export, done`. Set a checkpoint to true only after
the user's own approval message.
