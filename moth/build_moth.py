# build_moth.py: psd2live MCP steps on the imported project: legacy hair with named swings, cloth and hair
# simulations, rig fixes, head limits, save, export, parameter rename. Run after project import_psd with modifiers minimal.
import json
import subprocess
import sys
import uuid
from pathlib import Path

import mcp

HERE = Path(__file__).resolve().parent
mcp.connect()


def overview():
    return json.loads(mcp.call("workspace_overview", {"request": {}}))["data"]


def run(tool, op, req, wait=True):
    o = overview()
    req = {"state": o["state"], "project_id": o["project_id"], "request_id": uuid.uuid4().hex, **req}
    args = {"request": req}
    if op:
        args["op"] = op
        if wait:
            args["wait_ms"] = 30000
    if tool == "vertex_group_paint":
        tool, args = "workspace_call", {"operation": tool, "request": req}
    r = mcp.call(tool, args)
    while '"status":"running"' in r or '"status":"queued"' in r:
        r = mcp.call("job", {"op": "wait", "request": {"id": json.loads(r)["data"]["id"]}, "wait_ms": 30000})
    bad = r.startswith("ERROR") or '"status":"failed"' in r or '"ok":false' in r[:200]
    if bad:
        sys.exit(f"{tool} {op or ''} FAILED {r[:900]}")
    print(tool, op or "", "ok", flush=True)
    return r


# chain hair has invalid parameter ids (psd2live-rigging.md): replace it with legacy hair and named swings
run("modifier", "remove", {"id": "m6"})
HAIR = ["BackHair", "BackHair2", "BackHair3", "FrontHair", "FrontHairL", "FrontHairR", "Headwear"]
run("modifier", "add", {"type": "hair/legacy", "version": 1, "config": {"scaffold": "m1"},
                        "targets": [{"kind": "mesh", "id": "ArtMesh" + m} for m in HAIR]})
DEF = "modifier:m1:7368617265642f6465666f726d65723a4465666f726d"
for p, mesh, deg, length in (("Front", "4861697246726f6e7450687973696373", 3, 6),
                             ("Side", "506169725f46726f6e744861697234", 5, 10),
                             ("Back", "486169724261636b50687973696373", 4, 14)):
    arc = [{"type": "arc", "degrees": deg, "root": [0.5, 0.05], "tip": [0.5, 1.0], "root_pin": 0.2}]
    run("author_axis", None, {"parameter": {"id": "ParamHair" + p, "name": "Hair " + p}, "mirror": True,
                              "shapes": [{"target": "warp:" + DEF + mesh, "value": 1, "operations": arc}]})
    inputs = [{"parameter": n, "weight": w, "type": t} for n, w, t in
              (("ParamAngleX", 60, "x"), ("ParamAngleZ", 60, "angle"), ("ParamBodyAngleX", 40, "x"),
               ("ParamBodyAngleZ", 40, "angle"))]
    run("modifier", "add", {"type": "physics", "targets": [{"kind": "deformer", "id": DEF + mesh}], "config": {
        "id": "PhysicsHair" + p, "name": "Hair " + p, "inputs": inputs,
        "outputs": [{"parameter": "ParamHair" + p, "vertex": 1, "scale": 8.0}],
        "segments": [{"length": length, "mobility": 0.9, "delay": 0.8, "acceleration": 1.2}]}})


# a body nod down pinches the legs warp until the knees cross: hold the legs still on that side
LEGS = "warp:modifier:m1:7368617265642f6465666f726d65723a4465666f726d4c656773"
run("keyform_apply", None, {"changes": [
    {"op": "reset", "target": LEGS, "along": ["ParamBodyAngleY"],
     "key": {"ParamBodyAngleX": x, "ParamBodyAngleY": -10, "ParamProportion": p}}
    for x in (-10, 0, 10) for p in (-10, 0, 10)]})


# a half-squashed eye turns into a jagged blob: cut over to the closed lash below 0.6
for side in "LR":
    eye = f"ParamEye{side}Open"
    run("keyform_apply", None, {"changes": [
        {"op": "set", "target": f"mesh:ArtMesh{mesh}{side}", "key": {eye: at}, "channels": {"opacity": float(shown)}}
        for mesh, closed in (("Eyelash", False), ("Eyewhite", False), ("Irides", False), ("EyeClose", True))
        for at, shown in ((0, closed), (0.06, closed), (0.55, closed), (0.6, not closed))]})


