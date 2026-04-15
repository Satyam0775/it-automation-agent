# AI IT Support Agent

An AI-powered browser automation agent that accepts natural-language IT support requests and carries them out on a mock admin panel — navigating the UI just like a human would.

---

## Architecture

```
User CLI request
      │
      ▼
 agent/agent.py          ← Orchestrator (CLI entry point)
      │
      ├── agent/llm.py   ← Parses NL request → structured intent
      │     • Gemini API (if key set) OR rule-based fallback
      │
      └── agent/browser.py  ← Playwright automation (visible browser)
            • Login → navigate → fill forms → click buttons
            • Uses only: get_by_role / get_by_label / get_by_text
                  │
                  ▼
         backend/main.py   ← FastAPI mock IT admin panel
               • /login
               • /users
               • /create-user
               • /reset-password (POST)
               • Stores users in data/users.json
```

---

## Requirements

- Python 3.10+
- A terminal / command prompt

---

## Setup

```bash
# 1. Clone / unzip the project
cd ai-it-agent

# 2. Create and activate a virtual environment
python3.10 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Install Playwright browsers
playwright install chromium

# 5. (Optional) Set your Gemini API key
#    Edit .env and replace YOUR_GEMINI_API_KEY_HERE
#    The agent works without a key using rule-based parsing.
```

---

## Running

### Terminal 1 — Start the backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

Open http://localhost:8000 to verify the panel is running.

### Terminal 2 — Run the agent

```bash
cd agent

# Task 1: Create a new user
python agent.py "create user john@company.com"

# Task 2: Reset a password
python agent.py "reset password for alice@company.com"

# Other natural language variations
python agent.py "add new user sarah@company.com"
python agent.py "please reset the password for bob@company.com"
```

---

## What the agent does (step by step)

1. **Parse** — LLM (or rule-based) extracts `intent` and `email`  
2. **Launch** — Playwright opens a visible Chromium window  
3. **Login** — Fills username/password → clicks "Sign In"  
4. **Navigate** — Goes to the correct page for the task  
5. **Act** — Fills forms, clicks buttons (no CSS selectors used)  
6. **Report** — Reads the on-screen result message and prints it  

---

## Demo Tasks for Loom

| Task | Command |
|------|---------|
| Create new user | `python agent.py "create user demo@company.com"` |
| Reset password | `python agent.py "reset password for alice@company.com"` |

---

## Key Design Decisions

- **No direct DOM/API shortcuts** — all automation uses semantic locators (`get_by_role`, `get_by_label`, `get_by_text`) so it behaves like a real human
- **Gemini with fallback** — the agent is fully functional without an API key, making it demo-safe
- **Minimal UI** — the admin panel is intentionally simple so labels are unambiguous and automation is reliable
- **Slow mode + delays** — Playwright runs at 600 ms slow_mo with extra `time.sleep` calls for a clearly visible, human-paced demo
