import asyncio
import base64
import importlib.metadata
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from PIL import Image as PILImage

from istar_surf import guard as guard_module
from istar_surf import models, plugins, recording, server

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
        self.assertEqual(len(tools), 74)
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
                "surf_android_devices",
                "surf_android_dump_ui",
                "surf_android_key",
                "surf_android_screenshot",
                "surf_android_start_app",
                "surf_android_stop_app",
                "surf_android_swipe",
                "surf_android_tap",
                "surf_android_text",
                "surf_models_list",
                "surf_recording_info",
                "surf_recording_replay_dry",
                "surf_task_run",
                "surf_task_run_dry",
                "surf_task_validate",
                "surf_vision_find_text",
                "surf_vision_ocr",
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

    async def test_vision_tools_are_annotated_and_narrowed(self):
        tools = {tool.name: tool for tool in await server.server.list_tools()}
        for name in ("surf_vision_ocr", "surf_vision_find_text"):
            with self.subTest(tool=name):
                self.assertTrue(tools[name].annotations.readOnlyHint)
                self.assertFalse(tools[name].annotations.openWorldHint)
        ocr_properties = tools["surf_vision_ocr"].inputSchema["properties"]
        self.assertEqual(set(ocr_properties), {"path", "engine"})
        self.assertEqual(ocr_properties["path"]["maxLength"], 4096)
        self.assertEqual(
            [branch.get("enum") for branch in ocr_properties["engine"]["anyOf"]],
            [["windows", "tesseract"], None],
        )
        find = tools["surf_vision_find_text"].inputSchema
        self.assertEqual(find["required"], ["path", "query"])
        self.assertEqual(find["properties"]["query"]["maxLength"], 512)
        self.assertFalse(find["properties"]["exact"]["default"])

    async def test_android_tools_are_annotated_and_narrowed(self):
        tools = {tool.name: tool for tool in await server.server.list_tools()}
        for name in ("surf_android_devices", "surf_android_screenshot", "surf_android_dump_ui"):
            with self.subTest(tool=name):
                self.assertTrue(tools[name].annotations.readOnlyHint)
                self.assertFalse(tools[name].annotations.openWorldHint)
        for name in (
            "surf_android_tap",
            "surf_android_swipe",
            "surf_android_text",
            "surf_android_key",
            "surf_android_start_app",
            "surf_android_stop_app",
        ):
            with self.subTest(tool=name):
                self.assertFalse(tools[name].annotations.readOnlyHint)
                self.assertTrue(tools[name].annotations.destructiveHint)
        tap = tools["surf_android_tap"].inputSchema
        self.assertEqual(tap["required"], ["serial", "x", "y"])
        self.assertEqual(
            (tap["properties"]["x"]["minimum"], tap["properties"]["x"]["maximum"]), (0, 100000)
        )
        self.assertEqual(
            tap["properties"]["serial"]["pattern"], r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"
        )
        swipe = tools["surf_android_swipe"].inputSchema["properties"]
        self.assertEqual(swipe["duration_ms"]["default"], 300)
        self.assertEqual(
            (swipe["duration_ms"]["minimum"], swipe["duration_ms"]["maximum"]), (1, 60000)
        )
        self.assertEqual(
            tools["surf_android_text"].inputSchema["properties"]["text"]["maxLength"], 1000
        )
        key = tools["surf_android_key"].inputSchema["properties"]["key"]
        self.assertEqual([branch["type"] for branch in key["anyOf"]], ["string", "integer"])
        screenshot = tools["surf_android_screenshot"].inputSchema["properties"]
        self.assertEqual(set(screenshot), {"serial", "path"})
        self.assertIsNone(screenshot["path"]["default"])
        self.assertIsNone(screenshot["serial"]["default"])

    async def test_vision_summaries_are_bounded(self):
        from istar_surf.vision import Box, Line, OcrResult

        directory = tempfile.mkdtemp(prefix="istar-surf-vision-")
        path = os.path.join(directory, "screen.png")
        PILImage.new("RGB", (4, 4)).save(path)
        result = OcrResult("fake", (4, 4), (Line("Save changes", Box(1, 1, 10, 5)),))
        with patch.object(server, "ocr", return_value=result):
            summary = await server.surf_vision_find_text(path, "save")
            ocr_summary = await server.surf_vision_ocr(path, engine="windows")
        self.assertEqual(summary["engine"], "fake")
        self.assertEqual(summary["image_size"], [4, 4])
        self.assertEqual(summary["match_count"], 1)
        self.assertEqual(
            summary["matches"],
            [{"text": "Save changes", "bbox": [1, 1, 10, 5], "confidence": None}],
        )
        self.assertFalse(summary["matches_truncated"])
        self.assertEqual(ocr_summary["line_count"], 1)
        self.assertEqual(ocr_summary["text"], "Save changes")
        many = OcrResult(
            "fake",
            (10, 10),
            tuple(Line(f"line {index}", Box(0, index, 5, 1)) for index in range(300)),
        )
        bounded = server._ocr_summary(many)
        self.assertEqual(bounded["line_count"], 300)
        self.assertEqual(len(bounded["lines"]), server._OCR_LINE_LIMIT)
        self.assertTrue(bounded["lines_truncated"])
        self.assertLessEqual(len(bounded["text"]), server._OCR_TEXT_LIMIT)

    async def test_vision_tools_reject_a_missing_image(self):
        directory = tempfile.mkdtemp(prefix="istar-surf-vision-")
        for path in (os.path.join(directory, "absent.png"), directory):
            with self.subTest(path=path), self.assertRaises(ToolError) as raised:
                await server.surf_vision_ocr(path)
            self.assertIn("existing image file", str(raised.exception))
        with self.assertRaises(ToolError):
            await server.surf_vision_find_text(os.path.join(directory, "absent.png"), "text")

    async def test_android_devices_serializes_device_info(self):
        from istar_surf.android import DeviceInfo

        device = MagicMock()
        device.devices.return_value = [DeviceInfo("emulator-5554", "device", "Pixel", "sdk", 3)]
        with patch.object(server, "AndroidDevice", return_value=device):
            listed = await server.surf_android_devices()
        self.assertEqual(
            listed,
            [
                {
                    "serial": "emulator-5554",
                    "state": "device",
                    "model": "Pixel",
                    "product": "sdk",
                    "transport_id": 3,
                }
            ],
        )

    async def test_android_errors_become_clean_tool_errors(self):
        from istar_surf.android import NoDeviceError

        with (
            patch.object(
                server,
                "AndroidDevice",
                side_effect=NoDeviceError("No authorized device is available"),
            ),
            self.assertRaises(ToolError) as raised,
        ):
            await server.surf_android_devices()
        self.assertEqual(str(raised.exception), "No authorized device is available")

    async def test_android_screenshot_in_memory_and_saved(self):
        buffer = io.BytesIO()
        PILImage.new("RGB", (2, 2)).save(buffer, format="PNG")
        png = buffer.getvalue()

        def fake_screenshot(path):
            with open(path, "wb") as handle:
                handle.write(png)
            return Path(path)

        device = MagicMock()
        device.screenshot.side_effect = fake_screenshot
        target = os.path.join(tempfile.mkdtemp(prefix="istar-surf-shot-"), "screen.png")
        with patch.object(server, "AndroidDevice", return_value=device) as device_cls:
            image = await server.surf_android_screenshot(serial="emulator-5554")
            self.assertEqual(PILImage.open(io.BytesIO(image.data)).size, (2, 2))
            saved = await server.surf_android_screenshot(path=target)
        self.assertEqual(saved, {"saved": target})
        with open(target, "rb") as handle:
            self.assertEqual(handle.read(), png)
        self.assertEqual(device_cls.call_args_list[0].args, ("emulator-5554",))
        self.assertEqual(device_cls.call_args_list[1].args, (None,))
        self.assertEqual(device.screenshot.call_args_list[1].args, (target,))

    async def test_android_dump_ui_is_compact_and_bounded(self):
        from istar_surf.android import Bounds, UiElement

        element = UiElement(
            "Sign in",
            "com.example:id/button",
            "android.widget.Button",
            "com.example",
            "",
            Bounds(1, 2, 11, 22),
            True,
            0,
        )
        device = MagicMock()
        device.dump_ui.return_value = [element]
        with patch.object(server, "AndroidDevice", return_value=device):
            dump = await server.surf_android_dump_ui(serial="emulator-5554")
        self.assertEqual(dump["rotation"], 0)
        self.assertEqual(dump["count"], 1)
        self.assertEqual(
            dump["elements"],
            [
                {
                    "text": "Sign in",
                    "resource_id": "com.example:id/button",
                    "class_name": "android.widget.Button",
                    "package": "com.example",
                    "content_desc": "",
                    "bounds": [1, 2, 11, 22],
                    "center": [6, 12],
                    "clickable": True,
                }
            ],
        )
        self.assertFalse(dump["elements_truncated"])
        capped = server._ui_elements([element] * (server._UI_ELEMENT_LIMIT + 1))
        self.assertEqual(len(capped["elements"]), server._UI_ELEMENT_LIMIT)
        self.assertTrue(capped["elements_truncated"])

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


