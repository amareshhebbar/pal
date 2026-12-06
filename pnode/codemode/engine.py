import time

from .. import config, health, llm
from ..tools import registry as reg
from . import audit, catalog, runtime, selector, stubs, validator
from .bridge import Bridge
from .policy import Policy

AGENT_ALIAS = {"AR": "arundhati", "TR": "trader"}


class CodeMode:
    def __init__(self, specs=None, registry=None, notifier=None, chat=None, extra_check=None):
        self.specs = specs if specs is not None else catalog.load()
        self.registry = registry if registry is not None else reg.load_all()
        self.notifier = notifier
        self.chat = chat or llm.chat
        self.cfg = config.get("codemode", {}) or {}
        self.policy = Policy(state_fn=lambda: health.state().get("state", "NORMAL"), notifier=notifier, extra_check=extra_check)

    def persona(self, agent):
        p = config.conf_dir() / ("persona_arundhati.md" if agent == "AR" else "persona_trader.md")
        return p.read_text() if p.exists() else ""

    async def run(self, task: str, agent: str = "AR", priority: int = 2, lang: str | None = None, mocks: dict | None = None, extra_tools: list | None = None) -> dict:
        t0 = time.time()
        lang = lang or runtime.pick_lang(self.cfg.get("runtime", "auto"))
        available = set(self.registry) if mocks is None else set(self.specs)
        chosen = selector.select(self.specs, task, agent, int(self.cfg.get("max_tools", 20)), available)
        for name in extra_tools or []:
            if name in self.specs and self.specs[name] not in chosen:
                chosen.append(self.specs[name])
        offered = {s.name for s in chosen}
        sys_prompt = stubs.system_prompt(chosen, lang, self.persona(agent))
        msgs = [{"role": "system", "content": sys_prompt}, {"role": "user", "content": f"Task: {task}"}]
        alias = AGENT_ALIAS.get(agent, "arundhati")
        attempts = 0
        max_attempts = 1 + int(self.cfg.get("repair", 1))
        out = {"task": task, "agent": agent, "lang": lang, "model": alias, "offered": sorted(offered)}
        bridge = None
        while attempts < max_attempts:
            attempts += 1
            text = await self.chat(msgs, alias=alias, max_tokens=int(self.cfg.get("max_tokens", 700)), temperature=0.1, priority=priority)
            try:
                got_lang, code = validator.extract_code(text)
                if got_lang != lang:
                    raise validator.ValidationError(f"write {lang} not {got_lang}")
                validator.check(lang, code, offered)
            except validator.ValidationError as e:
                out.update(ok=False, error=f"validation: {e}", code=text)
                msgs += [{"role": "assistant", "content": text}, {"role": "user", "content": f"Your code was rejected: {e}. Fix it and output only the code block."}]
                continue
            bridge = Bridge(self.specs, self.registry, self.policy, agent, offered, int(self.cfg.get("max_calls", 50)), mocks)
            res = await runtime.run(lang, code, bridge, float(self.cfg.get("timeout_s", 20)), int(self.cfg.get("mem_mb", 128)))
            out.update(code=code, ok=res["ok"], result=res.get("result"), error=res.get("error"), logs=res.get("logs"))
            if res["ok"]:
                break
            msgs += [{"role": "assistant", "content": f"```{lang}\n{code}\n```"}, {"role": "user", "content": f"Runtime error: {res.get('error')}. Fix the code and output only the code block."}]
        out["attempts"] = attempts
        out["calls"] = [{k: v for k, v in c.items() if k != "t0"} for c in (bridge.calls if bridge else [])]
        out["ms"] = int((time.time() - t0) * 1000)
        if mocks is None:
            try:
                audit.record(out)
            except Exception:
                pass
        return out
