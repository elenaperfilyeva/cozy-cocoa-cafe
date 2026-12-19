# Lesson 3 homework

Short and sweet: it's almost the holidays. 

**Please finish by December 23.** I'll reply to everything posted in the Telegram homework thread through December 23.

Run everything from inside the `lesson-3` folder.
```
cd lesson-3
```

## Required (15 minutes)

1. **Fill in the course feedback form (about 2 minutes): [AI Agent Skills Assessment: after the course](https://forms.gle/4nC6iHxk7nKb1BC29).** It's the same form you filled in before the course, plus a few questions about the course, so we can see what changed. Your honest answers help me make the course better. I'll share the group results (not individual).
2. **Try the guardrails.** Uncomment the three lines in `MIDDLEWARE` in `agent.py`, then run `uv run python agent.py`:
   - Order a drink, answer `n`, ask for a change, then confirm.
   - Order with a card number in the message (`4111 1111 1111 1111`). Open the trace in LangSmith and find what the model received.
   - Order at 9 pm: `CAFE_FAKE_NOW="2026-12-20 9:00 pm" uv run python agent.py` (Windows: see the README).
3. **Share in the Telegram homework thread** one thing a guardrail stopped, copied from the terminal.

## Stretch (optional)

- ⭐⭐⭐ If you built your own agent in the Homework 1 stretch, add middleware to it: one built-in (human approval before a risky tool, or PII masking) and one of your own for a rule only your agent has. Share what it stops.

Happy holidays!
