"""Owned Playwright browser session; ephemeral by default, persistent by request.

The session owns its browser/context and never attaches to an existing user
profile unless a ``user_data_dir`` is passed explicitly. HTTP(S) is allowed,
including local addresses; this is not a network sandbox. Downloads are
cancelled unless ``accept_downloads=True``. Page text, console output,
snapshots and screenshots can contain sensitive data.
"""

import asyncio
import contextlib
from collections import deque
from urllib.parse import urlsplit

_DEFAULT_TIMEOUT_MS = 10_000
_MAX_TIMEOUT_MS = 120_000
_DEFAULT_CONSOLE_LIMIT = 200
_MAX_CONSOLE_LIMIT = 1_000
_MAX_TEXT = 2_000
_MAX_TABS = 50
_MAX_DOWNLOADS = 50
_MAX_DIALOGS = 50
_MAX_BATCH_STEPS = 50
_CONSOLE_LEVELS = {"debug": 0, "info": 1, "warning": 2, "error": 3}
_CONSOLE_TYPES = {
    "assert": "error",
    "error": "error",
    "warning": "warning",
    "debug": "debug",
    "trace": "debug",
}
_DIALOG_POLICIES = frozenset({"dismiss", "hold"})
_WAIT_STATES = frozenset({"attached", "detached", "visible", "hidden"})

# action -> (allowed argument names, required argument names)
_BATCH_ACTIONS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "navigate": (("url",), ("url",)),
    "back": ((), ()),
    "click": (("selector",), ("selector",)),
    "fill": (("selector", "value"), ("selector", "value")),
    "press": (("key",), ("key",)),
    "scroll": (("delta_x", "delta_y"), ()),
    "scroll_into_view": (("selector",), ("selector",)),
    "wait_for_selector": (("selector", "state", "timeout_ms"), ("selector",)),
    "wait_for_text": (("text", "selector", "timeout_ms"), ("text",)),
    "wait_for_url": (("url", "timeout_ms"), ("url",)),
    "select_tab": (("index",), ("index",)),
}


class BrowserError(RuntimeError):
    """An operation failed without exposing browser or page details."""


def _http_url(value: str) -> bool:
    if not isinstance(value, str) or not value or value != value.strip():
        return False
    if any(ord(char) < 33 or ord(char) == 127 for char in value):
        return False
    try:
        url = urlsplit(value)
        return (
            url.scheme.lower() in {"http", "https"}
            and bool(url.hostname)
            and url.username is None
            and url.password is None
            and (url.port is None or 0 < url.port < 65536)
        )
    except ValueError:
        return False