class TaskAndModelsToolTests(unittest.IsolatedAsyncioTestCase):
    """surf_task_validate, surf_task_run_dry and surf_models_list."""

    async def test_new_tools_are_read_only_and_narrowed(self):
        tools = {tool.name: tool for tool in await server.server.list_tools()}
        for name in ("surf_task_validate", "surf_task_run_dry", "surf_models_list"):
            with self.subTest(tool=name):
                self.assertTrue(tools[name].annotations.readOnlyHint)
                self.assertFalse(tools[name].annotations.openWorldHint)
        steps = tools["surf_task_validate"].inputSchema["properties"]["steps"]
        self.assertEqual((steps["minItems"], steps["maxItems"]), (1, 50))
        step = tools["surf_task_validate"].inputSchema["$defs"]["TaskStepInput"]
        self.assertEqual(step["required"], ["tool"])
        self.assertEqual(step["properties"]["on_fail"]["enum"], ["retry", "replan", "stop"])
        self.assertEqual(step["properties"]["max_retries"]["minimum"], 0)
        self.assertEqual(tools["surf_models_list"].inputSchema["properties"], {})

    async def test_task_validate_accepts_a_valid_plan(self):
        result = await server.surf_task_validate(
            [
                {"tool": "list_windows"},
                {"tool": "control_status", "args": {}, "expect": {"server": "IstarSurf"}},
            ]
        )
        self.assertEqual(result, {"valid": True, "errors": [], "step_count": 2})

    async def test_task_validate_reports_an_unknown_tool(self):
        result = await server.surf_task_validate([{"tool": "delete_everything"}])
        self.assertFalse(result["valid"])
        self.assertEqual(result["step_count"], 1)
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("unknown tool", result["errors"][0])

    async def test_task_validate_reports_a_plan_over_the_limit(self):
        steps = [{"tool": "list_windows", "args": {"n": index}} for index in range(51)]
        result = await server.surf_task_validate(steps)
        self.assertFalse(result["valid"])
        self.assertEqual(result["step_count"], 51)
        self.assertIn("over the limit of 50", result["errors"][0])

    async def test_task_tools_reject_malformed_steps(self):
        malformed = (
            [{"args": {}}],
            ["not a step"],
            [{"tool": "list_windows", "extra": 1}],
        )
        for steps in malformed:
            with self.subTest(steps=steps), self.assertRaises(ToolError):
                await server.surf_task_validate(steps)
        with self.assertRaises(ToolError):
            await server.surf_task_run_dry([{"tool": "list_windows", "on_fail": ["retry"]}])

    async def test_task_run_dry_previews_without_executing(self):
        steps = [
            {"tool": "desktop_click", "args": {"hwnd": 7, "x": 10, "y": 20}},
            {
                "tool": "desktop_type_text",
                "args": {"hwnd": 7, "text": "hunter2"},
                "on_fail": "stop",
                "max_retries": 0,
            },
        ]
        with patch.object(server.task, "TaskRunner") as runner:
            preview = await server.surf_task_run_dry(steps)
        runner.assert_not_called()
        self.assertEqual(
            preview,
            [
                {"index": 0, "tool": "desktop_click", "args": {"hwnd": 7, "x": 10, "y": 20}},
                {
                    "index": 1,
                    "tool": "desktop_type_text",
                    "args": {"hwnd": 7, "text": "<redacted>"},
                },
            ],
        )

    async def test_task_run_dry_rejects_an_invalid_plan(self):
        with self.assertRaises(ToolError) as raised:
            await server.surf_task_run_dry([{"tool": "not_a_tool"}])
        self.assertIn("unknown tool", str(raised.exception))

    async def test_models_list_is_empty_without_a_registry(self):
        with patch.dict(os.environ, {"ISTAR_SURF_MODELS": "", "ISTAR_CONTROL_MODELS": ""}):
            result = await server.surf_models_list()
        self.assertEqual(result, {"count": 0, "errors": [], "models": []})

    async def test_models_list_serializes_entries_and_errors(self):
        directory = tempfile.mkdtemp(prefix="istar-surf-models-")
        path = os.path.join(directory, "models.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(
                [
                    {
                        "id": "local-vision",
                        "tier": "vision",
                        "location": "local",
                        "context_limit": 32768,
                        "capabilities": ["text", "vision"],
                    },
                    {"id": "broken", "tier": "warp"},
                ],
                handle,
            )
        with patch.dict(os.environ, {"ISTAR_SURF_MODELS": path, "ISTAR_CONTROL_MODELS": ""}):
            result = await server.surf_models_list()
        self.assertEqual(result["count"], 1)
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("models[1]", result["errors"][0])
        self.assertEqual(
            result["models"],
            [
                {
                    "id": "local-vision",
                    "tier": "vision",
                    "location": "local",
                    "capabilities": ["text", "vision"],
                    "context_limit": 32768,
                    "enabled": True,
                }
            ],
        )


