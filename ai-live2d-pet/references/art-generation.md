# Art generation (prompts and image-tool notes)

Original characters only. Never name an existing character, artist, game or app in a prompt.
Generate one character sheet, pick it, then attach it as the reference image in every later prompt (new chat per
part, check the thumbnail really is in the prompt box or the tool invents another character).

## Sheet requirements (what rigs well)
2000+ px tall figure, flat key background, calm front pose, clean thick dark outline, flat cel shading with two
tones per colour, light from upper left, no glow, halo, scanlines or glitch squares, arms held a little away from the
body, visible background gaps between torso, sleeves, hair and legs, mouth closed. Slim, bold silhouette, few tiny
details. Key colour: magenta `#FF00FF`, or green `#00FF00` when the character has magenta in it. Never a colour that
is in the character.

## Character sheet prompt (template)
```
Character sheet of an original anime-style <archetype> named <name>. Full body, front view and 3/4 view side by side,
same character, neutral standing pose. <body proportions>, <eyes>, <skin>. Hair: <colour, shape, key locks>.
Outfit: <pieces and colours>. Clean thick dark outline, flat cel shading, two tones per colour, light from the upper
left. Flat solid magenta (#FF00FF) background, no text, no watermark, no props.
```
Then the Live2D-clean version, attaching the chosen sheet:
```
Generate an image: Character sheet of the same original character as in the attached reference image (<short
description>), one single figure, front view, neutral standing pose, full body, tall 3:4 portrait, the figure filling
the image height. Arms held well away from the body, visible background gaps between torso, arms, hair and legs.
Mouth closed. No halo, no glow, no scanlines, no glitch squares, no pixel effect. Clean thick dark outline, flat cel
shading, light from the upper left. Flat solid magenta (#FF00FF) background, no shadow, no text.
```
A single front view in 3:4 gives a much taller image than a two-view sheet, which is what the splitter wants.

## Part images (the hard parts)
Ask for each as its own image, same framing and scale as the sheet, same background:
- bald head with full face (forehead and ears visible, no bangs), eyes open with full irises
- hair pieces on their own (front locks, side locks, back hair, tails)
- body without arms; separate arm from elbow to fingertips with a clear five-finger open palm
- closed eyes; open mouth with teeth and tongue; 3/4 head view
- seated variant: sitting on a thin plain grey ledge, legs hanging in front with a gap between, hands beside hips
- walk variant: 3/4 view, near and far leg separated

## Tool notes (tested 2026-12, free plans)
- Gemini keeps identity better; ChatGPT isolates parts better (hands, cuffs) but drifts on hair and eye colour.
  Use Gemini first, ChatGPT for hands and cuffs. Always attach the sheet and keep prompts short and plain.
- Start Gemini prompts with "Generate an image:", otherwise it may answer with text only. If it only generates on a
  second message, attach the sheet in the first. At most two chats at a time.
- Gemini often refused or failed the extras (bald head, bent forearm). Reword to "arm from elbow to fingertips".
  "Held by the collar" and "lying on her side" prompts were refused or errored.
- ChatGPT free plan gave about 3 images then a daily limit. Hitting a limit: wait, do not upgrade.
- "Download full size" saves a `*_Generated_Image_*.jpg`; pick the file that is new after the click.
- Wide hair or twin tails overlapping neighbours: ask for 3 frames or accept it and repaint in Krita.
- Check every image by eye before splitting; regenerate rather than repair bad outlines.

## Sprite-strip clips (optional, for a non-Live2D fallback)
6 frames in a row come out cleaner than 8. Template: "Sprite sheet: the same character ..., 6 frames in a single
horizontal row of equal-size cells with generous empty space between figures, full body in every cell, facing the
viewer. <clip>. Identical scale and framing. No motion blur, no glitch effects. Flat key background."

## Optional: layer decomposition tool
See `landscape.md`. Use See-through output only as masks and underpaint. Ask before uploading art to a hosted demo.
