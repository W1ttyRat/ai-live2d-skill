# Copy the Volt v16 PSD with layer names psd2live recognises (its left/right is the character's own, so sides swap).
import sys
from PIL import Image, ImageDraw
from psd_tools import PSDImage

SIDE = {"L": "r", "R": "l"}  # Volt _L is on the viewer's left
# Alternate poses and lid states: psd2live has no switches for them and would draw them all at once.
DROP = ("hand_fist_", "hand_relaxed_", "hand_point_", "arm_", "lid_", "lash_half_", "tear_")
FIXED = {
    "hair_back": "back hair", "mouth_inside": "口腔", "mouth_cover_upper": "upper lip",
    "mouth_cover_lower": "lower lip", "mouth_lip_upper": "upper lip line", "mouth_lip_lower": "lower lip line",
    "hair_front_a": "front hair 1", "hair_front_b": "front hair 2", "hair_front_c": "front hair 3",
}
SIDED = {
    "hair_tail": "back hair", "leg": "legwear", "upper_arm": "handwear 1", "forearm": "handwear 2",
    "hand": "handwear 3", "blush": "blush", "eyewhite": "eyewhite", "iris": "irides", "lash_open": "eyelash",
    "lash_closed": "eye close", "brows": "eyebrow", "hair_side": "front hair 4", "ribbon": "headwear",
}


def rename(name):
    if name in FIXED:
        return FIXED[name]
    if name.startswith("hair_tail_"):
        _, _, side, piece = name.split("_")
        return f"back hair {1 if piece == 'top' else 2}-{SIDE[side]}"
    base, _, side = name.rpartition("_")
    return f"{SIDED[base]}-{SIDE[side]}" if base in SIDED else name


def walk(group):
    for layer in list(group):
        if layer.is_group():
            walk(layer)
            layer.name = layer.name.replace("P_", "")
        elif layer.name.startswith(DROP):
            group.remove(layer)
        else:
            layer.name = rename(layer.name)


def trim(group):
    # psd2live gives each layer a texture tile of the layer's stored size, so crop away the empty canvas.
    for index, layer in enumerate(list(group)):
        if layer.is_group():
            trim(layer)
            continue
        image = layer.topil()
        box = image.getchannel("A").getbbox()
        assert box, f"{layer.name}: empty"
        new = psd.create_pixel_layer(image.crop(box), name="layer", top=layer.top + box[1], left=layer.left + box[0],
                                     opacity=layer.opacity, blend_mode=layer.blend_mode)
        new.name = layer.name  # the setter stores non-Latin names as Unicode
        new.visible, new.clipping = layer.visible, layer.clipping
        psd.remove(new)
        group.remove(layer)
        group.insert(index, new)


psd = PSDImage.open(sys.argv[1])
walk(psd)
trim(psd)
# psd2live turns PSD folders into part IDs that Cubism rejects ("source-group:..."), so flatten them (one level).
for group in [layer for layer in psd if layer.is_group()]:
    index = psd.index(group)
    for offset, child in enumerate(list(group)):
        group.remove(child)
        psd.insert(index + offset, child)
    psd.remove(group)
# psd2live 3.9.1 corrupts this lock in the .cmo3 (FractionalDrawOrderNotStorable) unless it is the top layer.
# It overlaps nothing above it, so the composite is unchanged.
lock = next(layer for layer in psd if layer.name == "front hair 4-l")
psd.remove(lock)
psd.append(lock)
# Volt's mouth covers are skin patches moved by hand-made keys; psd2live leaves them over the cavity. Give it a
# closed drawing (the upper lip line) and an open drawing (the cavity) instead.
mouth = {layer.name: layer for layer in psd}
for name in ("upper lip", "lower lip", "lower lip line"):
    psd.remove(mouth[name])


def swap(old, image, top, left, name):
    index = psd.index(old)
    new = psd.create_pixel_layer(image, name="layer", top=top, left=left)
    new.name = name
    psd.remove(new)
    psd.remove(old)
    psd.insert(index, new)


# The art's lip line is two faint dashes that read as specks, so draw one thin curve of the same width (4x, then shrunk).
old = mouth["upper lip line"]
w, h = old.width + 2, 7
line = Image.new("RGBA", (w * 4, h * 4), (150, 82, 80, 0))
points = [(x, 8 + 12 * (1 - (2 * x / (w * 4 - 1) - 1) ** 2)) for x in range(4, w * 4 - 4)]
ImageDraw.Draw(line).line(points, fill=(150, 82, 80, 255), width=7, joint="curve")
swap(old, line.resize((w, h), Image.LANCZOS), old.top - 2, old.left - 1, "mouth close")
# The cavity is drawn wider than the hand rig ever opens, so shrink it about its centre.
old = mouth["口腔"]
w, h = round(old.width * 0.7), round(old.height * 0.7)
# Read the pixels from the source file: topil() on a layer created above drops the transparency.
art = next(layer for layer in PSDImage.open(sys.argv[1]).descendants() if layer.name == "mouth_inside").topil()
art = art.crop(art.getchannel("A").getbbox())
assert art.size == (old.width, old.height)
swap(old, art.resize((w, h), Image.LANCZOS), old.top + (old.height - h) // 2, old.left + (old.width - w) // 2,
     "mouth open")
# The face has two see-through slits under the lips that the removed lower cover used to hide: fill them from above.
old = next(layer for layer in psd if layer.name == "face")
art = next(layer for layer in PSDImage.open(sys.argv[1]).descendants() if layer.name == "face").topil().convert("RGBA")
art = art.crop(art.getchannel("A").getbbox())
assert art.size == (old.width, old.height)
slits = [(x, y) for y in range(266 - old.top, 272 - old.top) for x in range(300 - old.left, 340 - old.left)
         if art.getpixel((x, y))[3] < 250]
assert len(slits) == 20, len(slits)
for x, y in slits:
    art.putpixel((x, y), art.getpixel((x, 266 - old.top))[:3] + (255,))
swap(old, art, old.top, old.left, "face")
psd.save(sys.argv[2])
names = [layer.name for layer in psd.descendants() if not layer.is_group()]
assert len(names) == len(set(names)), "duplicate names"
print(len(names), names)
