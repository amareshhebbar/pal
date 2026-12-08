import pytest

from pnode.codemode.validator import ValidationError, check, extract_code

OFF = {"phone.battery", "notify.discord", "market.quote"}


def test_extract():
    assert extract_code("x\n```python\ndef run(tools):\n    return 1\n```") == ("python", "def run(tools):\n    return 1")
    assert extract_code("```js\nreturn 1\n```")[0] == "js"


@pytest.mark.parametrize("code", [
    "import os\ndef run(tools):\n    return 1",
    "def run(tools):\n    return ().__class__.__mro__",
    "def run(tools):\n    return open('/etc/passwd').read()",
    "def run(tools):\n    return eval('1')",
    "def run(tools):\n    return getattr(tools, 'x')",
    "def run(tools):\n    return tools.os.system(x='ls')",
    "def run(tools):\n    return tools.call('trade.place_order', {})",
    "def other(tools):\n    return 1",
    "async def run(tools):\n    return 1",
])
def test_python_blocked(code):
    with pytest.raises(ValidationError):
        check("python", code, OFF)


def test_python_ok():
    code = "def run(tools):\n    b = tools.phone.battery()\n    r = tools.all([['market.quote', {'symbol': 'X'}]])\n    return b"
    used = check("python", code, OFF)
    assert "phone.battery" in used and "market.quote" in used


@pytest.mark.parametrize("code", [
    "const f = require('fs'); return 1",
    "return this.constructor.constructor('return 1')()",
    "return globalThis",
    "return __host('x','{}')",
    "while(true){}",
    "return tools.trade.place_order({})",
])
def test_js_blocked(code):
    with pytest.raises(ValidationError):
        check("js", code, OFF)


def test_js_ok():
    assert check("js", "const b = tools.phone.battery(); return b;", OFF) == ["phone.battery"]
