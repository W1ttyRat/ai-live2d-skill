# Plan: text or image to a high quality Live2D model

Written 2026-12-07.

## Goal
From a text description or a reference image of an original character, produce a rigged, animated Live2D (2.5D) model
that looks consistent and moves naturally. A public Claude skill that anyone can use, proven on desktop-hub (the
author's desktop pet app, the "target app" below).

In this plan, "user" means the person running the skill and "author" means the maintainer of this repo.

- Before generating any image, the skill asks where to generate it: a web tool (for example Gemini or ChatGPT)
  or images the user supplies. The choice is saved in the manifest.
  Art is not uploaded to a service the user did not pick.
- Output: `.moc3`, textures, `physics3.json` and an editable `.cmo3`.
- Cubism PRO is the quality target. FREE stays as a basic tier with a lower bar. No local AI models are used.
- FREE caps: 30 parameters, 2 parameters per object, 100 meshes, 50 deformers, one 2048 texture.
- Not in scope: 3D, a standalone app, copying existing characters.

## Quality bar (a PRO model is done when all pass, judged in the target app at real size)
A FREE model is held to the same checks only as far as the FREE caps allow.

1. Same identity as the approved sheet.
2. No gaps, specks, halos or doubled parts at the limits of every parameter, alone and combined (head X/Y/Z, body).
3. Blink, mouth open and form, breathing and hair physics move without popping.
4. PRO only: gestures read clearly at mascot size. A FREE model passes without gestures.
5. Loads in the Cubism runtime at the intended export version.
6. The user approves a short preview recording.

## Automation research
Based on project READMEs and Live2D pages, checked 2026-12-07. Nothing was installed or tested.

| Tool | What it gives | Problem | Decision |
| --- | --- | --- | --- |
| [psd2live](https://github.com/tsunehimatoi/psd2live) (app GPL-3.0, some modules MIT) | Layered PSD to meshes, deformers, physics, `.cmo3` and `.moc3`, without Cubism Editor; has a command line and a local MCP server | Quality unknown; origin of its file writers not stated | Test first |
| [Official external API](https://docs.live2d.com/en/cubism-editor-manual/external-application-integration-api/) | Local WebSocket: read and set parameter values | Documents no mesh, deformer or keyform editing | Use for pose checks if useful |
| [CubismExternalEditMCP](https://github.com/nana7chi/CubismExternalEditMCP) (MIT) | Editing through the official API | Needs 5.4 alpha, expired 2026-09-14 | Revisit when 5.4 ships |
| [cubism53-native-mcp](https://github.com/OranImp/cubism53-native-mcp) (MIT) | Most capable: edits inside Cubism 5.3 | Attaches to the running editor process; may breach the [EULA](https://www.live2d.com/eula/live2D-editor-software-license-agreement_en.html), not confirmed | Do not use |
| [image-to-live2d](https://github.com/lvhaojie456/image-to-live2d), [live2d-auto-pipeline](https://github.com/CirnoOwO/live2d-auto-pipeline) | Image to first-pass model | Early; need an NVIDIA GPU, one a paid API key | Read for ideas |
| [image2live2d](https://github.com/Wzhang3912/image2live2d) | Writes `.moc3` itself | Reverse-engineered format, legal status open by its own account | Do not use |
| See-through | Image to rough layers | Blurry in our test | Optional: masks only |

## Approach
```
text or image -> approved sheet and part images -> split scripts -> layered PSD
  -> psd2live: automatic first rig            (fallback: Cubism by hand or computer control)
  -> Cubism Editor: check, fix, polish, export
  -> automated checks -> preview -> user approval
```
Do not build a new Cubism MCP now; psd2live already has a command line and an MCP server to drive. If psd2live falls short, in this order:
1. Adapt our layer names and splitting to what it expects.
2. Contribute fixes to psd2live, or keep a separate GPL fork. Do not copy its code into this MIT repo.
3. Write a small MCP over the official API once Live2D releases editing functions.

## Phases
Each ends with a user checkpoint.

| # | Work | Done when |
| --- | --- | --- |
| 0 | Test psd2live (details below) and make any PRO-only comparison | Go or no-go written down, with side by side captures against the hand rig |
| 1 | Quality harness: script that renders each parameter at min and max, plus head X/Y/Z and body combinations, into one contact sheet. First choose the renderer (Cubism Core in a headless browser, the target app, or psd2live) | Shows defects that were listed by hand for one existing model before the run |
| 2 | Image source: ask where to generate, support web tools and user-supplied images; update `init_project.py`, which accepts only `gemini` and `chatgpt`. Image input: accept a user's picture, check it is usable (pose, resolution; ask the user to confirm the rights), redraw to a rig-ready sheet | One image-based character reaches an approved layer preview |
| 3 | Splitting: reusable helpers for keying, alignment, colour match and hidden-part fill | A new character needs only measurements, not a new script from scratch |
| 4 | PRO rigging path from phase 0 result, with a fixed polish checklist; then the reduced FREE variant | One new PRO character passes the quality bar; one FREE model passes the quality bar as far as the caps allow |
| 5 | Dropped 2026-12-10: local GPU part generation and decomposition (see Open questions) | Nothing to do |
| 6 | Release: update skill, evals, README, licence notes; decide the default Cubism edition (`init_project.py` leaves it empty) | A fresh user finishes a model from text and one from an image |

### Phase 0 details
- Input: the latest Volt PSD (painted split). Kohaku's older split is too simple to judge the tool.
- First compare its layer names with the psd2live layer spec; rename if needed.
- Record the psd2live version. Export for SDK 4.0, not its 5.0 default.
- Time limit: two working sessions.
- Go if all hold: the `.cmo3` opens, saves and reopens in Cubism; the `.moc3` loads in the target app; blink, mouth,
  head angles and hair physics work with less fixing than rigging by hand. Anything else is a no-go.
- Note whether the result fits the FREE caps. If not, it only serves the PRO path.

## Later feature: animate command
Do not start this until phases 0 to 6 are finished and the main skill works correctly (a fresh user has finished a
model from text and one from an image, both passing the quality bar).

A second skill in the same plugin, for example `/ai-live2d-pet:animate`, adds to a finished model. It first tells the
user which kind of request it is, checks the edition caps and lists what it needs. Build in this order:

| Step | Request | Work | Needs |
| --- | --- | --- | --- |
| A | New motion with existing parameters (nod, sway) | Write `.motion3.json` and preview it | Exported model; an app that plays motion files |
| B | New movement the rig cannot do (brow tilt, lean) | New parameter and keys in Cubism, export | `.cmo3` |
| C | New thing (waving arm, hat, outfit) | New art, layers, rigging, export | `.cmo3` and `.psd` |

desktop-hub drives most movement from code, so it needs motion file playback before step A is useful there.

## Constraints and risks
- PRO work needs an active licence or trial. Trial use is for evaluation, not commercial use. The author's trial ends about mid January 2027; check Live2D's price and
  terms before relying on a paid licence.
- The FREE caps limit the basic tier's quality.
- A generated `.cmo3` may not survive a save and reopen in Cubism. Phase 0 must test it.
- Licence terms were checked 2026-12-10 (README, Licence notes). Still open: ownership of psd2live output, and whether a
  desktop pet that loads user models is an "expandable application".
- Fully automatic output at this quality bar is not proven by anything found. Expect hand polish.

## Open questions
- Local AI: dropped 2026-12-10 by the author's decision, so the skill uses none. See-through decomposition on an 8 GB
  RTX 3070 Ti also produced no layers in three tries.
- Walk and seated models: decided 2026-12-10, only the standing model is required for release.
- Default edition: decided 2026-12-10, the skill asks at project start; `init_project.py` leaves it empty.
