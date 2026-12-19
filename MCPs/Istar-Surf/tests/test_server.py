import asyncio
import base64
import io
import os
import sys
import tempfile
import threading
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from PIL import Image as PILImage

from istar_surf import guard as guard_module
from istar_surf import recording, server

_ORIGINAL_WINDOW_IDENTITY = guard_module.Guard._window_identity


class StdioTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        os.environ["ISTAR_SURF_AUTO_APPROVE"] = "1"
        os.environ["ISTAR_SURF_DATA_DIR"] = tempfile.mkdtemp(prefix="istar-surf-test-")
        # Each test gets its own event loop; an asyncio.Lock binds to the
        # first loop that uses it, so reset the module lock per test.
        server.desktop_lock = asyncio.Lock()
        guard_module.reset_guard()
        guard_module.Guard._window_identity = staticmethod(
            lambda hwnd: (4242, "Test Window", "test.exe")
        )

    def tearDown(self):
        guard_module.Guard._window_identity = _ORIGINAL_WINDOW_IDENTITY
        os.environ.pop("ISTAR_SURF_AUTO_APPROVE", None)
        os.environ.pop("ISTAR_SURF_DATA_DIR", None)
        guard_module.reset_guard()

    async def test_desktop_worker_does_not_block_loop_or_unlock_on_cancel(self):
        started = threading.Event()
        release = threading.Event()
        calls = []

        def hold():
            started.set()
            release.wait(2)
            calls.append("released")

        first = asyncio.create_task(server._desktop_call(hold))
        self.assertTrue(await asyncio.to_thread(started.wait, 1))
        first.cancel()
        second = asyncio.create_task(server._desktop_call(lambda: calls.append("second")))
        await asyncio.sleep(0.02)
        self.assertEqual(calls, [])
        release.set()
        with self.assertRaises(asyncio.CancelledError):
            await first
        await second
        self.assertEqual(calls, ["released", "second"])

    async def test_desktop_worker_keeps_lock_after_a_second_cancel(self):
        started = threading.Event()
        release = threading.Event()
        calls = []

        def hold():
            started.set()
            release.wait(2)
            calls.append("released")

        first = asyncio.create_task(server._desktop_call(hold))
        self.assertTrue(await asyncio.to_thread(started.wait, 1))
        first.cancel()
        await asyncio.sleep(0.01)
        first.cancel()
        second = asyncio.create_task(server._desktop_call(lambda: calls.append("second")))
        await asyncio.sleep(0.02)
        self.assertEqual(calls, [])
        release.set()
        with self.assertRaises(asyncio.CancelledError):
            await first
        await second
        self.assertEqual(calls, ["released", "second"])

    async def test_stdio_image_and_targeted_actions(self):
        # Stub OS input in the child, while exercising the actual MCP transport.
        script = """
import os
import tempfile
os.environ["ISTAR_SURF_AUTO_APPROVE"] = "1"
os.environ["ISTAR_SURF_DATA_DIR"] = tempfile.mkdtemp(prefix="istar-surf-child-")
from PIL import Image
from istar_surf import server
from istar_surf import guard as guard_module
guard_module.Guard._window_identity = staticmethod(lambda hwnd: (4242, "Test Window", "test.exe"))
class Desktop:
    def __init__(self, is_active=None):
        self.is_active = is_active
    def focus_window(self, hwnd):
        assert hwnd == 42
    def press_key(self, hwnd, key, duration):
        assert (hwnd, key, duration) == (42, "A", 0.05)
    def press_keys(self, hwnd, keys, duration):
        assert (hwnd, keys, duration) == (42, ["CTRL", "A"], 0.05)
    def screenshot(self, hwnd):
        assert hwnd == 42
        return Image.new("RGB", (2, 3))
server.Desktop = Desktop
server.show_indicator = lambda *args, **kwargs: type("Indicator", (), {"complete": lambda self: None, "close": lambda self: None})()
server.main()
"""
        params = StdioServerParameters(
            command=sys.executable,
            args=["-c", script],
            env={
                "ISTAR_SURF_AUTO_APPROVE": "1",
                "ISTAR_SURF_DATA_DIR": tempfile.mkdtemp(prefix="istar-surf-child-"),
            },
        )
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                for name, args in (
                    ("focus_window", {"hwnd": 42}),
                    ("desktop_press_key", {"hwnd": 42, "key": "A"}),
                    ("desktop_press_keys", {"hwnd": 42, "keys": ["CTRL", "A"]}),
                ):
                    result = await session.call_tool(name, args)
                    self.assertFalse(result.isError)
                result = await session.call_tool("desktop_screenshot", {"hwnd": 42})
                self.assertFalse(result.isError)
                image = result.content[0]
                self.assertEqual((image.type, image.mimeType), ("image", "image/png"))
                self.assertEqual(
                    PILImage.open(io.BytesIO(base64.b64decode(image.data))).size, (2, 3)
                )

    async def test_initialize_list_and_call_errors(self):
        params = StdioServerParameters(command=sys.executable, args=["-m", "istar_surf.server"])
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                initialized = await session.initialize()
                self.assertEqual(initialized.serverInfo.name, "IstarSurf")
                self.assertIn("physical global", initialized.instructions)
                resource = await session.read_resource("istar-surf://guide")
                self.assertIn("focus", resource.contents[0].text.lower())
                prompts = await session.list_prompts()
                self.assertIn("computer_use_workflow", {p.name for p in prompts.prompts})
                listed = await session.list_tools()
                names = {tool.name for tool in listed.tools}
                self.assertTrue(
                    {
                        "list_windows",
                        "focus_window",
                        "desktop_screenshot",
                        "desktop_click",
                        "desktop_press_key",
                        "desktop_press_keys",
                        "desktop_show_indicator",
                        "desktop_capture_window",
                        "desktop_move",
                        "desktop_scroll",
                        "desktop_drag",
                        "inspect_media",
                        "media_frame",
                        "media_audio_statistics",
                        "browser_aria_snapshot",
                        "browser_press",
                        "browser_back",
                        "browser_scroll",
                        "desktop_type_text",
                        "browser_open",
                        "browser_close",
                        "browser_screenshot",
                        "control_request",
                        "control_revoke",
                        "control_stop",
                        "control_resume",
                        "control_status",
                        "uia_observe",
                        "uia_invoke",
                        "uia_set_value",
                        "uia_toggle",
                        "media_compare_frames",
                        "media_audio_profile",
                    }
                    <= names
                )
                result = await session.call_tool("browser_close", {})
                self.assertFalse(result.isError)
                self.assertIn("closed", result.content[0].text)
                result = await session.call_tool("browser_snapshot", {})
                self.assertTrue(result.isError)
                self.assertIn("not open", result.content[0].text)
                result = await session.call_tool("browser_open", {"url": "file:///secret"})
                self.assertTrue(result.isError)
                self.assertIn("HTTP(S)", result.content[0].text)
                result = await session.call_tool("desktop_click", {"hwnd": 1})
                self.assertTrue(result.isError)

    async def test_active_predicate_and_make_desktop_reflect_stop(self):
        guard = guard_module.get_guard()
        result = guard.request(123, ["input"])
        self.assertTrue(result["approved"])
        predicate = server._active_predicate("input")
        self.assertTrue(predicate(123))
        self.assertFalse(predicate(999))
        with patch.object(server, "Desktop") as desktop_cls:
            server._make_desktop("input")
        passed = desktop_cls.call_args.kwargs["is_active"]
        self.assertTrue(passed(123))
        guard.stop()
        self.assertFalse(predicate(123))
        self.assertFalse(passed(123))

    def test_safe_text_strips_controls_and_bounds(self):
        self.assertEqual(server._safe_text("  a\x1b[31m b\u202e c  "), "a[31m b c")
        self.assertIsNone(server._safe_text(None))
        self.assertIsNone(server._safe_text(" \x00\x1b\u2066 "))
        self.assertEqual(len(server._safe_text("x" * 500)), 200)
        self.assertEqual(len(server._safe_text("x" * 500, limit=10)), 10)

    async def test_tool_schemas_are_narrowed_and_annotated(self):
        tools = {tool.name: tool for tool in await server.server.list_tools()}
        self.assertEqual(len(tools), 59)
        self.assertEqual(
            set(tools),
            {
                "browser_aria_snapshot",
                "browser_back",
                "browser_click",
                "browser_close",
                "browser_close_tab",
                "browser_console_messages",
                "browser_current_title",
                "browser_current_url",
                "browser_dialogs",
                "browser_fill",
                "browser_handle_dialog",
                "browser_navigate",
                "browser_new_tab",
                "browser_open",
                "browser_press",
                "browser_run_batch",
                "browser_scroll",
                "browser_scroll_into_view",
                "browser_select_tab",
                "browser_screenshot",
                "browser_snapshot",
                "browser_tabs",
                "browser_wait_for_selector",
                "browser_wait_for_text",
                "browser_wait_for_url",
                "control_request",
                "control_resume",
                "control_revoke",
                "control_status",
                "control_stop",
                "desktop_capture_window",
                "desktop_click",
                "desktop_drag",
                "desktop_move",
                "desktop_press_key",
                "desktop_press_keys",
                "desktop_screenshot",
                "desktop_scroll",
                "desktop_show_indicator",
                "desktop_type_text",
                "focus_window",
                "inspect_media",
                "list_windows",
                "media_audio_profile",
                "media_audio_statistics",
                "media_compare_frames",
                "media_frame",
                "surf_recording_info",
                "surf_recording_replay_dry",
                "uia_check",
                "uia_collapse",
                "uia_expand",
                "uia_invoke",
                "uia_observe",
                "uia_scroll",
                "uia_select",
                "uia_set_value",
                "uia_toggle",
                "uia_wait_for",
            },
        )
        for name, tool in tools.items():
            with self.subTest(tool=name):
                self.assertIsNotNone(tool.annotations)
        self.assertTrue(tools["list_windows"].annotations.readOnlyHint)
        self.assertTrue(tools["media_frame"].annotations.readOnlyHint)
        self.assertFalse(tools["desktop_type_text"].annotations.readOnlyHint)
        self.assertTrue(tools["browser_open"].annotations.openWorldHint)
        self.assertFalse(tools["control_request"].annotations.idempotentHint)
        request = tools["control_request"].inputSchema["properties"]
        self.assertEqual(request["capabilities"]["items"]["enum"], ["focus", "capture", "input"])
        self.assertEqual(request["capabilities"]["minItems"], 1)
        self.assertEqual(request["ttl_seconds"]["maximum"], 3600)
        self.assertIsNone(request["timeout_seconds"]["default"])
        self.assertEqual(
            tools["desktop_click"].inputSchema["properties"]["button"]["enum"],
            ["left", "right", "middle"],
        )
        self.assertEqual(
            tools["browser_snapshot"].inputSchema["properties"]["max_chars"]["maximum"],
            20000,
        )
        self.assertIsNotNone(tools["list_windows"].outputSchema)
        self.assertIn("grants", tools["control_status"].outputSchema["properties"])

    async def test_new_browser_tools_are_annotated_and_narrowed(self):
        tools = {tool.name: tool for tool in await server.server.list_tools()}
        for name in (
            "browser_console_messages",
            "browser_dialogs",
            "browser_wait_for_selector",
            "browser_wait_for_text",
            "browser_wait_for_url",
            "browser_tabs",
            "browser_current_url",
            "browser_current_title",
        ):
            with self.subTest(tool=name):
                self.assertTrue(tools[name].annotations.readOnlyHint)
                self.assertTrue(tools[name].annotations.openWorldHint)
        for name in ("browser_handle_dialog", "browser_run_batch"):
            with self.subTest(tool=name):
                self.assertFalse(tools[name].annotations.readOnlyHint)
        self.assertTrue(tools["browser_run_batch"].annotations.destructiveHint)
        self.assertFalse(tools["browser_select_tab"].annotations.readOnlyHint)
        self.assertFalse(tools["browser_close_tab"].annotations.readOnlyHint)
        self.assertEqual(
            tools["browser_wait_for_selector"].inputSchema["properties"]["state"]["enum"],
            ["attached", "detached", "visible", "hidden"],
        )
        self.assertEqual(
            tools["browser_console_messages"].inputSchema["properties"]["level"]["enum"],
            ["debug", "info", "warning", "error"],
        )
        self.assertEqual(
            tools["browser_run_batch"].inputSchema["properties"]["steps"]["maxItems"], 50
        )
        self.assertEqual(
            tools["browser_select_tab"].inputSchema["properties"]["index"]["maximum"], 49
        )

    async def test_new_uia_tools_are_annotated_and_narrowed(self):
        tools = {tool.name: tool for tool in await server.server.list_tools()}
        self.assertTrue(tools["uia_wait_for"].annotations.readOnlyHint)
        for name in ("uia_select", "uia_expand", "uia_collapse", "uia_check", "uia_scroll"):
            with self.subTest(tool=name):
                self.assertFalse(tools[name].annotations.readOnlyHint)
                self.assertTrue(tools[name].annotations.destructiveHint)
        self.assertEqual(
            tools["uia_scroll"].inputSchema["properties"]["direction"]["enum"],
            ["up", "down", "left", "right", "into_view"],
        )
        self.assertEqual(
            tools["uia_scroll"].inputSchema["properties"]["amount"]["enum"],
            ["small", "large"],
        )
        control_type = tools["uia_observe"].inputSchema["properties"]["control_type"]
        integer_branch = next(
            branch for branch in control_type["anyOf"] if branch.get("type") == "integer"
        )
        self.assertEqual((integer_branch["minimum"], integer_branch["maximum"]), (50000, 60000))

    async def test_control_request_forwards_timeout_and_sanitizes_title(self):
        os.environ.pop("ISTAR_SURF_AUTO_APPROVE", None)
        guard_module.reset_guard()
        seen = {}

        def fake_ask(self, exe, title, pid, caps, timeout):
            seen["timeout"] = timeout
            return False, "timeout"

        with (
            patch.object(guard_module.Guard, "_ask", fake_ask),
            patch.object(server, "_target_title", return_value="win\x1b\u202e title"),
            patch.object(server, "_publish_status") as published,
        ):
            result = await server.control_request(
                hwnd=42, capabilities=["input"], timeout_seconds=5
            )
        self.assertFalse(result["approved"])
        self.assertEqual(result["reason"], "timeout")
        self.assertEqual(seen["timeout"], 5.0)
        self.assertEqual(result["title"], "win title")
        self.assertEqual(published.call_count, 2)

    async def test_control_revoke_validates_hwnd(self):
        for hwnd in (True, 0, -1):
            with self.subTest(hwnd=hwnd), self.assertRaises(ValueError):
                await server.control_revoke(hwnd)
        self.assertEqual(await server.control_revoke(7), {"revoked": 7})
        self.assertEqual(await server.control_revoke(), {"revoked": "all"})

    async def test_control_status_sanitizes_grant_titles(self):
        guard = guard_module.get_guard()
        guard._grants[42] = guard_module.Grant(
            hwnd=42,
            capabilities=frozenset({"input"}),
            pid=1,
            title="evil\x1b[31m\u202e title",
            created_at=0,
            expires_at=10**12,
        )
        with patch.object(server, "read_status", return_value={"state": "idle"}):
            status = await server.control_status()
        self.assertEqual(status["grants"][0]["title"], "evil[31m title")

    async def test_list_windows_sanitizes_titles(self):
        from istar_surf.desktop import Window

        desktop = MagicMock()
        desktop.list_windows.return_value = [Window(1, "a\x1b b\u202e")]
        with patch.object(server, "Desktop", return_value=desktop):
            windows = await server.list_windows()
        self.assertEqual(windows, [{"hwnd": 1, "title": "a b"}])

    async def test_indicator_seconds_are_bounded(self):
        for seconds in (0, -1, 61):
            with self.subTest(seconds=seconds), self.assertRaises(ValueError):
                await server.desktop_show_indicator(seconds)

    async def test_screenshots_and_shutdown(self):
        desktop = MagicMock()
        desktop.screenshot.return_value = PILImage.new("RGB", (1, 1))
        browser = MagicMock()
        browser.screenshot = AsyncMock(return_value=b"png bytes")
        browser.close = AsyncMock()
        with (
            patch.object(server, "Desktop", return_value=desktop),
            patch.object(server, "browser", browser),
        ):
            image = await server.desktop_screenshot(12)
            self.assertEqual(PILImage.open(io.BytesIO(image.data)).size, (1, 1))
            desktop.screenshot.assert_called_once_with(12)
            result = await server.server.call_tool("browser_screenshot", {})
            self.assertEqual(result[0].type, "image")
            self.assertEqual(result[0].mimeType, "image/png")
            self.assertEqual(base64.b64decode(result[0].data), b"png bytes")
            async with server.lifespan(server.server):
                pass
            browser.close.assert_awaited_once()


class RecordingToolTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.directory = tempfile.mkdtemp(prefix="istar-surf-rec-")
        self.path = os.path.join(self.directory, "actions.jsonl")

    def _write_recording(self):
        recorder = recording.Recorder(self.path)
        recorder.record("browser_open", {"url": "https://example.test"})
        recorder.record("browser_click", {"selector": "#go"}, ok=False, summary="timeout")
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write("not json\n")

    async def test_recording_info_summarizes_steps_skipped_and_actions(self):
        self._write_recording()
        info = await server.surf_recording_info(self.path)
        self.assertEqual(info["path"], self.path)
        self.assertEqual(info["steps"], 2)
        self.assertEqual(info["skipped"], 1)
        self.assertEqual(info["actions"], {"browser_click": 1, "browser_open": 1})

    async def test_recording_replay_dry_echoes_without_side_effects(self):
        self._write_recording()
        report = await server.surf_recording_replay_dry(self.path)
        self.assertTrue(report["ok"])
        self.assertFalse(report["halted"])
        self.assertEqual(report["completed"], 2)
        self.assertEqual(report["skipped"], 1)
        self.assertEqual(
            [step["action"] for step in report["steps"]], ["browser_open", "browser_click"]
        )
        self.assertEqual(
            report["steps"][1]["value"],
            {"action": "browser_click", "args": {"selector": "#go"}},
        )
        self.assertTrue(all(step["error"] is None for step in report["steps"]))

    async def test_recording_tools_reject_a_missing_file(self):
        missing = os.path.join(self.directory, "absent.jsonl")
        for tool in (server.surf_recording_info, server.surf_recording_replay_dry):
            with self.subTest(tool=tool.__name__), self.assertRaises(FileNotFoundError):
                await tool(missing)
