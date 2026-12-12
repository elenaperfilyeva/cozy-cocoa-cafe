# Lesson 2 homework

Time to see your agent through LangSmith and measure it. Run everything from inside the `lesson-2` folder.
```
cd lesson-2
```

## Required (30–45 minutes)

1. **Read a trace.** Run `uv run langgraph dev` and chat with the agent in Studio about two things. Open one trace in LangSmith and find a tool call: what the agent sent to the tool, and what came back.
2. **Run the evaluation without the bug fix and with it.**
   - **First, fix the Ho-ho-ho check.** `starts_with_ho_ho_ho` in `eval.py` checks that every answer starts with "Ho-ho-ho!". If you brought your own `PERSONALITY` into `agent.py`, rewrite that check for a rule from your personality, or remove it from the `evaluators=[...]` list.
   - Run the evaluation **without** the fix:
     ```
     uv run python eval.py
     ```
   - Fix the bug: in `get_menu` in `agent.py`, find the `# FIX` block, delete the line above it and uncomment its two lines.
   - Run `uv run python eval.py` again, **with** the fix.
   - In LangSmith, open **Datasets & Experiments** → `cozy-cocoa-cafe-lesson-2`, select both experiments and click **Compare**. Did the vegan example start passing? Do the others still pass?
3. **Add 2 examples** to `EXAMPLES` in `eval.py`: one about the drink you added in Homework 1, and one about anything odd you noticed in the agent's answers. Then change `DATASET_NAME`, for example to `cozy-cocoa-cafe-lesson-2-v2`, so your new examples get uploaded as a new dataset.
4. **Write your own code evaluator.** For example, check the rule "two or three sentences" from `PERSONALITY` by counting sentences. Add it to the `evaluators=[...]` list and run `eval.py`.
5. **Share in the Telegram homework thread** a screenshot of your Compare view from step 2.

If you're past an hour, stop and post where you got to.

## Stretch (optional)

- ⭐⭐⭐ If you started your own agent in the Homework 1 stretch, write evaluations for it: a small dataset, at least one code evaluator and one LLM judge. Use `eval.py` as a template.
