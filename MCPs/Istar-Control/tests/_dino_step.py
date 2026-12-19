"""Launch steps for chrome://dino through a dedicated auto-approve istar-control child."""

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
            steps = [
                ("focus_window", {"hwnd": hwnd}),
            ]
            for name, args in steps:
                result = await session.call_tool(name, args)
                print(name, "=>", result.content[0].text if result.content else "image")


asyncio.run(main())
