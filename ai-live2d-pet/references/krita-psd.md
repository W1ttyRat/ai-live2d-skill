# .ora to .psd (script or Krita)

Two ways, both keep layer groups as PSD groups (Cubism parts).

**Script (no GUI, preferred when psd-tools is installed):**
`python -I scripts/export_psd.py name.ora name_v2.psd`, then `python -I scripts/check_psd.py name_v2.psd`.
It writes 8-bit RGB, no masks, drops alpha under 6% and pulls soft edge colours from the solid interior (no halos).
Install `psd-tools numpy pillow` in a venv in the project folder, after the user agrees.

**Krita:** open the `.ora` (ctrl+o, type the path, Enter), Save As `.psd` (ctrl+shift+s). With Krita closed,
`krita.com --export --export-filename x.psd x.ora` also works; it hangs while Krita is open. Layer groups must be PSD
groups, not Krita-only features (clone, vector, filter layers do not survive).

Use a new file name per iteration (`name_v2.psd`) so an import never overwrites a file that is open. A PSD
without real transparency makes the rig unusable: run `check_psd.py` or look before importing.

**Repainting hidden areas** (face under bangs, neck, legs under skirt): paint on the layer itself in Krita, keep it
inside the layer's own alpha footprint, re-save as a new PSD, then use psd2live "Model -> Reload PSD" (in the Cubism fallback,
"Replace" import); both keep the rig.
Optional: a Krita MCP server can paint for you, but community servers are unaudited; review the code and keep it
project-scoped before installing.
