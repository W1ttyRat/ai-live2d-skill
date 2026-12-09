# Creates a character project folder with the standard sub-folders, .gitignore and a starting manifest.json.
# Usage: python -I init_project.py <folder> <name> [--tool gemini|chatgpt|local|user]
#        [--local <address or command>] [--browser chrome|built-in]
import argparse
import json
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("folder")
    p.add_argument("name")
    p.add_argument("--tool", choices=["gemini", "chatgpt", "local", "user"], default="")
    p.add_argument("--local", default="")
    p.add_argument("--browser", choices=["chrome", "built-in"], default="chrome")
    a = p.parse_args()
    if a.local and a.tool != "local":
        p.error("--local needs --tool local")

    root = Path(a.folder)
    for sub in ["art-src/ai", "art-src/layers", "rig", "export"]:
        (root / sub).mkdir(parents=True, exist_ok=True)
    manifest = root / "manifest.json"
    if manifest.exists():
        raise SystemExit(f"{manifest} already exists, not overwriting")
    manifest.write_text(json.dumps({
        "name": a.name, "idea": "", "originality_confirmed": False, "browser": a.browser, "image_tool": a.tool,
        "local_ai": a.local, "rights_confirmed": False,
        "mode": "guide", "cubism_edition": "free", "models": ["stand"], "key_colour": "magenta", "stage": "idea",
        "images": [], "checkpoints": {"sheet": False, "parts": False, "layers": False},
        "rig": {"parameters": 0, "meshes": 0, "deformers": 0}, "notes": "", "next": "",
    }, indent=2), encoding="utf-8")
    gi = root / ".gitignore"
    if not gi.exists():
        gi.write_text("art-src/\nrig/\nexport/\n*.psd\n*.cmo3\n*.ora\n.env\n", encoding="utf-8")
    print(f"created {root}")


if __name__ == "__main__":
    main()
