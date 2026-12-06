import asyncio
import json
import sys
from pathlib import Path

CHILD = str(Path(__file__).with_name("sandbox_child.py"))


def quickjs_available() -> bool:
    try:
        import quickjs
        return True
    except Exception:
        return False


def pick_lang(setting: str) -> str:
    if setting == "python":
        return "python"
    if setting == "js":
        return "js" if quickjs_available() else "python"
    return "js" if quickjs_available() else "python"


class SandboxResult(dict):
    pass


async def run(lang: str, code: str, bridge, timeout_s: float = 20, mem_mb: int = 256) -> SandboxResult:
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-I", "-S", CHILD,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
        limit=8 * 1024 * 1024,
    ) if lang == "python" else await asyncio.create_subprocess_exec(
        sys.executable, "-I", CHILD,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
        limit=8 * 1024 * 1024,
    )

    async def write(msg):
        proc.stdin.write((json.dumps(msg, default=str) + "\n").encode())
        await proc.stdin.drain()

    async def loop():
        await write({"lang": lang, "code": code, "mem_mb": mem_mb, "cpu_s": int(timeout_s)})
        while True:
            line = await proc.stdout.readline()
            if not line:
                err = (await proc.stderr.read()).decode()[-500:]
                await proc.wait()
                if proc.returncode is not None and proc.returncode < 0:
                    return SandboxResult(ok=False, error=f"sandbox killed by signal {-proc.returncode} (cpu or memory limit)", logs=[])
                return SandboxResult(ok=False, error=f"sandbox exited: {err or proc.returncode}", logs=[])
            msg = json.loads(line)
            t = msg.get("t")
            if t == "call":
                try:
                    res = await bridge.call(msg["name"], msg.get("args") or {})
                    await write({"id": msg["id"], "ok": True, "result": res})
                except Exception as e:
                    await write({"id": msg["id"], "ok": False, "error": str(e)})
            elif t == "many":
                try:
                    res = await bridge.call_many(msg["calls"])
                    await write({"id": msg["id"], "ok": True, "result": res})
                except Exception as e:
                    await write({"id": msg["id"], "ok": False, "error": str(e)})
            elif t == "done":
                return SandboxResult(ok=True, result=msg.get("result"), logs=msg.get("logs", []))
            elif t == "error":
                return SandboxResult(ok=False, error=msg.get("error"), logs=msg.get("logs", []))

    try:
        return await asyncio.wait_for(loop(), timeout=timeout_s)
    except asyncio.TimeoutError:
        return SandboxResult(ok=False, error=f"timeout after {timeout_s}s", logs=[])
    finally:
        if proc.returncode is None:
            try:
                proc.kill()
            except ProcessLookupError:
                pass
            await proc.wait()
