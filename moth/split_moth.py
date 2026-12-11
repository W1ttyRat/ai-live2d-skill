# Moth girl split script: measurements only; helpers in the skill's split_lib.py.
# Usage: python split_moth.py  (needs art-src/key/*.png; writes art-src/layers/*.png, layers.json, check images)
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ai-live2d-pet/scripts"))
from split_lib import ellipse, poly, smear, warp  # noqa: E402

W, H = 3456, 4608  # sheet x2
SIZE = (W, H)
Y, X = np.mgrid[0:H, 0:W]
D = 1.04  # polygons below were read off 1659 px wide previews of the 1728 px images


def pts(p):
    return [(x * D, y * D) for x, y in p]


def sim(scale, src, dst):
    """Similarity without rotation: source point src lands on canvas point dst."""
    return np.float32([[scale, 0, dst[0] - scale * src[0]], [0, scale, dst[1] - scale * src[1]]])


def key(n):
    a = np.array(Image.open(f"art-src/key/{n}.png").convert("RGBA"))
    a[..., 1] = np.minimum(a[..., 1], np.maximum(a[..., 0], a[..., 2]))  # no green in the design: despill
    return a


def place(a, m):
    w = warp(a, m, SIZE)
    w[w[..., 3] < 40] = 0
    return w


def cut(a, mask):
    out = np.zeros_like(a)
    mask = mask & (a[..., 3] > 0)
    out[mask] = a[mask]
    return out


def srcpoly(a, p):
    return poly(pts(p), (a.shape[1], a.shape[0]))


def box(x0, y0, x1, y1):
    return (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)


def lum(a):
    return a[..., :3].astype(int).mean(axis=2)


SHEET = sim(2, (0, 0), (0, 0))
HEAD = sim(0.645, (865, 1130), (1729, 996))  # head, face-bald, hair-front, hair-back, neck
MOUTH = sim(0.436, (862, 1141), (1729, 996))
EYES3 = sim(1.107, (2486, 628), (1729, 998))  # closed eyes, third cell of the strip
SHAWL = sim(0.9, (863, 910), (1726, 1532))
ARM = sim(0.74, (268, 1548), (920, 2392))
L = {}

# face and features
f = place(key("face-bald"), HEAD)
chin = poly([(1200, 500), (2260, 500), (2260, 900), (2060, 1090), (1900, 1180), (1729, 1236), (1560, 1180),
             (1400, 1090), (1200, 900)], SIZE)
face = cut(f, chin)
dark = (lum(f) < 95) & (f[..., 3] > 0)
holes = np.zeros((H, W), bool)
for side, cx, x0, x1 in (("R", 1608, 1505, 1668), ("L", 1849, 1789, 1952)):
    eye = box(x0, 918, x1, 1048) & (f[..., 3] > 0)
    disk = ellipse((cx, 996), (40, 46), SIZE)
    inner = ellipse((cx, 999), (36, 41), SIZE)
    lash = eye & dark & ~inner & (Y < 1000)
    lower = eye & dark & ~inner & (Y >= 1000)  # stays still with the eye white
    iris = eye & disk & ~lash
    rgb = f[..., :3].astype(int)
    pale = eye & (lum(f) > 170) & (rgb[..., 0] - rgb[..., 2] < 14) & ~disk
    opening = np.zeros((H, W), np.uint8)
    ys, xs = np.where(pale | (iris & (Y > 970)))
    cv2.fillConvexPoly(opening, cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32)), 1)
    white = np.zeros_like(f)
    white[opening > 0] = (250, 248, 248, 255)
    white[pale | lower] = f[pale | lower]
    white[iris] = (250, 248, 248, 255)
    L[f"eyewhite_{side}"] = white
    L[f"iris_{side}"] = cut(f, iris)
    L[f"lash_{side}"] = cut(f, lash)
    brow = box(x0 + 10, 855, x1 - 5, 925) & dark
    L[f"brows_{side}"] = cut(f, ndi.binary_dilation(brow, iterations=3))
    holes |= box(x0 - 10, 855, x1 + 10, 1055)
mouth = box(1685, 1125, 1775, 1160) & dark
L["mouth"] = cut(f, ndi.binary_dilation(mouth, iterations=2))
holes |= ndi.binary_dilation(mouth, iterations=5)
# paint skin over the removed features: normalised blur of the plain skin around them
solid = face[..., 3] > 250
fill = holes & solid & ndi.binary_erosion(solid, iterations=8)
plain = solid & ~ndi.binary_dilation(fill, iterations=6) & (lum(face) > 225)
num = cv2.GaussianBlur(face[..., :3].astype(np.float32) * plain[..., None], (0, 0), 40)
den = cv2.GaussianBlur(plain.astype(np.float32), (0, 0), 40)[..., None]
face[fill, :3] = (num / np.maximum(den, 1e-6))[fill].astype(np.uint8)
L["face"] = face

