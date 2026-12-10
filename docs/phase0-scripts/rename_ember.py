# Copy Ember's PSD with psd2live layer names (swap sides, drop lid states, trim, flatten groups) and fix the art:
# face holes, mouth, eye whites for the blink, neck, collar behind the braid (needs art-src/ai/view-nobraid.jpg).
# Usage: python rename_ember.py export/ember.psd export/ember_p2l.psd
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull
from PIL import Image, ImageDraw
from psd_tools import PSDImage
from scipy import ndimage as ndi

COLLAR_TOP = 545  # px, top of the sailor collar beside the neck
NECK_BASE = (825, 545, 930, 640)  # px, x0 y0 x1 y1 of the collar opening around the neck base
EYE_CLEAN = 14  # px around the eye opening where the face is repainted as plain skin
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

# Blink: each eye white came with a skin patch that squashes into a smudge when the eye closes. Keep only the
# opening (convex hull of the white and the iris) and paint it white.
for side in "LR":
    a = np.array(src["eyewhite_" + side])
    rgb = a[..., :3].astype(int)
    iris = np.array(src["iris_" + side])[..., 3] > 128
    white = (a[..., 3] > 200) & (rgb.min(axis=-1) > 185) & (rgb[..., 0] - rgb[..., 2] < 10)  # skin is warmer
    blobs = ndi.label(white)[0]
    white = np.isin(blobs, np.unique(blobs[ndi.binary_dilation(iris, iterations=6) & white]))  # touches the iris
    pts = np.argwhere(white | iris)[:, ::-1]
    hull = Image.new("L", (a.shape[1], a.shape[0]))
    ImageDraw.Draw(hull).polygon([tuple(map(int, pts[i])) for i in ConvexHull(pts).vertices], fill=255)
    hull = np.array(hull) > 0
    keep = white & ~iris  # the art's own white and its shading; everything else gets one flat white
    out = np.zeros_like(a)
    out[hull] = np.where(keep[hull][:, None], a[hull], np.median(a[keep], axis=0).astype(np.uint8))
    out[hull, 3] = 255
    # The face under the eye keeps outlines of the old patch, which show as ghost lines when the eye closes.
    face = np.array(src["face"])
    around = ndi.binary_dilation(hull, iterations=EYE_CLEAN)
    ring = ndi.binary_dilation(around, iterations=6) & ~around
    skin = face[ring & (face[..., 3] > 0) & (face[..., 0] > 220) & (face[..., 1] > 190)]  # skin only, no lines
    weight = ndi.gaussian_filter(around.astype(float), 3)[..., None] * (face[..., 3:] > 0)  # soft edge
    face[..., :3] = (face[..., :3] * (1 - weight) + np.median(skin[:, :3], axis=0) * weight).astype(np.uint8)
    src["face"] = Image.fromarray(face)
    src["eyewhite_" + side] = Image.fromarray(out)
    print("eye opening", side, int(hull.sum()), "px")

# Neck: it starts right at the chin, so a head tilt shows the back hair through the gap under the jaw. Extend each
# column upward behind the face with its own top colour (the face layer covers it).
arr = np.array(src["neck"])
a = arr[..., 3] >= 250
for x in range(822, 906):  # shadowed neck columns between the side outlines (measured for Ember)
    y0 = int(np.argmax(a[:, x]))
    arr[NECK_TOP:y0, x] = arr[y0 + 6, x]
src["neck"] = Image.fromarray(arr)

# Collar, shoulder and jacket behind the braid: the braid hid them, so a tilt showed grey there. Take them from a
# pixel-aligned generated view with the braid behind her back (art-src/ai/view-nobraid.jpg).
under = np.array(Image.open(Path(__file__).parent / "art-src/ai/view-nobraid.jpg").convert("RGBA"))
rgb = under[..., :3].astype(int)
body = ndi.binary_erosion(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] <= 100)  # not magenta, no fringe
take = ndi.binary_dilation(np.array(src["hair_tail"])[..., 3] > 0, iterations=6) & body
take[:COLLAR_TOP] = False  # above this the view shows hair, not collar
assert take.sum() > 5000, "view-nobraid does not line up with the braid"
for n in ("jacket", "shirt", "bow"):
    a = np.array(src[n])
    hit = take if n == "jacket" else take & (a[..., 3] > 0)
    a[hit] = under[hit]
    src[n] = Image.fromarray(a)

# The neck is behind the jacket and moves with the head, so give the jacket a still copy of the neck base under the
# collar opening. Identical at rest, no gap on a tilt.
a = np.array(src["jacket"])
x0, y0, x1, y1 = NECK_BASE
hit = np.zeros(a.shape[:2], bool)
hit[y0:y1, x0:x1] = True
hit &= (a[..., 3] < 128) & body
a[hit] = under[hit]
src["jacket"] = Image.fromarray(a)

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
