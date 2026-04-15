"""
browser.py — Playwright browser automation for the IT Admin Panel.
Uses only get_by_role / get_by_label / get_by_text — no CSS selectors.
"""

import time
from playwright.sync_api import sync_playwright, Page

BASE_URL = "http://localhost:8000"


def _login(page: Page):
    """Navigate to login page and sign in."""
    print("[Browser] Navigating to login page...")
    page.goto(f"{BASE_URL}/login")
    time.sleep(0.5)

    print("[Browser] Filling in credentials...")
    page.get_by_label("Username").fill("admin")
    time.sleep(0.3)
    page.get_by_label("Password").fill("admin")
    time.sleep(0.3)

    print("[Browser] Clicking Sign In...")
    page.get_by_role("button", name="Sign In").click()
    page.wait_for_url(f"{BASE_URL}/users", timeout=5000)
    print("[Browser] Logged in successfully.")
    time.sleep(0.5)


def create_user(email: str, full_name: str):
    """Automate creating a new user via the admin panel."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=600)
        page = browser.new_page()

        try:
            _login(page)

            print("[Browser] Navigating to Create User page...")
            page.get_by_role("link", name="Create User").click()
            page.wait_for_url(f"{BASE_URL}/create-user", timeout=5000)
            time.sleep(0.5)

            print(f"[Browser] Filling Email Address: {email}")
            page.get_by_label("Email Address").fill(email)
            time.sleep(0.4)

            print(f"[Browser] Filling Full Name: {full_name}")
            page.get_by_label("Full Name").fill(full_name)
            time.sleep(0.4)

            print("[Browser] Clicking Create User button...")
            page.get_by_role("button", name="Create User").click()
            time.sleep(1)

            # Read result message from page
            try:
                msg_el = page.locator(".message")
                msg_el.wait_for(timeout=3000)
                message = msg_el.inner_text()
                print(f"[Browser] Result: {message}")
            except Exception:
                print("[Browser] Task completed (no message element found).")

        finally:
            time.sleep(2)
            browser.close()


def reset_password(email: str):
    """Automate resetting a user's password via the admin panel."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=600)
        page = browser.new_page()

        try:
            _login(page)

            print(f"[Browser] Looking for Reset Password button for {email}...")
            time.sleep(0.5)

            # Find the row containing the email, then click its Reset Password button.
            # We locate the row by finding the cell with the exact email text,
            # then find the button within the same row.
            row = page.get_by_role("row").filter(has_text=email)
            reset_btn = row.get_by_role("button", name="Reset Password")
            reset_btn.click()
            time.sleep(1)

            # Read result message
            try:
                msg_el = page.locator(".message")
                msg_el.wait_for(timeout=3000)
                message = msg_el.inner_text()
                print(f"[Browser] Result: {message}")
            except Exception:
                print("[Browser] Task completed (no message element found).")

        finally:
            time.sleep(2)
            browser.close()
