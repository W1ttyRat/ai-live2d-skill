# Repairs the open-mouth texture coordinates in a Cubism export of the psd2live Volt model. The .cmo3 from psd2live
# 3.9.1 makes Cubism derive them from the closed (flattened) mouth, so copy those of psd2live's own export.
# usage: patch_mouth_uv.py mouth_uvs.json exported.moc3
import json
import struct
import sys

uvs = json.load(open(sys.argv[1]))
data = open(sys.argv[2], "rb").read()


count = len(uvs["bad"])
hits = []
# Cubism Core may report V upside down compared with the file, so try both; allow float rounding.
for flip in (False, True):
    turn = lambda values: [1 - v if flip and i % 2 else v for i, v in enumerate(values)]
    old = turn(uvs["bad"])
    for at in range(0, len(data) - 4 * count + 1, 4):
        if abs(struct.unpack_from("<f", data, at)[0] - old[0]) > 1e-5:
            continue
        if all(abs(a - b) <= 1e-5 for a, b in zip(struct.unpack_from(f"<{count}f", data, at), old)):
            hits.append((at, struct.pack(f"<{count}f", *turn(uvs["good"]))))
if len(hits) != 1:
    sys.exit(f"mouth UVs found {len(hits)} times, expected once; nothing changed")
at, new = hits[0]
open(sys.argv[2], "wb").write(data[:at] + new + data[at + len(new) :])
print(f"patched {count // 2} vertices")
