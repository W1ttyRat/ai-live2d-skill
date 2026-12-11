# Project folder and manifest

Create one folder per character with `python -I scripts/init_project.py <folder> <name>`. Keep it out of any
repo unless the user wants it committed: art, `.psd`, `.psd2live` and `.cmo3` are large and hand-made, so add a `.gitignore`
and tell the user to back the folder up.

```
<name>/
  manifest.json
  art-src/ai/        approved generated images (sheet, parts)
  art-src/layers/    keyed and split full-canvas PNG layers, .ora, preview
  rig/               .psd per iteration, .psd2live project (fallback: .cmo3, new name after each rigging block)
  export/            .moc3, textures, physics3.json, .cmo3
  *.py               this character's split and rename scripts, and the MCP calls to replay after a reimport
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
  "cubism_edition": "",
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
`cubism_edition` is `free` or `pro` and stays empty unless the Cubism fallback is used, and `image_tool` is `gemini`, `chatgpt` or `user`; both are empty until the user has chosen. `rights_confirmed` is explained in `image-source.md`. `browser` only matters for the web tools.
`stage` is one of: `idea, sheet, parts, split, krita, rig, export, done` (`krita` means building the PSD, with or without Krita).
Record the psd2live version in `notes`. Set a checkpoint to true only after
the user's own approval message.
