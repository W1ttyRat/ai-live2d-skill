# Renders a .model3.json at every parameter's min and max, plus head and body angle combinations, into one PNG.
# Expressions (from the model3.json or --play) are added as tiles too.
# Usage: python -I contact_sheet.py model.model3.json [out.png] [--crop x,y,w,h] [--tile 300] [--cols 10]
# Needs Edge or Chrome, and internet access for Cubism Core and the renderer. The model is only served on 127.0.0.1.
# Each tile is a static pose. With --motion it instead plays a scripted movement with physics into an animated WebP
# and reports sudden jumps between frames. It also plays the motion files named in the model3.json or by --play
# (parameter curves only, each fading in from the previous frame).
import argparse
import base64
import functools
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from urllib.parse import quote

PAGE = """<!doctype html><meta charset="utf-8">
<script src="https://cubism.live2d.com/sdk-web/cubismcore/live2dcubismcore.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/pixi.js@6.5.10/dist/browser/pixi.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/pixi-live2d-display@0.4.0/dist/cubism4.min.js"></script>
<script type="module">
const cfg = __CONFIG__
const send = (body) => fetch('/result', { method: 'POST', body: JSON.stringify(body) })
try {
  const model = await PIXI.live2d.Live2DModel.from(cfg.model, { autoUpdate: false, autoInteract: false })
  const core = model.internalModel.coreModel
  const { ids, minimumValues: min, maximumValues: max, defaultValues: def } = core.getModel().parameters
  const [cx, cy, cw, ch] = cfg.crop
  const W = cfg.tile, H = Math.round((W * ch * model.internalModel.height) / (cw * model.internalModel.width))
  const app = new PIXI.Application({ width: W, height: H, backgroundColor: 0x808080, preserveDrawingBuffer: true, autoStart: false })
  app.stage.addChild(model)
  model.scale.set(W / (cw * model.internalModel.width))
  model.position.set(-cx * model.internalModel.width * model.scale.x, -cy * model.internalModel.height * model.scale.y)

  if (cfg.motion) {
    await motion()
  } else {
  const poses = [['default', {}]]
  ids.forEach((id, i) => {
    for (const v of [min[i], max[i]]) if (v !== def[i]) poses.push([`${id} ${+v.toFixed(2)}`, { [id]: v }])
  })
  const range = (id) => { const i = ids.indexOf(id); return i < 0 ? [] : [[id, min[i]], [id, def[i]], [id, max[i]]] }
  const grid = (prefix, names) => {
    const axes = names.map((n) => range(prefix + n)).filter((a) => a.length)
    let combos = [[]]
    for (const a of axes) combos = combos.flatMap((c) => a.map((p) => [...c, p]))
    // Single-parameter and neutral poses are already on the sheet.
    for (const c of combos) {
      const moved = c.filter(([id, v]) => v !== def[ids.indexOf(id)])
      if (moved.length > 1) poses.push([moved.map(([id, v]) => `${id.replace('Param', '')} ${v}`).join(', '), Object.fromEntries(c)])
    }
  }
  grid('ParamAngle', ['X', 'Y', 'Z'])
  grid('ParamBodyAngle', ['X', 'Y', 'Z'])
  grid('Param', ['AngleX', 'BodyAngleX'])

  for (const [name, file] of cfg.expressions) {
    const values = file.Parameters.filter((e) => ids.includes(e.Id)).map(({ Id, Value, Blend }) => {
      const d = def[ids.indexOf(Id)]
      return [Id, Blend === 'Overwrite' ? Value : Blend === 'Multiply' ? d * Value : d + Value]
    })
    poses.push([`expression ${name}`, Object.fromEntries(values)])
  }

  const LABEL = 28, cols = cfg.cols
  const sheet = document.createElement('canvas')
  sheet.width = cols * W
  sheet.height = Math.ceil(poses.length / cols) * (H + LABEL)
  const g = sheet.getContext('2d')
  if (!g) throw new Error('sheet too large, lower --tile')
  g.fillStyle = '#333'; g.fillRect(0, 0, sheet.width, sheet.height)
  g.fillStyle = '#fff'; g.font = '11px sans-serif'
  let neutral, changed = 0
  poses.forEach(([label, params], n) => {
    ids.forEach((id, i) => core.setParameterValueByIndex(i, params[id] ?? def[i]))
    core.update()
    app.render()
    const x = (n % cols) * W, y = Math.floor(n / cols) * (H + LABEL)
    g.drawImage(app.view, x, y + LABEL)
    const pixels = app.view.toDataURL()
    if (n === 0) neutral = pixels
    else if (pixels !== neutral) changed++
    // Two lines, so long combination names stay inside their own tile.
    const words = label.split(', ')
    g.fillText(words.slice(0, 2).join(', '), x + 3, y + 12, W - 6)
    g.fillText(words.slice(2).join(', '), x + 3, y + 25, W - 6)
  })
  if (!changed) throw new Error('every pose looks like the default, the model did not update')
  await send({ png: sheet.toDataURL().split(',')[1], poses: poses.length, changed, params: ids.length })
  }

  // Value of one motion3.json curve at time t. Segment types: 0 linear, 1 bezier, 2 stepped, 3 inverse stepped.
  function sample(s, t) {
    let t0 = s[0], v0 = s[1]
    for (let i = 2; i < s.length;) {
      const type = s[i], points = s.slice(i + 1, i + (type === 1 ? 7 : 3))
      const [t1, v1] = points.slice(-2)
      if (t <= t1) {
        if (type === 0) return v0 + (v1 - v0) * ((t - t0) / (t1 - t0))
        if (type === 2) return t < t1 ? v0 : v1
        if (type === 3) return v1
        const [ax, ay, bx, by] = points
        const at = (a, b, c, d, u) => (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * c + u ** 3 * d
        let lo = 0, hi = 1
        for (let k = 0; k < 24; k++) { const u = (lo + hi) / 2; if (at(t0, ax, bx, t1, u) < t) lo = u; else hi = u }
        return at(v0, ay, by, v1, lo)
      }
      t0 = t1; v0 = v1; i += points.length + 1
    }
    return v0
  }

  async function motion() {
    const physics = model.internalModel.physics
    // Self-check of sample(), one known value per segment type.
    for (const [type, points, want] of [[0, [1, 1], 0.5], [1, [1 / 3, 0, 2 / 3, 0, 1, 1], 0.125], [2, [1, 1], 0], [3, [1, 1], 1]]) {
      const got = sample([0, 0, type, ...points], 0.5)
      if (Math.abs(got - want) > 1e-4) throw new Error(`sample() segment type ${type}: ${got}, expected ${want}`)
    }
    const FPS = 20
    const wave = (t) => Math.sin(2 * Math.PI * t)          // default to max to min and back
    const bump = (t) => Math.sin(Math.PI * t) ** 2         // default to one side and back
    const snap = (t) => Math.min(1, t * 8, (1 - t) * 8)    // fast out, hold, fast back
    // [name, seconds, parameter ids, curve from 0..1 time to -1..1]
    const parts = [
      ['head X', 2, ['ParamAngleX'], wave], ['head Y', 2, ['ParamAngleY'], wave], ['head Z', 2, ['ParamAngleZ'], wave],
      ['body X', 2, ['ParamBodyAngleX'], wave],
      ['body Y', 2, ['ParamBodyAngleY'], wave], ['head snap', 2.5, ['ParamAngleX'], snap], ['settle', 2, [], wave],
      ['blink', 1, ['ParamEyeLOpen', 'ParamEyeROpen'], (t) => -bump(t)], ['mouth', 1.5, ['ParamMouthOpenY'], bump],
      ['mouth form', 2, ['ParamMouthForm'], wave], ['breath', 2, ['ParamBreath'], bump],
    ]
    const frames = []
    for (const [name, seconds, names, curve] of parts) {
      const driven = names.map((n) => ids.indexOf(n)).filter((i) => i >= 0)
      if (names.length && !driven.length) continue
      for (let f = 1; f <= seconds * FPS; f++) {
        const v = curve(f / (seconds * FPS))
        const values = driven.map((i) => [i, def[i] + v * (v > 0 ? max[i] - def[i] : def[i] - min[i])])
        frames.push({ name, values: Object.fromEntries(values) })
      }
    }
    for (const [name, file] of cfg.motions) {
      const curves = file.Curves.filter((c) => c.Target === 'Parameter' && ids.includes(c.Id))
      const fade = file.Meta.FadeInTime ?? 1, before = frames.at(-1)?.values ?? {}
      for (let f = 0; f <= file.Meta.Duration * FPS; f++) {
        const weight = fade > 0 ? 0.5 - 0.5 * Math.cos(Math.PI * Math.min(1, (f + 1) / FPS / fade)) : 1
        const target = new Map(Object.keys(before).map((i) => [+i, def[i]]))
        for (const c of curves) target.set(ids.indexOf(c.Id), sample(c.Segments, f / FPS))
        const values = [...target].map(([i, to]) => [i, (before[i] ?? def[i]) + (to - (before[i] ?? def[i])) * weight])
        frames.push({ name, values: Object.fromEntries(values) })
      }
    }
    const inputs = [...new Set(frames.flatMap((f) => Object.keys(f.values).map(Number)))]
    const copy = document.createElement('canvas')
    copy.width = W; copy.height = H
    const g = copy.getContext('2d', { willReadFrequently: true })
    const lo = Array.from(def), hi = Array.from(def), diffs = []
    let previous
    ids.forEach((id, i) => core.setParameterValueByIndex(i, def[i]))
    for (const [n, { values }] of frames.entries()) {
      // Only inputs are written, so physics outputs keep their state from frame to frame.
      for (const i of inputs) core.setParameterValueByIndex(i, values[i] ?? def[i])
      physics?.evaluate(core, 1 / FPS)
      ids.forEach((id, i) => {
        if (inputs.includes(i)) return
        const value = core.getParameterValueByIndex(i)
        lo[i] = Math.min(lo[i], value); hi[i] = Math.max(hi[i], value)
      })
      core.update()
      app.render()
      g.drawImage(app.view, 0, 0)
      const pixels = g.getImageData(0, 0, W, H).data
      await fetch('/frame', { method: 'POST', body: copy.toDataURL().split(',')[1] })
      if (previous) {
        let sum = 0
        for (let k = 0; k < pixels.length; k += 4) sum += Math.abs(pixels[k] - previous[k]) + Math.abs(pixels[k + 1] - previous[k + 1])
        diffs[n] = sum / (pixels.length / 2)
      }
      previous = pixels
    }
    // A pop is a frame that changes far more than the frames around it.
    const pops = []
    diffs.forEach((d, n) => {
      const near = [-3, -2, -1, 1, 2, 3].map((o) => diffs[n + o]).filter((x) => x !== undefined).sort((a, b) => a - b)
      const median = near[Math.floor(near.length / 2)]
      if (d > 1 && d > 3 * median) pops.push(`frame ${n} (${frames[n].name}): ${d.toFixed(1)} vs ${median.toFixed(1)}`)
    })
    const moved = ids.map((id, i) => (hi[i] - lo[i] > 0.01 ? `${id} ${lo[i].toFixed(2)}..${hi[i].toFixed(2)}` : null)).filter(Boolean)
    if (!diffs.some((d) => d > 0)) throw new Error('no frame changed, the model did not update')
    await send({ ms: 1000 / FPS, moved, pops })
  }
} catch (e) {
  await send({ error: String(e?.stack || e) })
}
</script>"""

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # keep-alive: a new connection per motion frame makes long runs fail

    def do_GET(self):
        if self.path != "/":
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(self.server.page)))
        self.end_headers()
        self.wfile.write(self.server.page)

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(204)
        self.end_headers()
        if self.path == "/frame":
            self.server.frames.append(base64.b64decode(body))
        else:
            self.server.result = json.loads(body)
            self.server.done.set()

    def handle(self):
        try:
            super().handle()
        except ConnectionError:
            pass  # the browser is closed while its keep-alive connection is open

    def log_message(self, *args):
        pass


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("model", type=Path, help="the .model3.json of an exported model")
    p.add_argument("out", nargs="?", type=Path, help="default contact_sheet.png, or motion.webp with --motion")
    p.add_argument("--crop", default="0,0,1,1", help="x,y,w,h as fractions of the model canvas, e.g. a face close-up")
    p.add_argument("--tile", type=int, default=300, help="tile width in pixels")
    p.add_argument("--cols", type=int, default=10)
    p.add_argument("--motion", action="store_true", help="animate with physics into a WebP (needs Pillow)")
    p.add_argument("--play", type=Path, nargs="+", default=[], help="extra .motion3.json files with --motion, else extra .exp3.json files")
    p.add_argument("--browser", help="path to Edge or Chrome")
    p.add_argument("--timeout", type=int, default=180)
    a = p.parse_args()
    a.out = a.out or Path("motion.webp" if a.motion else "contact_sheet.png")
    if a.motion:
        from PIL import Image  # fail before the browser run if Pillow is missing

    if not a.model.is_file() or not a.model.name.endswith(".model3.json"):
        sys.exit(f"{a.model}: not a .model3.json file")
    used = ".motion3.json" if a.motion else ".exp3.json"
    if unused := [str(f) for f in a.play if not f.name.endswith(used)]:
        sys.exit(f"--play takes only {used} files {'with' if a.motion else 'without'} --motion: {', '.join(unused)}")
    names = ("msedge", "chrome", "chromium", "google-chrome")
    browser = a.browser or next(filter(None, [shutil.which(n) for n in names] + [b for b in BROWSERS if Path(b).is_file()]), None)
    if not browser:
        sys.exit("No Edge or Chrome found, pass --browser")

    refs = json.loads(a.model.read_text(encoding="utf-8"))["FileReferences"]

    def load(listed, suffix):
        files = [a.model.parent / m["File"] for m in listed] + [f for f in a.play if f.name.endswith(suffix)]
        return [[f.name.removesuffix(suffix), json.loads(f.read_text(encoding="utf-8"))] for f in files]

    motions = load([m for group in refs.get("Motions", {}).values() for m in group], ".motion3.json") if a.motion else []
    expressions = load(refs.get("Expressions", []), ".exp3.json")

    config = {"model": "/" + quote(a.model.name), "crop": [float(v) for v in a.crop.split(",")], "tile": a.tile, "cols": a.cols, "motion": a.motion, "motions": motions, "expressions": expressions}
    handler = functools.partial(Handler, directory=str(a.model.resolve().parent))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    server.page = PAGE.replace("__CONFIG__", json.dumps(config).replace("<", "\\u003c")).encode()
    server.done, server.result, server.frames = threading.Event(), None, []
    threading.Thread(target=server.serve_forever, daemon=True).start()

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        proc = subprocess.Popen(
            [browser, "--headless=new", f"--user-data-dir={profile}", "--no-first-run", "--enable-unsafe-swiftshader",
             f"http://127.0.0.1:{server.server_port}/"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        try:
            server.done.wait(a.timeout)
        finally:
            proc.terminate()
            proc.wait(10)
            server.shutdown()

    r = server.result
    if not r or "error" in r:
        sys.exit(f"{r['error'] if r else f'No result after {a.timeout} s (is the internet reachable?)'} ({len(server.frames)} frames received)")
    if a.motion:
        frames = [Image.open(BytesIO(f)).convert("RGB") for f in server.frames]
        frames[0].save(a.out, save_all=True, append_images=frames[1:], duration=int(r["ms"]), loop=0)
        print(f"{a.out}: {len(frames)} frames, {len(motions)} motion files")
        print("physics outputs that moved:", ", ".join(r["moved"]) or "none")
        print("sudden jumps:", "; ".join(r["pops"]) or "none")
        return
    a.out.write_bytes(base64.b64decode(r["png"]))
    print(f"{a.out}: {r['poses']} poses, {r['changed']} differ from default, {r['params']} parameters")


if __name__ == "__main__":
    main()
