# Lesson 2: Studio and evaluations

The Lesson 1 agent with Homework 1 done. In this lesson we look inside it with LangGraph Studio and LangSmith, and measure it with evaluations.

| File | What's in it |
|---|---|
| `agent.py` | The agent and the terminal chat (`uv run python agent.py`) |
| `database.py` | The menu, toppings, café info and daily specials |
| `studio.py` | The same agent for Studio (Studio keeps the conversation memory itself) |
| `langgraph.json` | Tells Studio where the agent and your keys are |
| `eval.py` | The evaluation: a dataset, code evaluators and an LLM judge |
| `HOMEWORK.md` | Your homework |

Run everything from this folder:

```
cd lesson-2
```

## Run Studio

```
uv run langgraph dev
```

Studio opens in your browser. If it doesn't, open the `Studio UI:` link from the terminal in **Google Chrome**. Pick **cozy_cocoa_agent** and chat. Stop with **Ctrl+C**.

- `Path 'langgraph.json' does not exist`: you're not in `lesson-2`.
- Studio can't connect: use Chrome, or run `uv run langgraph dev --tunnel`.

## Add your OpenAI key to LangSmith

Judges you create on the LangSmith website run on LangSmith's servers, so they need your OpenAI key there too. In [smith.langchain.com](https://smith.langchain.com), go to **Settings → Secrets** (under Configuration) and add `OPENAI_API_KEY` with the key from your `.env`.

## Run the evaluation

```
uv run python eval.py
```

It creates the dataset `cozy-cocoa-cafe-lesson-2` in LangSmith (first time only), runs the agent on every example and scores it. Open the link it prints. To compare two runs, open the dataset, select both experiments and click **Compare**.

## Learn more

- [LangGraph Studio](https://docs.langchain.com/langsmith/studio)
- [Evaluation concepts](https://docs.langchain.com/langsmith/evaluation-concepts)
- [LLM-as-a-judge](https://docs.langchain.com/langsmith/llm-as-judge)
- [Online evaluations](https://docs.langchain.com/langsmith/online-evaluations)
