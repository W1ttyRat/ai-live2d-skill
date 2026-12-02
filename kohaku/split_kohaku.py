# Kohaku-specific split: keyed sheet + cleaned AI part images -> full-canvas named layer PNGs in art-src/layers/split/.
# Coordinates were measured on this sheet (1792x2400); do not reuse for another character.
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(sys.argv[1])
OUT = ROOT / "art-src/layers/split"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1792, 2400

sheet = np.array(Image.open(ROOT / "art-src/layers/keyed/sheet-1.png").convert("RGBA"))
sa = sheet[..., 3] > 0
rgb = sheet[..., :3].astype(int)
R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
sat = (R - B) / np.maximum(R, 1)
lum = (R + G + B) / 3


def poly(pts):
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=255)
    return np.array(im) > 0


claimed = np.zeros((H, W), bool)
layers = {}


def take(name, mask):
    m = mask & sa & ~claimed
    claimed[m] = True
    a = np.zeros((H, W, 4), np.uint8)
    a[m] = sheet[m]
    layers[name] = a
    return m


# ---------- sheet-based masks (image-left is the character's right; Cubism L = image right) ----------
head_poly = poly([(660, 195), (900, 185), (1130, 195), (1140, 430), (1135, 700), (1000, 700), (900, 640), (800, 700), (660, 700)])
ear_img_left = poly([(729, 112), (716, 170), (712, 270), (722, 300), (745, 335), (790, 330), (815, 290), (822, 240), (805, 200), (780, 160)])
ear_img_right = poly([(1076, 112), (1092, 200), (1097, 290), (1085, 338), (1040, 338), (1000, 300), (965, 240), (955, 205), (1000, 160)])
take("ear_R", ear_img_left)
take("ear_L", ear_img_right)

# hair_front: hair-coloured pixels in the head box plus dark outline touching them, kept off the eyes and mouth
hair = head_poly & (sat > 0.33) & (lum > 120) & (lum < 235)
_e = np.zeros((H, W), np.uint8)
for _cx in (840, 958):
    cv2.ellipse(_e, (_cx, 443), (36, 30), 0, 0, 360, 255, -1)
hair &= ~(_e > 0)  # irises are hair-coloured; keep them out of hair_front
hair = ndi.binary_opening(hair, iterations=1)
# close highlight holes and ragged edges, drop specks and the skin bits under the chin and mouth
hair = ndi.binary_closing(hair, structure=np.ones((3, 3), bool), iterations=4)
hair = ndi.binary_fill_holes(hair & ~poly([(800, 380), (1000, 380), (1000, 560), (800, 560)])) | (hair & poly([(800, 380), (1000, 380), (1000, 560), (800, 560)]))
hair &= ~poly([(850, 500), (950, 500), (950, 700), (850, 700)])
poly([(812, 388), (818, 378), (838, 371), (862, 372), (870, 381), (860, 387), (830, 391)]) | poly([(925, 376), (950, 372), (985, 382), (996, 393), (980, 395), (945, 387), (925, 387)])

_lab, _n = ndi.label(hair)
_sz = ndi.sum(hair, _lab, range(1, _n + 1))
hair = np.isin(_lab, [i + 1 for i, v in enumerate(_sz) if v > 600])
eye_box = poly([(800, 405), (1000, 405), (1000, 470), (800, 470)])
mouth_box = poly([(860, 510), (940, 510), (940, 545), (860, 545)])
dark = head_poly & (lum < 125) & ~eye_box & ~mouth_box
dark &= ndi.binary_dilation(hair, iterations=4)
dark &= ~poly([(850, 500), (950, 500), (950, 700), (850, 700)])
take("hair_front", hair | dark)


arm_img_left = poly([(705, 640), (690, 655), (660, 705), (600, 800), (535, 900), (500, 970), (490, 1040), (485, 1100), (490, 1150),
                     (480, 1200), (440, 1230), (395, 1290), (380, 1300), (400, 1308), (440, 1288), (468, 1262), (485, 1295),
                     (497, 1308), (507, 1296), (512, 1262), (525, 1242), (545, 1230), (572, 1236), (590, 1212), (650, 1190),
                     (692, 1160), (700, 1100), (692, 950), (698, 800)])
arm_img_right = poly([(1058, 640), (1105, 700), (1190, 870), (1290, 1000), (1315, 1080), (1322, 1160), (1320, 1190), (1310, 1205),
                      (1350, 1225), (1385, 1260), (1420, 1300), (1415, 1306), (1385, 1295), (1360, 1275), (1335, 1255), (1320, 1260),
                      (1318, 1295), (1305, 1305), (1295, 1290), (1275, 1265), (1255, 1245), (1250, 1238), (1220, 1230), (1200, 1200),
                      (1150, 1195), (1112, 1150), (1100, 1060), (1076, 950), (1072, 840)])
take("arm_R", arm_img_left)
take("arm_L", arm_img_right)

torso = poly([(705, 640), (780, 600), (880, 590), (980, 600), (1058, 640), (1072, 840), (1076, 950), (1100, 1060), (1112, 1160),
              (1112, 1182), (1040, 1197), (960, 1215), (880, 1225), (800, 1215), (712, 1195), (712, 1140), (702, 1060), (692, 950), (698, 800)])
