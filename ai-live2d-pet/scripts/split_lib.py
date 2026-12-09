# Shared helpers for a per-character split script: masks, priority claiming, colour match, alignment, hidden-part fill.
# Usage in your split script: `sys.path.insert(0, "<skill>/scripts"); from split_lib import *`. Needs numpy, scipy, Pillow, opencv.
# Self-check: python -I split_lib.py
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi


def poly(pts, size):
    """Boolean mask (h, w) of a polygon given as [(x, y), ...]. size = (w, h)."""
    im = Image.new("L", size, 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=255)
    return np.array(im) > 0


def ellipse(center, axes, size, angle=0):
    m = np.zeros((size[1], size[0]), np.uint8)
    cv2.ellipse(m, tuple(int(v) for v in center), tuple(int(v) for v in axes), angle, 0, 360, 255, -1)
    return m > 0


def hull(mask):
    """Filled convex hull of a mask (eyewhite = pale pixels near the iris, plus hull)."""
    ys, xs = np.where(mask)
    out = np.zeros(mask.shape, np.uint8)
    cv2.fillConvexPoly(out, cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32)), 1)
    return out > 0


class Splitter:
    """Holds the keyed sheet and the layers. take() claims pixels first-come, so call it in priority order."""

    def __init__(self, sheet_rgba):
        self.sheet = np.asarray(sheet_rgba, np.uint8)
        self.h, self.w = self.sheet.shape[:2]
        self.alpha = self.sheet[..., 3] > 0
        self.claimed = np.zeros((self.h, self.w), bool)
        self.layers = {}

    def poly(self, pts):
        return poly(pts, (self.w, self.h))

    def take(self, name, mask):
        m = mask & self.alpha & ~self.claimed
        self.claimed |= m
        a = np.zeros((self.h, self.w, 4), np.uint8)
        a[m] = self.sheet[m]
        self.layers[name] = a
        return m

    def remaining(self):
        return self.alpha & ~self.claimed

    def diag(self, path):
        """Write a PNG coloured by layer (grey = unclaimed) to check the masks."""
        out = np.full((self.h, self.w, 3), 40, np.uint8)
        for i, a in enumerate(self.layers.values()):
            hue = np.uint8([[[(i * 37) % 180, 220, 255]]])
            out[a[..., 3] > 0] = cv2.cvtColor(hue, cv2.COLOR_HSV2RGB)[0, 0]
        Image.fromarray(out).save(path)

    def save(self, folder, order=None):
        for n in order or self.layers:
            Image.fromarray(self.layers[n]).save(f"{folder}/{n}.png")


def smear(rgba, known, region, blur=0):
    """Fill `region` with the colour of the nearest `known` pixel (optionally blurred). Returns a new RGBA, region opaque."""
    _, idx = ndi.distance_transform_edt(~known, return_indices=True)
    out = rgba.copy()
    out[region, :3] = rgba[idx[0][region], idx[1][region], :3]
    if blur:
        sm = cv2.GaussianBlur(out[..., :3], (0, 0), blur)
        out[region, :3] = sm[region]
    out[region, 3] = 255
    return out


def hair_back_blob(sheet, hair_mask, region, k=0.75):
    """Dark filler behind the head: `k` x the mean hair colour over `region`."""
    out = np.zeros(sheet.shape, np.uint8)
    out[region, :3] = (sheet[hair_mask, :3].mean(axis=0) * k).astype(np.uint8)
    out[region, 3] = 255
    return out


def dilate_into(layer, others_mask, px=3):
    """Grow a structural layer `px` into pixels owned by neighbours (others_mask) to avoid seams. Colour = nearest own."""
    own = layer[..., 3] > 0
    grow = ndi.binary_dilation(own, iterations=px) & ~own & others_mask
    return smear(layer, own, grow)


def match_channels(src, ref, visible):
    """Per-channel mean/std match of src (H,W,3 or 4) to ref over `visible` (pixels present in both). Alpha is kept."""
    out = src.astype(np.float32).copy()
    for c in range(3):
        s, r = src[..., c][visible].astype(np.float32), ref[..., c][visible].astype(np.float32)
        out[..., c] = (out[..., c] - s.mean()) * (r.std() / max(s.std(), 1e-6)) + r.mean()
    return np.clip(out, 0, 255).astype(np.uint8)


