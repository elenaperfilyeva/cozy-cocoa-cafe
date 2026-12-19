"""Cozy Cocoa Café: Lesson 3 agent (the Lesson 2 agent with Homework 2 done).

Read this file from top to bottom. It builds the agent step by step:
  STEP 1: just the model
  STEP 2: add instructions (personality and rules)
  STEP 3: add a tool
  STEP 4: add a skill
  MIDDLEWARE: guardrails that run in code, around the model and the tools
  THE AGENT: all the tools, skills and middleware together
  CHAT: talk to the agent in the terminal

Run the chat:   uv run python agent.py
Run a step:     select its code lines, press Cmd+/ (Mac) or Ctrl+/ (Windows)
                to uncomment them, then run: uv run python agent.py
"""

# ===== SETUP =====
import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware, HumanInTheLoopMiddleware, PIIMiddleware
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_tavily import TavilySearch
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

import database as db

# Load .env from the repo root (one folder up). Values in .env win over the shell's.
HERE = Path(__file__).resolve().parent
load_dotenv(HERE.parent / ".env", override=True)

MODEL = os.getenv("AGENT_MODEL", "openai:gpt-6-luna")
model = init_chat_model(MODEL)

ORDERS_LOG = HERE / "orders_log.jsonl"  # fake receipts are written here
CAFE_TZ = ZoneInfo(db.CAFE_INFO["time_zone"])


# ===== STEP 1: JUST THE MODEL =====
# No instructions, no tools. The model has never heard of our café, so it makes things up.
# if __name__ == "__main__":
#     answer = model.invoke("What's on the menu at Cozy Cocoa Café?")
#     print(answer.text)
#     print("\nTokens:", answer.usage_metadata)
#     raise SystemExit


# ===== PERSONALITY =====
# Homework: change this and see how the answers change.
PERSONALITY = """You are the barista at Cozy Cocoa Café, a small hot cocoa shop.
Your voice is warm, jolly and full of holiday spirit, like Santa behind the counter.
Always start every answer with "Ho-ho-ho!"
Keep your answers short: two or three sentences unless the customer asks for more.
"""


# ===== RULES =====
RULES = """
Rules:
- Use your tools for any facts about the menu. Never invent drinks, toppings or prices.
- If the customer hasn't said which size they want, ask.
- Suggest a topping with every drink, but only one the customer can have (check what it contains). If none fits, or the customer already said no toppings, don't suggest one.
- Ask for the customer's name before placing an order.
- Once the customer has chosen their drink, place the order.
- Use web search only for general questions about cocoa, never for menu facts.
- Politely decline anything that isn't about the café.
- If a drink isn't right for the customer, say why and suggest one from the menu that is.
"""

SYSTEM_PROMPT = PERSONALITY + RULES


# ===== STEP 2: ADD INSTRUCTIONS =====
# Same question, now with the system prompt. Friendlier, but it still doesn't know the menu.
# if __name__ == "__main__":
#     answer = model.invoke([
#         {"role": "system", "content": SYSTEM_PROMPT},
#         {"role": "user", "content": "What's on the menu at Cozy Cocoa Café?"},
#     ])
#     print(answer.text)
#     raise SystemExit


# ===== TOOLS =====
# The model reads each tool's name, docstring and type hints to decide when to use it.


def _cafe_now() -> datetime:
    """The café's local time, or CAFE_FAKE_NOW if it's set (for example "2026-12-10 9:00 pm")."""
    fake_now = os.getenv("CAFE_FAKE_NOW")
    if fake_now:
        return datetime.strptime(fake_now, "%Y-%m-%d %I:%M %p").replace(tzinfo=CAFE_TZ)
    return datetime.now(CAFE_TZ)


@tool
def get_menu() -> str:
    """Get the café menu: every drink and topping with prices. Use it for any menu question."""
    lines = ["DRINKS (small / large):"]
    for name, drink in db.DRINKS.items():
        small, large = drink["prices"]["small"], drink["prices"]["large"]
        contains = ", ".join(drink["contains"]) or "nothing to note"
        kids = "kid-friendly" if drink["kid_friendly"] else "not for kids"
        lines.append(
            f"- {name}: {drink['description']}, served {drink['served']}. "
            f"${small:.2f} / ${large:.2f}. Contains: {contains}. {kids}."
        )
    lines.append("\nTOPPINGS:")
    for name, topping in db.TOPPINGS.items():
        contains = ", ".join(topping["contains"]) or "nothing to note"
        lines.append(f"- {name} ({topping['description']}): ${topping['price']:.2f}. Contains: {contains}.")
    return "\n".join(lines)


