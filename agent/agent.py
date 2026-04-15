"""
agent.py — AI IT Support Agent
Usage:
    python agent.py "create user john@company.com"
    python agent.py "reset password for alice@company.com"
"""

import sys
import os
from pathlib import Path

# Allow imports from this folder
sys.path.insert(0, str(Path(__file__).resolve().parent))

from dotenv import load_dotenv
from llm import parse_intent
from browser import create_user, reset_password

load_dotenv()


def run_agent(request: str):
    print("=" * 55)
    print(f"[Agent] Request: {request}")
    print("=" * 55)

    # Step 1 — Parse intent
    print("\n[Step 1] Parsing intent...")
    parsed = parse_intent(request)
    intent = parsed.get("intent", "unknown")
    email = parsed.get("email")
    full_name = parsed.get("full_name") or (email.split("@")[0].title() if email else "Unknown User")

    print(f"  Intent    : {intent}")
    print(f"  Email     : {email}")
    print(f"  Full Name : {full_name}")

    if not email:
        print("\n[Agent] ERROR: Could not extract an email address from the request.")
        return

    if intent == "unknown":
        print("\n[Agent] ERROR: Could not determine intent. Try phrasing like:")
        print('  "create user john@company.com"')
        print('  "reset password for john@company.com"')
        return

    # Step 2 — Execute via browser automation
    print(f"\n[Step 2] Executing '{intent}' via browser automation...")

    if intent == "create_user":
        create_user(email=email, full_name=full_name)
    elif intent == "reset_password":
        reset_password(email=email)

    print("\n[Agent] Done.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python agent.py \"<natural language request>\"")
        print('Example: python agent.py "create user john@company.com"')
        sys.exit(1)

    user_request = " ".join(sys.argv[1:])
    run_agent(user_request)
