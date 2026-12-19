---
name: webapp-testing
description: Tests local web apps end to end with Playwright Python scripts, driving a running UI through the dev server, asserting with web-first locators, and capturing console/page errors, failure screenshots and traces. Use when verifying a running app in a real browser, debugging frontend behaviour, or checking a dev build before merge. Not for native desktop apps (→computer-use), terminal TUIs (→tui-testing), or pentesting/scraping production sites (→security, web-research).
license: Complete terms in LICENSE.txt
---

# Web Application Testing

Write native Python Playwright scripts to test local web applications.

**Helper scripts available:**
- `scripts/with_server.py` - manages server lifecycle (supports multiple servers)

Run `python scripts/with_server.py --help` first and treat the script as a black box: it exists to be invoked, not read into context. Read its source only if a custom solution is truly needed.

## Decision tree: choosing your approach

```
User task → Is it static HTML?
    ├─ Yes → Read the HTML file directly to identify structure
    │         ├─ Clear → Write a Playwright script using the file:// URL
    │         └─ Fails/incomplete → Treat as dynamic (below)
    │
    └─ No (dynamic webapp) → Is the server already running?
        ├─ No → python scripts/with_server.py --server "<cmd>" --port <port> -- python your_script.py
        └─ Yes → Point the script at it (no helper needed)

Once the page is open:
    1. Reconnaissance: aria snapshot / screenshot / inspect the DOM
    2. Identify locators from the rendered state
    3. Act and assert with web-first assertions
```

## Locator strategy

Prefer locators that mirror what a user (or screen reader) perceives; they survive refactors that break CSS chains.

| Priority | Locator | Use for |
|---|---|---|
| 1 | `page.get_by_role("button", name="Save")` | buttons, links, headings, checkboxes |
| 2 | `page.get_by_label("Email")` | form fields with a label |
| 3 | `page.get_by_placeholder(...)`, `page.get_by_text(...)` | unlabelled inputs, non-interactive text |
| 4 | `page.get_by_test_id(...)` | explicit testing contract |
| 5 | `page.locator("css=...")` | last resort |

Locators are strict: an action fails when more than one element matches. Narrow down by chaining and filtering instead of writing long CSS paths:

```python
page.get_by_role("listitem").filter(has_text="Product 2").get_by_role("button", name="Add to cart").click()
```

## Waiting: no fixed sleeps

Playwright auto-waits for actionability (visible, stable, enabled, receives events) before every action, and `expect()` retries assertions for up to 5 s. That removes the need for `page.wait_for_timeout()` in almost every case.

```python
from playwright.sync_api import expect

page.get_by_role("button", name="Sign in").click()         # waits until clickable
expect(page.get_by_text("Welcome, John")).to_be_visible()  # retries until true
expect(page.get_by_role("listitem")).to_have_count(3)
```

Avoid `page.wait_for_load_state("networkidle")`: it means "no network requests for 500 ms", not "the UI is ready", so late hydration, timers or animations still break it. Wait for what the test actually needs:

```python
page.goto(url)
page.get_by_role("form", name="Checkout").wait_for()  # or expect(...).to_be_visible()
```

## Reconnaissance then action

1. **Inspect the rendered DOM**:
   ```python
   print(page.aria_snapshot())  # YAML accessibility tree: roles, names, states
   page.screenshot(path=str(shot_path), full_page=True, animations='disabled', caret='hide')
   print(page.content())       # raw HTML when you need attributes or ids
   ```
2. **Identify locators** from roles, labels and text you saw.
3. **Act and assert** with those locators.

## Capture console and page errors

```python
console_msgs, page_errors = [], []
page.on("console", lambda msg: console_msgs.append(f"[{msg.type}] {msg.text}"))
page.on("pageerror", lambda err: page_errors.append(str(err)))
# ...
assert not page_errors, page_errors  # uncaught exceptions fail the test
```

`console` alone misses uncaught exceptions; `pageerror` is where real JS crashes land.

## Screenshots: failure-only and deterministic

