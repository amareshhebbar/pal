def _args(spec, lang):
    if not spec.args:
        return "" if lang == "python" else "{}"
    if lang == "python":
        return ", ".join(f"{k}: {v}" for k, v in spec.args.items())
    return "{" + ", ".join(f"{k}: {v}" for k, v in spec.args.items()) + "}"


def render(specs: list, lang: str) -> str:
    lines = []
    for s in specs:
        call = f"tools.{s.name}({_args(s, lang)})"
        lines.append(f"{call} -> {s.returns}  | {s.desc}")
    return "\n".join(lines)


RULES_PY = """Write Python. Define exactly one function:
def run(tools):
    ...
    return result
Rules:
1. Call tools only as tools.namespace.method(keyword=value). Use keyword arguments only.
2. To run calls in parallel use tools.all([["namespace.method", {"arg": value}], ...]) which returns a list of results in order.
3. No imports, no open, no eval, no names that start with an underscore.
4. Return a small dict or list with only the final answer. Do not return raw tool dumps.
5. If a tool fails it raises an exception. Catch it with try and except Exception as e when the task can continue.
Output only one ```python code block."""

RULES_JS = """Write JavaScript. Write the body of a function that ends with return.
Rules:
1. Call tools only as tools.namespace.method({arg: value}). Calls are synchronous, no await.
2. To run calls in parallel use tools.all([["namespace.method", {arg: value}], ...]) which returns an array of results in order.
3. No require, import, eval, Function, globalThis, or names that start with an underscore.
4. Return a small object or array with only the final answer.
5. If a tool fails it throws. Use try and catch when the task can continue.
Output only one ```js code block."""


def system_prompt(specs: list, lang: str, persona: str = "") -> str:
    head = persona.strip() + "\n\n" if persona else ""
    rules = RULES_PY if lang == "python" else RULES_JS
    return f"{head}You are an agent in Code Mode. You solve the task by writing one small program that calls tools.\n\nAvailable tools:\n{render(specs, lang)}\n\n{rules}"
