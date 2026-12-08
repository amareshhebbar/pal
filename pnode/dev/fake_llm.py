import os
import time

from fastapi import FastAPI, Request

app = FastAPI(title="fake llm")

PY = {
    "battery": "def run(tools):\n    b = tools.phone.battery()\n    return {'percent': b.get('percentage'), 'temp': b.get('temperature')}",
    "time": "def run(tools):\n    return tools.time.now(tz='IST')",
    "remember": "def run(tools):\n    return tools.memory.add(text='e2e test fact', source='e2e')",
    "default": "def run(tools):\n    return tools.time.market_hours(exchange='MCX')",
}
JS = {
    "battery": "const b = tools.phone.battery();\nreturn {percent: b.percentage, temp: b.temperature};",
    "time": "return tools.time.now({tz: 'IST'});",
    "remember": "return tools.memory.add({text: 'e2e test fact', source: 'e2e'});",
    "default": "return tools.time.market_hours({exchange: 'MCX'});",
}


@app.post("/v1/chat/completions")
async def chat(request: Request):
    b = await request.json()
    msgs = b.get("messages", [])
    sys_text = msgs[0]["content"] if msgs else ""
    user = msgs[-1]["content"].lower() if msgs else ""
    if "JSON only" in user or "json only" in user:
        content = '{"action": "HOLD", "confidence": 0.2, "reason": "fake model"}'
    elif "Code Mode" in sys_text:
        table = JS if "Write JavaScript" in sys_text else PY
        key = next((k for k in table if k in user), "default")
        fence = "js" if table is JS else "python"
        content = f"```{fence}\n{table[key]}\n```"
    else:
        content = "fake reply"
    return {"id": "fake", "object": "chat.completion", "created": int(time.time()), "model": b.get("model"),
            "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}]}


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("FAKE_LLM_PORT", 8080)))