# neck: part image, flat top ring painted over and run up behind the jaw
n = place(key("neck"), HEAD)
neck = n.copy()
top = 1245
column = box(1668, 1100, 1791, top) & ~(box(0, 0, 1668, H) | box(1791, 0, W, H))
neck[1100:top, 1668:1791] = neck[top, 1668:1791]
neck[:1100] = 0
L["neck"] = neck

# eyes closed
ey = place(key("eyes"), EYES3)
for side, x0, x1 in (("R", 1505, 1680), ("L", 1778, 1953)):
    m = box(x0, 955, x1, 1055) & (lum(ey) < 110) & (ey[..., 3] > 0)
    lbl, _ = ndi.label(m, np.ones((3, 3)))
    sizes = np.bincount(lbl.ravel())
    sizes[0] = 0
    L[f"eye_closed_{side}"] = cut(ey, lbl == sizes.argmax())

# mouth open: the biggest non-skin blob around the mouth
mp = place(key("mouth"), MOUTH)
rgb = mp[..., :3].astype(int)
mo = box(1650, 1095, 1810, 1205) & (mp[..., 3] > 0) & ((lum(mp) < 175) | (np.abs(rgb[..., 0] - rgb[..., 2]) < 12))
mo = ndi.binary_opening(mo)
lbl, num_ = ndi.label(ndi.binary_closing(mo, iterations=3))
big = 1 + np.argmax(ndi.sum(np.ones_like(lbl), lbl, range(1, num_ + 1)))
L["mouth_open"] = cut(mp, ndi.binary_dilation(ndi.binary_fill_holes(lbl == big), iterations=2))

# front hair and antennae: drop the flat brown fill inside the locks and the cropped ponytails
hf = key("hair-front")
fillcol = hf[1200, 865, :3].astype(int)
near = (np.abs(hf[..., :3].astype(int) - fillcol).sum(axis=2) < 30) & (hf[..., 3] > 0)
lbl, _ = ndi.label(ndi.binary_opening(near, iterations=2))
inside = ndi.binary_fill_holes(lbl == lbl[1200, 865])
inside = ndi.binary_dilation(inside, iterations=3)
hf[inside] = 0
tails = srcpoly(hf, [(0, 1330), (300, 1300), (460, 1420), (440, 2212), (0, 2212)])
tails |= srcpoly(hf, [(1659, 1330), (1359, 1300), (1199, 1420), (1219, 2212), (1659, 2212)])
hf[tails] = 0
hf[srcpoly(hf, [(600, 1285), (700, 1180), (960, 1180), (1060, 1285), (1050, 1500), (610, 1500)])] = 0  # lines across the chin
ant = srcpoly(hf, [(0, 40), (150, 40), (590, 400), (665, 620), (625, 670), (560, 580), (470, 540), (250, 450), (0, 250)])
ant |= srcpoly(hf, [(1659, 40), (1509, 40), (1069, 400), (994, 620), (1034, 670), (1099, 580), (1189, 540),
                    (1409, 450), (1659, 250)])
L["antennae"] = place(cut(hf, ant), HEAD)
front = place(cut(hf, ~ant), HEAD)
lbl, _ = ndi.label(front[..., 3] > 0)
front[np.bincount(lbl.ravel())[lbl] < 1500] = 0
# side locks as their own layers, so they can swing (psd2live also needs one side hair layer on top)
side_r, side_l = (X < 1729 - 175) & (Y > 1000), (X > 1729 + 175) & (Y > 1000)
L["hair_front"] = cut(front, ~side_r & ~side_l)
L["hair_side_R"] = cut(front, (X < 1729 - 160) & (Y > 990))
L["hair_side_L"] = cut(front, (X > 1729 + 160) & (Y > 990))

# side ears: not in the hair part, so cut them from the head close-up
hd = key("head")
ears = {"R": [(88, 1132), (200, 1085), (300, 1000), (392, 958), (410, 1060), (425, 1250), (360, 1262), (270, 1215),
              (180, 1190)],
        "L": [(1571, 1132), (1460, 1085), (1360, 1000), (1268, 958), (1250, 1060), (1234, 1250), (1300, 1262),
              (1390, 1215), (1480, 1190)]}
for side, p in ears.items():
    L[f"ear_{side}"] = place(cut(hd, srcpoly(hd, p)), HEAD)

# back hair: only the dome behind the head
hb = key("hair-back")
dome = srcpoly(hb, [(180, 380), (1480, 380), (1480, 1240), (1330, 1400), (1100, 1520), (830, 1540), (560, 1520),
                    (330, 1400), (180, 1240)])