_MODEL_ENV_KEYS = (
    "ISTAR_SURF_MODEL_ENDPOINT",
    "ISTAR_CONTROL_MODEL_ENDPOINT",
    "ISTAR_SURF_MODEL_ID",
    "ISTAR_CONTROL_MODEL_ID",
    "ISTAR_SURF_MODEL_API_KEY",
    "ISTAR_CONTROL_MODEL_API_KEY",
    "ISTAR_SURF_MODELS",
    "ISTAR_CONTROL_MODELS",
)


@contextmanager
def _model_env(**values):
    """Run with every model-related variable cleared, then the given values set."""
    with patch.dict(os.environ):
        for key in _MODEL_ENV_KEYS:
            os.environ.pop(key, None)
        os.environ.update(values)
        yield


def _analysis_registry():
    """A registry whose reasoning-tier model serves the analysis task kind."""
    return models.ModelRegistry.from_dict(
        [
            {
                "id": "local-reasoner",
                "tier": "reasoning",
                "location": "local",
                "context_limit": 8192,
            }
        ]
    )


class _FakePolicy:
    """Minimal Policy double recording the replans the runner asks for."""

    def __init__(self):
        self.replans = []

    def plan(self, goal):
        return []

    def replan(self, goal, history, failed):
        self.replans.append(failed)
        return None


