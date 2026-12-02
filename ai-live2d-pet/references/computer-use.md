# Drive mode: operating Krita and Cubism by computer control

Only use when the user chose drive mode. Prefer shell commands for anything that is not GUI.

## Setup
- `request_access` for `"Krita (x64)"` and `"Live2D Cubism Editor 5.x"`, plus Cubism's bundled `java.exe`
  (`<Cubism install>\app\jre\bin\java.exe`) or screenshots show Cubism masked.
- `open_application` often does not focus: click the taskbar icon or window title. Keys are refused while the Claude
  window has focus. A locked screen or a `shellhost.exe` window blocks control.
- `ctrl+o` -> type path -> Enter works in both apps.

## Rules that avoid damage
- Do not reopen Cubism with computer control while it runs (starts a second copy).
- Cubism opens Explorer after each export: close it before sending keys.
- Coordinates from old notes assume a maximised 1389x868 frame; re-screenshot, do not trust remembered pixels.
- Box-drag and key-point operations are fragile: select another part first, then the warp, then drag; verify by reopening
  the key. See the traps in `cubism-rigging.md`.
- Do one parameter at a time, but verify once per parameter, not per click. Batch the clicks and keys, then take one
  zoomed or low-scale screenshot (see `token-budget.md`). No narration between actions.
- Do not click "Replace"/delete prompts blindly; read what they say.
- Never enter licence keys or account credentials; the user signs in and starts any trial.

## What is worth driving
Open PSD and import, set mesh intervals, auto deformers, parent fixes, repetitive keys on identical parameters
(blink, mouth open), export. What is not: judging how a pose looks (ask the user or compare screenshots), art repainting.
