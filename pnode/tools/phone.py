import glob
import json
import shutil
import subprocess

from .registry import ToolError, tool


def termux(cmd: str, *args, stdin: str | None = None, parse=True, timeout=10):
    if not shutil.which(cmd):
        raise ToolError(f"{cmd} not found, this tool needs Termux:API on the phone")
    r = subprocess.run([cmd, *map(str, args)], input=stdin, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise ToolError(r.stderr.strip() or f"{cmd} failed")
    if not parse:
        return r.stdout.strip()
    return json.loads(r.stdout) if r.stdout.strip() else {}


def thermal_zones() -> list:
    out = []
    for z in sorted(glob.glob("/sys/class/thermal/thermal_zone*")):
        try:
            t = int(open(f"{z}/temp").read().strip())
            typ = open(f"{z}/type").read().strip()
            out.append({"zone": z.rsplit("/", 1)[-1], "type": typ, "c": t / 1000 if t > 1000 else t})
        except Exception:
            continue
    return out


def meminfo() -> dict:
    d = {}
    try:
        for line in open("/proc/meminfo"):
            k, v = line.split(":", 1)
            d[k] = int(v.split()[0]) // 1024
    except Exception:
        pass
    return {"total_mb": d.get("MemTotal"), "available_mb": d.get("MemAvailable"), "swap_free_mb": d.get("SwapFree")}


@tool("phone.battery")
def battery():
    return termux("termux-battery-status")


@tool("phone.thermal")
def thermal():
    return {"zones": thermal_zones()}


@tool("phone.memory")
def memory():
    return meminfo()


@tool("phone.network")
def network():
    try:
        wifi = termux("termux-wifi-connectioninfo")
    except Exception as e:
        wifi = {"error": str(e)}
    return {"wifi": wifi}


@tool("phone.location")
def location():
    return termux("termux-location", "-p", "network", "-r", "once", timeout=40)


@tool("phone.notify")
def notify(title: str, text: str):
    termux("termux-notification", "--title", title, "--content", text, parse=False)
    return {"ok": True}


@tool("phone.tts")
def tts(text: str):
    termux("termux-tts-speak", text[:500], parse=False, timeout=60)
    return {"ok": True}


@tool("phone.vibrate")
def vibrate(ms: int = 500):
    termux("termux-vibrate", "-d", min(int(ms), 3000), parse=False)
    return {"ok": True}


@tool("phone.clipboard_set")
def clipboard_set(text: str):
    termux("termux-clipboard-set", stdin=text, parse=False)
    return {"ok": True}
