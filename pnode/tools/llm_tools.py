from .. import llm
from .registry import ToolError, tool


@tool("llm.summarize")
async def summarize(text: str, max_words: int = 80):
    return {"summary": await llm.chat([{"role": "user", "content": f"Summarize in at most {max_words} words:\n\n{text[:12000]}"}], max_tokens=max_words * 2, priority=3)}


@tool("llm.classify")
async def classify(text: str, labels: list):
    if not labels:
        raise ToolError("labels empty")
    out = await llm.chat([{"role": "user", "content": f"Pick exactly one label from {labels} for this text. Reply with the label only.\n\n{text[:6000]}"}], max_tokens=16, priority=3)
    pick = next((l for l in labels if l.lower() in out.lower()), labels[0])
    return {"label": pick}


@tool("llm.ask")
async def ask(question: str, max_tokens: int = 300):
    return {"answer": await llm.chat([{"role": "user", "content": question}], max_tokens=min(int(max_tokens), 800), priority=3)}
