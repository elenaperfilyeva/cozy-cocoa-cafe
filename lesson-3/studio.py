"""The café agent for LangGraph Studio. Run from this folder: uv run langgraph dev

Same model, tools, skills, prompt and middleware as agent.py, but without a checkpointer:
the LangGraph server remembers each conversation (thread) itself.
"""

from langchain.agents import create_agent

from agent import MIDDLEWARE, SKILLS_PROMPT, SYSTEM_PROMPT, TOOLS, load_skill, model

agent = create_agent(
    model,
    TOOLS + [load_skill],
    system_prompt=SYSTEM_PROMPT + SKILLS_PROMPT,
    middleware=MIDDLEWARE,
    name="cozy_cocoa_agent",
)
