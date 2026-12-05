# Lesson 1: First AI agent

This folder has the Cozy Cocoa Café agent we build in Lesson 1: a barista that knows the menu, searches the web for cocoa questions and takes (fake) orders.

| File | What's in it |
|---|---|
| `agent.py` | The whole story: demo steps, personality, rules, tools, the agent and the terminal chat |
| `database.py` | The menu, toppings, café info and daily specials |
| `HOMEWORK.md` | Your homework |
| `check_hw1.py` | Checks your homework |

All commands below run from inside this folder. In the VS Code terminal, run this first:

```
cd lesson-1
```

## Chat with the agent

Make sure all four steps in `agent.py` are commented out, then run:

```
uv run python agent.py
```

Chat commands:

- `/new` starts a new conversation (the agent forgets the old one)
- `/quit` exits

After each answer you'll see the tools the agent used, for example `-> get_menu()`.

## Key concepts

Picture **a person locked in a room with a huge pile of books**. They've read every book and know everything in them, but nothing that isn't.

| Concept | In one line | In the room |
|---|---|---|
| **Model** | Reads text and predicts the next token, over and over. It knows only what it saw in training. It runs in the cloud or on your own machine / server. | The person who has read all the books |
| **Tokens** | Pieces of words. For model deployed on cloud you pay per token, and the context (everything the model sees at once) is measured in tokens. Too much context and the model loses focus and hallucinates more. | How much the person can hold in mind at once |
| **Instructions** (system prompt) | Role, tone, format and rules, sent with every call. Include "say you don't know when you don't know". | A note telling them how to answer |
| **Tools** | Functions the model can ask your code to run. It picks a tool by its **name and description**, so write them well. | A clock, a thermometer outside the window, a mailbox |
| **MCP** | A standard way to plug in tools someone else wrote ("USB-C for tools"). Runs over stdio (local process) or HTTP. | Devices that plug into the same socket |
| **Skills** | Named packages of extra instructions. The agent sees only the name and a one-line description, and loads the full text when a task needs it. This saves tokens, because instructions are paid for on every call. | A handbook they look things up in, instead of memorizing it |
| **Agent framework** | Runs the loop for you: model → tool call → result → model, plus memory. We use LangChain. | |

## Learn more

- LangChain: [overview](https://docs.langchain.com/oss/python/langchain/overview), [agents](https://docs.langchain.com/oss/python/langchain/agents), [models](https://docs.langchain.com/oss/python/langchain/models), [tools](https://docs.langchain.com/oss/python/langchain/tools), [MCP](https://docs.langchain.com/oss/python/langchain/mcp)
- See tokens: [OpenAI tokenizer](https://platform.openai.com/tokenizer)
- MCP: [modelcontextprotocol.io](https://modelcontextprotocol.io/)
- Skills: [agentskills.io](https://agentskills.io/), the open Agent Skills standard (the `SKILL.md` format)
- Other agent frameworks: [Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/) (successor to Semantic Kernel), [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/), [Pydantic AI](https://ai.pydantic.dev/), [CrewAI](https://docs.crewai.com/), [Google ADK](https://google.github.io/adk-docs/), [AWS Strands](https://strandsagents.com/)
