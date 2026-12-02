# ai-live2d-skill

A Claude skill that takes an original, AI-generated character to a rigged Live2D model (`.moc3` + textures) for
desktop pets and avatars, using only AI art, Krita and Cubism Editor. Based on a real pipeline used for three
characters (stand, walk and seated models each).

- `ai-live2d-pet/SKILL.md`: entry point and principles
- `ai-live2d-pet/references/`: art prompts, layer splitting, Krita, Cubism rigging, export and licensing, drive mode, landscape
- `ai-live2d-pet/scripts/`: key background, write .ora, composite preview, moc3 audit (Python, Pillow, numpy, scipy)
- `ai-live2d-pet/evals/`: test cases (`claude plugin eval .` from the skill folder)

Install by copying `ai-live2d-pet/` into a `.claude/skills/` folder (project or user).
Live2D and Cubism are trademarks of Live2D Inc. Check Live2D's licence terms before shipping a model.
