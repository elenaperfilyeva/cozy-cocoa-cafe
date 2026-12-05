"""Homework 1 checker. Run it from this folder: uv run python check_hw1.py

It makes no model or API calls, so it's free and gives the same result every time.
"""

import os
import sys

REQUIRED_FIELDS = ["description", "prices", "contains", "kid_friendly", "served"]
REQUIRED_TOOLS = ["get_menu", "web_search", "place_order", "get_todays_special"]
MONDAY = "2026-12-07 10:00"
SATURDAY = "2026-12-12 10:00"
results = []


def report(name, ok, detail, hint=None):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    if hint and not ok:
        print(f"       Hint: {hint}")


def check_drinks():
    import database as db

    hint = "Copy an existing drink in DRINKS in database.py and change its values."
    for name, drink in db.DRINKS.items():
        missing = [field for field in REQUIRED_FIELDS if field not in drink]
        if missing:
            return report("New drink", False, f"{name!r} is missing: {', '.join(missing)}", hint)
    if len(db.DRINKS) < 7:
        return report("New drink", False, f"DRINKS has {len(db.DRINKS)} drinks, expected at least 7", hint)
    report("New drink", True, f"DRINKS has {len(db.DRINKS)} drinks, all with the required fields")


def import_agent():
    """Import agent.py without running its steps or chat. Return (module, error message)."""
    try:
        import agent
        return agent, None
    except SystemExit:
        return None, "agent.py stopped while importing (is a step outside its if __name__ block?)"
    except Exception as e:
        return None, f"importing agent.py failed with {type(e).__name__}: {e}"


def check_special(agent):
    import database as db

    hint = "Follow the TODO steps in get_todays_special in agent.py."
    if agent is None:
        return report("Today's special", False, "skipped because agent.py didn't import", "Fix the problem below first.")
    for day, fake_now in [("Monday", MONDAY), ("Saturday", SATURDAY)]:
        expected = db.DAILY_SPECIALS[day]
        os.environ["CAFE_FAKE_NOW"] = fake_now
        try:
            answer = str(agent.get_todays_special.func())  # the plain function behind the tool
        except Exception as e:
            return report("Today's special", False, f"on a {day} it raised {type(e).__name__}: {e}", hint)
        if expected.lower() not in answer.lower():
            return report("Today's special", False, f"on a {day} expected {expected!r}, got {answer!r}", hint)
    report("Today's special", True, "right drink on a Monday and a Saturday")


def check_agent_import(agent, error):
    if agent is None:
        return report("agent.py", False, error, "Run uv run python agent.py and fix the first error it shows.")
    names = [t.name for t in getattr(agent, "TOOLS", [])]
    missing = [name for name in REQUIRED_TOOLS if name not in names]
    if missing:
        return report("agent.py", False, "TOOLS is missing: " + ", ".join(missing), "Add these tools to the TOOLS list.")
    report("agent.py", True, f"imports cleanly and TOOLS has {len(names)} tools")


if __name__ == "__main__":
    print("Checking Homework 1...\n")
    check_drinks()
    agent, error = import_agent()
    check_special(agent)
    check_agent_import(agent, error)
    passed = sum(results)
    print(f"\nALL {len(results)} CHECKS PASSED. NICE WORK!" if all(results) else f"\n{passed} of {len(results)} checks passed. See the hints above.")
    sys.exit(0 if all(results) else 1)