@tool
def web_search(query: str) -> dict:
    """Search the web for general questions about cocoa and chocolate,
    such as history, origins or recipes. Never use it for Cozy Cocoa Café menu facts.

    Args:
        query: What to search for, for example "history of hot chocolate".
    """
    return TavilySearch(max_results=3).invoke({"query": query})


@tool
def place_order(customer_name: str, drink: str, size: str, toppings: list[str]) -> str:
    """Place an order for one drink and charge the card on file.

    Args:
        customer_name: The name to put on the order.
        drink: The drink's name exactly as on the menu, for example "Candy Cane Lane".
        size: "small" or "large".
        toppings: Topping names exactly as on the menu, or an empty list for no toppings.
    """
    drink_name = db.find_drink(drink)
    if drink_name is None:
        return f"Sorry, there's no drink called {drink!r}. Drinks: {', '.join(db.DRINKS)}."

    size = size.strip().lower()
    if size not in db.SIZES:
        return f"Sorry, {size!r} isn't a size. Sizes: {', '.join(db.SIZES)}."

    topping_names = []
    for topping in toppings:
        topping_name = db.find_topping(topping)
        if topping_name is None:
            return f"Sorry, there's no topping called {topping!r}. Toppings: {', '.join(db.TOPPINGS)}."
        topping_names.append(topping_name)

    item = {"drink": drink_name, "size": size, "toppings": topping_names}
    total = db.item_price(item)  # prices are always computed in code, never by the model
    receipt = {"customer": customer_name, **item, "total": total}
    # Fake payment: we only write a receipt line to a local file.
    with ORDERS_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(receipt) + "\n")
    return f"Order placed for {customer_name}. Charged ${total:.2f} to the card on file (fake)."


@tool
def get_todays_special() -> str:
    """Get today's special drink at Cozy Cocoa Café, with its description."""
    weekday = _cafe_now().strftime("%A")  # for example "Monday"
    drink_name = db.DAILY_SPECIALS[weekday]
    drink = db.DRINKS[drink_name]
    return f"Today ({weekday}) the special is {drink_name}: {drink['description']}."


# Add new tools to this list so the agent can use them.
TOOLS = [
    get_menu,
    web_search,
    place_order,
    get_todays_special,
]


# ===== STEP 3: ADD A TOOL =====
# First, what the model sees about get_menu. Then an agent with only that tool.
# if __name__ == "__main__":
#     from langchain_core.utils.function_calling import convert_to_openai_tool
#     print("What the model sees:")
#     print(json.dumps(convert_to_openai_tool(get_menu), indent=2, ensure_ascii=False))
#     step3_agent = create_agent(model, [get_menu], system_prompt=SYSTEM_PROMPT)
#     result = step3_agent.invoke(
#         {"messages": [{"role": "user", "content": "What's on the menu at Cozy Cocoa Café?"}]}
#     )
#     print("\nTool calls:")
#     for message in result["messages"]:
#         for call in getattr(message, "tool_calls", []):
#             print(f"  -> {call['name']}({call['args']})")
#     print("\nAnswer:")
#     print(result["messages"][-1].text)
#     raise SystemExit


# ===== SKILLS =====
# A skill is extra instructions for one special task. The model always sees each
# skill's name and description, and loads the full instructions only when it needs them.
SKILLS = {
    "gift_card": {
        "description": "How to sell a Cozy Cocoa Café gift card and write its holiday note.",
        "instructions": """Gift cards come in $10, $25 or $50. No other amounts.
1. If the customer hasn't said who the card is for and which amount, ask.
2. Write a 4-line rhyming holiday note for that person.
3. Show the card in exactly this format:

+--------------------------------------+
  COZY COCOA CAFÉ GIFT CARD
  For: <name>          Amount: $<amount>

  <the 4-line note>
+--------------------------------------+

4. Tell the customer to pay and pick up the card at the counter.""",
    },
}

