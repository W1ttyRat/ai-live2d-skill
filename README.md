# ai-live2d-skill

A Claude skill that takes an original, AI-generated character to a rigged Live2D model (`.moc3` + textures) for
desktop pets and avatars, using AI art and [psd2live](https://github.com/tsunehimatoi/psd2live). The Cubism Editor is
only a fallback and Krita is optional.

<img src="docs/kohaku-model.png" alt="Kohaku, the example model made with this skill" width="450">

*Kohaku, a nine-tailed fox spirit girl, made end to end with an earlier version of this skill (Cubism Free edition; picture rendered from the final layers at the default pose).*

![Kohaku animated: head turn, blink, breathing, hair sway and a smile](docs/kohaku-demo.gif)

*The exported `.moc3` driven by parameters (head turn, blink, breathing, hair sway, smile), rendered with pixi-live2d-display.*

## Status

The main rigging path is psd2live. Two characters have gone through it from Gemini art: Yumi (to the desktop-hub desktop
pet, with gesture arms) and a moth girl (the author approved its motion preview; its parts and layers were not separately approved). Kohaku
above and the Kohaku sections below show the earlier Cubism Editor path. Not yet shown: a new user finishing a model on
their own, from text or from a picture. Progress and next steps: [docs/PLAN.md](docs/PLAN.md).

## What is in this repo

- `ai-live2d-pet/SKILL.md`: entry point and principles
- `ai-live2d-pet/references/`: art prompts, layer splitting, PSD, psd2live rigging, Cubism fallback, export and licensing, drive mode, landscape, token budget
- `ai-live2d-pet/scripts/`: key background, write .ora, export and check .psd, composite preview, moc3 audit (Python, Pillow, numpy, scipy; psd-tools for .psd)
- `ai-live2d-pet/evals/`: test cases (`claude plugin eval .` from the skill folder)
- `kohaku/`, `moth/`: example projects (manifest and per-character scripts; art, rig and export files stay local)

## How to use the skill

1. Install: run `/plugin marketplace add W1ttyRat/ai-live2d-skill` then `/plugin install ai-live2d-pet@ai-live2d-skill`, or copy the `ai-live2d-pet/` folder into `.claude/skills/` in your project (or `~/.claude/skills/` for all projects).
2. Install the tools: Python 3 with `pillow numpy scipy psd-tools opencv-python`, and
   [psd2live](https://github.com/tsunehimatoi/psd2live/releases) (tried on 3.9.1, Windows). Optional:
   [Krita](https://krita.org). A [Cubism Editor](https://www.live2d.com/en/cubism/download/) is needed only for the fallback.
3. Connect psd2live's MCP server: open psd2live, copy the token from Settings -> MCP, run this in your own terminal,
   then start a new Claude Code session:

   ```
   claude mcp add --transport http psd2live http://127.0.0.1:23871/mcp --header "Authorization: Bearer <token>"
   ```
4. Start Claude Code in the project and ask it to use the skill, with a short description of your character or a picture
   of your own original character (see the example prompt below). It creates a project folder with a `manifest.json`
   that tracks progress.
5. Approve at the checkpoints: the character sheet, the part images, the layer preview. Claude generates them in your
   browser image tool (Gemini or ChatGPT), or you generate them yourself from its prompts. It asks before downloading.
6. Claude keys and splits the art into layers, writes a `.psd`, then rigs it with psd2live, fixes defects through its
   MCP server and exports `.moc3`, textures and `physics3.json`.
7. Load the export in your desktop pet or app. Read the licence notes below before shipping a model.

To resume later, tell Claude "continue from the last session"; it reads `manifest.json` to see where it stopped.

## What you can do with the finished model

The export is a plain `.moc3` plus texture atlas, which any Live2D runtime can load. Typical uses:

- **Desktop pet:** an always-on-top window that shows the model, for example built with the Cubism SDK for Web, Unity or
  Native. The standing model is the release target; walk and seated models are optional extras that let it move around or perch.
- **App or game mascot:** an animated character in your own app, website or game through the Cubism SDK.
- **Avatar:** a VTuber-style avatar in tools that load Live2D models. Eyes, mouth, head angles and breathing are
  already parameters, so face tracking can drive them.
- **Further work:** edit the `.psd2live` project in psd2live. The `.cmo3` also opens in Cubism Editor, but psd2live's
  rig is over the FREE edition's caps, so that needs PRO.

The skill stops at the exported model. Wiring it into a pet window or app is a separate job, and you map the model's
parameter ids in that app. Read the licence notes below before you ship.

## Licence notes

Checked 2026-12-11 against the pages linked here; a summary, not legal advice. Terms change, so read them before
releasing. Where Japanese and English differ, Live2D's Japanese text applies.

- **This repo:** MIT.
- **psd2live:** [GPL-3.0](https://github.com/tsunehimatoi/psd2live). The skill runs it and includes none of its code.
- **Who owns psd2live's output:** not stated by psd2live. The GPL covers a program's output only if that output is
  itself a covered work ([GPL-3.0, section 2](https://www.gnu.org/licenses/gpl-3.0.html)). **Unclear:** whether
  exported motions or physics settings copy enough of psd2live to count. Its author gives no exception or permission for
  output, so ask them before a commercial release.
- **`.moc3` made without the Cubism Editor:** Live2D's pages and licences do not mention third-party tools that write
  `.moc3`, or sharing a model file without the SDK. **Unclear:** whether Live2D permits or restricts either. Ask Live2D
  if it matters to your release.
- **Publishing an app that uses the Cubism SDK or Core:** the terms attach to using the SDK, and we found no exception
  for how the model was made. Individuals and small businesses (yearly sales under 10 million yen) are exempt from the
  release licence, others need it and pay for it. ([SDK license](https://www.live2d.com/en/sdk/license/),
  [Core licence](https://www.live2d.com/eula/live2d-proprietary-software-license-agreement_en.html))
- **Expandable applications** (for example apps that take any number of models) need Live2D's review and a separate
  agreement before release, with no small-business exemption, and Live2D says free apps are generally not approved.
  **Unclear:** whether a desktop pet that loads user models counts; ask Live2D.
  ([Expandable applications](https://www.live2d.com/en/sdk/license/expandable/))
- **Cubism Editor (fallback only):** FREE allows commercial use only for general users and small businesses; larger
  organisations need PRO. ([comparison](https://www.live2d.com/en/cubism/comparison/))
- **Image tools:** the [OpenAI terms](https://openai.com/policies/terms-of-use/) forbid automatically or
  programmatically extracting output, and [Google's terms](https://policies.google.com/terms) forbid automated access
  against a site's machine-readable instructions (checked 2026-12-10). Having Claude drive the web page may break them
  and put your account at risk. To avoid that, run the prompts yourself and give Claude the image files.

## The skill uses your computer

Parts of the pipeline are done by Claude operating your machine, not just writing files:

- **Browser (art):** Claude drives your real Chrome through the Claude in Chrome extension to run prompts in Gemini or
  ChatGPT, attach the reference sheet and download images. Chrome must be open, the extension connected, and you
  signed in to the image tool. You handle logins, CAPTCHAs and consent screens yourself.
- **psd2live:** Claude edits the rig through psd2live's local MCP server; the app must be open.
- **Krita and Cubism Editor (drive mode, optional):** the apps must be installed and open, with a model or file loaded, and you
  must grant Claude computer-control access to them when asked (Claude in the desktop app, computer use enabled).
  Claude then clicks, types and takes screenshots in them while you wait. Do not use the mouse or keyboard, open other
  windows, lock the screen or let it sleep during a drive-mode run, or the controls land in the wrong place.
- **Guide mode** (default for Krita and Cubism) needs no screen control: Claude prepares files and exact steps and you do the clicks.

Claude asks before downloading files and never enters licence keys or account credentials.


## Token usage

Almost all tokens go to re-reading the conversation, and every screenshot stays in it. The skill is set up to keep that
small:

- **One session per phase:** art, then layers and PSD, then rigging, then export. At the end of each phase Claude saves
  progress, notes and a `next` step in `manifest.json` and tells you to start a fresh session to continue from it.
- **Quiet working:** no step-by-step narration. Claude only speaks at checkpoints, blockers, permission requests and
  the end of a phase.
- **Few screenshots:** actions are batched and checked once per group, text reads are preferred over screenshots, zoomed
  or low-scale captures are used for status checks, and you see images only at checkpoints, as one contact sheet.
- **Short script output:** helper scripts print one summary line.

Full rules: [token-budget.md](ai-live2d-pet/references/token-budget.md). The usage table further down is from the Kohaku run
before these changes; the new rules have not been measured yet.

## Example: the prompt that made Kohaku (earlier Cubism path)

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

<img src="docs/kohaku-sheet.jpg" alt="Approved character sheet" width="450">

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
