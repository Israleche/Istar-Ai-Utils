import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

# Example: discovering buttons, links and inputs on a page.
# Prefer user-facing locators (role, label, text) over CSS when you act on them.

URL = "http://localhost:5173"  # replace with your app

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(URL)
    page.wait_for_load_state("domcontentloaded")

    # YAML accessibility tree: the fastest way to see roles and names
    print(page.aria_snapshot())

    # If the page renders late, wait for a concrete element instead of networkidle:
    # page.get_by_role('heading').first.wait_for()

    # Discover all buttons on the page
    buttons = page.get_by_role("button").all()
    print(f"\nFound {len(buttons)} buttons:")
    for i, button in enumerate(buttons):
        text = button.inner_text() if button.is_visible() else "[hidden]"
        print(f"  [{i}] {text}")

    # Discover links
    links = page.get_by_role("link").all()
    print(f"\nFound {len(links)} links:")
    for link in links[:5]:  # Show first 5
        text = link.inner_text().strip()
        href = link.get_attribute("href")
        print(f"  - {text} -> {href}")

    # Discover input fields
    inputs = page.locator("input, textarea, select").all()
    print(f"\nFound {len(inputs)} input fields:")
    for input_elem in inputs:
        name = (
            input_elem.get_attribute("name")
            or input_elem.get_attribute("id")
            or "[unnamed]"
        )
        input_type = input_elem.get_attribute("type") or "text"
        print(f"  - {name} ({input_type})")

    # Take screenshot for visual reference (OS temp dir works on Windows and Unix)
    shot_path = Path(tempfile.gettempdir()) / "page_discovery.png"
    page.screenshot(
        path=str(shot_path), full_page=True, animations="disabled", caret="hide"
    )
    print(f"\nScreenshot saved to {shot_path}")

    browser.close()