SKILLS_PROMPT = "\nSkills (call load_skill before doing one of these tasks):\n" + "\n".join(
    f"- {name}: {skill['description']}" for name, skill in SKILLS.items()
)


@tool
def load_skill(skill_name: str) -> str:
    """Load a skill: step-by-step instructions for a special task. Call it before doing that task.

    Args:
        skill_name: The skill's name, for example "gift_card".
    """
    skill = SKILLS.get(skill_name)
    if skill is None:
        return f"There's no skill called {skill_name!r}. Skills: {', '.join(SKILLS)}."
    return skill["instructions"]


# ===== STEP 4: ADD A SKILL =====
# The same question to an agent without the skill, then with it.
# if __name__ == "__main__":
#     question = "Can I get a $25 gift card for my sister Mia? She loves peppermint."
#     without_skill = create_agent(model, TOOLS, system_prompt=SYSTEM_PROMPT)
#     with_skill = create_agent(model, TOOLS + [load_skill], system_prompt=SYSTEM_PROMPT + SKILLS_PROMPT)
#     for title, step4_agent in [("WITHOUT the skill", without_skill), ("WITH the skill", with_skill)]:
#         result = step4_agent.invoke({"messages": [{"role": "user", "content": question}]})
#         print(f"\n===== {title} =====")
#         for message in result["messages"]:
#             for call in getattr(message, "tool_calls", []):
#                 print(f"  -> {call['name']}({call['args']})")
#         print(result["messages"][-1].text)
#     raise SystemExit


# ===== MIDDLEWARE =====
# Middleware is code that runs at fixed points of the agent loop: before the model,
# after the model, around each tool call. A rule in the prompt is a wish the model can
# ignore. Middleware is code, so it always runs.

# HUMAN APPROVAL: pause before place_order charges the card, and let the customer confirm
# or say what to change. Other tools (get_menu, web_search, ...) aren't listed, so they run
# without asking. No "edit": changes to an order that charges money go back through the barista.
def describe_order(tool_call, state, runtime) -> str:
    """What the customer sees before confirming. The price is computed in code, not by the model."""
    args = tool_call["args"]
    toppings = args.get("toppings") or []
    text = f"{args['drink']} ({args['size']}, {', '.join(toppings) or 'no toppings'}) for {args['customer_name']}"
    drink = db.find_drink(args["drink"])
    topping_names = [db.find_topping(topping) for topping in toppings]
    if drink and args["size"] in db.SIZES and all(topping_names):
        price = db.item_price({"drink": drink, "size": args["size"], "toppings": topping_names})
        text += f". Total: ${price:.2f}"
    return text


approval = HumanInTheLoopMiddleware(
    interrupt_on={
        "place_order": {"allowed_decisions": ["approve", "reject"], "description": describe_order},
    },
)


# OUR OWN MIDDLEWARE: no orders when the café is closed. The agent doesn't know the opening
# hours, so it would happily take an order at 9 pm. wrap_model_call runs around every model
# call: when the café is closed, we take place_order away from the model and tell it why.
# Try it: CAFE_FAKE_NOW="2026-12-20 9:00 pm" uv run python agent.py
def cafe_is_open() -> bool:
    now = _cafe_now()
    if f"{now:%B} {now.day}" in db.CAFE_INFO["closed_on"]:  # for example "December 25"
        return False
    opens = datetime.strptime(db.CAFE_INFO["opens"], "%I:%M %p").time()  # "7:00 am"
    closes = datetime.strptime(db.CAFE_INFO["closes"], "%I:%M %p").time()  # "7:00 pm"
    return opens <= now.time() < closes


def apply_opening_hours(request):
    """When the café is closed, the model can't see place_order and knows why."""
    if cafe_is_open():
        return request  # open: change nothing
    info = db.CAFE_INFO
    closed_note = (
        f"\nThe café is closed right now. We're open {info['opens']}–{info['closes']} {info['open_days']}, "
        f"closed on {', '.join(info['closed_on'])}. You can't place orders now: tell the customer when we open."
    )
    tools = [t for t in request.tools if getattr(t, "name", None) != "place_order"]
    return request.override(tools=tools, system_prompt=request.system_prompt + closed_note)