class TaskRunToolTests(unittest.IsolatedAsyncioTestCase):
    """surf_task_run: read-only-gated execution through the task runner."""

    def setUp(self):
        self._saved_mode = server.mode
        server.mode = server.MODE_FULL

    def tearDown(self):
        server.mode = self._saved_mode

    async def test_task_run_is_an_action_tool_with_narrowed_schema(self):
        tools = {tool.name: tool for tool in await server.server.list_tools()}
        run = tools["surf_task_run"]
        self.assertFalse(run.annotations.readOnlyHint)
        self.assertTrue(run.annotations.destructiveHint)
        self.assertFalse(run.annotations.openWorldHint)
        properties = run.inputSchema["properties"]
        self.assertEqual(
            (properties["steps"]["minItems"], properties["steps"]["maxItems"]), (1, 50)
        )
        max_steps = properties["max_steps"]
        self.assertIsNone(max_steps["default"])
        integer_branch = next(
            branch for branch in max_steps["anyOf"] if branch.get("type") == "integer"
        )
        self.assertEqual((integer_branch["minimum"], integer_branch["maximum"]), (1, 50))
        self.assertIsNone(properties["record_path"]["default"])
        policy = properties["policy"]
        self.assertEqual(policy["default"], "auto")
        self.assertEqual(policy["enum"], ["auto", "heuristic", "http"])
        self.assertEqual(run.inputSchema["required"], ["goal", "steps"])

    async def test_task_run_executes_a_read_only_plan_end_to_end(self):
        from istar_surf.desktop import Window

        desktop = MagicMock()
        desktop.list_windows.return_value = [Window(7, "Editor")]
        with _model_env(), patch.object(server, "Desktop", return_value=desktop):
            result = await server.surf_task_run(
                "inspect the desktop",
                [
                    {"tool": "control_status", "expect": {"server": "IstarSurf"}},
                    {"tool": "list_windows"},
                ],
            )
        self.assertEqual(
            set(result),
            {"status", "steps", "reason", "trace_path", "policy_used", "policy_note"},
        )
        self.assertEqual(result["status"], "done")
        self.assertEqual(result["reason"], "ok")
        self.assertIsNone(result["trace_path"])
        self.assertEqual(result["policy_used"], "heuristic")
        self.assertIn("no model endpoint", result["policy_note"])
        self.assertEqual(
            [step["tool"] for step in result["steps"]], ["control_status", "list_windows"]
        )
        self.assertEqual(
            [step["index"] for step in result["steps"]],
            [0, 1],
        )
        self.assertTrue(all(step["ok"] and step["attempts"] == 1 for step in result["steps"]))
        self.assertTrue(all(step["summary"] == "ok" for step in result["steps"]))
        desktop.list_windows.assert_called_once_with()

    async def test_task_run_rejects_non_read_only_steps_before_execution(self):
        desktop_call = AsyncMock(side_effect=AssertionError("desktop action must not run"))
        read_status = MagicMock(side_effect=AssertionError("status must not be read"))
        with (
            patch.object(server, "_desktop_call", desktop_call),
            patch.object(server, "read_status", read_status),
        ):
            result = await server.surf_task_run(
                "click the button",
                [
                    {"tool": "control_status"},
                    {"tool": "desktop_click", "args": {"hwnd": 1, "x": 0, "y": 0}},
                    {"tool": "browser_close"},
                ],
            )
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["steps"], [])
        self.assertIn("desktop_click", result["reason"])
        self.assertIn("browser_close", result["reason"])
        self.assertIn("not read-only", result["reason"])
        desktop_call.assert_not_awaited()
        read_status.assert_not_called()

    async def test_task_run_rejects_an_unknown_tool(self):
        result = await server.surf_task_run("go", [{"tool": "delete_everything"}])
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["steps"], [])
        self.assertIn("unknown tool", result["reason"])

    async def test_task_run_rejects_malformed_steps(self):
        malformed = (
            [{"args": {}}],
            ["not a step"],
            [{"tool": "list_windows", "extra": 1}],
            [{"tool": "list_windows", "on_fail": ["retry"]}],
        )
        for steps in malformed:
            with self.subTest(steps=steps), self.assertRaises(ToolError):
                await server.surf_task_run("go", steps)

    async def test_task_run_max_steps_is_bounded(self):
        for max_steps in (0, 51, True, "3"):
            with self.subTest(max_steps=max_steps), self.assertRaises(ValueError):
                await server.surf_task_run("go", [{"tool": "control_status"}], max_steps=max_steps)
        result = await server.surf_task_run(
            "go",
            [{"tool": "control_status"}, {"tool": "list_windows"}],
            max_steps=1,
        )
        self.assertEqual(result["status"], "failed")
        self.assertIn("over the limit of 1", result["reason"])

    async def test_task_run_record_path_writes_a_parseable_jsonl(self):
        directory = tempfile.mkdtemp(prefix="istar-surf-task-run-")
        path = os.path.join(directory, "trace.jsonl")
        desktop = MagicMock()
        desktop.list_windows.return_value = []
        with patch.object(server, "Desktop", return_value=desktop):
            result = await server.surf_task_run(
                "trace it",
                [{"tool": "list_windows"}, {"tool": "control_status"}],
                record_path=path,
            )
        self.assertEqual(result["status"], "done")
        self.assertEqual(result["trace_path"], path)
        records, skipped = recording.load_records(path)
        self.assertEqual(skipped, 0)
        self.assertEqual(
            [record["action"] for record in records], ["list_windows", "control_status"]
        )
        self.assertTrue(all(record["result"]["ok"] for record in records))

    async def test_task_run_record_path_must_name_a_writable_file(self):
        directory = tempfile.mkdtemp(prefix="istar-surf-task-run-")
        with self.assertRaises(ValueError):
            await server.surf_task_run("go", [{"tool": "control_status"}], record_path=directory)

    async def test_task_run_auto_without_endpoint_degrades_to_heuristic(self):
        desktop = MagicMock()
        desktop.list_windows.return_value = []
        with _model_env(), patch.object(server, "Desktop", return_value=desktop):
            result = await server.surf_task_run("go", [{"tool": "control_status"}])
        self.assertEqual(result["status"], "done")
        self.assertEqual(result["policy_used"], "heuristic")
        self.assertIn("no model endpoint", result["policy_note"])
        self.assertIn("ISTAR_SURF_MODEL_ENDPOINT", result["policy_note"])

    async def test_task_run_auto_with_endpoint_and_registry_uses_http_policy(self):
        fake = _FakePolicy()
        captured = {}
        real_runner = server.task.TaskRunner

        class CapturingRunner(real_runner):
            def __init__(self, *args, **kwargs):
                captured["policy"] = kwargs.get("policy")
                super().__init__(*args, **kwargs)

        desktop = MagicMock()
        desktop.list_windows.return_value = []
        with (
            _model_env(ISTAR_SURF_MODEL_ENDPOINT="http://127.0.0.1:9/v1"),
            patch.object(server.models, "load_registry", return_value=_analysis_registry()),
            patch.object(
                server.policy_http.HttpPolicy, "from_registry", return_value=fake
            ) as build,
            patch.object(server.task, "TaskRunner", CapturingRunner),
            patch.object(server, "Desktop", return_value=desktop),
        ):
            result = await server.surf_task_run("go", [{"tool": "control_status"}])
        self.assertIs(captured["policy"], fake)
        self.assertEqual(result["status"], "done")
        self.assertEqual(result["policy_used"], "http")
        self.assertNotIn("policy_note", result)
        build.assert_called_once()
        self.assertEqual(build.call_args.kwargs["kind"], "analysis")
        self.assertIn("control_status", build.call_args.kwargs["known_tools"])

    async def test_task_run_auto_with_endpoint_but_no_registry_model_degrades(self):
        desktop = MagicMock()
        desktop.list_windows.return_value = []
        with (
            _model_env(ISTAR_SURF_MODEL_ENDPOINT="http://127.0.0.1:9/v1"),
            patch.object(server.models, "load_registry", return_value=models.ModelRegistry()),
            patch.object(server, "Desktop", return_value=desktop),
        ):
            result = await server.surf_task_run("go", [{"tool": "control_status"}])
        self.assertEqual(result["policy_used"], "heuristic")
        self.assertIn("ISTAR_SURF_MODELS", result["policy_note"])

    async def test_task_run_http_without_endpoint_is_a_clean_tool_error(self):
        with _model_env(), self.assertRaises(ToolError) as raised:
            await server.surf_task_run("go", [{"tool": "control_status"}], policy="http")
        message = str(raised.exception)
        self.assertIn("policy='http'", message)
        self.assertIn("ISTAR_SURF_MODEL_ENDPOINT", message)

    async def test_task_run_http_without_a_registry_model_is_a_clean_tool_error(self):
        with (
            _model_env(ISTAR_SURF_MODEL_ENDPOINT="http://127.0.0.1:9/v1"),
            patch.object(server.models, "load_registry", return_value=models.ModelRegistry()),
            self.assertRaises(ToolError) as raised,
        ):
            await server.surf_task_run("go", [{"tool": "control_status"}], policy="http")
        self.assertIn("ISTAR_SURF_MODELS", str(raised.exception))

    async def test_task_run_heuristic_is_forced_even_with_an_endpoint(self):
        desktop = MagicMock()
        desktop.list_windows.return_value = []
        with (
            _model_env(ISTAR_SURF_MODEL_ENDPOINT="http://127.0.0.1:9/v1"),
            patch.object(server.models, "load_registry", return_value=_analysis_registry()),
            patch.object(
                server.policy_http.HttpPolicy,
                "from_registry",
                side_effect=AssertionError("the HTTP policy must not be built"),
            ),
            patch.object(server, "Desktop", return_value=desktop),
        ):
            result = await server.surf_task_run(
                "go", [{"tool": "control_status"}], policy="heuristic"
            )
        self.assertEqual(result["status"], "done")
        self.assertEqual(result["policy_used"], "heuristic")
        self.assertNotIn("policy_note", result)

    async def test_task_run_is_refused_in_read_only_mode(self):
        with patch.object(server, "mode", server.MODE_READ_ONLY):
            with self.assertRaises(ToolError) as raised:
                await server.surf_task_run("go", [{"tool": "control_status"}])
        self.assertIn("surf_task_run", str(raised.exception))
        self.assertIn("read-only", str(raised.exception))

    async def test_task_run_is_previewed_in_dry_run_mode(self):
        with patch.object(server, "mode", server.MODE_DRY_RUN):
            preview = await server.surf_task_run("go", [{"tool": "control_status"}], max_steps=3)
        self.assertEqual(
            preview,
            {
                "would_call": "surf_task_run",
                "args": {
                    "goal": "go",
                    "steps": [{"tool": "control_status"}],
                    "max_steps": 3,
                    "record_path": None,
                    "policy": "auto",
                },
            },
        )


