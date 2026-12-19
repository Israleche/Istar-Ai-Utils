"""Probe: stdio MCP tool control_request on a live Chrome window; report only facts.

Checks: server prints tool call, we poll process windows for a dialog title.
Kills everything on exit unless KEEP=1.
"""

import asyncio
import subprocess
import sys


async def main():
    hwnd = int(sys.argv[1])
    from mcp import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client

    async with stdio_client(
        StdioServerParameters(
            command=sys.executable,
            args=["-m", "istar_control.server"],
            env={
                "ISTAR_CONTROL_AUTO_APPROVE": "0",
                "ISTAR_CONTROL_DATA_DIR": sys.argv[2],
            },
        )
    ) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            task = asyncio.create_task(
                session.call_tool(
                    "control_request",
                    {
                        "hwnd": hwnd,
                        "capabilities": ["focus", "input", "capture"],
                        "ttl_seconds": 120,
                    },
                )
            )
            for _ in range(16):  # ~8s
                await asyncio.sleep(0.5)
                out = subprocess.run(
                    [
                        "pwsh",
                        "-NoLogo",
                        "-NoProfile",
                        "-NonInteractive",
                        "-Command",
                        "Get-Process python | Where-Object MainWindowTitle -match 'approve control' | Select-Object Id,MainWindowTitle | Format-List",
                    ],
                    capture_output=True,
                    text=True,
                )
                if out.stdout.strip():
                    print("DIALOG SEEN:", out.stdout)
                    break
                if task.done():
                    print("call returned before dialog:", task.result().content[0].text[:120])
                    break
            else:
                print("dialog never seen within 8s")


asyncio.run(main())
