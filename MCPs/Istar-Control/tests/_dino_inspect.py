"""Capture and print raw block contents (types + truncated text) from desktop_screenshot."""

import asyncio
import sys


async def main():
    hwnd = int(sys.argv[1])
    data_dir = sys.argv[2]
    from mcp import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client

    env = {
        "ISTAR_CONTROL_AUTO_APPROVE": "1",
        "ISTAR_CONTROL_DATA_DIR": data_dir,
    }
    async with stdio_client(
        StdioServerParameters(command=sys.executable, args=["-m", "istar_control.server"], env=env)
    ) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            result = await session.call_tool("desktop_screenshot", {"hwnd": hwnd})
            print(type(result), [type(b).__name__ for b in (result.content or [])])
            for block in result.content or []:
                print("TEXT:", getattr(block, "text", None)[:500])
                print("ERR FLAG:", getattr(result, "isError", None))


asyncio.run(main())