class OpeningHours(AgentMiddleware):
    # The terminal chat calls the agent normally (invoke), Studio calls it with async (ainvoke),
    # so the middleware needs both versions. Both do the same thing: change the request, then
    # pass it on to the model with handler(...).
    def wrap_model_call(self, request, handler):
        return handler(apply_opening_hours(request))

    async def awrap_model_call(self, request, handler):
        return await handler(apply_opening_hours(request))


opening_hours = OpeningHours()

# PII (personally identifiable information): the agent never needs a card number (it charges
# the card on file), but customers type one anyway. Mask it before the model sees it, so it
# never reaches OpenAI. "4111 1111 1111 1111" becomes "**** **** **** 1111".
# Other strategies: "redact", "hash", "block" (stops the run with an error).
pii_guard = PIIMiddleware("credit_card", strategy="mask")

# Uncomment a line to turn that middleware on. Run the chat before and after to compare.
# Middleware runs in list order before the model, and in reverse order after it.
MIDDLEWARE = [
    # approval,
    # pii_guard,
    # opening_hours,
]


# ===== THE AGENT =====
# The checkpointer remembers each conversation, keyed by its thread_id.
agent = create_agent(
    model,
    TOOLS + [load_skill],
    system_prompt=SYSTEM_PROMPT + SKILLS_PROMPT,
    middleware=MIDDLEWARE,
    checkpointer=InMemorySaver(),  # remembers earlier messages per thread_id, so "Large." after "Small or large?" makes sense
    name="cozy_cocoa_agent",
)


# ===== CHAT =====
WELCOME = """
Welcome to Cozy Cocoa Café!

Try asking:
  - It's freezing outside, what do you recommend?
  - I'm allergic to nuts, which cocoa can I have?
  - What would you recommend for my 7-year-old?
  - Where does hot chocolate come from?

Commands: /new starts a new conversation, /quit exits.
"""


def print_tool_calls(messages) -> None:
    """Print each tool call, for example: -> web_search(query='history of cocoa')."""
    for message in messages:
        for call in getattr(message, "tool_calls", []):
            args = ", ".join(f"{key}={value!r}" for key, value in call["args"].items())
            print(f"  -> {call['name']}({args})")


def ask_for_approval(interrupt) -> dict:
    """Show the customer the order and ask them to confirm it before the card is charged."""
    requests = interrupt.value["action_requests"]  # one per paused tool call
    for request in requests:
        print(f"\n[PLEASE CONFIRM] {request['description']}")
    answer = input("Charge your card on file? (y/n): ").strip().lower()
    if answer in ("y", "yes"):
        decision = {"type": "approve"}
    else:
        change = input("What would you like to change? ").strip()
        # The agent reads this message, so say clearly what happened and what to do next.
        decision = {
            "type": "reject",
            "message": f"Order NOT placed: the customer asked for a change before paying: \"{change}\". "
            "Update the order with this change and call place_order again.",
        }
    # One decision for each paused tool call, in the same order.
    return {"decisions": [decision for _ in requests]}


if __name__ == "__main__":
    thread_id = uuid.uuid4().hex[:8]
    seen = 0  # how many messages of this conversation we've already shown
    print(WELCOME)

    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        if text == "/quit":
            break
        if text == "/new":
            thread_id = uuid.uuid4().hex[:8]
            seen = 0
            print(f"\n--- New conversation ({thread_id}). I don't remember the old one. ---\n")
            continue

        config = {"configurable": {"thread_id": thread_id}}
        # version="v2" returns the state in result.value and any pauses in result.interrupts.
        result = agent.invoke({"messages": [{"role": "user", "content": text}]}, config, version="v2")
        # The agent pauses (an interrupt) when a tool needs approval. Answer, then resume
        # the same conversation (same thread_id) with Command(resume=...).
        while result.interrupts:
            print_tool_calls(result.value["messages"][seen:])
            seen = len(result.value["messages"])
            resume = ask_for_approval(result.interrupts[0])
            result = agent.invoke(Command(resume=resume), config, version="v2")

        messages = result.value["messages"]
        print_tool_calls(messages[seen:])
        seen = len(messages)
        print(f"\nBarista: {messages[-1].text}\n")

    print("Bye! Stay cozy.")