def _selector(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("A non-empty selector is required")
    return value


def _bounded_text(value, limit: int = _MAX_TEXT) -> str:
    return str(value)[:limit]


def _bounded_int(value: int, name: str, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= maximum:
        raise ValueError(f"{name} must be an integer between 1 and {maximum}")
    return value


def _optional_timeout(value: int | None, default: int) -> int:
    if value is None:
        return default
    return _bounded_int(value, "timeout_ms", _MAX_TIMEOUT_MS)


def _path_arg(value: str, name: str) -> str:
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise ValueError(f"{name} must be a non-empty path string")
    return value


class BrowserSession:
    """An independently launched browser and its owned context.

    By default the context is fresh and in-memory. ``user_data_dir`` starts a
    persistent profile instead, and ``storage_state`` loads saved cookies and
    origin storage into the fresh context; both are opt-in. Snapshot,
    screenshot, console and dialog data contain page content and must be
    treated as sensitive.
    """

    def __init__(
        self,
        *,
        timeout_ms: int = _DEFAULT_TIMEOUT_MS,
        console_limit: int = _DEFAULT_CONSOLE_LIMIT,
        dialog_policy: str = "dismiss",
        accept_downloads: bool = False,
        user_data_dir: str | None = None,
        storage_state: str | None = None,
    ) -> None:
        self._timeout_ms = _bounded_int(timeout_ms, "timeout_ms", _MAX_TIMEOUT_MS)
        self._console_limit = _bounded_int(console_limit, "console_limit", _MAX_CONSOLE_LIMIT)
        if dialog_policy not in _DIALOG_POLICIES:
            raise ValueError("dialog_policy must be 'dismiss' or 'hold'")
        if not isinstance(accept_downloads, bool):
            raise ValueError("accept_downloads must be a boolean")
        if user_data_dir is not None:
            user_data_dir = _path_arg(user_data_dir, "user_data_dir")
        if storage_state is not None:
            storage_state = _path_arg(storage_state, "storage_state")
        if user_data_dir is not None and storage_state is not None:
            raise ValueError("user_data_dir and storage_state are mutually exclusive")
        self._dialog_policy = dialog_policy
        self._accept_downloads = accept_downloads
        self._user_data_dir = user_data_dir
        self._storage_state = storage_state
        self._console: deque[dict] = deque(maxlen=self._console_limit)
        self._dialogs: deque[dict] = deque(maxlen=_MAX_DIALOGS)
        self._downloads: deque[dict] = deque(maxlen=_MAX_DOWNLOADS)
        self._pending_dialog = None
        self._pending_dialog_record: dict | None = None
        self._tasks: set[asyncio.Task] = set()
        self._playwright = None
        self._browser = None
        self._context = None
        self._page = None
        self._opening = False
        self._cleanup_task = None

    async def open(self, url: str, *, headless: bool = True) -> None:
        if not _http_url(url):
            raise ValueError("Only HTTP(S) URLs without credentials are allowed")
        if not isinstance(headless, bool):
            raise ValueError("headless must be a boolean")
        if self._opening or any(
            obj is not None
            for obj in (
                self._playwright,
                self._browser,
                self._context,
                self._cleanup_task,
            )
        ):
            raise BrowserError("Session is already open")
        self._opening = True
        try:
            from playwright.async_api import async_playwright

            self._console.clear()
            self._dialogs.clear()
            self._downloads.clear()
            self._pending_dialog = None
            self._pending_dialog_record = None
            self._playwright = await async_playwright().start()
            if self._user_data_dir is not None:
                self._context = await self._playwright.chromium.launch_persistent_context(
                    self._user_data_dir,
                    headless=headless,
                    service_workers="block",
                    accept_downloads=self._accept_downloads,
                )
            else:
                self._browser = await self._playwright.chromium.launch(headless=headless)
                options: dict[str, object] = {
                    "service_workers": "block",
                    "accept_downloads": self._accept_downloads,
                }
                if self._storage_state is not None:
                    options["storage_state"] = self._storage_state
                self._context = await self._browser.new_context(**options)
            await self._context.route("**/*", self._filter_request)
            self._context.set_default_timeout(self._timeout_ms)
            self._context.set_default_navigation_timeout(self._timeout_ms)
            self._page = await self._context.new_page()
            self._attach_page(self._page)
            self._context.on("page", self._on_new_page)
            await self._page.goto(url, wait_until="domcontentloaded", timeout=self._timeout_ms)
        except BaseException as error:
            try:
                await self.close()
            except BrowserError:
                pass
            if not isinstance(error, Exception):
                raise
            detail = type(error).__name__
            raise BrowserError(f"Failed to open browser session ({detail})") from error
        finally:
            self._opening = False

    @staticmethod
    async def _filter_request(route) -> None:
        if _http_url(route.request.url):
            await route.continue_()
        else:
            await route.abort()

    # -- event capture ---------------------------------------------------

    def _attach_page(self, page) -> None:
        page.on("console", self._on_console)
        page.on("pageerror", self._on_pageerror)
        page.on("dialog", self._on_dialog)
        page.on("download", self._on_download)

    def _on_new_page(self, page) -> None:
        self._attach_page(page)
        self._page = page

    def _on_console(self, message) -> None:
        try:
            location = message.location or {}
            entry = {
                "type": _bounded_text(message.type, 32),
                "text": _bounded_text(message.text),
                "url": _bounded_text(location.get("url", ""), 512),
                "line": location.get("lineNumber"),
                "column": location.get("columnNumber"),
            }
        except Exception:
            return
        entry["level"] = _CONSOLE_TYPES.get(entry["type"], "info")
        self._console.append(entry)

    def _on_pageerror(self, error) -> None:
        self._console.append(
            {
                "type": "pageerror",
                "level": "error",
                "text": _bounded_text(error),
                "url": "",
                "line": None,
                "column": None,
            }
        )

    def _on_dialog(self, dialog) -> None:
        try:
            record = {
                "type": _bounded_text(dialog.type, 32),
                "message": _bounded_text(dialog.message),
                "default_value": _bounded_text(dialog.default_value, 512),
            }
        except Exception:
            record = {"type": "unknown", "message": "", "default_value": ""}
        self._dialogs.append(record)
        if self._dialog_policy == "hold":
            self._pending_dialog = dialog
            self._pending_dialog_record = record
            return
        self._pending_dialog = None
        self._pending_dialog_record = None
        self._spawn(dialog.dismiss())

    def _on_download(self, download) -> None:
        try:
            entry = {
                "url": _bounded_text(download.url, 2048),
                "suggested_filename": _bounded_text(download.suggested_filename, 256),
                "accepted": self._accept_downloads,
            }
        except Exception:
            return
        self._downloads.append(entry)
        if not self._accept_downloads:
            self._spawn(download.cancel())

    def _spawn(self, coroutine) -> None:
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            with contextlib.suppress(Exception):
                coroutine.close()
            return
        task = loop.create_task(self._quiet(coroutine))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    @staticmethod
    async def _quiet(coroutine) -> None:
        try:
            await coroutine
        except Exception:
            # Event-driven housekeeping must never break the page event loop.
            return

    # -- readers ---------------------------------------------------------

    def console_messages(self, *, level: str = "info", limit: int | None = None) -> list[dict]:
        """Return captured console and page-error entries at or above ``level``."""
        if level not in _CONSOLE_LEVELS:
            raise ValueError("level must be one of debug, info, warning or error")
        if limit is not None:
            _bounded_int(limit, "limit", self._console_limit)
        threshold = _CONSOLE_LEVELS[level]
        entries = [
            dict(entry)
            for entry in self._console
            if _CONSOLE_LEVELS.get(entry["level"], 1) >= threshold
        ]
        return entries[-limit:] if limit is not None else entries

    def dialog_history(self, *, limit: int | None = None) -> list[dict]:
        """Return recorded dialogs, oldest first; messages are bounded."""
        if limit is not None:
            _bounded_int(limit, "limit", _MAX_DIALOGS)
        entries = [dict(entry) for entry in self._dialogs]
        return entries[-limit:] if limit is not None else entries

    def pending_dialog(self) -> dict | None:
        """Return the held dialog's record, or None when no dialog is pending."""
        if self._pending_dialog_record is None:
            return None
        return dict(self._pending_dialog_record)

    def downloads(self, *, limit: int | None = None) -> list[dict]:
        """Return recorded download attempts, oldest first."""
        if limit is not None:
            _bounded_int(limit, "limit", _MAX_DOWNLOADS)
        entries = [dict(entry) for entry in self._downloads]
        return entries[-limit:] if limit is not None else entries

    # -- dialogs ---------------------------------------------------------

    async def handle_dialog(self, *, accept: bool = True, prompt_text: str | None = None) -> None:
        """Answer the pending dialog when ``dialog_policy='hold'``."""
        if not isinstance(accept, bool):
            raise ValueError("accept must be a boolean")
        if prompt_text is not None and not isinstance(prompt_text, str):
            raise ValueError("prompt_text must be a string")
        if prompt_text is not None and not accept:
            raise ValueError("prompt_text requires accept=True")
        dialog = self._pending_dialog
        if dialog is None:
            raise BrowserError("No pending dialog")
        self._pending_dialog = None
        self._pending_dialog_record = None
        try:
            if accept:
                if prompt_text is None:
                    await dialog.accept()
                else:
                    await dialog.accept(prompt_text)
            else:
                await dialog.dismiss()
        except Exception:
            raise BrowserError("Dialog handling failed") from None

    # -- waits -----------------------------------------------------------

    async def wait_for_selector(
        self, selector: str, *, state: str = "visible", timeout_ms: int | None = None
    ) -> None:
        selector = _selector(selector)
        if state not in _WAIT_STATES:
            raise ValueError("state must be attached, detached, visible or hidden")
        timeout = _optional_timeout(timeout_ms, self._timeout_ms)
        page = self._active_page()
        try:
            await page.wait_for_selector(selector, state=state, timeout=timeout)
        except Exception:
            raise BrowserError("Wait for selector failed") from None

    async def wait_for_text(
        self, text: str, *, selector: str = "body", timeout_ms: int | None = None
    ) -> None:
        if not isinstance(text, str) or not text:
            raise ValueError("A non-empty text is required")
        selector = _selector(selector)
        timeout = _optional_timeout(timeout_ms, self._timeout_ms)
        page = self._active_page()
        try:
            from playwright.async_api import expect

            await expect(page.locator(selector)).to_contain_text(text, timeout=timeout)
        except Exception:
            raise BrowserError("Wait for text failed") from None

    async def wait_for_url(self, url: str, *, timeout_ms: int | None = None) -> None:
        if (
            not isinstance(url, str)
            or not url
            or len(url) > 2048
            or any(ord(char) < 32 or ord(char) == 127 for char in url)
        ):
            raise ValueError("url must be a non-empty pattern of at most 2048 characters")
        timeout = _optional_timeout(timeout_ms, self._timeout_ms)
        page = self._active_page()
        try:
            await page.wait_for_url(url, timeout=timeout)
        except Exception:
            raise BrowserError("Wait for URL failed") from None

    # -- tabs ------------------------------------------------------------

    def _pages(self) -> list:
        context = self._context
        if context is None:
            raise BrowserError("Session is not open")
        try:
            pages = [page for page in context.pages if not page.is_closed()]
        except Exception:
            raise BrowserError("Reading tabs failed") from None
        return pages[:_MAX_TABS]

    def _tab_index(self, page) -> int:
        pages = self._pages()
        try:
            return pages.index(page)
        except ValueError:
            raise BrowserError("Tab is not available") from None

    async def tabs(self) -> list[dict]:
        """Return open tabs as index, url, title and current entries."""
        result = []
        for index, page in enumerate(self._pages()):
            try:
                title = _bounded_text(await page.title(), 512)
            except Exception:
                title = ""
            result.append(
                {
                    "index": index,
                    "url": _bounded_text(page.url, 2048),
                    "title": title,
                    "current": page is self._page,
                }
            )
        return result

    def current_url(self) -> str:
        return _bounded_text(self._active_page().url, 2048)

    async def current_title(self) -> str:
        page = self._active_page()
        try:
            return _bounded_text(await page.title(), 512)
        except Exception:
            raise BrowserError("Title read failed") from None

    async def select_tab(self, index: int) -> None:
        if isinstance(index, bool) or not isinstance(index, int):
            raise ValueError("index must be an integer")
        pages = self._pages()
        if not 0 <= index < len(pages):
            raise BrowserError("Tab index out of range")
        self._page = pages[index]

    async def new_tab(self, url: str | None = None) -> int:
        """Open a tab, optionally navigate it, and make it current."""
        if url is not None and not _http_url(url):
            raise ValueError("Only HTTP(S) URLs without credentials are allowed")
        context = self._context
        if context is None:
            raise BrowserError("Session is not open")
        try:
            page = await context.new_page()
        except Exception:
            raise BrowserError("Opening a tab failed") from None
        self._page = page
        if url is not None:
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=self._timeout_ms)
            except Exception:
                with contextlib.suppress(Exception):
                    await page.close()
                raise BrowserError("Navigation failed") from None
        return self._tab_index(page)

    async def close_tab(self, index: int | None = None) -> None:
        """Close a tab by index, or the current tab when omitted."""
        if index is not None and (isinstance(index, bool) or not isinstance(index, int)):
            raise ValueError("index must be an integer")
        pages = self._pages()
        if not pages:
            raise BrowserError("No tabs to close")
        if index is None:
            if self._page not in pages:
                raise BrowserError("No active tab")
            index = pages.index(self._page)
        if not 0 <= index < len(pages):
            raise BrowserError("Tab index out of range")
        page = pages[index]
        try:
            await page.close()
        except Exception:
            raise BrowserError("Closing a tab failed") from None
        if page is self._page:
            remaining = self._pages()
            self._page = remaining[-1] if remaining else None

    # -- batch runner ----------------------------------------------------

    @staticmethod
    def _batch_step(step, index: int) -> tuple[str, dict]:
        if not isinstance(step, dict):
            raise ValueError(f"step {index} must be an object")
        action = step.get("action")
        if not isinstance(action, str) or action not in _BATCH_ACTIONS:
            raise ValueError(f"step {index} has an unknown action")
        allowed, required = _BATCH_ACTIONS[action]
        unknown = sorted(set(step) - {"action", *allowed})
        if unknown:
            raise ValueError(f"step {index} has unsupported arguments")
        if any(name not in step for name in required):
            raise ValueError(f"step {index} is missing required arguments")
        return action, {name: step[name] for name in allowed if name in step}

    async def run_batch(self, steps: list[dict]) -> list[dict]:
        """Run whitelisted actions in order, halting at the first failure.

        Each result reports ``index``, ``action``, ``ok`` and, on failure,
        a bounded ``error`` message. Malformed steps raise ValueError before
        any action runs.
        """
        if not isinstance(steps, list) or not 1 <= len(steps) <= _MAX_BATCH_STEPS:
            raise ValueError(f"steps must be a list of 1 to {_MAX_BATCH_STEPS} objects")
        prepared = [self._batch_step(step, index) for index, step in enumerate(steps)]
        results = []
        for index, (action, arguments) in enumerate(prepared):
            try:
                await getattr(self, action)(**arguments)
            except Exception as error:
                results.append({"index": index, "action": action, "ok": False, "error": str(error)})
                break
            results.append({"index": index, "action": action, "ok": True})
        return results

    # -- page operations -------------------------------------------------

    def _active_page(self):
        if self._page is None:
            raise BrowserError("Session is not open")
        return self._page

    async def navigate(self, url: str) -> None:
        if not _http_url(url):
            raise ValueError("Only HTTP(S) URLs without credentials are allowed")
        page = self._active_page()
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=self._timeout_ms)
        except Exception:
            raise BrowserError("Navigation failed") from None

    async def back(self) -> None:
        page = self._active_page()
        try:
            await page.go_back(wait_until="domcontentloaded", timeout=self._timeout_ms)
        except Exception:
            raise BrowserError("Back navigation failed") from None

    async def aria_snapshot(self, selector: str = "body", *, max_chars: int = 4000) -> str:
        selector = _selector(selector)
        if (
            isinstance(max_chars, bool)
            or not isinstance(max_chars, int)
            or not 1 <= max_chars <= 20000
        ):
            raise ValueError("max_chars must be an integer between 1 and 20000")
        page = self._active_page()
        try:
            return (await page.locator(selector).aria_snapshot(timeout=self._timeout_ms))[
                :max_chars
            ]
        except Exception:
            raise BrowserError("ARIA snapshot failed") from None

    async def press(self, key: str) -> None:
        if (
            not isinstance(key, str)
            or not key
            or len(key) > 100
            or any(ord(c) < 32 or ord(c) == 127 for c in key)
        ):
            raise ValueError("key must be a non-empty key expression of at most 100 characters")
        page = self._active_page()
        try:
            await page.keyboard.press(key)
        except Exception:
            raise BrowserError("Key press failed") from None

    async def scroll(self, delta_x: int = 0, delta_y: int = 0) -> None:
        if any(
            isinstance(n, bool) or not isinstance(n, int) or not -2000 <= n <= 2000
            for n in (delta_x, delta_y)
        ):
            raise ValueError("scroll deltas must be integers between -2000 and 2000")
        page = self._active_page()
        try:
            await page.mouse.wheel(delta_x, delta_y)
        except Exception:
            raise BrowserError("Scroll failed") from None

    async def scroll_into_view(self, selector: str) -> None:
        selector = _selector(selector)
        page = self._active_page()
        try:
            await page.locator(selector).scroll_into_view_if_needed(timeout=self._timeout_ms)
        except Exception:
            raise BrowserError("Scroll into view failed") from None

    async def snapshot(self, *, max_chars: int = 4000) -> str:
        if (
            isinstance(max_chars, bool)
            or not isinstance(max_chars, int)
            or not 1 <= max_chars <= 20000
        ):
            raise ValueError("max_chars must be an integer between 1 and 20000")
        page = self._active_page()
        try:
            text = await page.locator("body").inner_text(timeout=self._timeout_ms)
            return " ".join(text.split())[:max_chars]
        except Exception:
            raise BrowserError("Snapshot failed") from None

    async def screenshot(self) -> bytes:
        page = self._active_page()
        try:
            return await page.screenshot(type="png", timeout=self._timeout_ms)
        except Exception:
            raise BrowserError("Screenshot failed") from None

    async def click(self, selector: str) -> None:
        selector = _selector(selector)
        page = self._active_page()
        try:
            await page.locator(selector).click(timeout=self._timeout_ms)
        except Exception:
            raise BrowserError("Click failed") from None

    async def fill(self, selector: str, value: str) -> None:
        selector = _selector(selector)
        if not isinstance(value, str):
            raise ValueError("value must be a string")
        page = self._active_page()
        try:
            await page.locator(selector).fill(value, timeout=self._timeout_ms)
        except Exception:
            raise BrowserError("Fill failed") from None

    # -- lifecycle -------------------------------------------------------

    async def close(self) -> None:
        self._page = None
        self._pending_dialog = None
        self._pending_dialog_record = None
        if self._cleanup_task is None:
            self._cleanup_task = asyncio.create_task(self._cleanup())
        task = self._cleanup_task
        cancelled = False
        while not task.done():
            try:
                await asyncio.shield(task)
            except asyncio.CancelledError:
                cancelled = True
        try:
            failed = task.result()
        except asyncio.CancelledError:
            if self._cleanup_task is task:
                self._cleanup_task = None
            if cancelled:
                raise
            raise BrowserError("Session cleanup failed") from None
        if self._cleanup_task is task:
            self._cleanup_task = None
        if cancelled:
            raise asyncio.CancelledError
        if failed:
            raise BrowserError("Session cleanup failed") from None

    async def _cleanup(self) -> bool:
        failed = False
        for attribute, method in (
            ("_context", "close"),
            ("_browser", "close"),
            ("_playwright", "stop"),
        ):
            obj = getattr(self, attribute)
            if obj is not None:
                try:
                    await getattr(obj, method)()
                except Exception:
                    failed = True
                else:
                    setattr(self, attribute, None)
        return failed