take("hoodie", torso)

shorts = poly([(705, 1160), (1115, 1160), (1118, 1395), (905, 1395), (900, 1395), (700, 1395)])
take("shorts", shorts)

brown = (R < 200) & (G < 120) & (R - G > 25) & (B < 100) & (lum < 130)
take("shoes", brown & poly([(740, 2075), (920, 2075), (920, 2320), (740, 2320)]) | brown & poly([(930, 2075), (1090, 2075), (1090, 2320), (930, 2320)]))
leg_img_left = poly([(705, 1385), (700, 1500), (712, 1600), (725, 1700), (722, 1800), (730, 1900), (750, 2000), (758, 2100), (775, 2200),
                     (845, 2200), (838, 2100), (836, 2000), (842, 1900), (850, 1800), (852, 1700), (862, 1600), (868, 1500), (872, 1385)])
leg_img_right = poly([(930, 1385), (927, 1500), (940, 1600), (950, 1700), (947, 1800), (953, 1900), (940, 2000), (938, 2100), (945, 2200),
                      (1030, 2200), (1018, 2100), (1030, 2000), (1060, 1900), (1075, 1800), (1087, 1700), (1090, 1600), (1093, 1500), (1095, 1385)])
take("legs_R", leg_img_left)
take("legs_L", leg_img_right)

take("face_base", head_poly)  # skin visible in the sheet head box that is not hair or ears (backup under the AI face)

# tails: everything else, split by side; holes behind body filled from the nearest tail pixel
rest = sa & ~claimed
rest_tail_zone = rest.copy()
body = claimed.copy()
for side, name in ((np.arange(W)[None, :] < 900, "tail_R"), (np.arange(W)[None, :] >= 900, "tail_L")):
    m = rest & np.repeat(side, H, 0)
    m = ndi.binary_opening(m, iterations=2)
    ys, xs = np.where(m)
    hull = np.zeros((H, W), np.uint8)
    pts = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32))
    cv2.fillConvexPoly(hull, pts, 1)
    fill_zone = (hull > 0) & body & (np.arange(H)[:, None] < 1600) & np.repeat(side, H, 0)
    fill_zone &= ~poly([(660, 0), (1130, 0), (1130, 600), (660, 600)])  # not into the head
    _, idx = ndi.distance_transform_edt(~m, return_indices=True)
    a = np.zeros((H, W, 4), np.uint8)
    a[m] = sheet[m]
    fz = fill_zone & ~m
    a[fz, :3] = sheet[idx[0][fz], idx[1][fz], :3]
    a[fz, 3] = 255
    layers[name] = a

# ---------- AI part images ----------
def load_part(name):
    return np.array(Image.open(ROOT / f"art-src/layers/clean/{name}.png").convert("RGBA"))


