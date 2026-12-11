# Image source and image input

## Choose the source (before any image)
Ask one question and save the answer as `image_tool` in the manifest. Do not assume a default.

| Answer | `image_tool` | How |
| --- | --- | --- |
| Web tool | `gemini` or `chatgpt` | `browser-generation.md` |
| The user's own sheet and part images | `user` | the user puts the files in `art-src/ai/` |

Art goes only to the source the user picked. Another service, hosted demo or machine needs a new yes.
The prompts (`art-generation.md`) and the three checkpoints apply to every source.

## A picture the user supplies
For a character picture to build from (any `image_tool`):
1. **Rights.** Ask the user to confirm the character is theirs or they may use and animate it. Stop if it is an existing
   character or they do not confirm. Then set `rights_confirmed` and `originality_confirmed` to true.
2. **Check.** Read the pixel size and look at the picture once. Rig-ready means the sheet requirements in
   `art-generation.md`: one figure, front view, full body, figure about 2000 px tall, arms and hair clear of the torso,
   flat key background, no effects. List what fails.
3. **Redraw** unless everything passes; do not offer to rig a failing picture as it is. Copy the picture to `art-src/ai/input.<ext>`, attach it to the chosen web tool
   and use the Live2D-clean prompt from `art-generation.md`. If `image_tool` is `user`, give the user the
   list of failures and that prompt to run in their own image tool; if they have none, ask for a new picture.
4. The redraw (or the passing picture) goes to checkpoint 1: the user compares it with the original for identity.
