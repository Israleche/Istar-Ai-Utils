import asyncio
import http.server
import pathlib
import sys
import tempfile
import threading
import types
import unittest
from unittest.mock import AsyncMock, MagicMock, Mock, patch

from istar_surf.browser import BrowserError, BrowserSession, _http_url


class BrowserTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.session = BrowserSession()
        self.page = MagicMock()
        self.page.goto = AsyncMock()
        self.page.go_back = AsyncMock()
        self.page.screenshot = AsyncMock(return_value=b"png")
        self.page.wait_for_selector = AsyncMock()
        self.page.wait_for_url = AsyncMock()
        self.page.title = AsyncMock(return_value="Example")
        self.page.url = "https://example.test/"
        self.page.is_closed = MagicMock(return_value=False)
        self.page.close = AsyncMock()
        self.page.keyboard.press = AsyncMock()
        self.page.mouse.wheel = AsyncMock()
        self.locator = MagicMock()
        self.locator.inner_text = AsyncMock(return_value="  Hello\n world  ")
        self.locator.click = AsyncMock()
        self.locator.fill = AsyncMock()
        self.page.locator.return_value = self.locator
        self.context = MagicMock()
        self.context.route = AsyncMock()
        self.context.new_page = AsyncMock(return_value=self.page)
        self.context.close = AsyncMock()
        self.context.on = MagicMock()
        self.context.set_default_timeout = Mock()
        self.context.set_default_navigation_timeout = Mock()
        self.context.pages = [self.page]
        self.browser = MagicMock()
        self.browser.new_context = AsyncMock(return_value=self.context)
        self.browser.close = AsyncMock()
        self.playwright = MagicMock()
        self.playwright.chromium.launch = AsyncMock(return_value=self.browser)
        self.playwright.chromium.launch_persistent_context = AsyncMock(return_value=self.context)
        self.playwright.stop = AsyncMock()
        manager = MagicMock()
        manager.start = AsyncMock(return_value=self.playwright)
        api = types.ModuleType("playwright.async_api")
        api.async_playwright = lambda: manager
        self.assertion = MagicMock()
        self.assertion.to_contain_text = AsyncMock()
        self.expect = MagicMock(return_value=self.assertion)
        api.expect = self.expect
        package = types.ModuleType("playwright")
        self.modules = patch.dict(sys.modules, {"playwright": package, "playwright.async_api": api})
        self.modules.start()
        self.addCleanup(self.modules.stop)

    @staticmethod
    def _handlers(emitter):
        return {entry.args[0]: entry.args[1] for entry in emitter.on.call_args_list}

    async def test_owned_lifecycle_and_operations(self):
        await self.session.open("https://example.test/")
        self.playwright.chromium.launch.assert_awaited_once_with(headless=True)
        self.browser.new_context.assert_awaited_once_with(
            service_workers="block", accept_downloads=False
        )
        self.context.route.assert_awaited_once()
        self.context.set_default_timeout.assert_called_once_with(10000)
        self.context.set_default_navigation_timeout.assert_called_once_with(10000)
        self.page.goto.assert_awaited_once_with(
            "https://example.test/", wait_until="domcontentloaded", timeout=10000
        )
        self.assertEqual(
            [entry.args[0] for entry in self.page.on.call_args_list],
            ["console", "pageerror", "dialog", "download"],
        )
        await self.session.navigate("http://example.test/next")
        self.page.goto.assert_awaited_with(
            "http://example.test/next", wait_until="domcontentloaded", timeout=10000
        )
        self.assertEqual(await self.session.snapshot(max_chars=5), "Hello")
        self.locator.inner_text.assert_awaited_once_with(timeout=10000)
        self.assertEqual(await self.session.screenshot(), b"png")
        self.page.screenshot.assert_awaited_once_with(type="png", timeout=10000)
        await self.session.click("#button")
        self.locator.click.assert_awaited_once_with(timeout=10000)
        await self.session.fill("#input", "text")
        self.locator.fill.assert_awaited_once_with("text", timeout=10000)
        await self.session.close()
        await self.session.close()
        self.context.close.assert_awaited_once()
        self.browser.close.assert_awaited_once()
        self.playwright.stop.assert_awaited_once()

    async def test_validation_and_interception(self):
        for url in (
            "file:///tmp/x",
            "javascript:alert(1)",
            "https://user:pass@host/",
            "http://",
            "https://a:99999",
            " https://a",
            "https://a\n",
        ):
            self.assertFalse(_http_url(url), url)
            with self.assertRaises(ValueError):
                await self.session.open(url)
        for url, allowed in (
            ("https://example.test/", True),
            ("file:///secret", False),
        ):
            route = MagicMock()
            route.request.url = url
            route.continue_ = AsyncMock()
            route.abort = AsyncMock()
            await self.session._filter_request(route)
            (route.continue_ if allowed else route.abort).assert_awaited_once()
        with self.assertRaises(BrowserError):
            await self.session.snapshot()
        with self.assertRaises(ValueError):
            await self.session.click(" ")
        with self.assertRaises(ValueError):
            await self.session.fill("#x", None)
        with self.assertRaises(ValueError):
            await self.session.snapshot(max_chars=True)

    async def test_extended_operations_and_validation(self):
        await self.session.open("https://example.test/")
        self.locator.aria_snapshot = AsyncMock(return_value="- button: Submit")
        self.locator.scroll_into_view_if_needed = AsyncMock()
        self.assertEqual(await self.session.aria_snapshot("#form", max_chars=8), "- button")
        self.locator.aria_snapshot.assert_awaited_once_with(timeout=10000)
        await self.session.press("Control+A")
        self.page.keyboard.press.assert_awaited_once_with("Control+A")
        await self.session.scroll(-100, 200)
        self.page.mouse.wheel.assert_awaited_once_with(-100, 200)
        await self.session.scroll_into_view("#form")
        self.locator.scroll_into_view_if_needed.assert_awaited_once_with(timeout=10000)
        await self.session.back()
        self.page.go_back.assert_awaited_once_with(wait_until="domcontentloaded", timeout=10000)
        for invalid in (True, 0, 20001):
            with self.assertRaises(ValueError):
                await self.session.aria_snapshot(max_chars=invalid)
        for invalid in (True, 2001, -2001, 1.5):
            with self.assertRaises(ValueError):
                await self.session.scroll(delta_y=invalid)
        for invalid in ("", "x\n", "x" * 101, None):
            with self.assertRaises(ValueError):
                await self.session.press(invalid)
        self.locator.aria_snapshot.side_effect = RuntimeError("private")
        with self.assertRaisesRegex(BrowserError, "^ARIA snapshot failed$"):
            await self.session.aria_snapshot()
        await self.session.close()

    async def test_console_and_pageerror_capture(self):
        await self.session.open("https://example.test/")
        handlers = self._handlers(self.page)
        handlers["console"](
            MagicMock(
                type="error",
                text="boom",
                location={
                    "url": "https://example.test/a.js",
                    "lineNumber": 3,
                    "columnNumber": 4,
                },
            )
        )
        handlers["console"](MagicMock(type="log", text="hello", location={}))
        handlers["pageerror"](RuntimeError("kaboom"))
        entries = self.session.console_messages()
        self.assertEqual([entry["text"] for entry in entries], ["boom", "hello", "kaboom"])
        self.assertEqual(
            [entry["text"] for entry in self.session.console_messages(level="error")],
            ["boom", "kaboom"],
        )
        self.assertEqual(self.session.console_messages(limit=1)[0]["text"], "kaboom")
        self.assertEqual(entries[0]["url"], "https://example.test/a.js")
        self.assertEqual(entries[0]["line"], 3)
        with self.assertRaises(ValueError):
            self.session.console_messages(level="verbose")
        with self.assertRaises(ValueError):
            self.session.console_messages(limit=0)
        for _ in range(205):
            handlers["console"](MagicMock(type="log", text="x", location={}))
        self.assertEqual(len(self.session.console_messages()), 200)
        await self.session.close()

    async def test_dialog_auto_dismiss_and_history(self):
        await self.session.open("https://example.test/")
        handler = self._handlers(self.page)["dialog"]
        dialog = MagicMock(type="confirm", message="sure?", default_value="")
        dialog.dismiss = AsyncMock()
        handler(dialog)
        await asyncio.sleep(0)
        dialog.dismiss.assert_awaited_once()
        self.assertEqual(
            self.session.dialog_history(),
            [{"type": "confirm", "message": "sure?", "default_value": ""}],
        )
        self.assertIsNone(self.session.pending_dialog())
        await self.session.close()

    async def test_dialog_hold_and_handle(self):
        session = BrowserSession(dialog_policy="hold")
        dialog = MagicMock(type="prompt", message="name?", default_value="anon")
        dialog.accept = AsyncMock()
        dialog.dismiss = AsyncMock()
        session._on_dialog(dialog)
        self.assertEqual(
            session.pending_dialog(),
            {"type": "prompt", "message": "name?", "default_value": "anon"},
        )
        await session.handle_dialog(accept=True, prompt_text="Istar")
        dialog.accept.assert_awaited_once_with("Istar")
        self.assertIsNone(session.pending_dialog())

        session._on_dialog(dialog)
        await session.handle_dialog(accept=False)
        dialog.dismiss.assert_awaited_once()

        with self.assertRaises(BrowserError):
            await session.handle_dialog()
        session._on_dialog(dialog)
        with self.assertRaises(ValueError):
            await session.handle_dialog(accept=False, prompt_text="x")
        with self.assertRaises(ValueError):
            BrowserSession(dialog_policy="accept")

    async def test_wait_helpers(self):
        await self.session.open("https://example.test/")
        await self.session.wait_for_selector("#x", state="attached", timeout_ms=1234)
        self.page.wait_for_selector.assert_awaited_once_with("#x", state="attached", timeout=1234)
        await self.session.wait_for_selector("#x")
        self.page.wait_for_selector.assert_awaited_with("#x", state="visible", timeout=10000)
        await self.session.wait_for_text("hello", selector="#main")
        self.expect.assert_called_once_with(self.locator)
        self.assertion.to_contain_text.assert_awaited_once_with("hello", timeout=10000)
        await self.session.wait_for_url("**/next")
        self.page.wait_for_url.assert_awaited_once_with("**/next", timeout=10000)
        for state in ("open", "", None):
            with self.assertRaises(ValueError):
                await self.session.wait_for_selector("#x", state=state)
        with self.assertRaises(ValueError):
            await self.session.wait_for_text("")
        with self.assertRaises(ValueError):
            await self.session.wait_for_selector("#x", timeout_ms=0)
        with self.assertRaises(ValueError):
            await self.session.wait_for_url("")
        self.page.wait_for_selector.side_effect = RuntimeError("secret")
        with self.assertRaisesRegex(BrowserError, "^Wait for selector failed$"):
            await self.session.wait_for_selector("#x")
        self.assertion.to_contain_text.side_effect = RuntimeError("secret")
        with self.assertRaisesRegex(BrowserError, "^Wait for text failed$"):
            await self.session.wait_for_text("hello")
        self.page.wait_for_url.side_effect = RuntimeError("secret")
        with self.assertRaisesRegex(BrowserError, "^Wait for URL failed$"):
            await self.session.wait_for_url("**/next")
        await self.session.close()

    async def test_tabs(self):
        await self.session.open("https://example.test/")
        closed = {"value": False}
        other = MagicMock()
        other.url = "https://example.test/two"
        other.title = AsyncMock(return_value="Two")
        other.is_closed = MagicMock(side_effect=lambda: closed["value"])
        other.close = AsyncMock(side_effect=lambda: closed.update(value=True))
        other.goto = AsyncMock()
        other.on = MagicMock()
        self.context.pages = [self.page, other]

        tabs = await self.session.tabs()
        self.assertEqual([tab["index"] for tab in tabs], [0, 1])
        self.assertTrue(tabs[0]["current"])
        self.assertFalse(tabs[1]["current"])
        self.assertEqual(tabs[1]["url"], "https://example.test/two")
        self.assertEqual(tabs[1]["title"], "Two")
        self.assertEqual(self.session.current_url(), "https://example.test/")
        self.assertEqual(await self.session.current_title(), "Example")

        popup = MagicMock()
        popup.on = MagicMock()
        self._handlers(self.context)["page"](popup)
        self.assertIs(self.session._page, popup)
        self.assertIn("console", [entry.args[0] for entry in popup.on.call_args_list])

        await self.session.select_tab(1)
        self.assertIs(self.session._page, other)
        await self.session.close_tab()
        other.close.assert_awaited_once()
        self.assertIs(self.session._page, self.page)

        self.context.new_page = AsyncMock(return_value=other)
        closed["value"] = False
        index = await self.session.new_tab("https://example.test/two")
        other.goto.assert_awaited_once_with(
            "https://example.test/two", wait_until="domcontentloaded", timeout=10000
        )
        self.assertEqual(index, 1)

        with self.assertRaises(ValueError):
            await self.session.select_tab(True)
        with self.assertRaises(BrowserError):
            await self.session.select_tab(5)
        with self.assertRaises(ValueError):
            await self.session.new_tab("file:///tmp/x")
        await self.session.close()

    async def test_downloads_guard(self):
        session = BrowserSession()
        download = MagicMock(url="https://example.test/file.bin", suggested_filename="file.bin")
        download.cancel = AsyncMock()
        session._on_download(download)
        await asyncio.sleep(0)
        download.cancel.assert_awaited_once()
        self.assertEqual(
            session.downloads(),
            [
                {
                    "url": "https://example.test/file.bin",
                    "suggested_filename": "file.bin",
                    "accepted": False,
                }
            ],
        )

        accepted = BrowserSession(accept_downloads=True)
        download = MagicMock(url="https://example.test/file.bin", suggested_filename="file.bin")
        download.cancel = AsyncMock()
        accepted._on_download(download)
        await asyncio.sleep(0)
        download.cancel.assert_not_awaited()
        self.assertTrue(accepted.downloads()[0]["accepted"])

    async def test_profile_storage_state_and_options(self):
        persistent = BrowserSession(user_data_dir="profile-dir")
        await persistent.open("https://example.test/")
        self.playwright.chromium.launch_persistent_context.assert_awaited_once_with(
            "profile-dir", headless=True, service_workers="block", accept_downloads=False
        )
        self.playwright.chromium.launch.assert_not_awaited()
        self.context.set_default_timeout.assert_called_once_with(10000)
        await persistent.close()
        self.browser.close.assert_not_awaited()
        self.playwright.stop.assert_awaited_once()

        self.browser.new_context.reset_mock()
        stored = BrowserSession(storage_state="state.json")
        await stored.open("https://example.test/")
        self.browser.new_context.assert_awaited_once_with(
            service_workers="block", accept_downloads=False, storage_state="state.json"
        )
        await stored.close()

        with self.assertRaises(ValueError):
            BrowserSession(user_data_dir="profile", storage_state="state.json")
        with self.assertRaises(ValueError):
            BrowserSession(user_data_dir="")
        with self.assertRaises(ValueError):
            BrowserSession(storage_state="  ")
        with self.assertRaises(ValueError):
            BrowserSession(timeout_ms=0)
        with self.assertRaises(ValueError):
            BrowserSession(timeout_ms=True)
        with self.assertRaises(ValueError):
            BrowserSession(timeout_ms=120001)
        with self.assertRaises(ValueError):
            BrowserSession(console_limit=0)
        with self.assertRaises(ValueError):
            BrowserSession(accept_downloads="yes")

    async def test_batch_runner(self):
        await self.session.open("https://example.test/")
        results = await self.session.run_batch(
            [
                {"action": "click", "selector": "#a"},
                {"action": "fill", "selector": "#b", "value": "x"},
                {"action": "scroll", "delta_y": 100},
                {"action": "wait_for_selector", "selector": "#b", "state": "attached"},
                {"action": "navigate", "url": "https://example.test/next"},
            ]
        )
        self.assertEqual([result["ok"] for result in results], [True] * 5)
        self.locator.click.assert_awaited_once_with(timeout=10000)
        self.locator.fill.assert_awaited_once_with("x", timeout=10000)

        self.locator.click.reset_mock()
        self.locator.fill.reset_mock()
        self.locator.click.side_effect = RuntimeError("secret")
        results = await self.session.run_batch(
            [
                {"action": "click", "selector": "#a"},
                {"action": "fill", "selector": "#b", "value": "x"},
            ]
        )
        self.assertEqual(
            results,
            [{"index": 0, "action": "click", "ok": False, "error": "Click failed"}],
        )
        self.locator.fill.assert_not_awaited()

        for invalid in (
            [],
            [{}],
            [{"action": "evaluate", "script": "1"}],
            [{"action": "click"}],
            [{"action": "click", "selector": "#a", "extra": 1}],
            ["click"],
            [{"action": "back"}] * 51,
        ):
            with self.assertRaises(ValueError):
                await self.session.run_batch(invalid)
        await self.session.close()

    async def test_failed_open_cleans_up_and_hides_exception(self):
        self.page.goto.side_effect = RuntimeError("secret url")
        with self.assertRaises(BrowserError) as error:
            await self.session.open("https://example.test/")
        self.assertNotIn("secret", str(error.exception))
        self.context.close.assert_awaited_once()
        self.browser.close.assert_awaited_once()
        self.playwright.stop.assert_awaited_once()

    async def test_cleanup_continues_after_failure(self):
        await self.session.open("https://example.test/")
        self.context.close.side_effect = RuntimeError("secret")
        with self.assertRaises(BrowserError) as error:
            await self.session.close()
        self.assertNotIn("secret", str(error.exception))
        self.browser.close.assert_awaited_once()
        self.playwright.stop.assert_awaited_once()

    async def test_open_failure_remains_clear_when_cleanup_fails(self):
        self.page.goto.side_effect = RuntimeError("secret url")
        self.context.close.side_effect = RuntimeError("secret cleanup")
        with self.assertRaisesRegex(
            BrowserError, r"^Failed to open browser session \(RuntimeError\)$"
        ):
            await self.session.open("https://example.test/")
        self.browser.close.assert_awaited_once()
        self.playwright.stop.assert_awaited_once()

    async def test_cancelled_open_cleans_up(self):
        self.page.goto.side_effect = asyncio.CancelledError()
        with self.assertRaises(asyncio.CancelledError):
            await self.session.open("https://example.test/")
        self.context.close.assert_awaited_once()
        self.browser.close.assert_awaited_once()
        self.playwright.stop.assert_awaited_once()

    async def test_cancel_at_each_cleanup_step_is_deferred(self):
        for step in ("context", "browser", "playwright"):
            with self.subTest(step=step):
                session = BrowserSession()
                objects = {name: MagicMock() for name in ("context", "browser", "playwright")}
                started, release = asyncio.Event(), asyncio.Event()

                async def blocked(_started=started, _release=release):
                    _started.set()
                    await _release.wait()

                for name, obj in objects.items():
                    method = "stop" if name == "playwright" else "close"
                    setattr(
                        obj,
                        method,
                        AsyncMock(side_effect=blocked if name == step else None),
                    )
                    setattr(session, "_" + name, obj)
                task = asyncio.create_task(session.close())
                await started.wait()
                task.cancel()
                await asyncio.sleep(0)
                self.assertFalse(task.done())
                self.assertIs(getattr(session, "_" + step), objects[step])
                release.set()
                with self.assertRaises(asyncio.CancelledError):
                    await task
                for name, obj in objects.items():
                    method = "stop" if name == "playwright" else "close"
                    getattr(obj, method).assert_awaited_once()
                    self.assertIsNone(getattr(session, "_" + name))
                await session.close()

    async def test_cleanup_failures_retain_handles_for_retry(self):
        await self.session.open("https://example.test/")
        self.context.close.side_effect = [RuntimeError("private"), None]
        self.browser.close.side_effect = [RuntimeError("private"), None]
        self.playwright.stop.side_effect = [RuntimeError("private"), None]
        with self.assertRaisesRegex(BrowserError, "^Session cleanup failed$"):
            await self.session.close()
        self.assertIs(self.session._context, self.context)
        self.assertIs(self.session._browser, self.browser)
        self.assertIs(self.session._playwright, self.playwright)
        with self.assertRaises(BrowserError):
            await self.session.open("https://example.test/")
        await self.session.close()
        self.assertIsNone(self.session._context)
        self.assertIsNone(self.session._browser)
        self.assertIsNone(self.session._playwright)

    async def test_cancel_with_cleanup_error_retains_handle(self):
        await self.session.open("https://example.test/")
        started, release = asyncio.Event(), asyncio.Event()

        async def fail_after_release():
            started.set()
            await release.wait()
            raise RuntimeError("private")

        self.context.close.side_effect = fail_after_release
        task = asyncio.create_task(self.session.close())
        await started.wait()
        task.cancel()
        release.set()
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertIs(self.session._context, self.context)
        self.context.close.side_effect = None
        await self.session.close()
        self.assertIsNone(self.session._context)


class BrowserIntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def test_local_page_operations(self):
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            self.skipTest("Playwright is not installed")
        async with async_playwright() as playwright:
            try:
                browser = await playwright.chromium.launch()
            except Exception as error:
                if "Executable doesn't exist" in str(error):
                    self.skipTest("Playwright Chromium headless shell is not installed")
                raise
            await browser.close()

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                body = (
                    b'<html><body><h1>Local page</h1><input aria-label="Name">'
                    b'<a href="/next">Next</a><div style="height:2000px"></div>'
                    b"<button>End</button></body></html>"
                )
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        session = BrowserSession()
        try:
            url = f"http://127.0.0.1:{server.server_port}/"
            await session.open(url)
            self.assertIn('textbox "Name"', await session.aria_snapshot())
            await session.click("input")
            await session.press("A")
            self.assertEqual(await session._page.locator("input").input_value(), "A")
            await session.scroll(delta_y=500)
            await session.scroll_into_view("button")
            self.assertGreater(await session._page.evaluate("window.scrollY"), 500)
            await session.navigate(url + "next")
            await session.back()
            self.assertEqual(session._page.url, url)

            await session.wait_for_selector("button")
            await session.wait_for_text("End")
            await session.wait_for_url(url)

            await session._page.evaluate("console.warn('hello-console')")
            self.assertTrue(
                any(
                    "hello-console" in entry["text"]
                    for entry in session.console_messages(level="warning")
                )
            )

            await session._page.evaluate("alert('hello-dialog')")
            self.assertIn("hello-dialog", [entry["message"] for entry in session.dialog_history()])
            self.assertIsNone(session.pending_dialog())

            self.assertEqual(len(await session.tabs()), 1)
            self.assertEqual(session.current_url(), url)
            self.assertIsInstance(await session.current_title(), str)
            index = await session.new_tab(url + "next")
            self.assertEqual(index, 1)
            self.assertEqual(len(await session.tabs()), 2)
            await session.select_tab(0)
            await session.close_tab(1)
            self.assertEqual(len(await session.tabs()), 1)

            with tempfile.TemporaryDirectory() as directory:
                state = pathlib.Path(directory) / "state.json"
                await session._context.storage_state(path=str(state))
                self.assertTrue(state.exists())
                await session.close()
                stored = BrowserSession(storage_state=str(state))
                try:
                    await stored.open(url)
                    self.assertEqual(stored.current_url(), url)
                finally:
                    await stored.close()
        finally:
            await session.close()
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    unittest.main()
