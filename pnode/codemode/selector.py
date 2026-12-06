import re

STOP = {"the", "a", "an", "and", "or", "to", "of", "for", "in", "on", "me", "my", "is", "it", "if", "with", "from", "at", "by", "be", "this", "that", "please", "all", "any", "send", "get", "check", "tell", "what", "do"}


def words(text: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower().replace("_", " ")) if w not in STOP and len(w) > 1}


def score(spec, task_words: set) -> float:
    name_w = words(spec.name.replace(".", " "))
    desc_w = words(spec.desc)
    tag_w = words(" ".join(str(t) for t in spec.tags))
    s = 3 * len(task_words & name_w) + 2 * len(task_words & tag_w) + len(task_words & desc_w)
    return s


def select(specs: dict, task: str, agent: str, k: int = 20, available: set | None = None) -> list:
    tw = words(task)
    pool = [s for s in specs.values() if agent in s.agents and s.approval != "blocked" and (available is None or s.name in available)]
    core = [s for s in pool if s.core]
    ranked = sorted((s for s in pool if not s.core), key=lambda s: (-score(s, tw), s.name))
    picked = [s for s in ranked if score(s, tw) > 0][: max(0, k - len(core))]
    names = {s.name for s in picked}
    for s in picked:
        if s.ns in {"market", "ta"}:
            for extra in pool:
                if extra.ns == s.ns and extra.name not in names and len(picked) < k - len(core) and score(extra, tw) > 0:
                    picked.append(extra)
                    names.add(extra.name)
    return core + picked
