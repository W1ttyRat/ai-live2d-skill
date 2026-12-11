# Writes export/moth_p2l.psd: the split layers under psd2live's names, trimmed to their pixels.
# Usage: python rename_moth.py  (after split_moth.py)
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from psd_tools import PSDImage

NAMES = {
    "tail_R": "back hair 1", "tail_L": "back hair 2", "hair_back": "back hair", "shawl_back": "topwear 2",
    "legwear": "legwear", "footwear": "footwear", "neck": "neck", "topwear": "topwear 1", "arm_R": "handwear-r",
    "arm_L": "handwear-l", "skirt": "bottomwear", "shawl": "neckwear", "ear_R": "ears-r", "ear_L": "ears-l",
    "face": "face", "mouth": "mouth close", "mouth_open": "mouth open", "hair_front": "front hair 1",
    "antennae": "headwear",
    "wave_upper": "handwear 2-r", "wave_fore": "handwear 3-r", "think_upper": "handwear 2-l", "think_fore": "handwear 3-l", "hair_side_R": "front hair 4-r", "hair_side_L": "front hair 4-l",
}
for side in "RL":
    for ours, theirs in (("eyewhite", "eyewhite"), ("iris", "irides"), ("lash", "eyelash"),
                         ("eye_closed", "eye close"), ("brows", "eyebrow")):
        NAMES[f"{ours}_{side}"] = f"{theirs}-{side.lower()}"

order = json.load(open("layers.json"))["order"]
art = {n: Image.open(f"art-src/layers/{n}.png").convert("RGBA") for n in order}

# mouth: one closed curve instead of the two dashes, open drawing at 70%
x0, y0, x1, y1 = art["mouth"].getchannel("A").getbbox()
w, h = x1 - x0, 9
big = Image.new("RGBA", (w * 4, h * 4), (40, 20, 20, 0))
pts = [(x, 14 + 3 * (1 - (2 * x / (w * 4 - 1) - 1) ** 2)) for x in range(4, w * 4 - 4)]
ImageDraw.Draw(big).line(pts, fill=(40, 20, 20, 255), width=11, joint="curve")
closed = Image.new("RGBA", art["mouth"].size)
closed.paste(big.resize((w, h), Image.LANCZOS), (x0, y0))
art["mouth"] = closed
box = art["mouth_open"].getchannel("A").getbbox()
piece = art["mouth_open"].crop(box)
size = (round(piece.width * 0.7), round(piece.height * 0.7))
opened = Image.new("RGBA", closed.size)
opened.paste(piece.resize(size, Image.LANCZOS), ((box[0] + box[2] - size[0]) // 2, (box[1] + box[3] - size[1]) // 2))
art["mouth_open"] = opened

psd = PSDImage.new("RGBA", closed.size)
for n in order:
    a = np.array(art[n])
    a[a[..., 3] < 40] = 0
    im = Image.fromarray(a)
    b = im.getchannel("A").getbbox()
    layer = psd.create_pixel_layer(im.crop(b), name="layer", top=b[1], left=b[0])
    layer.name = NAMES[n]
Path("export").mkdir(exist_ok=True)
psd.save("export/moth_p2l.psd")
print(len(psd), "layers")
