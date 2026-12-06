import json
import sys

_out = sys.stdout
_in = sys.stdin
_logs = []
_seq = [0]


def _send(msg):
    _out.write(json.dumps(msg, default=str) + "\n")
    _out.flush()


def _recv():
    line = _in.readline()
    if not line:
        raise SystemExit(3)
    return json.loads(line)


def _rpc(kind, payload):
    _seq[0] += 1
    _send({"t": kind, "id": _seq[0], **payload})
    r = _recv()
    if not r.get("ok"):
        raise RuntimeError(r.get("error", "tool error"))
    return r.get("result")


def host_call(name, args):
    return _rpc("call", {"name": name, "args": args or {}})


def host_all(calls):
    norm = [[c[0], c[1] if len(c) > 1 else {}] for c in calls]
    return _rpc("many", {"calls": norm})


class _NS:
    def __init__(self, ns):
        self._ns = ns

    def __getattr__(self, m):
        if m.startswith("_"):
            raise AttributeError(m)
        return lambda **kw: host_call(f"{self._ns}.{m}", kw)


class _Tools:
    def __getattr__(self, ns):
        if ns.startswith("_"):
            raise AttributeError(ns)
        if ns == "all":
            return host_all
        if ns == "call":
            return lambda name, args=None: host_call(name, args)
        return _NS(ns)


SAFE = {
    "abs": abs, "all": all, "any": any, "bool": bool, "dict": dict, "enumerate": enumerate, "filter": filter,
    "float": float, "int": int, "isinstance": isinstance, "len": len, "list": list, "map": map, "max": max,
    "min": min, "range": range, "reversed": reversed, "round": round, "set": set, "sorted": sorted, "str": str,
    "sum": sum, "tuple": tuple, "zip": zip, "Exception": Exception, "ValueError": ValueError,
    "KeyError": KeyError, "RuntimeError": RuntimeError, "True": True, "False": False, "None": None,
    "print": lambda *a: _logs.append(" ".join(str(x) for x in a)),
}

JS_PRELUDE = """
function __wrap(s){ const r = JSON.parse(s); if (r && r.__error) { throw new Error(r.__error); } return r.v; }
const tools = new Proxy({}, { get(_, ns) {
  if (ns === 'all') return (calls) => __wrap(__hostall(JSON.stringify(calls)));
  if (ns === 'call') return (n, a) => __wrap(__host(n, JSON.stringify(a || {})));
  return new Proxy({}, { get(_, m) { return (a) => __wrap(__host(ns + '.' + m, JSON.stringify(a || {}))); } });
}});
const console = { log: (...a) => __log(a.map(x => typeof x === 'string' ? x : JSON.stringify(x)).join(' ')) };
"""


def _js_bridge(fn):
    def inner(*a):
        try:
            return json.dumps({"v": fn(*a)}, default=str)
        except Exception as e:
            return json.dumps({"__error": str(e)})
    return inner


def _limits(mem_mb, cpu_s):
    try:
        import resource
        b = int(mem_mb) * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (b, b))
        resource.setrlimit(resource.RLIMIT_CPU, (int(cpu_s), int(cpu_s) + 1))
    except Exception:
        pass


def main():
    job = _recv()
    lang, code = job["lang"], job["code"]
    try:
        if lang == "js":
            import quickjs
            ctx = quickjs.Context()
            ctx.set_memory_limit(int(job.get("mem_mb", 128)) * 1024 * 1024)
            ctx.add_callable("__host", _js_bridge(lambda n, a: host_call(n, json.loads(a))))
            ctx.add_callable("__hostall", _js_bridge(lambda c: host_all(json.loads(c))))
            ctx.add_callable("__log", lambda s: _logs.append(str(s)))
            _limits(job.get("mem_mb", 256) + 128, job.get("cpu_s", 20))
            ctx.eval(JS_PRELUDE)
            if "function run" in code:
                src = code + "\nJSON.stringify(run(tools));"
            else:
                src = "JSON.stringify((function(){\n" + code + "\n})());"
            raw = ctx.eval(src)
            result = json.loads(raw) if isinstance(raw, str) else raw
        else:
            _limits(job.get("mem_mb", 256) + 128, job.get("cpu_s", 20))
            g = {"__builtins__": SAFE}
            exec(compile(code, "<agent>", "exec"), g)
            result = g["run"](_Tools())
        json.dumps(result, default=str)
        _send({"t": "done", "result": result, "logs": _logs})
    except BaseException as e:
        _send({"t": "error", "error": f"{type(e).__name__}: {e}", "logs": _logs})


if __name__ == "__main__":
    main()
