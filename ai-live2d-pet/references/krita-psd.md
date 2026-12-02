# Krita: .ora to .psd

Krita is only used as a converter here (plus optional repainting of hidden areas).
1. Open the `.ora` (ctrl+o, type the path, Enter).
2. Save As `.psd` (ctrl+shift+s). Use a new file name per iteration (`name_v2.psd`) so a Cubism import never
   overwrites a file that is open.
3. Repainting hidden areas (face under bangs, neck, legs under skirt): paint on the layer itself in Krita, keep it
   inside the layer's own alpha footprint, re-save as a new PSD, then use Cubism "Replace" import (keeps rig and keys).

Krita's command-line export hangs while Krita is open: use the window. Layer groups must be PSD groups, not
Krita-only features (clone, vector, filter layers do not survive).
Optional: a Krita MCP server can paint for you, but community servers are unaudited; review the code and keep it
project-scoped before installing.