L["hair_back"] = place(cut(hb, dome), HEAD)

# shawl: front panels and collar lobes; lining and back of the collar go behind the body
sh = key("shawl")
under = srcpoly(sh, [(60, 1510), (130, 1455), (255, 1385), (295, 1440), (430, 1340), (480, 1368), (600, 1230),
                     (690, 1185), (750, 1040), (790, 900), (870, 900), (910, 1040), (970, 1185), (1060, 1230),
                     (1180, 1368), (1230, 1340), (1365, 1440), (1405, 1385), (1530, 1455), (1600, 1510),
                     (1600, 1900), (60, 1900)])
under |= srcpoly(sh, [(590, 470), (1070, 470), (960, 555), (880, 615), (828, 665), (780, 615), (700, 555)])
cords = srcpoly(sh, [(700, 880), (960, 880), (962, 1040), (910, 1070), (905, 1300), (860, 1300), (840, 960),
                     (815, 960), (800, 1300), (755, 1300), (750, 1070), (695, 1040)]) & (lum(sh) < 150)
cords = ndi.binary_dilation(cords, iterations=3) | srcpoly(
    sh, [(755, 1140), (805, 1140), (805, 1300), (755, 1300)]) | srcpoly(
    sh, [(858, 1140), (905, 1140), (905, 1300), (858, 1300)])
L["shawl_back"] = place(cut(sh, under & ~cords), SHAWL)
L["shawl"] = place(cut(sh, ~under | cords), SHAWL)

# body: dress top, skirt, legs and shoes (same framing as the sheet)
bd = place(key("body"), SHEET)
waist, hem, shoe = 2090, 3150, 4140
L["topwear"] = cut(bd, Y < waist + 30)
lace = [(0, 50), (40, 70), (90, 75), (135, 105), (180, 115), (250, 130), (300, 133), (345, 135), (380, 150),
        (420, 152), (450, 163), (480, 163), (515, 150), (550, 155), (600, 152), (650, 135), (700, 130), (750, 112),
        (800, 100), (850, 75), (900, 55), (935, 40)]  # lace bottom edge, read off a 1.13x crop at (1200, 2850)
lace = [(1200 + 1.13 * x, 2874 + 1.13 * y) for x, y in lace]
hemline = poly([(1000, waist - 20), (2450, waist - 20), (2450, 2890)] + lace[::-1] + [(1000, 2900)], SIZE)
skirt = cut(bd, hemline)
L["skirt"] = skirt
legs = cut(bd, ~hemline & (Y > 2800) & (Y < shoe + 20))
lbl, _ = ndi.label(legs[..., 3] > 0)
legs[np.bincount(lbl.ravel())[lbl] < 20000] = 0
# hidden thighs: repeat one plain row upwards behind the skirt
row = 3115  # in the shadow under the lace, above the thigh feathers
patch = legs[row].copy()
inner = ndi.binary_erosion(patch[:, 3] > 200, iterations=10)  # flat shadow inside, the leg outline stays
patch[inner, :3] = np.percentile(patch[inner, :3], 20, axis=0)  # the shadow tone
scraps = ndi.binary_dilation(hemline, iterations=16)  # lace crumbs the cut left on the legs
legs[scraps & (patch[:, 3] > 200)[None, :] & (Y < row)] = 0
for y in range(2850, row):
    add = (patch[:, 3] > 200) & (legs[y, :, 3] < 250) & ((skirt[y, :, 3] > 250) | scraps[y])
    a = legs[y, add, 3:].astype(int)
    legs[y, add, :3] = (legs[y, add, :3] * a + patch[add, :3] * (255 - a)) // 255
    legs[y, add, 3] = 255
L["legwear"] = legs
L["footwear"] = cut(bd, Y >= shoe)

# arms: one drawing, mirrored for the other side
L["arm_R"] = place(key("arm"), ARM)
axis = 1727
mir = np.zeros_like(L["arm_R"])
xs = 2 * axis - np.arange(W)
ok = (xs >= 0) & (xs < W)
mir[:, ok] = L["arm_R"][:, xs[ok]]
L["arm_L"] = mir

# gesture arms, hidden until their parameter is on. Each is cut in two: the upper arm goes under the shawl,
# the forearm and hand over it. Points are read off half-size previews of the 1728 px images.
def gesture(name, mirror, shoulder, target, scale, fore):
    a = key(name)
    fore = poly([(2 * x, 2 * y) for x, y in fore], (a.shape[1], a.shape[0])) > 0
    if mirror:
        a, fore = a[:, ::-1], fore[:, ::-1]
        shoulder = (a.shape[1] - shoulder[0], shoulder[1])
    m = sim(scale, shoulder, target)
    return place(cut(a, ~fore), m), place(cut(a, fore), m)


