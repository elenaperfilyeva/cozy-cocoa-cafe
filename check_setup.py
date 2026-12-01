"""Setup check for the cozy-cocoa-cafe course. Run: uv run python check_setup.py"""

import logging
import os
import sys
import threading
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_MODEL = "openai:gpt-6-luna"  # cheap OpenAI model with tool calling
TIMEOUT = 30  # seconds to wait for each network call
KEYS = ["OPENAI_API_KEY", "LANGSMITH_API_KEY", "TAVILY_API_KEY"]

# Load .env from this folder. Values in .env win over the shell's.
ENV_FILE = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_FILE, override=True)
MODEL = os.getenv("AGENT_MODEL") or DEFAULT_MODEL
PROJECT = os.getenv("LANGSMITH_PROJECT") or "cozy-cocoa-cafe"
NETWORK_HINT = "Check your internet connection and try again."
results = []


def report(name, ok, detail, hint=None):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    if hint:
        print(f"       Hint: {hint}")


def run_with_timeout(fn):
    """Run fn() in a background thread and give up after TIMEOUT seconds."""
    box = {}

    def target():
        try:
            box["value"] = fn()
        except Exception as e:
            box["error"] = e

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(TIMEOUT)
    if "error" in box:
        raise box["error"]
    if "value" not in box:
        raise TimeoutError
    return box["value"]


def check_keys():
    # A key is missing if it is empty or still the placeholder from .env.example.
    values = {k: os.getenv(k, "").strip() for k in KEYS}
    missing = [k for k, v in values.items() if not v or v.startswith("paste-your-")]
    if not missing:
        report("Keys", True, "all three keys are set")
    elif not ENV_FILE.exists():
        report("Keys", False, "no .env file found", "Copy .env.example to a new file named .env in the cozy-cocoa-cafe folder.")
    else:
        report("Keys", False, "missing: " + ", ".join(missing), "Paste these keys into .env and save the file.")
    for k in KEYS:  # show only the last 4 characters, never the whole key
        print(f"       {k}: " + ("missing" if k in missing else f"set (ends with …{values[k][-4:]})"))


def langsmith_problem():
    """Return None if the LangSmith key works, otherwise a hint."""
    from langsmith import Client
    logging.getLogger("langsmith").setLevel(logging.CRITICAL)  # we print our own hint instead
    try:
        next(iter(Client(timeout_ms=TIMEOUT * 1000).list_projects(limit=1)), None)
    except Exception as e:
        if "401" in str(e) or "403" in str(e):  # LangSmith says the key is not valid
            return "LangSmith rejected your key. Create a new one in LangSmith settings and paste it into .env."
        return "Could not reach LangSmith. " + NETWORK_HINT
    finally:
        logging.getLogger("langsmith").setLevel(logging.WARNING)


def check_openai(trace):
    import openai
    from langchain.chat_models import init_chat_model
    from langsmith import tracing_context
    try:
        model = init_chat_model(MODEL, timeout=TIMEOUT, max_retries=1)
        with tracing_context(enabled=trace, project_name=PROJECT):  # check 4 traces this call
            reply = model.invoke("Reply with one word: cocoa", config={"run_name": "setup-check"})
        return report("OpenAI", True, f"{MODEL} replied {reply.text.strip()!r}")
    except openai.AuthenticationError:
        hint = "OpenAI rejected your key. Copy it again from platform.openai.com/api-keys into .env."
    except openai.RateLimitError as e:
        if e.code in ("credit_balance_exhausted", "insufficient_quota") or e.type == "insufficient_quota":
            hint = "Your OpenAI account has no credits. Buy $5 at platform.openai.com/account/billing."
        else:
            hint = "OpenAI says you are sending too many requests. Wait a minute and try again."
    except (openai.NotFoundError, openai.PermissionDeniedError):
        hint = f"The model {MODEL} is not available to your account. Remove AGENT_MODEL from .env, or ask in the group."
    except openai.APIConnectionError:
        hint = "Could not reach OpenAI. " + NETWORK_HINT
    except Exception as e:
        hint = f"Unexpected error ({type(e).__name__}). Post this output in the group."
    report("OpenAI", False, "the test call did not work", hint)


def check_tavily():
    from langchain_tavily import TavilySearch
    from langsmith import tracing_context

    def search():
        with tracing_context(enabled=False):  # only the OpenAI call should be traced
            return TavilySearch(max_results=1).invoke({"query": "hot cocoa recipe"})

    try:
        out = run_with_timeout(search)
        if "error" not in out and out.get("results"):
            return report("Tavily", True, "search returned a result")
        if "401" in str(out.get("error")):
            hint = "Tavily rejected your key. Copy it again from app.tavily.com into .env."
        else:
            hint = "Tavily returned an error. Check your key at app.tavily.com and try again."
    except TimeoutError:
        hint = "Tavily did not answer in time. " + NETWORK_HINT
    except Exception as e:
        hint = f"Unexpected error ({type(e).__name__}). Post this output in the group."
    report("Tavily", False, "the test search did not work", hint)


def check_langsmith(problem):
    from langchain_core.tracers.langchain import wait_for_all_tracers
    if problem:
        return report("LangSmith", False, "could not confirm your key", problem)
    wait_for_all_tracers()  # send the trace before the script exits
    report("LangSmith", True, "key works and the trace was sent")
    print(f"       Open smith.langchain.com and look for the run `setup-check` in the project `{PROJECT}`.")


if __name__ == "__main__":
    print("Checking your setup...\n")
    check_keys()
    if results[0]:
        problem = langsmith_problem()
        check_openai(trace=problem is None)
        check_tavily()
        if problem or results[1]:  # a bad key is reported even if OpenAI failed
            check_langsmith(problem)
        else:
            print("[SKIP] LangSmith: needs the OpenAI check to pass first")
    else:
        print("[SKIP] OpenAI, Tavily, LangSmith: fix your keys first")
    passed = sum(results)
    print("\nALL 4 CHECKS PASSED. YOU ARE READY FOR LESSON 1!" if passed == 4 else f"\n{passed} of 4 checks passed. See the hints above.")
    sys.exit(0 if passed == 4 else 1)
