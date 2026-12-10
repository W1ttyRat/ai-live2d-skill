# Token budget: keep sessions short and quiet

Most cost is cache reads: the whole conversation (every screenshot included) is re-read on each step. So the levers
are fewer images, fewer messages, and shorter sessions.

## One session per phase
Finish a phase, save state, then tell the user to start a new session. Do not carry on in the same one.

| Session | Covers | Ends at |
| --- | --- | --- |
| A. Art | idea, prompts, Gemini sheet and parts, downloads | checkpoint 2 approved, files in `art-src/ai/` |
| B. Layers | key, split script, `.ora`, `.psd` | checkpoint 3 approved, `.psd` saved |
| C. Rig | psd2live test run, project, fixes through MCP | polish checklist defects fixed |
| D. Export | psd2live `.moc3` export, `audit_moc3.py`, test load | `.moc3` verified |

Walk and seated models are their own sessions (repeat B to D).

At the end of a phase:
1. Update `manifest.json`: `stage`, checkpoints, and `notes` (pivots in PSD pixels, mesh settings, traps hit, the
   deformer tree decisions: anything you would otherwise have to rediscover).
2. Set `next` to one concrete sentence (example: "Add Hair Warp keys on Angle X/Y, then blink").
3. Tell the user, in two lines: the phase is done and saved, and start a new session with
   `Use the ai-live2d-pet skill, continue <folder>` (the new session reads the manifest, nothing else).

A new session should read only `SKILL.md`, the manifest, and the one reference for its phase.

## Quiet by default
- No narration. Do not describe clicks, waits, retries or what a screenshot shows. Speak only at: a checkpoint, a
  blocker, a permission request, a risky action, or the end of a phase.
- One short line at a checkpoint (what is ready, what you need). Final phase report: a few lines.
- Do not repeat file contents, tool output or prior decisions back to the user.

## Screenshots are the biggest cost
- Do not screenshot after every click. Act, then verify once at the end of a small group of actions.
- Batch predictable steps (`computer_batch`, `browser_batch`) and take one screenshot after the batch.
- Prefer text over pixels: `get_page_text` / `read_page` / `find` in the browser, shell output and
  `audit_moc3.py` for files. Use a screenshot only when layout or art must be seen.
- When one is needed, use `zoom` on the region of interest, or a reduced `scale` (0.4 to 0.5) for status checks. Full
  size only when judging art.
- Show the user an image only at a checkpoint. Build one contact sheet (several candidates or parts in one PNG, made
  with Pillow) instead of showing each image in turn.
- Never re-screenshot to "double check" a state you just verified.

## Other savings
- Read each reference once, only the one for the current phase. Do not re-read files you just wrote or edited.
- Scripts must print one summary line, not per-layer or per-pixel logs. Redirect noisy output to a file.
- Waiting for a slow image or export: one longer `wait` (up to 10 s, repeated) beats many short polls with screenshots.
- Generate several part images in one pass, but only open the results once, at the checkpoint.
- Use the cheaper model for mechanical work (downloads, renames, scripts, repetitive keys) and keep the stronger one for
  judging art and planning the rig.
- Ask the user to clear or restart rather than push on when the context is large (long tool dumps, many images).
