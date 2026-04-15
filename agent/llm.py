"""
llm.py — Parse natural-language IT requests into structured intents.
Uses Google Gemini if GEMINI_API_KEY is set; falls back to rule-based parsing.
"""

import os
import re
import json


def _rule_based_parse(text: str) -> dict:
    """Simple regex-based intent parser (no API needed)."""
    text_lower = text.lower()

    # Detect intent
    if any(k in text_lower for k in ["create user", "add user", "new user", "register user"]):
        intent = "create_user"
    elif any(k in text_lower for k in ["reset password", "change password", "reset pass"]):
        intent = "reset_password"
    else:
        intent = "unknown"

    # Extract email
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}", text)
    email = email_match.group(0) if email_match else None

    # Try to extract a full name for create_user (words before/after "named"/"name")
    full_name = None
    name_match = re.search(r"(?:named?|for|user)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)", text)
    if name_match:
        full_name = name_match.group(1)
    elif email:
        # Derive a display name from the email local part
        local = email.split("@")[0]
        full_name = local.replace(".", " ").replace("_", " ").title()

    return {"intent": intent, "email": email, "full_name": full_name}


def _gemini_parse(text: str, api_key: str) -> dict:
    """Use Gemini to parse the intent."""
    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-flash")

        prompt = f"""You are an IT support assistant. Parse the following request into a JSON object.

Request: "{text}"

Return ONLY a valid JSON object with these fields:
- "intent": one of "create_user" or "reset_password"
- "email": the email address mentioned, or null
- "full_name": the person's full name if mentioned, otherwise derive from email local part

Example output:
{{"intent": "create_user", "email": "john@company.com", "full_name": "John"}}

JSON:"""

        response = model.generate_content(prompt)
        raw = response.text.strip()
        # Strip markdown fences if present
        raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
        return json.loads(raw)
    except Exception as e:
        print(f"[LLM] Gemini failed ({e}), falling back to rule-based parser.")
        return _rule_based_parse(text)


def parse_intent(text: str) -> dict:
    """
    Parse a natural-language IT request.
    Returns: {"intent": str, "email": str | None, "full_name": str | None}
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if api_key and api_key != "YOUR_GEMINI_API_KEY_HERE":
        print("[LLM] Using Gemini API...")
        result = _gemini_parse(text, api_key)
    else:
        print("[LLM] No API key found — using rule-based parser.")
        result = _rule_based_parse(text)

    print(f"[LLM] Parsed intent: {result}")
    return result
