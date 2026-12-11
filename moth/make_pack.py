# Builds export/moth-pack.zip, a desktop-hub character pack, from the app export in export/app.
# Usage: python make_pack.py
import io
import json
import zipfile

from PIL import Image

manifest = {
    "format": 1,
    "name": "Moth",
    "persona": "Moth is a gentle, curious moth girl who likes lamps and quiet nights. Keep answers short and warm.",
    "voice": {"neural": {"sid": 3, "speed": 1.0}},
    "motion": {"arms": True, "gains": {"angleX": 12, "angleY": 10, "angleZ": 8}},
    "portrait": "portrait.png",
    "models": {"stand": {"moc": "model.moc3", "textures": ["texture_00.png"]}},
}
with zipfile.ZipFile("export/moth-pack.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("character.json", json.dumps(manifest, indent=2))
    z.write("export/app/moth_p2l.moc3", "model.moc3")
    z.write("export/app/moth_p2l.4096/texture_00.png", "texture_00.png")
    face = Image.new("RGBA", Image.open("art-src/layers/face.png").size)  # head for the character picker
    for name in json.load(open("layers.json"))["order"]:
        if name != "mouth_open" and not name.startswith(("eye_closed", "wave_", "think_")):
            face.alpha_composite(Image.open(f"art-src/layers/{name}.png"))
    png = io.BytesIO()
    face.crop((1304, 450, 2154, 1512)).resize((256, 320)).save(png, "PNG")  # the picker tile is 4:5
    z.writestr("portrait.png", png.getvalue())
