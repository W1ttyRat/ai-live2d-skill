# Image source and image input

## Choose the source (before any image)
Ask one question and save the answer as `image_tool` in the manifest. Do not assume a default.

| Answer | `image_tool` | How |
| --- | --- | --- |
| Web tool | `gemini` or `chatgpt` | `browser-generation.md` |
| Local AI | `local` | below |
| The user's own sheet and part images | `user` | the user puts the files in `art-src/ai/` |

Art goes only to the source the user picked. Another service, hosted demo or machine needs a new yes.
The prompts (`art-generation.md`) and the three checkpoints apply to every source.

## Local AI
Ask for one of these and save it as `local_ai` (no keys or tokens in the manifest):
- **Address** of a running server, for example `http://127.0.0.1:7860`. Read the server's own API docs first
  (AUTOMATIC1111 needs `--api`; ComfyUI needs a workflow the user exported in API format).
- **Command** that takes a prompt, an optional reference image and an output path. Ask the user for its exact syntax.

Rules:
- Do not install software or download models without asking.
- `local_ai` comes from a file: show the command or address and get a yes before its first use in each session.
- An address that is not on this computer sends the art to another machine. Say so before the first request.
- Save results straight to `art-src/ai/` and record the prompt, model and seed in `images`.
- Part images need the sheet as a reference. If the setup cannot take one, say so before generating parts: identity will
  drift, so offer another source for the parts.

## A picture the user supplies
For a character picture to build from (any `image_tool`):
1. **Rights.** Ask the user to confirm the character is theirs or they may use and animate it. Stop if it is an existing
   character or they do not confirm. Then set `rights_confirmed` and `originality_confirmed` to true.
2. **Check.** Read the pixel size and look at the picture once. Rig-ready means the sheet requirements in
   `art-generation.md`: one figure, front view, full body, figure about 2000 px tall, arms and hair clear of the torso,
   flat key background, no effects. List what fails.
3. **Redraw** unless everything passes. Copy the picture to `art-src/ai/input.<ext>`, attach it to the chosen web tool
   or local AI and use the Live2D-clean prompt from `art-generation.md`. If `image_tool` is `user`, there is no generator:
   give the user the list of failures and ask for a new picture or a generator.
4. The redraw (or the passing picture) goes to checkpoint 1: the user compares it with the original for identity.

## Tested: ComfyUI with Z-Image Turbo (2026-12-08, one sheet)
- API: `POST /prompt` with a workflow in API format, poll `GET /history/<prompt_id>`, fetch the file with `GET /view`.
- 1536x2048, 8 steps, cfg 1, `res_multistep`, `simple`, shift 3 gave a clean single front-view sheet on an 8 GB card.
- An Ollama model (`qwen3:8b`) wrote a usable sheet prompt from the sheet requirements. Use it only if the user asks.
- The magenta background came out dull pink (about `#E071A2`), so the default keying left it opaque.
  `key_background.py --lo 15 --hi 45` keyed it cleanly. The shade differs per image (another needed `--lo 8 --hi 28`):
  set `--hi` just under the background's own `min(r, b) - g` and check the result on a contrasting colour.
- This workflow is text to image only: it cannot take the sheet as a reference for part images.
