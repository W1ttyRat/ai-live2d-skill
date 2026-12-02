# ai-live2d-skill

A Claude skill that takes an original, AI-generated character to a rigged Live2D model (`.moc3` + textures) for
desktop pets and avatars, using only AI art, Krita and Cubism Editor.

![Kohaku, the example model made with this skill](docs/kohaku-model.png)

*Kohaku, a nine-tailed fox spirit girl, made end to end with this skill (standing model, Cubism Free edition; picture rendered from the final layers at the default pose).*

## What is in this repo

- `ai-live2d-pet/SKILL.md`: entry point and principles
- `ai-live2d-pet/references/`: art prompts, layer splitting, Krita, Cubism rigging, export and licensing, drive mode, landscape, token budget
- `ai-live2d-pet/scripts/`: key background, write .ora, composite preview, moc3 audit (Python, Pillow, numpy, scipy)
- `ai-live2d-pet/evals/`: test cases (`claude plugin eval .` from the skill folder)
- `kohaku/`: the example project (manifest and the per-character split script; art, rig and export files stay local)

## How to use the skill

1. Install: copy the `ai-live2d-pet/` folder into `.claude/skills/` in your project (or `~/.claude/skills/` for all projects).
2. Install the tools: Python 3 with `pillow numpy scipy`, [Krita](https://krita.org) and
   [Live2D Cubism Editor](https://www.live2d.com/en/cubism/download/) (the Free edition works, with its limits).
3. Start Claude Code in the project and ask it to use the skill, with a short description of your character
   (see the example prompt below). It creates a project folder with a `manifest.json` that tracks progress.
4. Approve at the checkpoints. Claude generates the character sheet in your browser image tool (Gemini by default)
   and shows it to you before downloading anything. Ask for changes ("make her a bit older") until you like it,
   then say "Approve and download".
5. Claude generates the hidden parts (head states, back hair, arms, tails), keys out the background, splits the art
   into named layers and writes a layered `.psd`/`.ora` for Krita and Cubism.
6. In Cubism Editor, Claude can either guide you step by step or drive the app itself (say "Switch to drive mode").
   It builds meshes, deformers and parameters (eyes, mouth, head and body angles, breathing, tail sway).
7. Export the runtime files (`.moc3`, `.model3.json`, texture atlas) and load them in your desktop pet or app.
   Check Live2D's licence terms before shipping a model.

To resume later, tell Claude "continue from the last session"; it reads `manifest.json` to see where it stopped.

## The skill uses your computer

Parts of the pipeline are done by Claude operating your machine, not just writing files:

- **Browser (art):** Claude drives your real Chrome through the Claude in Chrome extension to run prompts in Gemini or
  ChatGPT, attach the reference sheet and download images. Chrome must be open, the extension connected, and you
  signed in to the image tool. You handle logins, CAPTCHAs and consent screens yourself.
- **Krita and Cubism Editor (drive mode):** the apps must be installed and open, with a model or file loaded, and you
  must grant Claude computer-control access to them when asked (Claude in the desktop app, computer use enabled).
  Claude then clicks, types and takes screenshots in them while you wait. Do not use the mouse or keyboard, open other
  windows, lock the screen or let it sleep during a drive-mode run, or the controls land in the wrong place.
- **Guide mode** (default for Cubism) needs none of this: Claude prepares files and exact steps and you do the clicks.

Claude asks before downloading files and never enters licence keys or account credentials.

Note: driving Krita and Cubism by screen control is slow and fragile. If you know a better way for Claude to work with
Krita or Live2D (an MCP server, a plugin or a scripting route), please open an issue or message me. Cubism Editor has no
scripting API today, so that is the main gap.

## Token usage

Almost all tokens go to re-reading the conversation, and every screenshot stays in it. The skill is set up to keep that
small:

- **One session per phase:** art, then layers and Krita, then rigging, then export. At the end of each phase Claude saves
  progress, notes and a `next` step in `manifest.json` and tells you to start a fresh session to continue from it.
- **Quiet working:** no step-by-step narration. Claude only speaks at checkpoints, blockers, permission requests and
  the end of a phase.
- **Few screenshots:** actions are batched and checked once per group, text reads are preferred over screenshots, zoomed
  or low-scale captures are used for status checks, and you see images only at checkpoints, as one contact sheet.
- **Short script output:** helper scripts print one summary line.

Full rules: [token-budget.md](ai-live2d-pet/references/token-budget.md). The usage table further down is from the Kohaku run
before these changes; the new rules have not been measured yet.

## Example: the prompt that made Kohaku

```text
Use the ai-live2d-pet skill. Make a Live2D desktop pet from an original character: an anime-style,
hand-drawn look with clean linework, soft cel shading and a warm pastel palette. Character: a cheerful
young nine-tail-fox-spirit girl with fluffy ears and tails, a short oversized hoodie and a small bell
charm, big expressive eyes. No existing IPs. Start with a front-facing standing model. Create the
project, generate the character sheet for my approval, and show me the images before downloading anything.
```

Follow-up messages used across the build: "make her a bit older", "Approve and download", "Yes, start parts",
"The PSD is exported to kohaku/rig/kohaku_v1.psd, continue from the last session", "Switch to drive mode",
"Add eye warps".

The approved character sheet (magenta key background, generated with Gemini):

![Approved character sheet](docs/kohaku-sheet.jpg)

## Kohaku run: model and token usage (before the token changes)

Everything for Kohaku was done by Claude Sonnet 5.5 (`claude-sonnet-5-5`) in two Claude Code sessions
(art, layers and PSD export; then rigging and export). Totals from the session logs:

| Token type | Count |
| --- | --- |
| Input (uncached) | 496 |
| Output | 131,060 |
| Cache write | 468,655 |
| Cache read | 39,186,418 |
| Total | about 39.8 million |

Almost all of the total is cache reads (the conversation context re-read on each step, with screenshots), which
are billed at a much lower rate than normal input. Actual output was about 131k tokens. Counts are approximate and
exclude the Gemini image generation, which ran in the browser.

## Notes

Live2D and Cubism are trademarks of Live2D Inc. Check Live2D's licence terms before shipping a model.
