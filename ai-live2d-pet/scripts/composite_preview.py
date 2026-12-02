# Composites the layers of an .ora over a flat colour so a split can be checked by eye before Cubism import.
# Usage: python -I composite_preview.py in.ora [out.png] [--bg "#7f7f7f"] [--hide name1,name2]
import argparse
import zipfile
import xml.etree.ElementTree as ET
from io import BytesIO

from PIL import Image


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("ora")
    p.add_argument("out", nargs="?", default="preview.png")
    p.add_argument("--bg", default="#7f7f7f")
    p.add_argument("--hide", default="", help="comma-separated layer names to leave out")
    a = p.parse_args()
    hidden = {n for n in a.hide.split(",") if n}

    with zipfile.ZipFile(a.ora) as z:
        root = ET.fromstring(z.read("stack.xml"))
        w, h = int(root.get("w")), int(root.get("h"))
        canvas = Image.new("RGBA", (w, h), a.bg)
        layers = [e for e in root.iter("layer")]  # top first
        for e in reversed(layers):
            if e.get("name") in hidden:
                continue
            im = Image.open(BytesIO(z.read(e.get("src")))).convert("RGBA")
            canvas.alpha_composite(im, (int(e.get("x", 0)), int(e.get("y", 0))))
    canvas.convert("RGB").save(a.out)
    print(f"{a.out}: {len(layers) - len(hidden & {e.get('name') for e in layers})} layers shown")


if __name__ == "__main__":
    main()
