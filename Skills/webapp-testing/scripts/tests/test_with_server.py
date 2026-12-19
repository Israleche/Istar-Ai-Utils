"""Regression tests for with_server.py.

The helper starts one or more servers, waits for their ports, runs a command
and always cleans up. A regression in readiness polling or cleanup would
either hang automation or leak background servers, so these tests pin both
against a fake server in a temp dir (no real web server, no network beyond
localhost).
"""

import importlib.util
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "with_server.py"
SPEC = importlib.util.spec_from_file_location("with_server", SCRIPT)
W = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(W)

FAKE_SERVER = """
import os, socket, sys, time
port, stop = int(sys.argv[1]), sys.argv[2]
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("localhost", port))
s.listen()
deadline = time.time() + 30
while not os.path.exists(stop) and time.time() < deadline:
    time.sleep(0.05)
s.close()
"""


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("localhost", 0))
        return s.getsockname()[1]


def _fake_server_cmd(tmp_path: Path, port: int) -> str:
    script = tmp_path / "fake_server.py"
    if not script.exists():
        script.write_text(FAKE_SERVER)
    stop = tmp_path / "stop"
    return f'"{sys.executable}" "{script}" {port} "{stop}"'


def _run_cli(args: list[str], timeout: int = 60) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def test_is_server_ready_true_for_listening_socket():
    with socket.socket() as s:
        s.bind(("localhost", 0))
        s.listen()
        port = s.getsockname()[1]
        assert W.is_server_ready(port, timeout=2) is True


def test_is_server_ready_gives_up_after_timeout():
    port = _free_port()
    start = time.time()
    assert W.is_server_ready(port, timeout=1) is False
    # polls in 0.5s steps: it must honor the 1s timeout, not a default 30
    assert time.time() - start < 3


def test_runs_command_after_server_is_ready(tmp_path: Path):
    port = _free_port()
    try:
        r = _run_cli(
            [
                "--server",
                _fake_server_cmd(tmp_path, port),
                "--port",
                str(port),
                "--",
                sys.executable,
                "-c",
                "print('payload-run')",
            ]
        )
    finally:
        (tmp_path / "stop").write_text("")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Server ready" in r.stdout
    assert "payload-run" in r.stdout
    assert "All servers stopped" in r.stdout


def test_propagates_command_exit_code(tmp_path: Path):
    port = _free_port()
    try:
        r = _run_cli(
            [
                "--server",
                _fake_server_cmd(tmp_path, port),
                "--port",
                str(port),
                "--",
                sys.executable,
                "-c",
                "import sys; sys.exit(7)",
            ]
        )
    finally:
        (tmp_path / "stop").write_text("")
    assert r.returncode == 7


def test_two_servers_both_must_be_ready(tmp_path: Path):
    p1, p2 = _free_port(), _free_port()
    try:
        r = _run_cli(
            [
                "--server",
                _fake_server_cmd(tmp_path, p1),
                "--port",
                str(p1),
                "--server",
                _fake_server_cmd(tmp_path, p2),
                "--port",
                str(p2),
                "--",
                sys.executable,
                "-c",
                "print('two-ok')",
            ]
        )
    finally:
        (tmp_path / "stop").write_text("")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "All 2 server(s) ready" in r.stdout
    assert "two-ok" in r.stdout


def test_server_count_mismatch_is_rejected(tmp_path: Path):
    r = _run_cli(
        ["--server", "echo hi", "--port", "1", "--port", "2", "--", "echo", "x"]
    )
    assert r.returncode == 1
    assert "must match" in r.stdout


def test_missing_command_is_rejected():
    r = _run_cli(["--server", "echo hi", "--port", "1"])
    assert r.returncode == 1
    assert "No command" in r.stdout


def test_failing_server_fails_the_run(tmp_path: Path):
    port = _free_port()
    # the "server" exits immediately without listening: readiness must time out
    r = _run_cli(
        [
            "--server",
            f'"{sys.executable}" -c "pass"',
            "--port",
            str(port),
            "--timeout",
            "1",
            "--",
            sys.executable,
            "-c",
            "print('never')",
        ]
    )
    assert r.returncode != 0
    assert "Server failed to start" in (r.stdout + r.stderr)
    assert "never" not in r.stdout


def test_server_exiting_early_fails_fast_with_its_output(tmp_path: Path):
    port = _free_port()
    crashing = tmp_path / "crashing_server.py"
    crashing.write_text("import sys\nprint('boom: cannot bind')\nsys.exit(3)\n")
    start = time.time()
    r = _run_cli(
        [
            "--server",
            f'"{sys.executable}" "{crashing}"',
            "--port",
            str(port),
            "--timeout",
            "30",
            "--",
            sys.executable,
            "-c",
            "print('never')",
        ]
    )
    elapsed = time.time() - start
    out = r.stdout + r.stderr
    assert r.returncode != 0
    assert "Server failed to start" in out
    assert "server exited early with code 3" in out
    assert "boom: cannot bind" in out  # the server log is surfaced, not swallowed
    assert "never" not in r.stdout
    assert elapsed < 15  # failed fast instead of waiting the full 30s timeout


def test_warns_when_port_is_already_taken(tmp_path: Path):
    with socket.socket() as s:
        s.bind(("localhost", 0))
        s.listen()
        port = s.getsockname()[1]
        try:
            r = _run_cli(
                [
                    "--server",
                    _fake_server_cmd(tmp_path, port),
                    "--port",
                    str(port),
                    "--",
                    sys.executable,
                    "-c",
                    "print('ran')",
                ]
            )
        finally:
            (tmp_path / "stop").write_text("")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "already in use" in (r.stdout + r.stderr)
    assert "ran" in r.stdout
