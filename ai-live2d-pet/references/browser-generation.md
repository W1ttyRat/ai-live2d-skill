# Generating the art in Gemini or ChatGPT through a browser

The user gives an idea; you turn it into prompts (`art-generation.md`), run them in the image tool they chose, show
the results, and only continue with what they approve.

## Which browser
Default: **Claude in Chrome** (`mcp__claude-in-chrome__*`, read the `chrome-browser` skill first). It uses the user's
real Chrome and sign-ins and has `file_upload` and `upload_image` tools, which part images need to attach the sheet as
a reference. If the extension is not connected, tell the user and ask them to connect it.

**Tested 2026-12-02 on Gemini (signed in, Plus plan):** `file_upload` attached a PNG and its thumbnail showed in the
prompt box (nothing was sent). Recipe: open the "Upload & tools" menu first (clicking `Upload & tools` creates the hidden
inputs), `find` "file input", pass the `ref` of a `file-input` to `file_upload`. Do not click "Upload files" (opens a
native picker Claude cannot use). `file_upload` only accepts paths this session may read, so keep the project folder
inside the session's working directory or have the user run `/add-dir` for it, else the call is refused. Always
screenshot to confirm the thumbnail before sending a prompt. ChatGPT was not tested.

**Download tested 2026-12-02 (Gemini via Chrome):** clicking the download icon (tooltip "Download full size") at the top
right of a generated image showed an "Image downloaded" toast, and `Gemini_Generated_Image_<id>.jpg` (about 1.3 MB)
appeared in the user's `Downloads` folder after a few seconds, so poll the folder instead of checking once. Find the
icon with a screenshot (hover the image if hidden); it is not reliably found by `find`. Then move and rename the new
file into `art-src/ai/` in the project folder.
Gemini image generation also failed twice in a row on a trivial prompt ("something went wrong", then "encountering an
error"), so expect outages: retry once, then stop and ask the user instead of looping.
Remember the choice in `manifest.json` (`"browser": "chrome"`).

Fallback: the **built-in browser pane** (`mcp__Claude_Browser__*`, read the `built-in-browser` skill first).
Tested 2026-12-02 on a local page: downloads work (the file lands in the user's `Downloads` folder), but Claude cannot
upload files there (`form_input` is refused for file inputs, clicking one showed no picker, no upload tool exists).
So in the pane use it only for the first sheet (text prompt, no reference), or have the user attach the sheet by hand
before you send each part prompt. Never claim a reference was attached without seeing its thumbnail.

## Rules
- The user signs in, not you. Open the site, and if a login, CAPTCHA, age or consent screen appears, stop and ask them
  to do it in the browser. Never bypass a CAPTCHA, never type credentials or tokens, never accept terms for them.
- Sites need the user's approval in the session; if refused, say so and move on.
- Put only the art prompt in the page. Never paste the user's name, email, project paths or other personal details.
- Prefer one chat per part image with the sheet attached; one Gemini chat for all parts also worked on one character
  (each part on the first try). Either way, confirm the sheet thumbnail is there and check every part against the sheet
  (`art-generation.md`). Start Gemini prompts with "Generate an image:". Work in at most two chats at a time.
- Daily image limits: when hit, stop, tell the user, offer to resume tomorrow or switch tool. Do not upgrade, do not
  open a second account.
- Each failure or refusal: reword once using the safe wordings in `art-generation.md`, then ask the user.
- Terms (checked 2026-12-10): OpenAI forbids automatically or programmatically extracting output, Google forbids
  automated access against its sites' machine-readable instructions. Before the first browser run, tell the user once
  that this may break the tool's terms and risk their account, and offer the other route: they run your prompts and
  save the images to `art-src/ai/` (`image_tool: user`). Continue in the browser only if they choose it.

## Loop per image
1. Open the tool, new chat, attach the reference if any, paste the prompt, send.
2. Wait for the image (poll with `get_page_text` or `find`, not screenshots; images take up to a minute or two).
3. At the checkpoint only, **show the results to the user** (one contact sheet) with the prompts used. Do not download yet.
4. On a checkpoint approval, ask permission to download, naming the files you will save and the folder
   (`art-src/ai/` in the project folder). Downloads are an explicit-permission action; one yes per batch is enough.
5. Use the tool's "download full size" control, pick the file that is new after the click (Gemini names files
   `Gemini_Generated_Image_*.jpg`), move and rename it into the project folder, check its pixel size.
6. Record it in `manifest.json` (see `project-state.md`). If the user rejects, rerun with the changed prompt and note
   why in the manifest so the next prompt improves.

## The three checkpoints (never skip)
1. **Sheet:** show 1 to 3 candidate sheets. User picks one; that file becomes the reference for everything after.
2. **Parts:** show the part images (head without bangs, hair pieces, arm, eyes, mouth, plus seated or walk if wanted)
   side by side. User approves or lists which to redo. Bad parts cost layer and rig time later.
3. **Layer preview:** after splitting, show `composite_preview.py` output with and without front layers. User approves
   before the PSD and rig work starts.
Between checkpoints stay silent: no per-step messages, no screenshots of uploads, typing or waiting. Verify the
reference thumbnail with one zoomed, low-scale screenshot. Generate all part images first, then open each result once
and build a single contact sheet for checkpoint 2 (save the page images, or screenshot the chat once per image, then
combine with Pillow). Details: `token-budget.md`. This phase ends at checkpoint 2: save the manifest and suggest a new
session for layers.