class IsolationModeTests(unittest.IsolatedAsyncioTestCase):
    """The full/read-only/dry-run modes and their call-time gate."""

    def setUp(self):
        self._saved_mode = server.mode
        server.mode = server.MODE_FULL

    def tearDown(self):
        server.mode = self._saved_mode

    def test_resolve_mode_default_is_full(self):
        for environ in ({}, {"ISTAR_SURF_MODE": ""}, {"ISTAR_SURF_MODE": " full "}):
            with self.subTest(environ=environ):
                self.assertEqual(server._resolve_mode([], environ), server.MODE_FULL)

    def test_resolve_mode_from_environment_and_aliases(self):
        for value in ("read-only", "read_only", "READONLY"):
            with self.subTest(value=value):
                self.assertEqual(
                    server._resolve_mode([], {"ISTAR_SURF_MODE": value}), server.MODE_READ_ONLY
                )
        for value in ("dry-run", "dry_run"):
            with self.subTest(value=value):
                self.assertEqual(
                    server._resolve_mode([], {"ISTAR_SURF_MODE": value}), server.MODE_DRY_RUN
                )

    def test_resolve_mode_flags_win_and_read_only_is_strictest(self):
        self.assertEqual(
            server._resolve_mode(["--read-only"], {"ISTAR_SURF_MODE": "full"}),
            server.MODE_READ_ONLY,
        )
        self.assertEqual(
            server._resolve_mode(["--dry-run"], {"ISTAR_SURF_MODE": "read-only"}),
            server.MODE_DRY_RUN,
        )
        self.assertEqual(
            server._resolve_mode(["--read-only", "--dry-run"], {}), server.MODE_READ_ONLY
        )

    def test_resolve_mode_rejects_unknown_values(self):
        with self.assertRaises(ValueError) as raised:
            server._resolve_mode([], {"ISTAR_SURF_MODE": "yolo"})
        self.assertIn("ISTAR_SURF_MODE", str(raised.exception))

    def test_main_resolves_flags_before_running(self):
        with (
            patch.object(sys, "argv", ["istar-surf", "--read-only"]),
            patch.object(server.server, "run") as run,
        ):
            server.main()
        self.assertEqual(server.mode, server.MODE_READ_ONLY)
        run.assert_called_once_with(transport="stdio")

    async def test_read_only_blocks_action_tools_with_a_clean_error(self):
        server.mode = server.MODE_READ_ONLY
        browser = MagicMock()
        browser.click = AsyncMock(side_effect=AssertionError("browser action must not run"))
        desktop_call = AsyncMock(side_effect=AssertionError("desktop action must not run"))
        blocking_call = AsyncMock(side_effect=AssertionError("device action must not run"))
        cases = (
            (server.desktop_press_key, {"hwnd": 1, "key": "A"}),
            (server.focus_window, {"hwnd": 1}),
            (server.uia_invoke, {"hwnd": 1, "automation_id": "ok"}),
            (server.browser_click, {"selector": "#go"}),
            (server.surf_android_tap, {"serial": "emulator-5554", "x": 1, "y": 2}),
            (
                server.surf_android_start_app,
                {"serial": "emulator-5554", "package_or_activity": "com.example"},
            ),
        )
        with (
            patch.object(server, "browser", browser),
            patch.object(server, "_desktop_call", desktop_call),
            patch.object(server, "_blocking_call", blocking_call),
        ):
            for tool, arguments in cases:
                with self.subTest(tool=tool.__name__), self.assertRaises(ToolError) as raised:
                    await tool(**arguments)
                self.assertIn("read-only", str(raised.exception))
                self.assertIn(tool.__name__, str(raised.exception))
        desktop_call.assert_not_awaited()
        blocking_call.assert_not_awaited()
        browser.click.assert_not_awaited()

    async def test_read_only_allows_read_tools(self):
        from istar_surf.desktop import Window

        server.mode = server.MODE_READ_ONLY
        desktop = MagicMock()
        desktop.list_windows.return_value = [Window(1, "title")]
        with (
            patch.object(server, "Desktop", return_value=desktop),
            patch.object(server, "read_status", return_value={"state": "idle"}),
        ):
            self.assertEqual(await server.list_windows(), [{"hwnd": 1, "title": "title"}])
            status = await server.control_status()
        self.assertEqual(status["server"], "IstarSurf")
        self.assertEqual(status["activity"], {"state": "idle"})

    async def test_dry_run_previews_actions_without_calling_them(self):
        server.mode = server.MODE_DRY_RUN
        desktop_call = AsyncMock()
        blocking_call = AsyncMock()
        browser = MagicMock()
        browser.click = AsyncMock()
        with (
            patch.object(server, "_desktop_call", desktop_call),
            patch.object(server, "_blocking_call", blocking_call),
            patch.object(server, "browser", browser),
        ):
            click = await server.desktop_click(hwnd=7, x=10, y=20)
            key = await server.surf_android_key(serial="emulator-5554", key="home")
            batch = await server.browser_run_batch([{"action": "click", "selector": "#go"}])
            new_tab = await server.browser_new_tab()
        desktop_call.assert_not_awaited()
        blocking_call.assert_not_awaited()
        browser.click.assert_not_awaited()
        self.assertEqual(
            json.loads(click),
            {
                "would_call": "desktop_click",
                "args": {"hwnd": 7, "x": 10, "y": 20, "button": "left", "duration": 0.05},
            },
        )
        self.assertEqual(json.loads(key)["args"], {"serial": "emulator-5554", "key": "home"})
        self.assertEqual(batch[0]["would_call"], "browser_run_batch")
        self.assertEqual(new_tab, {"would_call": "browser_new_tab", "args": {"url": None}})

    async def test_dry_run_redacts_text_bearing_arguments(self):
        server.mode = server.MODE_DRY_RUN
        typed = json.loads(await server.desktop_type_text(hwnd=1, text="hunter2"))
        self.assertEqual(typed["args"]["text"], "<redacted>")
        batch = await server.browser_run_batch(
            [{"action": "fill", "selector": "#password", "value": "hunter2"}]
        )
        self.assertEqual(batch[0]["args"]["steps"][0]["value"], "<redacted>")
        self.assertEqual(batch[0]["args"]["steps"][0]["selector"], "#password")

    async def test_dry_run_validates_arguments_like_full_mode(self):
        server.mode = server.MODE_DRY_RUN
        with self.assertRaises(TypeError):
            await server.desktop_click(hwnd=1, x=2)  # y is required
        with self.assertRaises(TypeError):
            await server.desktop_click(1, 2, 3, "left", 0.05, "extra")  # too many

    async def test_dry_run_keeps_read_tools_working(self):
        from istar_surf.desktop import Window

        server.mode = server.MODE_DRY_RUN
        desktop = MagicMock()
        desktop.list_windows.return_value = [Window(2, "title")]
        with patch.object(server, "Desktop", return_value=desktop):
            self.assertEqual(await server.list_windows(), [{"hwnd": 2, "title": "title"}])

    async def test_full_mode_runs_the_implementation(self):
        desktop_call = AsyncMock(return_value=None)
        with patch.object(server, "_desktop_call", desktop_call):
            result = await server.desktop_press_key(hwnd=1, key="A")
        desktop_call.assert_awaited_once()
        self.assertEqual(result, "Input sent; application outcome is not verified.")


