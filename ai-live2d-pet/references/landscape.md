# What exists (checked 2026-12-02, unverified details marked)

No tool covers art generation through a finished rigged model. Findings from web search:

| Tool | What it does | Fit |
| --- | --- | --- |
| Gemini / ChatGPT image generation | Character sheet and part images | Core of this skill; free tiers have daily image limits |
| See-through (github.com/shitagaki-lab/see-through, paper arXiv 2602.03749) | One anime illustration -> up to 23 semantic layers as PSD with depth order | Good for masks and underpaint; tested hosted demo gave blurry layers at 768 px, baked-in hair shadow on the face, no mouth interior. Running it locally needs a GPU. Authors say it is not a full Live2D generator |
| ComfyUI-See-through, PachiPakuGen (SAM 3 cleanup of neck/mouth) | Wrappers and post-processing for See-through | Optional; check SAM 3 license terms |
| psd2live | PSD -> Live2D-style meshes without the proprietary SDK | Not verified against current Cubism runtimes |
| StretchyStudio | Browser puppet rigging of See-through PSDs | Not Live2D `.moc3` output |
| Live2D Automation MCP server (glama.ai/mcp/servers/J621111/live2d-automation) | Proof-of-concept, drives Cubism GUI | Not finished; the skill's drive mode does the same by computer control |
| live2d-halfbody-skill (skillsllm.com) | Claude skill: one illustration -> half-body VTube Studio avatar | Different target (VTube Studio, half body); details unverified |
| Krita MCP servers (maryfellowes krita-mcp, halby24 KritaMCP, others) | Let an AI paint in a running Krita | Painting only, no Live2D awareness; community code, audit before installing |
| Bunraku (arXiv, July 2026) | Research: editable Live2D character from one illustration | Code availability unverified |

Gaps this skill fills: prompts that produce rig-ready art, a layer plan and naming that Cubism meshes well, the
Cubism rigging recipe (the editor itself has no scripting API in the free flow), export settings that
older runtimes accept, and the traps found while doing it.

Decision rule: if the user only needs a quick avatar, the hosted layer-split tools may be enough. If they need a
desktop pet with walk and perch models and clean layers, follow this skill and use See-through only for masks.
