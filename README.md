# Cozy Cocoa Café: course setup

![alt text](cozy_cocoa_cafe_ai_agent.jpeg)

## What you'll set up

- **The course code** on your laptop
- **uv** (if you don't have it yet), a Python package and project manager.
- **Three accounts with API keys:** 
   - OpenAI
   - LangSmith
   - Tavily
- **A short check script** that confirms everything works
- **A 1-minute pre-course survey**

**Time:** about 30-40 minutes - Let me know in Telegram chat if it took more time for you.

**Cost:** $5-10 of OpenAI credits (start with $5, add $5 more later in the course if needed). LangSmith and Tavily are free.

**Please finish by Thursday, Dec 3.**

Reach me out in Telegram chat if you have any issues or questions related to initial setup by **Thursday, Dec 3**

## Before you start

- A Mac or Windows laptop where you can install software
- **git** installed (run `git --version` to make sure)
- **An IDE** installed - **VS Code is recommended**, because I'll use it during the course.
- **Google Chrome** recommended for the course
- A payment card for OpenAI ($5)

## Step 1: Get the code

```
git clone https://github.com/elenaperfilyeva/cozy-cocoa-cafe.git
```

This creates a folder named `cozy-cocoa-cafe`. In VS Code, use **File → Open Folder** to open that folder, then **Terminal → New Terminal**.

Trust the project in VSCode
![alt text](image.png)

## Step 2: Install uv

Skip this step if `uv --version` already shows a version number.

- Mac, if you have Homebrew: `brew install uv`
- Mac, without Homebrew: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows (PowerShell): `winget install --id=astral-sh.uv -e`

Then open a **new** terminal in VS Code and run `uv --version`. You should see a version number. Other options are on the [uv installation page](https://docs.astral.sh/uv/getting-started/installation/).

## Step 3: Create your `.env` file

Copy `.env.example` to a new file named `.env` in the same folder:

- Mac: `cp .env.example .env`
- Windows (PowerShell): `Copy-Item .env.example .env`

Open `.env` in VS Code and keep it open. In the next step you'll paste each key straight into it, replacing the `paste-your-...` values. Save the file when you're done.

## Step 4: Create accounts and API keys

1. **OpenAI**
   - Sign in to [platform.openai.com](https://platform.openai.com), or create an account if you don't have one. If you already use ChatGPT, you can sign in with the same login. A ChatGPT subscription (Plus, Pro, etc.) does **not** include API credits, so you still need the next step.
   - Go to [Billing](https://platform.openai.com/account/billing) and buy $5 of credits (the minimum).
   - **Turn off auto-reload.** When you buy credits, the "Use auto-reload" option is on by default. Turn it off.
   - Create an API key at [platform.openai.com/api-keys](https://platform.openai.com/api-keys):
     1. **+ Create new secret key** on top right corner
     2. Name: `cozy-cocoa-cafe`
     3. **Create secret key**
     4. Copy and paste it into `.env` as `OPENAI_API_KEY`.
2. **LangSmith**
   - Sign up for the free Developer plan at [smith.langchain.com](https://smith.langchain.com).
   - Open **Settings → API Keys** and click **+ API Key**:
     1. Description: `cozy-cocoa-cafe`
     2. Key Type: `Personal Access Token` (default)
     3. **Create API Key**
     4. Copy and paste the key into `.env` as `LANGSMITH_API_KEY`.
3. **Tavily**
   - Sign up at [app.tavily.com](https://app.tavily.com) (free, no card), create Tavily API Key:
     1. API Keys section on Home page [app.tavily.com/home](https://app.tavily.com/home)
     2. **+ Create API Key**
     3. Key name: `cozy-cocoa-cafe`
     4. **Create**
     5. Copy and paste your API key into `.env` as `TAVILY_API_KEY`.

Save `.env`. Never share your keys with anyone, including in chat.

## Step 5: Install and check

Make sure your terminal is in the `cozy-cocoa-cafe` folder.

```
uv sync
uv run python check_setup.py
```

Everything should say PASS.

**Example of successful output:**

```
uv run python check_setup.py
Checking your setup...

[PASS] Keys: all three keys are set
       OPENAI_API_KEY: set (ends with …wzEA)
       LANGSMITH_API_KEY: set (ends with …50bb)
       TAVILY_API_KEY: set (ends with …ZjhD)
[PASS] OpenAI: openai:gpt-6-luna replied 'cocoa'
[PASS] Tavily: search returned a result
[PASS] LangSmith: key works and the trace was sent
       Open smith.langchain.com and look for the run `setup-check` in the project `cozy-cocoa-cafe`.

All 4 checks passed. You are ready for Lesson 1!
```

## Step 6: Fill in the pre-course survey (1 min)

Please fill in this short survey: [forms.gle/7H3g7ntqh1fbzF6T8](https://forms.gle/7H3g7ntqh1fbzF6T8)

It shows where you're starting from, so after the course we can see what changed. There are no right or wrong answers.

## If something fails

If you can't fix it yourself, reach out to me in our Telegram chat **by Thursday, Dec 3**. Include the whole output of `check_setup.py` (it never shows your keys). I'll help everyone still stuck on Friday, Dec 4, so you're ready for Lesson 1 on Saturday, Dec 5.
