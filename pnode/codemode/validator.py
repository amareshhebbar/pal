import ast
import re

BANNED_NAMES = {
    "exec", "eval", "compile", "open", "__import__", "globals", "locals", "vars", "getattr", "setattr",
    "delattr", "input", "breakpoint", "help", "memoryview", "type", "object", "super", "classmethod",
    "staticmethod", "property", "dir", "id", "exit", "quit",
}

JS_BANNED = [r"\brequire\s*\(", r"\bimport\b", r"\beval\s*\(", r"\bFunction\b", r"\bconstructor\b", r"\bglobalThis\b",
             r"__\w+", r"\bprototype\b", r"\bwhile\s*\(\s*true\s*\)", r"\bfor\s*\(\s*;\s*;\s*\)"]


class ValidationError(ValueError):
    pass


def extract_code(text: str) -> tuple[str, str]:
    m = re.search(r"```(python|py|js|javascript)\s*\n(.*?)```", text, re.S)
    if m:
        lang = "python" if m.group(1) in ("python", "py") else "js"
        return lang, m.group(2).strip()
    m = re.search(r"```\s*\n(.*?)```", text, re.S)
    if m:
        body = m.group(1).strip()
        return ("python" if "def run" in body else "js"), body
    raise ValidationError("no code block found")


def _chain(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return list(reversed(parts))
    return None


def check_python(code: str, offered: set) -> list:
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        raise ValidationError(f"syntax error line {e.lineno}: {e.msg}")
    has_run = any(isinstance(n, ast.FunctionDef) and n.name == "run" for n in tree.body)
    if not has_run:
        raise ValidationError("define def run(tools):")
    used = []
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            raise ValidationError("imports are not allowed")
        if isinstance(n, (ast.Global, ast.Nonlocal)):
            raise ValidationError("global and nonlocal are not allowed")
        if isinstance(n, (ast.AsyncFunctionDef, ast.Await)):
            raise ValidationError("async code is not allowed, calls are synchronous")
        if isinstance(n, ast.Attribute) and n.attr.startswith("_"):
            raise ValidationError(f"attribute {n.attr} is not allowed")
        if isinstance(n, ast.Name) and (n.id.startswith("_") or n.id in BANNED_NAMES):
            raise ValidationError(f"name {n.id} is not allowed")
        if isinstance(n, ast.Call):
            ch = _chain(n.func)
            if ch and ch[0] == "tools":
                if len(ch) == 3:
                    used.append(f"{ch[1]}.{ch[2]}")
                elif len(ch) == 2 and ch[1] in ("all", "call"):
                    if ch[1] == "call" and n.args and isinstance(n.args[0], ast.Constant):
                        used.append(str(n.args[0].value))
                elif len(ch) == 2:
                    raise ValidationError(f"unknown call tools.{ch[1]}")
        if isinstance(n, ast.List) and n.elts and isinstance(n.elts[0], ast.Constant) and isinstance(n.elts[0].value, str) and n.elts[0].value.count(".") == 1 and len(n.elts) == 2:
            used.append(n.elts[0].value)
    bad = sorted({u for u in used if u not in offered})
    if bad:
        raise ValidationError(f"tools not offered: {', '.join(bad)}")
    return used


def check_js(code: str, offered: set) -> list:
    for pat in JS_BANNED:
        if re.search(pat, code):
            raise ValidationError(f"pattern not allowed: {pat}")
    used = re.findall(r"tools\.([a-z_][a-z0-9_]*)\.([a-z_][a-z0-9_]*)\s*\(", code)
    names = [f"{a}.{b}" for a, b in used]
    names += re.findall(r"\[\s*[\"']([a-z_]+\.[a-z0-9_]+)[\"']\s*,", code)
    names += re.findall(r"tools\.call\(\s*[\"']([a-z_]+\.[a-z0-9_]+)[\"']", code)
    bad = sorted({u for u in names if u not in offered})
    if bad:
        raise ValidationError(f"tools not offered: {', '.join(bad)}")
    return names


def check(lang: str, code: str, offered: set) -> list:
    return check_python(code, offered) if lang == "python" else check_js(code, offered)