def warp(img, s, tx, ty):
    return cv2.warpAffine(img, np.array([[s, 0, tx], [0, s, ty]], np.float32), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


open_eyes = load_part("head-open-eyes")
# open-eyes part -> sheet: eye midpoint (904.5, 1124.5) -> (899, 440), scale 0.275
S0 = 0.275
T0 = (899 - 904.5 * S0, 440 - 1124.5 * S0)


def register(other):
    """Scale and shift that map the open-eyes head onto another head, from silhouette overlap on the lower face."""
    a = (open_eyes[..., 3] > 0)[600:1500]
    best = (-1, 1, 0, 0)
    for s in np.arange(0.9, 1.12, 0.02):
        oa = cv2.resize((other[..., 3] > 0).astype(np.uint8) * 255, None, fx=s, fy=s)
        ph = np.zeros((H, W), np.uint8)
        hh, ww = oa.shape
        ph[: min(H, hh), : min(W, ww)] = oa[:H, :W]
        ph = ph > 0
        # phase correlation of the two silhouettes
        r = cv2.phaseCorrelate(np.float32(np.pad(a, ((600, H - 1500), (0, 0)))), np.float32(ph))
        (dx, dy), resp = r
        if resp > best[0]:
            best = (resp, s, dx, dy)
    _, s, dx, dy = best
    return s, dx, dy


def to_sheet_matrix(s, dx, dy):
    # other = s * open_eyes_coords + (dx,dy) is how phaseCorrelate reports it; invert to put "other" in open-eyes coords then sheet
    # other_pixel p_o ; open-eyes pixel p_e = (p_o/s) - (dx,dy)/s ; sheet = S0*p_e + T0
    k = S0 * s
    return k, T0[0] - S0 * dx, T0[1] - S0 * dy


# face from the open-eyes part, kept inside the sheet silhouette so nothing sticks out
face = warp(open_eyes, S0, T0[0], T0[1])
sil = ndi.binary_dilation(sa & (head_poly | ear_img_left | ear_img_right | poly([(660, 560), (1130, 560), (1130, 640), (660, 640)])), iterations=6)
face[~sil] = 0
face[600:] = 0
# remove the stray pale shapes beside the neck and feather the bottom cut so it blends into the hoodie
# erase the AI face's eyebrows (the sheet's own brows stay in hair_front), filled from the surrounding skin
_bm = np.zeros((H, W), np.uint8)
for _b in ((806, 386, 880, 413), (912, 383, 988, 411)):
    _bm[_b[1]:_b[3], _b[0]:_b[2]] = 255
_bm = cv2.dilate(_bm, np.ones((3, 3), np.uint8)) & (face[..., 3] > 0).astype(np.uint8) * 255
face[..., :3] = cv2.inpaint(np.ascontiguousarray(face[..., :3]), _bm, 6, cv2.INPAINT_TELEA)
face[562:, :862] = 0
face[562:, 938:] = 0
# pull the AI face's side contour in (its head is wider than the sheet's) so the sheet's jaw line is the only one
_inner = ndi.binary_erosion(face[..., 3] > 0, iterations=14)
_inner[540:] = face[540:, :, 3] > 0
face[..., 3] = (cv2.GaussianBlur((_inner * 255).astype(np.uint8), (0, 0), 3).astype(np.float32) / 255.0 * face[..., 3]).astype(np.uint8)
face[..., 3] = (face[..., 3] * np.clip((600 - np.arange(H)) / 40.0, 0, 1)[:, None]).astype(np.uint8)
# The AI face is a different shape from the sheet's head, so use the sheet's own skin for the face and keep only the AI
# eyes (feathered patches). Skin hidden under the hair is filled from the nearest light skin pixel (above the jaw only).
_fb = layers["face_base"]
_known = _fb[..., 3] > 0
_skin = _known & (lum > 170) & (sat < 0.5)
_, _idx = ndi.distance_transform_edt(~_skin, return_indices=True)
_region = head_poly & sa & ~_known
_region[470:] = False
sheet_fill = np.zeros((H, W, 4), np.uint8)
sheet_fill[_region, :3] = sheet[_idx[0][_region], _idx[1][_region], :3]
sheet_fill[_region, 3] = 255
_patch = np.zeros((H, W), np.uint8)
for _cx in (836, 964):
    cv2.ellipse(_patch, (_cx, 440), (62, 40), 0, 0, 360, 255, -1)
_patch = cv2.GaussianBlur(_patch, (0, 0), 5).astype(np.float32) / 255.0
_out = sheet_fill.copy()
_out[..., :3] = np.where(_out[..., 3:4] > 0, _out[..., :3], face[..., :3])
_a = face[..., 3].astype(np.float32) / 255.0 * _patch
_out[..., :3] = (_out[..., :3] * (1 - _a[..., None]) + face[..., :3] * _a[..., None]).astype(np.uint8)
_out[..., 3] = np.maximum(_out[..., 3], (_a * 255).astype(np.uint8))
layers["face"] = _out

# blink lids and open mouth from the other two heads, registered onto the open-eyes head
closed = load_part("head-closed-eyes")
mouth = load_part("head-open-mouth")
for nm, part in (("closed", closed), ("mouth", mouth)):
    s, dx, dy = register(part)
    k, tx, ty = to_sheet_matrix(s, dx, dy)
    print(nm, "reg", round(s, 3), round(dx, 1), round(dy, 1), "-> sheet scale", round(k, 4))
    wp = warp(part, k, tx, ty + (10 if nm == "closed" else 0))
    if nm == "closed":
        for lid_name, cx in (("lid_R", 840), ("lid_L", 958)):
            box = np.zeros((H, W), np.uint8)
            cv2.ellipse(box, (cx, 450), (66, 44), 0, 0, 360, 255, -1)
            box = cv2.GaussianBlur(box, (0, 0), 3) / 255.0
            a = wp.copy()
            a[..., 3] = (a[..., 3] * box).astype(np.uint8)
            layers[lid_name] = a
    else:
        box = np.zeros((H, W), np.uint8)
        cv2.ellipse(box, (897, 528), (36, 24), 0, 0, 360, 255, -1)
        box = cv2.GaussianBlur(box, (0, 0), 2) / 255.0
        a = wp.copy()
        a[..., 3] = (a[..., 3] * box).astype(np.uint8)
        layers["mouth_open"] = a

# hair_back from the AI part, widened to the sheet hair mass and clamped behind the shoulders
hb = load_part("hair-back")
ys, xs = np.where(hb[..., 3] > 0)
bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
sb = 470.0 / (bx1 - bx0)
tx = 898 - (bx0 + bx1) / 2 * sb
ty = 228 - by0 * sb
hbw = warp(hb, sb, tx, ty)
hbw[690:] = 0
layers["hair_back"] = hbw

# ---------- write ----------
ORDER = ["tail_R", "tail_L", "hair_back", "legs_R", "legs_L", "shoes", "shorts", "hoodie", "arm_R", "arm_L", "face_base", "face",
         "ear_R", "ear_L", "lid_R", "lid_L", "mouth_open", "hair_front"]
for n in ORDER:
    Image.fromarray(layers[n]).save(OUT / f"{n}.png")
    print(n, int((layers[n][..., 3] > 0).sum()))
Image.fromarray(np.array(sa) * np.uint8(255)).save(OUT / "_sheet_alpha.png")
