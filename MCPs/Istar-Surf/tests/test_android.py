import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from istar_surf.android import (
    AdbCommandError,
    AdbNotFoundError,
    AdbRunner,
    AdbTimeoutError,
    AndroidDevice,
    AndroidError,
    Bounds,
    DeviceInfo,
    NoDeviceError,
    parse_bounds,
    parse_devices,
    parse_packages,
    parse_ui_dump,
)

UI_XML = """<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<hierarchy rotation="1">
  <node index="0" text="" resource-id="" class="android.widget.FrameLayout" package="com.example" content-desc="" clickable="false" enabled="true" bounds="[0,0][1080,2400]">
    <node index="0" text="Sign in" resource-id="com.example:id/button" class="android.widget.Button" package="com.example" content-desc="Submit credentials" clickable="true" enabled="true" bounds="[100,200][900,300]" />
    <node index="1" text="Hello &amp; welcome" resource-id="" class="android.widget.TextView" package="com.example" content-desc="" clickable="false" bounds="[0,320][1080,400]" />
  </node>
</hierarchy>"""

UI_DUMP_PATH = "/data/local/tmp/istar_surf_ui.xml"


class FakeRunner:
    """Stands in for AdbRunner: records argv and replays queued responses."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def run(self, args, *, timeout):
        self.calls.append((list(args), timeout))
        if not self.responses:
            return b""
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        if isinstance(response, str):
            return response.encode("utf-8")
        return response


def make_device(*responses, serial=None):
    runner = FakeRunner(*responses)
    return AndroidDevice(serial=serial, runner=runner), runner


class BoundsTests(unittest.TestCase):
    def test_parse_and_center(self):
        bounds = parse_bounds("[10,20][110,220]")
        self.assertEqual((bounds.x1, bounds.y1, bounds.x2, bounds.y2), (10, 20, 110, 220))
        self.assertEqual((bounds.width, bounds.height), (100, 200))
        self.assertEqual(bounds.center, (60, 120))
        self.assertEqual(parse_bounds("[0,0][101,201]").center, (50, 100))
        self.assertEqual(parse_bounds("[5,5][5,5]").center, (5, 5))

    def test_rejects_malformed_and_inverted(self):
        for value in (
            "",
            "10,20",
            "[1,2][3]",
            "[-1,0][1,1]",
            "[5,0][1,1]",
            "[0,5][1,1]",
            "x[0,0][1,1]",
            "[0,0][1,1]x",
            123,
        ):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_bounds(value)


class UiDumpTests(unittest.TestCase):
    def test_parses_elements_in_document_order(self):
        elements = parse_ui_dump(UI_XML)
        self.assertEqual(len(elements), 3)
        button = elements[1]
        self.assertEqual(button.text, "Sign in")
        self.assertEqual(button.resource_id, "com.example:id/button")
        self.assertEqual(button.class_name, "android.widget.Button")
        self.assertEqual(button.package, "com.example")
        self.assertEqual(button.content_desc, "Submit credentials")
        self.assertTrue(button.clickable)
        self.assertEqual(button.bounds, Bounds(100, 200, 900, 300))
        self.assertEqual(button.center, (500, 250))
        self.assertEqual(button.rotation, 1)
        self.assertEqual(elements[2].text, "Hello & welcome")
        self.assertFalse(elements[2].clickable)

    def test_rejects_invalid_documents(self):
        for xml in (
            "",
            "not xml",
            "<root/>",
            '<hierarchy rotation="9"><node bounds="[0,0][1,1]" /></hierarchy>',
            "<hierarchy><node /></hierarchy>",
            '<hierarchy><node bounds="[2,0][1,1]" /></hierarchy>',
            5,
        ):
            with self.subTest(xml=xml), self.assertRaises(AndroidError):
                parse_ui_dump(xml)


class ListParsingTests(unittest.TestCase):
    def test_devices(self):
        text = (
            "List of devices attached\n"
            "R58M12ABC\tdevice product:dream2lte model:SM_G955F "
            "device:dream2lte transport_id:3\n"
            "emulator-5554\toffline transport_id:4\n"
            "192.168.1.5:5555\tunauthorized\n"
            "\n"
        )
        devices = parse_devices(text)
        self.assertEqual(
            devices[0],
            DeviceInfo(
                serial="R58M12ABC",
                state="device",
                model="SM_G955F",
                product="dream2lte",
                transport_id=3,
            ),
        )
        self.assertEqual(devices[1].state, "offline")
        self.assertEqual(devices[2].serial, "192.168.1.5:5555")
        self.assertEqual(devices[2].state, "unauthorized")
        self.assertIsNone(devices[2].model)
        self.assertEqual(parse_devices("List of devices attached\n"), [])

    def test_packages(self):
        self.assertEqual(
            parse_packages("package:com.b\npackage:com.a\nnoise\npackage:com.a\npackage:\n"),
            ["com.a", "com.b"],
        )
        self.assertEqual(parse_packages(""), [])


class CommandTests(unittest.TestCase):
    def test_serial_is_prepended_to_shell_commands(self):
        device, runner = make_device(serial="emulator-5554")
        device.tap(10, 20)
        self.assertEqual(
            runner.calls,
            [(["-s", "emulator-5554", "shell", "input tap 10 20"], 20.0)],
        )

    def test_devices_ignores_serial(self):
        device, runner = make_device(
            "List of devices attached\nemulator-5554\tdevice\n",
            serial="emulator-5554",
        )
        devices = device.devices()
        self.assertEqual(runner.calls[0][0], ["devices", "-l"])
        self.assertEqual(devices[0].serial, "emulator-5554")

    def test_tap_swipe_and_key(self):
        device, runner = make_device()
        device.tap(1, 2)
        device.swipe(1, 2, 3, 4)
        device.swipe(5, 6, 7, 8, 500)
        device.key(4)
        device.key("home")
        device.key("KEYCODE_BACK")
        device.key("66")
        self.assertEqual(
            [call[0] for call in runner.calls],
            [
                ["shell", "input tap 1 2"],
                ["shell", "input swipe 1 2 3 4 300"],
                ["shell", "input swipe 5 6 7 8 500"],
                ["shell", "input keyevent 4"],
                ["shell", "input keyevent 3"],
                ["shell", "input keyevent 4"],
                ["shell", "input keyevent 66"],
            ],
        )

    def test_coordinate_and_key_validation(self):
        device, runner = make_device()
        for call in (
            lambda: device.tap(-1, 2),
            lambda: device.tap(1, 100_001),
            lambda: device.tap(True, 2),
            lambda: device.tap(1.5, 2),
            lambda: device.swipe(1, 2, 3, 4, 0),
            lambda: device.swipe(1, 2, 3, 4, 60_001),
            lambda: device.key("not_a_key"),
            lambda: device.key("home; reboot"),
            lambda: device.key(513),
            lambda: device.key(True),
        ):
            with self.subTest(call=call), self.assertRaises(ValueError):
                call()
        self.assertEqual(runner.calls, [])

    def test_text_encodes_spaces_and_splits_percent(self):
        device, runner = make_device()
        device.text("hello world")
        device.text("100%sale")
        device.text("")
        self.assertEqual(
            [call[0] for call in runner.calls],
            [
                ["shell", "input text hello%sworld"],
                ["shell", "input text 100%"],
                ["shell", "input text sale"],
            ],
        )

    def test_text_quotes_apostrophes(self):
        device, runner = make_device()
        device.text("it's")
        self.assertEqual(runner.calls[0][0], ["shell", r"input text 'it'\''s'"])

    def test_text_rejects_untypeable_values(self):
        device, runner = make_device()
        for value in ("\u00f1", "a\nb", "emoji \U0001f600", "x" * 1001, 5, None):
            with self.subTest(value=repr(value)), self.assertRaises(ValueError):
                device.text(value)
        self.assertEqual(runner.calls, [])

    def test_shell_quotes_sequence_arguments(self):
        device, runner = make_device()
        device.shell(["echo", "a; rm -rf /"])
        device.shell(["pm", "list", "packages"])
        device.shell("pm list packages")
        self.assertEqual(
            [call[0] for call in runner.calls],
            [
                ["shell", "echo 'a; rm -rf /'"],
                ["shell", "pm list packages"],
                ["shell", "pm list packages"],
            ],
        )

    def test_shell_rejects_invalid_commands(self):
        device, runner = make_device()
        for command in ("", "a\0b", [], ["ok", ""], ["ok", 5], None):
            with self.subTest(command=command), self.assertRaises(ValueError):
                device.shell(command)
        self.assertEqual(runner.calls, [])

    def test_timeout_validation(self):
        device, runner = make_device()
        for value in (0, -1, 121, float("nan"), float("inf"), True, "5"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                device.tap(1, 2, timeout=value)
        self.assertEqual(runner.calls, [])
        device.tap(1, 2, timeout=1.5)
        self.assertEqual(runner.calls[0][1], 1.5)

    def test_constructor_validation(self):
        runner = FakeRunner()
        for serial in ("", "a b", "x;y", "a" * 129, 5):
            with self.subTest(serial=serial), self.assertRaises(ValueError):
                AndroidDevice(serial, runner=runner)
        with self.assertRaises(ValueError):
            AndroidDevice(timeout=0)


class ScreenshotTests(unittest.TestCase):
    def test_writes_png(self):
        png = b"\x89PNG\r\n\x1a\n" + b"data"
        device, runner = make_device(png)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "shot.png"
            self.assertEqual(device.screenshot(target), target)
            self.assertEqual(target.read_bytes(), png)
        self.assertEqual(runner.calls[0][0], ["exec-out", "screencap", "-p"])

    def test_rejects_non_png_output(self):
        device, _ = make_device(b"error: no devices")
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(AndroidError):
            device.screenshot(Path(tmp) / "shot.png")

    def test_rejects_bad_paths(self):
        device, runner = make_device()
        with tempfile.TemporaryDirectory() as tmp:
            for path in ("", tmp, Path(tmp) / "missing" / "x.png", 5):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    device.screenshot(path)
        self.assertEqual(runner.calls, [])


class DumpUiTests(unittest.TestCase):
    def test_parses_and_removes_temp_file(self):
        device, runner = make_device(f"UI hierchary dumped to: {UI_DUMP_PATH}", UI_XML, "")
        elements = device.dump_ui()
        self.assertEqual(len(elements), 3)
        self.assertEqual(
            [call[0] for call in runner.calls],
            [
                ["shell", f"uiautomator dump {UI_DUMP_PATH}"],
                ["shell", f"cat {UI_DUMP_PATH}"],
                ["shell", f"rm -f {UI_DUMP_PATH}"],
            ],
        )

    def test_cleans_up_on_failure(self):
        device, runner = make_device("dumped", "garbage xml", "")
        with self.assertRaises(AndroidError):
            device.dump_ui()
        self.assertEqual(runner.calls[-1][0], ["shell", f"rm -f {UI_DUMP_PATH}"])


class AppTests(unittest.TestCase):
    def test_start_app_with_activity(self):
        device, runner = make_device(
            "Starting: Intent { cmp=com.example/.MainActivity }\nStatus: ok"
        )
        output = device.start_app("com.example/.MainActivity")
        self.assertEqual(
            runner.calls[0][0],
            ["shell", "am start -W -n com.example/.MainActivity"],
        )
        self.assertIn("Status: ok", output)

    def test_start_app_resolves_launcher(self):
        device, runner = make_device("priority=0\ncom.example/.MainActivity\n", "Starting: Intent")
        device.start_app("com.example")
        self.assertEqual(
            runner.calls[0][0],
            [
                "shell",
                "cmd package resolve-activity --brief "
                "-a android.intent.action.MAIN "
                "-c android.intent.category.LAUNCHER com.example",
            ],
        )
        self.assertEqual(
            runner.calls[1][0],
            ["shell", "am start -W -n com.example/.MainActivity"],
        )

    def test_start_app_without_resolvable_activity(self):
        device, _ = make_device("priority=0\nNo activity found\n")
        with self.assertRaises(AndroidError):
            device.start_app("com.example")

    def test_stop_app_and_packages(self):
        device, runner = make_device("", "package:com.b\npackage:com.a\npackage:com.a\n")
        device.stop_app("com.example")
        self.assertEqual(device.packages(), ["com.a", "com.b"])
        self.assertEqual(
            [call[0] for call in runner.calls],
            [
                ["shell", "am force-stop com.example"],
                ["shell", "pm list packages"],
            ],
        )

    def test_rejects_injected_identifiers(self):
        device, runner = make_device()
        for call in (
            lambda: device.start_app("com.example; reboot"),
            lambda: device.start_app("com.example/$(reboot)"),
            lambda: device.stop_app("com.example && reboot"),
            lambda: device.stop_app(""),
        ):
            with self.subTest(call=call), self.assertRaises(ValueError):
                call()
        self.assertEqual(runner.calls, [])


class RunnerTests(unittest.TestCase):
    def test_returns_stdout_and_never_uses_a_host_shell(self):
        completed = subprocess.CompletedProcess([], 0, stdout=b"ok\n", stderr=b"")
        with patch("istar_surf.android.subprocess.run", return_value=completed) as run:
            output = AdbRunner("adb").run(["devices"], timeout=5)
        self.assertEqual(output, b"ok\n")
        args, kwargs = run.call_args
        self.assertEqual(args[0], ["adb", "devices"])
        self.assertFalse(kwargs["shell"])
        self.assertEqual(kwargs["timeout"], 5.0)

    def test_missing_adb(self):
        with patch("istar_surf.android.subprocess.run", side_effect=FileNotFoundError):
            with self.assertRaises(AdbNotFoundError):
                AdbRunner().run(["devices"], timeout=5)

    def test_timeout(self):
        error = subprocess.TimeoutExpired("adb", 5)
        with patch("istar_surf.android.subprocess.run", side_effect=error):
            with self.assertRaises(AdbTimeoutError):
                AdbRunner().run(["devices"], timeout=5)

    def test_no_device_errors(self):
        for stderr in (
            b"error: no devices/emulators found",
            b"error: device offline",
            b"error: device unauthorized.",
            b"adb: device 'XYZ' not found",
        ):
            completed = subprocess.CompletedProcess([], 1, stdout=b"", stderr=stderr)
            with (
                self.subTest(stderr=stderr),
                patch("istar_surf.android.subprocess.run", return_value=completed),
            ):
                with self.assertRaises(NoDeviceError):
                    AdbRunner().run(["shell", "input", "tap", "1", "2"], timeout=5)

    def test_multiple_devices_and_other_failures(self):
        completed = subprocess.CompletedProcess(
            [], 1, stdout=b"", stderr=b"error: more than one device/emulator"
        )
        with patch("istar_surf.android.subprocess.run", return_value=completed):
            with self.assertRaises(AdbCommandError) as error:
                AdbRunner().run(["shell", "input", "tap", "1", "2"], timeout=5)
        self.assertIn("serial", str(error.exception))

        completed = subprocess.CompletedProcess([], 1, stdout=b"", stderr=b"error: closed")
        with patch("istar_surf.android.subprocess.run", return_value=completed):
            with self.assertRaises(AdbCommandError) as error:
                AdbRunner().run(["shell", "input", "tap", "1", "2"], timeout=5)
        self.assertIn("exit code 1", str(error.exception))

    def test_validates_arguments(self):
        for args, timeout in (([], 5), (["ok", "a\0b"], 5), (["ok"], 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                AdbRunner().run(args, timeout=timeout)
        with self.assertRaises(ValueError):
            AdbRunner("")


def connected_serial():
    adb = shutil.which("adb")
    if adb is None:
        return None
    try:
        completed = subprocess.run(
            [adb, "devices"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    for device in parse_devices(completed.stdout):
        if device.state == "device":
            return device.serial
    return None


@unittest.skipUnless(shutil.which("adb"), "adb is not installed")
class RealDeviceTests(unittest.TestCase):
    def setUp(self):
        serial = connected_serial()
        if serial is None:
            self.skipTest("no authorized Android device connected")
        self.device = AndroidDevice(serial)

    def test_devices_lists_target(self):
        self.assertTrue(
            any(
                device.serial == self.device.serial and device.state == "device"
                for device in self.device.devices()
            )
        )

    def test_shell_echo(self):
        self.assertEqual(self.device.shell(["echo", "istar"]), "istar")

    def test_packages_is_read_only(self):
        self.assertTrue(self.device.packages())

    def test_screenshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.device.screenshot(Path(tmp) / "screen.png")
            self.assertTrue(path.read_bytes().startswith(b"\x89PNG"))


if __name__ == "__main__":
    unittest.main()