def fit_affine(src_pts, dst_pts):
    """2x3 matrix mapping hand-measured landmarks src -> dst (2 pts: similarity, 3+: affine least squares)."""
    s, d = np.float32(src_pts), np.float32(dst_pts)
    if len(s) == 2:
        return cv2.estimateAffinePartial2D(s, d, method=cv2.LMEDS)[0]
    a = np.hstack([s, np.ones((len(s), 1), np.float32)])
    return np.linalg.lstsq(a, d, rcond=None)[0].T.astype(np.float32)


def warp(img, m, size):
    """Warp an RGBA part onto the canvas (size = (w, h)) with a 2x3 matrix; transparent outside.
    Interpolates premultiplied so transparent pixels do not darken the edge."""
    f = img.astype(np.float32)
    f[..., :3] *= f[..., 3:] / 255
    f = cv2.warpAffine(f, m, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    f[..., :3] = f[..., :3] * 255 / np.maximum(f[..., 3:], 1e-6)
    return np.clip(f + 0.5, 0, 255).astype(np.uint8)


def key_by_distance(rgb, bg, lo=30, hi=80):
    """Alpha by RGB distance from a muted background colour `bg`; use when G - max(R,B) fails. Returns uint8 alpha."""
    d = np.linalg.norm(rgb[..., :3].astype(np.float32) - np.float32(bg), axis=2)
    return (np.clip((d - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)


def despill(rgba, key="green"):
    """Remove the key-coloured fringe on edge pixels (alpha < 255). Green: clamp G to max(R, B).
    Magenta: subtract the amount min(R, B) exceeds G from both R and B."""
    out = rgba.copy()
    e = out[..., 3] < 255
    r, g, b = (out[..., i].astype(int) for i in range(3))
    if key == "green":
        out[..., 1][e] = np.minimum(g, np.maximum(r, b))[e]
    else:
        spill = np.maximum(np.minimum(r, b) - g, 0)
        out[..., 0][e] = (r - spill)[e]
        out[..., 2][e] = (b - spill)[e]
    return out


if __name__ == "__main__":
    W, H = 60, 40
    sheet = np.zeros((H, W, 4), np.uint8)
    sheet[5:35, 5:55] = (200, 100, 50, 255)
    sp = Splitter(sheet)
    a = sp.take("a", sp.poly([(0, 0), (30, 0), (30, 40), (0, 40)]))
    b = sp.take("b", sp.poly([(0, 0), (60, 0), (60, 40), (0, 40)]))
    assert not (a & b).any() and (a | b).sum() == sp.alpha.sum() and not sp.remaining().any()
    m = fit_affine([(0, 0), (10, 0), (0, 10)], [(5, 5), (25, 5), (5, 25)])
    assert np.allclose(m, [[2, 0, 5], [0, 2, 5]], atol=1e-4)
    m2 = fit_affine([(0, 0), (10, 0)], [(5, 5), (25, 5)])
    assert abs(m2[0, 0] - 2) < 1e-3
    known = np.zeros((H, W), bool)
    known[:, :10] = True
    img = np.zeros((H, W, 4), np.uint8)
    img[known] = (9, 8, 7, 255)
    assert (smear(img, known, ~known)[20, 50, :3] == (9, 8, 7)).all()
    ref = np.full((H, W, 3), 100, np.uint8)
    ref[::2] = 140
    src = np.full((H, W, 3), 50, np.uint8)
    src[::2] = 60
    assert abs(float(match_channels(src, ref, np.ones((H, W), bool))[..., 0].mean()) - 120) < 1
    edge = np.zeros((2, 2, 4), np.uint8)
    edge[...] = (200, 50, 200, 100)
    assert (despill(edge, "magenta")[0, 0, :3] == (50, 50, 50)).all()
    assert despill(np.uint8([[[50, 200, 50, 100]]]))[0, 0, 1] == 50
    px = np.zeros((4, 4, 4), np.uint8)
    px[1:3, 1:3] = (200, 100, 50, 255)
    w = warp(px, np.float32([[1, 0, 0.5], [0, 1, 0]]), (4, 4))
    assert (w[1, 3, :3] == (200, 100, 50)).all() and 0 < w[1, 3, 3] < 255
    print("ok")
