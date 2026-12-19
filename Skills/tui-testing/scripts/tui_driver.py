"""Drive an interactive console app through ConPTY; assert on a VT screen.

Transport: pywinpty (Windows ConPTY, module ``winpty``). Screen model: pyte.
No compiler needed. Unix agents: same shape via tmux send-keys +
capture-pane (see IstarFormat/TUI_SURVEY.md at the hub root).
"""

import codecs
import re
import time

from winpty import PTY
import pyte

UP = "\x1b[A"
DOWN = "\x1b[B"
ENTER = "\r"
ESC = "\x1b"

POLL = 0.1  # seconds between screen polls while waiting
SETTLE = 0.3  # quiet period that ends one ConPTY output burst
CAP = 2.0  # max seconds a single _pump may spend draining

# Selected-row markers in preference order: Unicode first, then the ASCII
# fallback the sample TUIs use at L1 (BoxAscii.Bullet = '>').
MARKERS = ("\u25ba", ">")


class TuiDriver:
    def __init__(self, cols=100, rows=40):
        self.cols, self.rows = cols, rows
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.Stream(self.screen)
        self.pty = PTY(cols, rows)
        self.raw = ""
        # Chunks can split a multibyte char; decode incrementally so the
        # pieces join instead of becoming two U+FFFD.
        self._decoder = codecs.getincrementaldecoder("utf-8")("replace")

    def spawn(self, app, args="", cwd=None, env=None):
        if isinstance(env, dict):  # pywinpty wants "k=v\0k=v\0" string
            env = "\0".join(f"{k}={v}" for k, v in env.items()) + "\0"
        self.pty.spawn(app, args, cwd=cwd, env=env)

    def _pump(self, settle=SETTLE, cap=CAP):
        """Drain output until the stream goes quiet.

        One non-blocking read is never enough: ConPTY delivers in bursts,
        so a single pump observes a stale screen (measured: marker rows
        lagging ~4s behind earlier text). Keep reading until `settle`
        seconds pass with no new data (or `cap` seconds total).
        """
        if self.pty is None:
            return
        end = time.time() + cap
        quiet_until = time.time() + settle
        while time.time() < min(end, quiet_until):
            try:
                chunk = self.pty.read(blocking=False)
            except Exception:
                chunk = ""
            if not chunk:
                try:
                    if self.pty.iseof():  # app exited: stop draining
                        break
                except Exception:
                    pass
                time.sleep(0.05)
                continue
            if isinstance(chunk, bytes):
                chunk = self._decoder.decode(chunk)
            self.raw += chunk
            try:
                self.stream.feed(chunk)
            except Exception:
                # Keep damage local to the offending char: a chunk split
                # mid-sequence can abort the feed, so re-feed one by one
                # and let later absolute repaints resync the screen.
                for ch in chunk:
                    try:
                        self.stream.feed(ch)
                    except Exception:
                        pass
            quiet_until = time.time() + settle

    def snapshot(self):
        self._pump()
        return "\n".join(ln.rstrip() for ln in self.screen.display)

    @staticmethod
    def _marker_line(snap):
        lines = snap.splitlines()
        for marker in MARKERS:
            for ln in lines:
                if marker in ln:
                    return ln
        return ""

    def marker_line(self):
        return self._marker_line(self.snapshot())

    def wait_for(self, pattern, timeout=20.0):
        """Poll until `pattern` matches the raw tail or the rendered screen."""
        rx = re.compile(pattern)
        end = time.time() + timeout
        while time.time() < end:
            self._pump()
            if rx.search(self.raw[-30000:]):
                return True
            if rx.search("\n".join(self.screen.display)):
                return True
            time.sleep(POLL)
        raise TimeoutError(
            f"not seen within {timeout}s: {pattern!r}\n--- screen ---\n"
            + self.snapshot()
        )

    def wait_until(self, predicate, timeout=10.0, desc="condition"):
        """Poll until `predicate(snapshot)` is true; include the last screen."""
        end = time.time() + timeout
        snap = ""
        while time.time() < end:
            snap = self.snapshot()
            if predicate(snap):
                return True
            time.sleep(POLL)
        raise TimeoutError(f"{desc} not met within {timeout}s\n--- screen ---\n" + snap)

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
            time.sleep(POLL)
        raise TimeoutError(
            f"seen {len(rx.findall(self.raw))}x, wanted {count}x: {pattern!r}\n"
            "--- screen ---\n" + self.snapshot()
        )

    def wait_for_marker(self, text, timeout=10.0):
        end = time.time() + timeout
        while time.time() < end:
            if text in self._marker_line(self.snapshot()):
                return True
            time.sleep(POLL)
        raise TimeoutError(
            f"marker never on {text!r}\n--- screen ---\n" + self.snapshot()
        )

    def send(self, text):
        if self.pty is None:
            raise RuntimeError("driver is closed")
        self.pty.write(text)

    def close(self):
        """Release the ConPTY; the app under test should already have exited.

        pywinpty ends the winpty agent when the PTY object is dropped, so
        teardown is dropping our reference. Call it from ``finally`` after
        ``wait_for`` on the goodbye text so no agent outlives the test.
        """
        pty, self.pty = self.pty, None
        del pty
