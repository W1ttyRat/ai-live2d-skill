# Keys a flat magenta or green background out of an image and writes a transparent PNG.
# Usage: python -I key_background.py in.jpg out.png [--key magenta|green] [--lo 70] [--hi 180] [--fringe 2]
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage


def key_alpha(rgb: np.ndarray, key: str, lo: float, hi: float) -> np.ndarray:
    r, g, b = (rgb[..., i].astype(np.float32) for i in range(3))
    m = np.minimum(r, b) - g if key == "magenta" else g - np.maximum(r, b)
    return 1.0 - np.clip((m - lo) / (hi - lo), 0.0, 1.0)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("--key", choices=["magenta", "green"], default="magenta")
    p.add_argument("--lo", type=float, default=70)
    p.add_argument("--hi", type=float, default=180)
    p.add_argument("--fringe", type=int, default=2, help="pixels to strip from the outline")
    a = p.parse_args()

    rgb = np.array(Image.open(a.src).convert("RGB"))
    alpha = key_alpha(rgb, a.key, a.lo, a.hi)
    solid = alpha > 0.5
    solid = ndimage.binary_opening(solid, iterations=1)  # remove speckle
    if a.fringe > 0:
        solid = ndimage.binary_erosion(solid, iterations=a.fringe)
    alpha = np.where(solid, np.clip(alpha, 0, 1), 0.0)
    out = np.dstack([rgb, (alpha * 255).astype(np.uint8)])
    Image.fromarray(out, "RGBA").save(a.dst)
    print(f"{a.dst}: {int(solid.sum())} figure pixels of {solid.size}")


if __name__ == "__main__":
    main()
