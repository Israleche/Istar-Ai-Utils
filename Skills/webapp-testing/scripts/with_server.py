#!/usr/bin/env python3
"""
Start one or more servers, wait for them to be ready, run a command, then clean up.

Usage:
    # Single server
    python scripts/with_server.py --server "npm run dev" --port 5173 -- python automation.py
    python scripts/with_server.py --server "npm start" --port 3000 -- python test.py

    # Multiple servers
    python scripts/with_server.py \
      --server "cd backend && python server.py" --port 3000 \
      --server "cd frontend && npm run dev" --port 5173 \
      -- python test.py

Notes:
    - Server output goes to a log file in the OS temp dir (portable, not a
      Unix-only path), and its tail is printed when a server fails to start,
      so a crash is visible.
    - A server that exits during startup fails the run immediately instead of
      waiting for the full timeout.
    - Cleanup stops the whole process tree (node/vite workers included).
"""

import argparse
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

READY_POLL_SECONDS = 0.5
LOG_TAIL_LINES = 20


def is_server_ready(port, timeout=30):
    """Wait for server to be ready by polling the port."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            with socket.create_connection(("localhost", port), timeout=1):
                return True
        except (socket.error, ConnectionRefusedError):
            time.sleep(READY_POLL_SECONDS)
    return False


def port_in_use(port):
    """Whether something already listens on the port (before we start anything)."""
    try:
        with socket.create_connection(("localhost", port), timeout=1):
            return True
    except (socket.error, ConnectionRefusedError):
        return False


def log_tail(log_path, lines=LOG_TAIL_LINES):
    """Last lines of a server log, for error messages."""
    try:
        text = Path(log_path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    return "\n".join(text.splitlines()[-lines:])


def start_server(cmd, log_path):
    """Start a server with its output redirected to log_path.

    shell=True supports commands with cd and &&. A new process group/session
    lets the cleanup step kill the whole tree (npm -> node -> vite workers).
    """
    kwargs = {}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    with open(log_path, "w", encoding="utf-8") as log:
        return subprocess.Popen(
            cmd, shell=True, stdout=log, stderr=subprocess.STDOUT, **kwargs
        )


def wait_for_server(process, port, timeout):
    """Wait until the port answers, failing fast if the server process exits."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if process.poll() is not None:
            return False, f"server exited early with code {process.returncode}"
        try:
            with socket.create_connection(("localhost", port), timeout=1):
                return True, None
        except (socket.error, ConnectionRefusedError):
            time.sleep(READY_POLL_SECONDS)
    return False, f"timed out after {timeout}s"


def stop_server(process):
    """Stop a server and its children, escalating to kill after 5 seconds."""
    if process.poll() is not None:
        return
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else:
            os.killpg(os.getpgid(process.pid), signal.SIGTERM)
        process.wait(timeout=5)
    except (subprocess.TimeoutExpired, ProcessLookupError, OSError):
        process.kill()
        process.wait()


def main():
    parser = argparse.ArgumentParser(description="Run command with one or more servers")
    parser.add_argument(
        "--server",
        action="append",
        dest="servers",
        required=True,
        help="Server command (can be repeated)",
    )
    parser.add_argument(
        "--port",
        action="append",
        dest="ports",
        type=int,
        required=True,
        help="Port for each server (must match --server count)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="Timeout in seconds per server (default: 30)",
    )
    parser.add_argument(
        "command", nargs=argparse.REMAINDER, help="Command to run after server(s) ready"
    )

    args = parser.parse_args()

    # Remove the '--' separator if present
    if args.command and args.command[0] == "--":
        args.command = args.command[1:]

    if not args.command:
        print("Error: No command specified to run")
        sys.exit(1)

    # Parse server configurations
    if len(args.servers) != len(args.ports):
        print("Error: Number of --server and --port arguments must match")
        sys.exit(1)

    servers = []
    for cmd, port in zip(args.servers, args.ports):
        servers.append({"cmd": cmd, "port": port})

    log_dir = tempfile.mkdtemp(prefix="with_server_")
    server_processes = []

    try:
        # Start all servers
        for i, server in enumerate(servers):
            print(f"Starting server {i + 1}/{len(servers)}: {server['cmd']}")

            if port_in_use(server["port"]):
                print(
                    f"Warning: port {server['port']} is already in use; readiness may "
                    "pass for a server this script did not start",
                    file=sys.stderr,
                )

            log_path = os.path.join(log_dir, f"server_{i + 1}.log")
            process = start_server(server["cmd"], log_path)
            server_processes.append(process)

            # Wait for this server to be ready
            print(f"Waiting for server on port {server['port']}...")
            ready, reason = wait_for_server(
                process, server["port"], timeout=args.timeout
            )
            if not ready:
                message = f"Server failed to start on port {server['port']}: {reason}"
                output = log_tail(log_path)
                if output:
                    message += f"\n--- server output ---\n{output}"
                print(message, file=sys.stderr)
                sys.exit(1)

            print(f"Server ready on port {server['port']}")

        print(f"\nAll {len(servers)} server(s) ready")

        # Run the command
        print(f"Running: {' '.join(args.command)}\n")
        result = subprocess.run(args.command)
        sys.exit(result.returncode)

    finally:
        # Clean up all servers
        print(f"\nStopping {len(server_processes)} server(s)...")
        for i, process in enumerate(server_processes):
            stop_server(process)
            print(f"Server {i + 1} stopped")
        shutil.rmtree(log_dir, ignore_errors=True)
        print("All servers stopped")


if __name__ == "__main__":
    main()
