import sys
import textwrap

import pytest

from pnode.mcp_adapter.adapter import McpPool

SERVER = textwrap.dedent('''
    try:
        from mcp.server.mcpserver import MCPServer as S
    except Exception:
        from mcp.server.fastmcp import FastMCP as S
    app = S("demo")

    @app.tool()
    def add(a: int, b: int) -> int:
        """Add two numbers"""
        return a + b

    @app.tool()
    def danger(x: str) -> str:
        """Should be excluded"""
        return x

    app.run()
''')


async def test_mcp_pool_roundtrip(tmp_path):
    srv = tmp_path / "srv.py"
    srv.write_text(SERVER)
    pool = McpPool({"demo": {"transport": "stdio", "command": sys.executable, "args": [str(srv)], "read_only": True, "exclude": ["danger"]}})
    await pool.start()
    try:
        if not pool.sessions:
            pytest.skip("mcp server could not start here")
        specs = pool.specs()
        assert "demo.add" in specs and "demo.danger" not in specs
        assert specs["demo.add"]["side"] == "R"
        res = await pool.functions()["demo.add"](a=2, b=3)
        assert res == 5 or res == {"result": 5} or str(res) == "5"
        out = pool.write_generated(tmp_path / "gen.yaml")
        assert "demo.add" in out.read_text()
    finally:
        await pool.stop()
