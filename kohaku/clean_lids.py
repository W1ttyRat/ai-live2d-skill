# Removes the hair-shadow band and strand line baked into the closed-eye lid layers (lid_L, lid_R) of the Kohaku PSD.
# Usage: python clean_lids.py in.psd out.psd   (needs psd-tools, numpy, Pillow)
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

src, dst = sys.argv[1], sys.argv[2]
psd = PSDImage.open(src)
layers = {l.name.rstrip("\0"): l for l in psd.descendants()}

# per layer: columns to repaint (outer side), reference columns with clean skin, rows holding the lashes (kept)
CFG = {
    "lid_L": dict(paint=(84, 200), ref=(40, 60), lash_rows=(50, 82), lash_cols=(0, 99)),
    "lid_R": dict(paint=(0, 22), ref=(60, 90), lash_rows=(50, 82), lash_cols=(23, 200)),
}


def clean(name, c):
    layer = layers[name]
    im = np.array(layer.topil().convert("RGBA"))
    h, w = im.shape[:2]
    rgb = im[..., :3].astype(np.float32)
    dark = rgb.min(axis=2) < 130
    r0, r1 = c["ref"]
    # skin colour per row: mean of clean skin-like pixels in the reference columns, smoothed down the rows
    ref = rgb[:, r0:r1]
    good = ~dark[:, r0:r1] & (im[:, r0:r1, 3] > 200)
    med = np.median(ref[good], axis=0)
    good &= np.abs(ref - med).max(axis=2) < 30
    skin = np.full((h, 3), np.nan, np.float32)
    for y in range(h):
        if good[y].sum() >= 3:
            skin[y] = ref[y][good[y]].mean(axis=0)
    ok = ~np.isnan(skin[:, 0])
    for k in range(3):
        skin[:, k] = np.interp(np.arange(h), np.where(ok)[0], skin[ok, k])
    skin = gaussian_filter1d(skin, 8, axis=0, mode="nearest")
    p0, p1 = c["paint"]
    p1 = min(p1, w)
    area = np.zeros((h, w), bool)
    area[:, max(p0 - 8, 0):p1 + 8] = True
    keep = np.zeros((h, w), bool)  # lash pixels stay
    keep[c["lash_rows"][0]:c["lash_rows"][1], c["lash_cols"][0]:c["lash_cols"][1]] = True
    keep &= dark
    sel = area & ~keep
    # full repaint on the strand side, feathered over 8 px towards the eye so no seam shows
    xs = np.arange(w)[None, :]
    wgt = np.clip((xs - (p0 - 8)) / 8.0, 0, 1) if p0 > 0 else np.clip((p1 + 8 - xs) / 8.0, 0, 1)
    wgt = np.where(sel, wgt, 0)[..., None]
    rgb = rgb * (1 - wgt) + np.broadcast_to(skin[:, None, :], (h, w, 3)) * wgt
    im[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    parent = layer.parent
    new = PixelLayer.frompil(Image.fromarray(im, "RGBA"), parent, name=layer.name, top=layer.top, left=layer.left)
    parent[list(parent).index(layer)] = new


for n, c in CFG.items():
    clean(n, c)
psd.save(dst)
print("saved", dst)