class _FakeEntryPoint:
    """Minimal importlib.metadata.EntryPoint stand-in for plugin wiring."""

    def __init__(self, name, loaded=None, *, error=None):
        self.name = name
        self._loaded = loaded
        self._error = error
        self.dist = SimpleNamespace(version="1.0.0")

    def load(self):
        if self._error is not None:
            raise self._error
        return self._loaded


class PluginWiringTests(unittest.IsolatedAsyncioTestCase):
    """server._register_plugin_tools wires plugin tools without ever aborting."""

    async def test_plugin_tool_is_registered_on_the_served_server(self):
        fresh = FastMCP("plugin-test")

        @fresh.tool()
        def core_echo() -> str:
            return "core"

        def register(registry):
            registry.add_tool("plugin_echo", lambda: "plugin")

        spec = plugins.PluginSpec("demo", "1.0", register)
        entry_point = _FakeEntryPoint("demo", spec)
        with patch.object(importlib.metadata, "entry_points", return_value=(entry_point,)):
            registry = server._register_plugin_tools(fresh)
        self.assertEqual(registry.errors, [])
        names = {tool.name for tool in await fresh.list_tools()}
        self.assertEqual(names, {"core_echo", "plugin_echo"})

    async def test_broken_plugin_is_logged_and_startup_continues(self):
        fresh = FastMCP("plugin-test")
        entry_point = _FakeEntryPoint("broken", error=ImportError("missing dependency"))
        with (
            patch.object(importlib.metadata, "entry_points", return_value=(entry_point,)),
            patch.object(server.logging, "warning") as warning,
        ):
            registry = server._register_plugin_tools(fresh)
        self.assertEqual(len(registry.errors), 1)
        self.assertIn("broken", registry.errors[0])
        warning.assert_called()
        self.assertEqual(await fresh.list_tools(), [])

    async def test_startup_without_plugins_keeps_the_core_inventory(self):
        registry = server._register_plugin_tools()
        self.assertEqual(registry.errors, [])
        tools = await server.server.list_tools()
        self.assertEqual(len(tools), 74)
        self.assertEqual(set(registry.tools()), {tool.name for tool in tools})
