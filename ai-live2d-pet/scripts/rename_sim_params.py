# rename_sim_params.py <export folder>: psd2live exports baked simulation parameters from an app-imported project as
# "modifier:..." ids, which Cubism rejects. Renames them to ParamSim<name> in the .moc3, physics3 and cdi3 files.
import json, sys
from pathlib import Path

folder = Path(sys.argv[1])
cdi = next(folder.glob("*.cdi3.json"))
renames = {p["Id"]: "ParamSim" + "".join(c for c in p["Name"] if c.isascii() and c.isalnum())
           for p in json.loads(cdi.read_text(encoding="utf-8"))["Parameters"] if p["Id"].startswith("modifier:")}
if len(set(renames.values())) != len(renames):
    sys.exit("two simulation parameters share a name, rename one in psd2live: " + ", ".join(sorted(renames.values())))

moc = next(folder.glob("*.moc3"))
data = moc.read_bytes()
for old, new in renames.items():
    field = old.encode().ljust(64, b"\0")  # moc3 ids are fixed 64-byte, null padded fields
    if field not in data or len(new) > 63:
        sys.exit(f"cannot rename {old} to {new} in {moc.name}")
    data = data.replace(field, new.encode().ljust(64, b"\0"))
moc.write_bytes(data)

for path in (cdi, *folder.glob("*.physics3.json")):
    text = path.read_text(encoding="utf-8")
    for old, new in renames.items():
        text = text.replace(json.dumps(old), json.dumps(new))
    path.write_text(text, encoding="utf-8")
print(f"renamed {len(renames)} parameters")
