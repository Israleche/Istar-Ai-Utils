"""Drive an interactive console app through ConPTY; assert on a VT screen.

Transport: pywinpty (Windows ConPTY). Screen model: pyte. No compiler needed.
Unix agents: same shape via tmux send-keys + capture-pane (see TUI_SURVEY.md).
"""

import re
import time

from winpty import PTY
import pyte

UP = "\x1b[A"
DOWN = "\x1b[B"
ENTER = "\r"
ESC = "\x1b"


class TuiDriver:
    def __init__(self, cols=100, rows=40):
        self.cols, self.rows = cols, rows
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.Stream(self.screen)
        self.pty = PTY(cols, rows)
        self.raw = ""

    def spawn(self, app, args="", cwd=None, env=None):
        if isinstance(env, dict):  # pywinpty wants "k=v\0k=v\0" string
            env = "\0".join(f"{k}={v}" for k, v in env.items()) + "\0"
        self.pty.spawn(app, args, cwd=cwd, env=env)

    def _pump(self, settle=0.3, cap=2.0):
        """Drain output until the stream goes quiet.

        One non-blocking read is never enough: ConPTY delivers in bursts,
        so a single pump observes a stale screen (measured: marker rows
        lagging ~4s behind earlier text). Keep reading until `settle`
        seconds pass with no new data (or `cap` seconds total).
        """
        end = time.time() + cap
        quiet_until = time.time() + settle
        while time.time() < min(end, quiet_until):
            try:
                chunk = self.pty.read(blocking=False)
            except Exception:
                chunk = ""
            if not chunk:
                time.sleep(0.05)
                continue
            if isinstance(chunk, bytes):
                chunk = chunk.decode("utf-8", errors="replace")
            self.raw += chunk
            try:
                self.stream.feed(chunk)
            except Exception:
                # A chunk split mid-sequence can poison the whole feed and
                # desync every later absolute repaint. Re-feed char by char
                # so damage stays local to the offending char.
                for ch in chunk:
                    try:
                        self.stream.feed(ch)
                    except Exception:
                        pass
            quiet_until = time.time() + settle

    def snapshot(self):
        self._pump()
        return "\n".join(ln.rstrip() for ln in self.screen.display)

    def marker_line(self):
        for ln in self.snapshot().splitlines():
            # ► selected-row marker; L1 (ASCII-only) terminals fall back to '>'
            if "\u25ba" in ln or re.search(r"\| > ", ln):
                return ln
        return ""

    def wait_for(self, pattern, timeout=20.0):
        rx = re.compile(pattern)
        end = time.time() + timeout
        while time.time() < end:
            self._pump()
            if rx.search(self.raw[-30000:]):
                return True
            if rx.search("\n".join(self.screen.display)):
                return True
            time.sleep(0.3)
        raise TimeoutError(
            f"not seen within {timeout}s: {pattern!r}\n--- screen ---\n"
            + self.snapshot()
        )

    def wait_for_count(self, pattern, count, timeout=20.0):
        # Counts RAW bytes: only use patterns printed by a SINGLE Write-Host
        # call (e.g. meta/status lines). Streamed word-by-word text has SGR
        # codes interleaved per word and never matches contiguously here
        # (use wait_for, which also checks the rendered screen, for those).
        rx = re.compile(pattern)
        end = time.time() + timeout
        while time.time() < end:
            self._pump()
            if len(rx.findall(self.raw)) >= count:
                return True
            time.sleep(0.3)
        raise TimeoutError(
            f"seen {len(rx.findall(self.raw))}x, wanted {count}x: {pattern!r}\n"
            "--- screen ---\n" + self.snapshot()
        )

    def wait_for_marker(self, text, timeout=10.0):
        end = time.time() + timeout
        while time.time() < end:
            if text in self.marker_line():
                return True
            time.sleep(0.3)
        raise TimeoutError(
            f"marker never on {text!r}\n--- screen ---\n" + self.snapshot()
        )

    def send(self, text):
        self.pty.write(text)

    def close(self):
        pass  # short-lived tests exit the app itself; PTY dies with it