Take a screenshot when something fails (or when the task asks for one), not after every step. Deterministic options make visual comparisons stable across runs:

```python
expect(page).to_have_screenshot(
    "home.png",
    animations="disabled",               # freeze CSS animations and transitions
    caret="hide",                        # no blinking cursor
    mask=[page.get_by_test_id("clock")],  # hide volatile regions
    max_diff_pixels=0,
)
```

Wait for fonts first (`page.evaluate("document.fonts.ready")`), keep a fixed viewport, and prefer element-level screenshots (`locator.screenshot()`) for components. `to_have_screenshot` writes the baseline on first run and produces a diff image on mismatch. For plain captures: `page.screenshot(path=..., animations='disabled', caret='hide')`.

## Test isolation

- One `browser.new_context()` per test (or the pytest-playwright `page` fixture): cookies, localStorage and cache never leak between tests.
- Reuse `storage_state` for authenticated flows instead of logging in through the UI every time.
- Close what you open: context, browser, and any server the helper started.

## Debugging a failure: trace viewer

When the DOM is gone by the time you look, record a trace and inspect it:

```python
context = browser.new_context()
context.tracing.start(screenshots=True, snapshots=True, sources=True)
# ... test ...
context.tracing.stop(path="trace.zip")
```

Open it with `playwright show-trace trace.zip` or at trace.playwright.dev: filmstrip, DOM snapshots before/after each action, console and network. With pytest-playwright use `pytest --tracing retain-on-failure`.

## Server lifecycle with with_server.py

The helper starts each server, polls its port (30 s per server by default), runs your command, and stops everything afterwards even when the command fails. Server output is kept in an OS temp log and its tail is printed if startup fails; on Windows it kills the whole process tree (node/vite workers included).

**Single server:**
```bash
python scripts/with_server.py --server "npm run dev" --port 5173 -- python your_automation.py
```

**Multiple servers (e.g., backend + frontend):**
```bash
python scripts/with_server.py \
  --server "cd backend && python server.py" --port 3000 \
  --server "cd frontend && npm run dev" --port 5173 \
  -- python your_automation.py
```

- A port that answers is not proof the app is correct: a dev server may still compile on first request. Wait for a real UI element in the script.
- If the port was already in use, the helper warns: readiness may be passing for a server it did not start.
- Windows/pwsh: quote commands that contain spaces; the helper and your scripts should use the OS temp dir (`tempfile.gettempdir()`), never a Unix-style temp path.

The automation script contains only Playwright logic (servers are managed for you):

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)  # always headless for automation
    page = browser.new_page()
    page.goto('http://localhost:5173')  # server already running and ready
    # ... your automation logic
    browser.close()
```

## Common pitfalls

❌ Inspecting the DOM before the app renders → ✅ wait for a concrete element or assertion, not `networkidle`
❌ `page.wait_for_timeout(1000)` to "let things settle" → ✅ `expect(...)` or `locator.wait_for()`
❌ `page.locator("div > button:nth-child(2)")` → ✅ role/label/text locators, filtered
❌ Listening only to `console` → ✅ also `pageerror` for uncaught exceptions
❌ Screenshot after every step → ✅ on failure or on request, deterministic when compared
❌ Reusing one context across tests → ✅ fresh context per test

## Best practices

- Use bundled scripts as black boxes: `--help` first, source only if a custom solution is truly needed.
- Use `sync_playwright()` for scripts and always close the browser.
- Assert with `expect()` (web-first) instead of reading a value and comparing it manually.
- Capture `console` and `pageerror`; fail on page errors unless they are expected.
- Save artifacts under the OS temp dir (`tempfile.gettempdir()`) or the project directory, never a hardcoded Unix-style temp path.

## Reference files

- `examples/element_discovery.py` - aria snapshot plus buttons, links and inputs on a page
- `examples/static_html_automation.py` - automating a static HTML file via file:// URL
- `examples/console_logging.py` - capturing console messages and page errors
- `scripts/with_server.py` - server lifecycle helper
- `scripts/tests/test_with_server.py` - regression tests for the helper