L["think_upper"], L["think_fore"] = gesture("arm-think", False, (1400, 1000), (1990, 1400), 0.62,
    [(330, 300), (570, 300), (570, 620), (590, 735), (650, 860), (670, 1000), (560, 990), (330, 890)])
# the wave drawing points the wrong way for this side, so it is mirrored
L["wave_upper"], L["wave_fore"] = gesture("arm-wave", True, (240, 960), (1450, 1500), 0.58,
    [(300, 100), (600, 100), (600, 760), (460, 900), (320, 920), (250, 850), (300, 640), (330, 500), (300, 300)])

# ponytails: the sheet's visible pixels, extended behind the shawl
sheet = place(key("sheet-1"), SHEET)
def half(p):
    """Canvas mask of a polygon read off the sheet preview, plus its mirror image."""
    m = cv2.resize(poly(pts(p), (1728, 2304)).astype(np.uint8), SIZE, interpolation=cv2.INTER_NEAREST) > 0
    return m, m[:, np.clip(2 * axis - np.arange(W), 0, W - 1)]


seen = half([(655, 550), (715, 565), (712, 610), (668, 650), (640, 682), (600, 762), (562, 848), (505, 830),
             (500, 740), (530, 640), (570, 580)])
behind = half([(668, 650), (715, 612), (722, 700), (665, 800), (585, 860), (562, 848), (600, 762), (640, 682)])
under_hair = place(key("hair-back"), HEAD)
for side, m, u in (("R", seen[0], behind[0]), ("L", seen[1], behind[1])):
    t = cut(sheet, m)
    known = t[..., 3] > 250
    # behind the shawl: the drawn ponytail from the back hair part, with its own outline, so a tilt shows real tips
    hidden = L["shawl"][..., 3] > 250
    gap = ~known & ndi.binary_dilation(known, iterations=16) & (hidden | u)  # flat seam between the two drawings
    t[gap, :3] = np.percentile(t[known, :3][t[known, :3].mean(axis=1) > 90], 25, axis=0).astype(np.uint8)
    t[gap, 3] = 255
    own = (X < 1729) if side == "R" else (X >= 1729)
    strands = own & (np.abs(X - 1729) > 230) & (Y > 1200) & hidden & ~known & (under_hair[..., 3] > 250)
    t[strands] = under_hair[strands]
    L[f"tail_{side}"] = t

ORDER = ["tail_R", "tail_L", "hair_back", "shawl_back", "legwear", "footwear", "neck", "topwear", "arm_R", "arm_L",
         "skirt", "wave_upper", "think_upper", "shawl", "ear_R", "ear_L", "face", "mouth", "mouth_open", "eyewhite_R", "eyewhite_L", "iris_R", "iris_L", "lash_R",
         "lash_L", "eye_closed_R", "eye_closed_L", "brows_R", "brows_L", "hair_front", "antennae", "wave_fore", "think_fore", "hair_side_L", "hair_side_R"]
assert set(ORDER) == set(L), set(L) ^ set(ORDER)
Path("art-src/layers").mkdir(parents=True, exist_ok=True)
for name in ORDER:
    assert (L[name][..., 3] > 0).any(), name
    Image.fromarray(L[name]).save(f"art-src/layers/{name}.png")
json.dump({"dir": "art-src/layers", "order": ORDER}, open("layers.json", "w"), indent=1)


# check sheet: reference | rest | closed eyes + open mouth | no front hair or shawl
def comp(hide):
    c = Image.new("RGBA", SIZE, (128, 128, 128, 255))
    for name in ORDER:
        if name not in hide:
            c.alpha_composite(Image.fromarray(L[name]))
    return c


rest = {"mouth_open", "eye_closed_R", "eye_closed_L", "wave_upper", "wave_fore", "think_upper", "think_fore"}
ref = Image.new("RGBA", SIZE, (128, 128, 128, 255))
ref.alpha_composite(Image.fromarray(sheet))
shut = {"mouth", "lash_R", "lash_L", "iris_R", "iris_L", "eyewhite_R", "eyewhite_L"}
views = [ref, comp(rest), comp(shut), comp(rest | {"hair_front", "shawl", "arm_L", "skirt"})]
full = Image.new("RGBA", (3456, 1152))
head = Image.new("RGBA", (3600, 1300))
for i, im in enumerate(views):
    full.paste(im.resize((864, 1152), Image.LANCZOS), (i * 864, 0))
    head.paste(im.crop((1280, 450, 2180, 1750)), (i * 900, 0))
full.convert("RGB").save("art-src/check_full.jpg")
head.convert("RGB").save("art-src/check_head.jpg")
print("layers", len(ORDER))
