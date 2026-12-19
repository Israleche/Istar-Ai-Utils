import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

# Example: capturing console messages and uncaught page errors during automation.

URL = "http://localhost:5173"  # Replace with your URL
out_file = Path(tempfile.gettempdir()) / "console.log"

console_logs = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})

    # console covers console.* calls; pageerror covers uncaught exceptions
    page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))
    page.on("pageerror", lambda err: console_logs.append(f"[pageerror] {err}"))

    # Navigate to page
    page.goto(URL)
    page.wait_for_load_state("domcontentloaded")

    # Interact with the page (triggers logs); wait for the UI, not a timer
    page.get_by_role("link", name="Dashboard").click()
    page.get_by_role("heading", name="Dashboard").wait_for()

    browser.close()

# Save console logs to file
out_file.write_text("\n".join(console_logs), encoding="utf-8")

print(f"\nCaptured {len(console_logs)} console messages")
print(f"Logs saved to: {out_file}")