def mesh_id(name):
    r = json.loads(mcp.call("workspace_inspect", {"request": {"target": "mesh:ArtMesh" + name}}))
    return r.get("data", {}).get("name"), "ArtMesh" + name


# psd2live numbers same-tag meshes in its own order: find each arm by its layer name
ARM = dict(mesh_id("Handwear" + side + n) for side in "RL" for n in ("", "2", "3"))
REST = [ARM["handwear-r"], ARM["handwear-l"]]


def paint(mesh, **edit):
    run("vertex_group_paint", None, {"edit": {"targets": ["ArtMesh" + mesh], "kind": "pin", **edit}})


def grad(mesh, held, free):
    """Pin 1 at canvas y `held` (follows the body), 0 at `free` (swings)."""
    paint(mesh, action="gradient", mode="set", **{"from": [1727, held], "to": [1727, free]})


grad("Bottomwear", 2100, 3200)
grad("Neckwear", 1500, 2150)
grad("Headwear", 680, 300)
grad("BackHair", 1180, 1900)
grad("BackHair2", 1180, 1900)
for mesh, x in zip((m.removeprefix("ArtMesh") for m in REST), (960, 2494)):
    paint(mesh, action="gradient", mode="set", **{"from": [1727, 4000], "to": [1727, 4500]})  # all pinned
    paint(mesh, action="brush", mode="subtract", points=[[x, 2270]], radius=200, strength=0.7, falloff="smooth")

for sid, kind, preset, meshes in (("Skirt", "cloth", "cotton", ["Bottomwear"]),
                                  ("Shawl", "cloth", "cotton", ["Neckwear"]),
                                  ("Sleeves", "cloth", "cotton", [m.removeprefix("ArtMesh") for m in REST]),
                                  ("Antennae", "cloth", "silk", ["Headwear"]),
                                  ("Tails", "hair", "hair", ["BackHair", "BackHair2"])):
    run("simulation", "put", {"id": sid, "name": sid, "kind": kind, "material_preset": preset,
                              "targets": ["ArtMesh" + m for m in meshes]})
    if kind == "cloth":  # at the defaults the bake swings to its ends and hems break up
        run("simulation", "put", {"id": sid, "material": {"goal": 0.4, "damping": 2.5}, "exaggeration": 1.0,
                                  "outputs": {f"ParamSim{sid}_{m}": {"gain": 0.5} for m in ("1", "2", "Y")}})
    run("simulation", "bake", {"id": sid})

# gesture arms: each painted pose crossfades with the resting arm it replaces
for pid, name, low in (("ParamArmThinkL", "Arm think", 0), ("ParamArmWaveR", "Arm wave", 0), ("ParamHandR", "Hand", -1)):
    run("parameter", "create", {"parameter_id": pid, "name": name, "min": low, "max": 1, "default": 0}, wait=False)
# handwear 2/3-r is the wave, 2/3-l the thinking pose (rename_moth.py)
for pid, side in (("ParamArmThinkL", "l"), ("ParamArmWaveR", "r")):
    run("keyform_apply", None, {"changes": [
        {"op": "set", "target": "mesh:" + mesh, "key": {pid: at}, "channels": {"opacity": float(shown)}}
        for mesh, rest in ((ARM[f"handwear-{side}"], True), (ARM[f"handwear 2-{side}"], False),
                           (ARM[f"handwear 3-{side}"], False))
        for at, shown in ((0, rest), (0.48, rest), (0.52, not rest), (1, not rest))]})
run("rig_deform", None, {"changes": [
    {"target": "mesh:" + ARM["handwear 3-r"], "key": {"ParamHandR": v},
     "operations": [{"type": "rotate", "degrees": 10 * v, "pivot": [0.74, 0.93]}]} for v in (-1, 1)]})

# brows stay under the bangs
for entry in ("m8", "m15"):  # m8 face.neck shifts the exported neck
    run("modifier", "enable", {"id": entry, "enabled": False})
# head limits last: later geometry edits fail once the range is narrowed
for axis, limit in (("AngleX", 12), ("AngleY", 10), ("AngleZ", 20)):
    run("parameter", "update", {"parameter_id": "Param" + axis, "min": -limit, "max": limit}, wait=False)
run("project", "save_as", {"path": (HERE / "moth.psd2live").as_posix()})
run("project", "export_model", {"output_directory": (HERE / "export/app").as_posix()})
subprocess.run([sys.executable, "-I", HERE.parent / "ai-live2d-pet/scripts/rename_sim_params.py", HERE / "export/app"],
               check=True)
