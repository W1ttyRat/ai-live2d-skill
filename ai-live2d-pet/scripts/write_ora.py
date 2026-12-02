# Packs full-canvas layer PNGs into an OpenRaster (.ora) file with optional groups, ready for Krita -> PSD.
# Usage: python -I write_ora.py layers.json out.ora
# layers.json: {"dir": "layers", "order": ["hair_back", ..., "hair_front"],   (bottom to top, names of PNGs in dir)
#               "groups": {"P_Face": ["face", "mouth"], "P_EyeL": ["iris_R"]}}  (optional; a group sits at the
#               position of its topmost member; ungrouped layers stay at the top level)
import json
import sys
import zipfile
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import quoteattr

from PIL import Image


def build(cfg: dict, base: Path, dst: Path) -> None:
    layer_dir = base / cfg["dir"]
    order: list[str] = cfg["order"]
    groups: dict[str, list[str]] = cfg.get("groups", {})
    member_of = {m: g for g, ms in groups.items() for m in ms}
    images = {n: Image.open(layer_dir / f"{n}.png").convert("RGBA") for n in order}
    w, h = next(iter(images.values())).size
    if any(im.size != (w, h) for im in images.values()):
        raise SystemExit("all layers must have the same size (full canvas)")

    # Build the stack top-first. OpenRaster lists the top layer first.
    def layer_xml(name: str, indent: str) -> str:
        return f'{indent}<layer name={quoteattr(name)} src="data/{name}.png" x="0" y="0" opacity="1.0" visibility="visible"/>'

    lines: list[str] = []
    done: set[str] = set()
    for name in reversed(order):
        group = member_of.get(name)
        if group is None:
            lines.append(layer_xml(name, "  "))
        elif group not in done:
            done.add(group)
            lines.append(f"  <stack name={quoteattr(group)} opacity=\"1.0\" visibility=\"visible\">")
            lines += [layer_xml(m, "    ") for m in reversed(order) if member_of.get(m) == group]
            lines.append("  </stack>")
    stack = (f'<?xml version="1.0" encoding="UTF-8"?>\n<image version="0.0.3" w="{w}" h="{h}">\n<stack>\n'
             + "\n".join(lines) + "\n</stack>\n</image>\n")

    merged = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for name in order:
        merged.alpha_composite(images[name])

    def png(im: Image.Image) -> bytes:
        buf = BytesIO()
        im.save(buf, "PNG")
        return buf.getvalue()

    thumb = merged.copy()
    thumb.thumbnail((256, 256))
    with zipfile.ZipFile(dst, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "image/openraster", compress_type=zipfile.ZIP_STORED)  # first, uncompressed
        z.writestr("stack.xml", stack, compress_type=zipfile.ZIP_DEFLATED)
        for name, im in images.items():
            z.writestr(f"data/{name}.png", png(im), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("mergedimage.png", png(merged), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("Thumbnails/thumbnail.png", png(thumb), compress_type=zipfile.ZIP_DEFLATED)
    print(f"{dst}: {len(order)} layers, {len(groups)} groups, {w}x{h}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    cfg_path = Path(sys.argv[1])
    build(json.loads(cfg_path.read_text(encoding="utf-8")), cfg_path.parent, Path(sys.argv[2]))
