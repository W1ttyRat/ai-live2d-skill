"""Check a layered PSD for Live2D import. Fails on: not 8-bit RGB, duplicate names, masks, empty layers, full-canvas
layers without transparency. Warns on many faint alpha pixels (possible halo; normal for blush or soft shadows).
Usage: python -I scripts/check_psd.py <file.psd>
Needs psd-tools and numpy."""
import sys
import numpy as np
from psd_tools import PSDImage

psd = PSDImage.open(sys.argv[1])
bad, warn = [], []
if psd.depth != 8: bad.append(f"depth {psd.depth}, need 8")
if int(psd.color_mode) != 3: bad.append(f"mode {psd.color_mode}, need RGB")
names = [l.name for l in psd.descendants() if not l.is_group()]
dup = {n for n in names if names.count(n) > 1}
if dup: bad.append(f"duplicate layer names: {sorted(dup)}")
for l in psd.descendants():
    if l.is_group(): continue
    if l.has_mask(): bad.append(f"{l.name}: mask not applied")
    img = l.numpy("shape")
    if img is None or not img.any(): bad.append(f"{l.name}: empty or no transparency channel")
    else:
        a = l.numpy()[..., -1]
        faint = float(((a > 0) & (a < 0.15)).sum()) / max(1, int((a > 0).sum()))
        if faint > 0.08: warn.append(f"warning: {l.name}: {faint:.0%} faint alpha pixels (halo?)")
        if l.size == psd.size and (a >= 1).all(): bad.append(f"{l.name}: fills the canvas with no transparency")
print(f"{len(names)} layers, {psd.width}x{psd.height}")
print("\n".join(warn + (bad or ["OK"])))
sys.exit(1 if bad else 0)
