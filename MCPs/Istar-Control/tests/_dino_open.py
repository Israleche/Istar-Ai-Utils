"""Open chrome://dino in the real Chrome window via desktop input, through istar-control."""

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

            async def step(name, args):
                result = await session.call_tool(name, args)
                print(
                    name,
                    "=>",
                    [getattr(c, "text", type(c).__name__)[:80] for c in (result.content or [])],
                )

            await step("focus_window", {"hwnd": hwnd})
            await asyncio.sleep(0.4)
            await step("desktop_press_keys", {"hwnd": hwnd, "keys": ["ctrl", "t"]})
            await asyncio.sleep(0.6)
            await step("desktop_type_text", {"hwnd": hwnd, "text": "chrome://dino"})
            await step("desktop_press_key", {"hwnd": hwnd, "key": "enter"})
            await asyncio.sleep(2.0)


asyncio.run(main())
