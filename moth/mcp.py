# Tiny client for psd2live's local MCP server: mcp.py list [name] | mcp.py call <tool> <json|@file>
import base64, json, re, sys, urllib.request, winreg

URL = "http://127.0.0.1:23871/mcp"
with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\JavaSoft\Prefs\io\github\psd2live\agent") as k:
    raw = winreg.QueryValueEx(k, "agent_mcp_bearer_token")[0]
token = re.sub(r"/(.)", lambda m: m[1].upper(), raw).replace("\\", "/")
session = {}


def rpc(method, params=None, notify=False):
    body = {"jsonrpc": "2.0", "method": method, "params": params or {}}
    if not notify:
        body["id"] = 1
    head = {"Authorization": "Bearer " + token, "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream", **session}
    r = urllib.request.urlopen(urllib.request.Request(URL, json.dumps(body).encode(), head), timeout=600)
    if r.headers.get("mcp-session-id"):
        session["Mcp-Session-Id"] = r.headers["mcp-session-id"]
    if notify:
        return None
    if "event-stream" in r.headers.get("content-type", ""):
        for line in r:
            if line.startswith(b"data:"):
                msg = json.loads(line[5:])
                if msg.get("id") == 1:
                    return msg
    return json.loads(r.read())


def connect():
    rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                       "clientInfo": {"name": "client", "version": "1"}})
    rpc("notifications/initialized", notify=True)


def call(tool, args):
    msg = rpc("tools/call", {"name": tool, "arguments": args})
    if "error" in msg:
        return "ERROR " + json.dumps(msg["error"])
    out = []
    for i, c in enumerate(msg["result"]["content"]):
        if c["type"] == "image":
            path = f"{__file__}.{tool}{i}.png"
            open(path, "wb").write(base64.b64decode(c["data"]))
            out.append("image: " + path)
        else:
            out.append(c.get("text", json.dumps(c)))
    return ("ERROR " if msg["result"].get("isError") else "") + "\n".join(out)


if __name__ == "__main__":
    connect()
    if sys.argv[1] == "list":
        for t in rpc("tools/list")["result"]["tools"]:
            if len(sys.argv) == 2:
                print(t["name"], "-", t.get("description", "")[:200])
            elif t["name"] in sys.argv[2:]:
                print(json.dumps(t))
    else:
        a = sys.argv[3] if len(sys.argv) > 3 else "{}"
        a = open(a[1:], encoding="utf-8").read() if a.startswith("@") else a
        print(call(sys.argv[2], json.loads(a))[:30000])
