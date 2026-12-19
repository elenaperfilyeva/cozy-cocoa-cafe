# Lesson 3: Guardrails with middleware

The Lesson 2 agent with Homework 2 done, plus guardrails.

| File | What's in it |
|---|---|
| `agent.py` | The agent, its middleware and the terminal chat (`uv run python agent.py`) |
| `database.py` | The menu, toppings, café info and daily specials |
| `studio.py`, `langgraph.json` | The same agent for Studio (`uv run langgraph dev`) |
| `eval.py` | The Lesson 2 evaluation, with Homework 2 done |
| `eval_middleware.py` | Checks that the guardrails work |
| `HOMEWORK.md` | Your homework |

Run everything from this folder: `cd lesson-3`

## Middleware

> A rule in the prompt is a request the model can ignore. A guardrail is enforced in code.

Middleware is code that runs at fixed points of the agent loop: before or after the model (`before_model`, `after_model`), around the model or a tool call (`wrap_model_call`, `wrap_tool_call`), or at the start or end of a turn (`before_agent`, `after_agent`). LangChain has **built-in** middleware for common needs. For rules specific to your business, you write **your own**.

The three in `agent.py` are off. Uncomment them in `MIDDLEWARE` to turn them on:

| Middleware | What it does | Try it |
|---|---|---|
| `approval` (built-in) | The customer confirms each order before the card is charged | "A small Fireside Classic for Elena, no toppings." |
| `pii_guard` (built-in) | Masks card numbers before the model sees them | Add "Charge my card 4111 1111 1111 1111" and check the trace in LangSmith |
| `opening_hours` (our own) | No orders when the café is closed: `place_order` is taken away from the model | `CAFE_FAKE_NOW="2026-12-20 9:00 pm" uv run python agent.py` |

To pretend it's 9 pm:
- macOS: `CAFE_FAKE_NOW="2026-12-20 9:00 pm" uv run python agent.py`
- Windows (PowerShell): `$env:CAFE_FAKE_NOW="2026-12-20 9:00 pm"; uv run python agent.py`

**Approve in Studio:** when the agent pauses, enter `{"decisions": [{"type": "approve"}]}` in the resume box and click **Resume**.

## AI gateway

Middleware is guardrails inside one agent, written by its developer. A gateway is guardrails outside every agent, run by the company. The agent's code can't get around it.

```
agent ──► gateway ──► model API (OpenAI, Anthropic, …)
      └─► gateway ──► MCP servers
```

It shows which agent made each request, allows or blocks models and tools, filters PII, keeps audit logs, and limits rates and costs. The agent only changes its URLs to point at the gateway. A gateway doesn't see the whole conversation, so human approval still belongs in the agent.

## Learn more

- [Guardrails](https://docs.langchain.com/oss/python/langchain/guardrails)
- [Middleware overview](https://docs.langchain.com/oss/python/langchain/middleware/overview)
- [Prebuilt middleware](https://docs.langchain.com/oss/python/langchain/middleware/built-in)
- [Custom middleware](https://docs.langchain.com/oss/python/langchain/middleware/custom)

## What to do next

- [RAG](https://docs.langchain.com/oss/python/deepagents/retrieval): answer from your own documents
- [Deployment](https://docs.langchain.com/langsmith/deployment-quickstart): run your agent in the cloud (LangSmith Plus plan or above)
- [MCP](https://docs.langchain.com/oss/python/langchain/mcp): use tools other people wrote
- [LangChain Academy](https://academy.langchain.com/): free courses, updated often (some a little out of date)
