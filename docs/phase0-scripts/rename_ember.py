# Copy Ember's PSD with psd2live layer names: swap sides, drop lid states, trim, flatten groups, fix mouth and face holes.
# Usage: python rename_ember.py export/ember.psd export/ember_p2l.psd
import sys
import numpy as np
from PIL import Image, ImageDraw
from psd_tools import PSDImage
from scipy import ndimage as ndi

NECK_TOP = 470  # px, above the chin, inside the face
SIDE = {"L": "r", "R": "l"}  # Ember _L is on the viewer's left = the character's right
DROP = ("lid_half_", "lid_closed_")  # alternate eyelid states: psd2live has no switches and would draw them all
FIXED = {
    "hair_back": "back hair", "hair_tail": "back hair 1", "legs": "legwear 1", "socks": "legwear 2",
    "boots": "footwear", "skirt": "bottomwear", "jacket": "topwear 1", "shirt": "topwear 2", "bow": "neckwear",
    "hair_front": "front hair 1",
}
SIDED = {
    "hand": "handwear 2", "sleeve": "handwear 1", "eyewhite": "eyewhite", "iris": "irides", "lash": "eyelash",
    "brows": "eyebrow", "hair_side": "front hair 4",
}


def rename(name):
    if name in FIXED:
        return FIXED[name]
    base, _, side = name.rpartition("_")
    return f"{SIDED[base]}-{SIDE[side]}" if base in SIDED else name


psd = PSDImage.open(sys.argv[1])
src = {l.name: l.topil().convert("RGBA") for l in psd.descendants() if not l.is_group()}  # full-canvas art by old name
layers = []
for layer in psd.descendants():
    if layer.is_group() or layer.name.startswith(DROP):
        continue
    layers.append((layer.name, layer.opacity, layer.blend_mode))  # bottom to top

# Face: fill enclosed transparent holes (under the lips, cheek slivers) with the nearest opaque colour.
face = np.array(src["face"])
solid = face[..., 3] >= 250
holes = ndi.binary_fill_holes(solid) & ~solid
idx = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True)
face[holes] = face[idx[0][holes], idx[1][holes]]
face[holes, 3] = 255
src["face"] = Image.fromarray(face)
print("face holes filled:", int(holes.sum()))

# Eye whites: the art has a hole where the iris sits, and psd2live clips the iris to the eye white, so the iris vanished.
# Make the white solid under the iris (and inside any enclosed hole), colour taken from the nearest white pixel.
for s in "LR":
    arr = np.array(src["eyewhite_" + s])
    solid = arr[..., 3] >= 250
    iris = np.array(src["iris_" + s])[..., 3] > 0
    fill = (ndi.binary_fill_holes(solid | iris) & ~solid)
    idx = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    arr[fill] = arr[idx[0][fill], idx[1][fill]]
    arr[fill, 3] = 255
    src["eyewhite_" + s] = Image.fromarray(arr)
    print("eyewhite", s, "filled:", int(fill.sum()))

# Neck: it starts right at the chin, so a head tilt shows the back hair through the gap under the jaw. Extend each
# column upward behind the face with its own top colour (the face layer covers it).
arr = np.array(src["neck"])
a = arr[..., 3] >= 250
for x in range(822, 906):  # shadowed neck columns between the side outlines (measured for Ember)
    y0 = int(np.argmax(a[:, x]))
    arr[NECK_TOP:y0, x] = arr[y0 + 6, x]
src["neck"] = Image.fromarray(arr)

# Mouth: one thin closed curve over the lip-line extent, the open drawing at 70% about its centre.
box = src["mouth"].getchannel("A").getbbox()
colour = tuple(int(v) for v in np.array(src["mouth"])[..., :3][np.array(src["mouth"])[..., 3] > 200].min(axis=0))
w, h = box[2] - box[0] + 2, 7
big = Image.new("RGBA", (w * 4, h * 4), colour + (0,))
pts = [(x, 8 + 12 * (1 - (2 * x / (w * 4 - 1) - 1) ** 2)) for x in range(4, w * 4 - 4)]
ImageDraw.Draw(big).line(pts, fill=colour + (255,), width=7, joint="curve")
close = big.resize((w, h), Image.LANCZOS)
obox = src["mouth_open"].getchannel("A").getbbox()
oimg = src["mouth_open"].crop(obox)
ow, oh = round(oimg.width * 0.7), round(oimg.height * 0.7)
openm = oimg.resize((ow, oh), Image.LANCZOS)
cx, cy = (obox[0] + obox[2]) // 2, (obox[1] + obox[3]) // 2
pieces = {"mouth": (close, box[0] - 1, box[1] - 2), "mouth_open": (openm, cx - ow // 2, cy - oh // 2)}

out = PSDImage.new("RGBA", psd.size)
for name, opacity, blend in layers:
    if name in pieces:
        image, left, top = pieces[name]
    else:
        image = src[name]
        b = image.getchannel("A").getbbox()
        assert b, f"{name}: empty"
        image, left, top = image.crop(b), b[0], b[1]
    new = out.create_pixel_layer(image, name="layer", top=top, left=left, opacity=opacity, blend_mode=blend)
    new.name = {"mouth": "mouth close", "mouth_open": "mouth open"}.get(name, rename(name))

# psd2live 3.9.1 corrupts one side hair layer in the .cmo3 unless it is the top layer; pick the side with less overlap.
names = {l.name: l for l in out}
front = np.array(src["hair_front"].getchannel("A")) > 0
ov = {s: int((front & (np.array(src[f"hair_side_{s}"].getchannel("A")) > 0)).sum()) for s in "LR"}
print("hair_side overlap with hair_front:", ov)
pick = min(ov, key=ov.get)
lock = names[f"front hair 4-{SIDE[pick]}"]
out.remove(lock)
out.append(lock)
out.save(sys.argv[2])
final = [l.name for l in out]
assert len(final) == len(set(final)), "duplicate names"
print(len(final), final)
