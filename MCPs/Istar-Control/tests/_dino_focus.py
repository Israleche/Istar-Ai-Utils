"""Try to bring Chrome hwnd to foreground with Alt+Tab; verify via screenshot."""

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

            async def call(name, args):
                result = await session.call_tool(name, args)
                text = ""
                for block in result.content or []:
                    text += getattr(block, "text", "") or ""
                return result.isError, text.strip()[:120]

            for attempt in range(1, 25):
                _, out = await call(
                    "desktop_press_keys", {"hwnd": hwnd, "keys": ["ALT", "TAB"], "duration": 0.2}
                )
                await asyncio.sleep(0.45)
                is_err, out = await call("desktop_screenshot", {"hwnd": hwnd})
                print(f"attempt {attempt}: screenshot err={is_err} {out!r}")
                if not is_err:
                    print("CHROME_FOREGROUND")
                    break


asyncio.run(main())
