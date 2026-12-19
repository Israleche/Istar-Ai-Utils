import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

# Example: automating interaction with a static HTML file via a file:// URL.

html_file = Path("path/to/your/file.html").resolve()
out_dir = Path(tempfile.gettempdir()) / "webapp-testing"
out_dir.mkdir(exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})

    # as_uri() builds a correct file:// URL on Windows too (no backslash issues)
    page.goto(html_file.as_uri())

    # Take screenshot
    page.screenshot(path=str(out_dir / "static_page.png"), full_page=True)

    # Interact using user-facing locators
    page.get_by_role("button", name="Click Me").click()
    page.get_by_label("Name").fill("John Doe")
    page.get_by_label("Email").fill("john@example.com")

    # Submit form
    page.get_by_role("button", name="Submit").click()

    # Web-first assertion: retries until the UI settles (no fixed sleeps)
    expect(page.get_by_text("Thanks")).to_be_visible()

    # Take final screenshot
    page.screenshot(path=str(out_dir / "after_submit.png"), full_page=True)

    browser.close()

print(f"Static HTML automation completed! Screenshots in {out_dir}")
