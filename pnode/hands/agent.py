import base64
import os
import shutil
import subprocess
import time
from pathlib import Path

import psutil
from fastapi import Depends, FastAPI, HTTPException, Request

from .. import config
from ..tools.laptop import tier_of


def _token():
    return os.environ.get("HANDS_TOKEN") or config.get("hands_token")


def auth(request: Request):
    tok = _token()
    if not tok or request.headers.get("authorization") != f"Bearer {tok}":
        raise HTTPException(401, "bad token")


def safe_path(p: str) -> Path:
    path = Path(os.path.expanduser(p)).resolve()
    roots = [Path(os.path.expanduser(r)).resolve() for r in config.load("hands.yaml").get("allowed_roots", ["~"])]
    if not any(path == r or r in path.parents for r in roots):
        raise HTTPException(403, f"path outside allowed roots: {path}")
    if any(part in (".ssh", ".gnupg") for part in path.parts):
        raise HTTPException(403, "secret folder")
    return path


def _first(cmds):
    for c in cmds:
        if shutil.which(c[0]):
            return c
    return None


app = FastAPI(title="Arundhati laptop hands")


@app.get("/status", dependencies=[Depends(auth)])
def status():
    temps = {}
    try:
        for k, v in (psutil.sensors_temperatures() or {}).items():
            if v:
                temps[k] = max(x.current for x in v)
    except Exception:
        pass
    bat = psutil.sensors_battery()
    return {"online": True, "cpu": psutil.cpu_percent(interval=0.3), "ram": psutil.virtual_memory().percent,
            "battery": {"percent": bat.percent, "plugged": bat.power_plugged} if bat else None, "temps": temps,
            "uptime_s": int(time.time() - psutil.boot_time())}


@app.post("/exec", dependencies=[Depends(auth)])
async def exec_cmd(request: Request):
    b = await request.json()
    cmd = b.get("cmd", "")
    if tier_of(cmd) == "banned":
        raise HTTPException(403, "banned command")
    cwd = safe_path(b.get("cwd", "~"))
    t = min(int(b.get("timeout_s", 60)), 600)
    try:
        r = subprocess.run(["bash", "-lc", cmd], cwd=cwd, capture_output=True, text=True, timeout=t)
        return {"code": r.returncode, "stdout": r.stdout[-20000:], "stderr": r.stderr[-5000:]}
    except subprocess.TimeoutExpired:
        return {"code": -1, "stdout": "", "stderr": f"timeout after {t}s"}


@app.post("/read_file", dependencies=[Depends(auth)])
async def read_file(request: Request):
    b = await request.json()
    p = safe_path(b["path"])
    if not p.is_file():
        raise HTTPException(404, "not a file")
    return {"path": str(p), "text": p.read_text(errors="replace")[: int(b.get("max_chars", 20000))]}


@app.post("/write_file", dependencies=[Depends(auth)])
async def write_file(request: Request):
    b = await request.json()
    p = safe_path(b["path"])
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(b["content"])
    return {"ok": True, "path": str(p)}


@app.post("/list_dir", dependencies=[Depends(auth)])
async def list_dir(request: Request):
    b = await request.json()
    p = safe_path(b.get("path", "~"))
    out = []
    for e in sorted(p.iterdir())[:500]:
        try:
            out.append({"name": e.name, "dir": e.is_dir(), "size": e.stat().st_size})
        except OSError:
            continue
    return out


@app.post("/screenshot", dependencies=[Depends(auth)])
def screenshot():
    out = Path.home() / "Pictures" / "arundhati" / f"shot_{int(time.time())}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = _first([["grim", str(out)], ["gnome-screenshot", "-f", str(out)], ["spectacle", "-b", "-n", "-o", str(out)], ["scrot", str(out)]])
    if not cmd:
        raise HTTPException(500, "install grim or gnome-screenshot")
    subprocess.run(cmd, timeout=20)
    if not out.exists():
        raise HTTPException(500, "screenshot failed")
    data = out.read_bytes()
    return {"path": str(out), "bytes": len(data), "png_b64_head": base64.b64encode(data[:48]).decode()}


@app.post("/open_url", dependencies=[Depends(auth)])
async def open_url(request: Request):
    b = await request.json()
    if not str(b.get("url", "")).startswith(("http://", "https://")):
        raise HTTPException(400, "http or https only")
    subprocess.Popen(["xdg-open", b["url"]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return {"ok": True}


@app.post("/input", dependencies=[Depends(auth)])
async def input_action(request: Request):
    b = await request.json()
    if not shutil.which("ydotool"):
        raise HTTPException(500, "install ydotool and start ydotoold")
    a = b.get("action")
    if a == "move":
        cmd = ["ydotool", "mousemove", "--absolute", "-x", str(int(b["x"])), "-y", str(int(b["y"]))]
    elif a == "click":
        cmd = ["ydotool", "click", "0xC0"]
    elif a == "type":
        cmd = ["ydotool", "type", str(b.get("text", ""))[:2000]]
    elif a == "key":
        cmd = ["ydotool", "key", *str(b.get("keys", "")).split()]
    else:
        raise HTTPException(400, "action must be move, click, type or key")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    return {"ok": r.returncode == 0, "stderr": r.stderr[-500:]}


def main():
    import uvicorn
    uvicorn.run(app, host=os.environ.get("HANDS_HOST", "0.0.0.0"), port=int(os.environ.get("HANDS_PORT", 7800)))
