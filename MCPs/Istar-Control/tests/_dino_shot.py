"""Capture a screen crop or WGC window image to a PNG file; inspect base64 from MCP."""

import asyncio
import base64
import sys


async def main():
    hwnd = int(sys.argv[1])
    out_path = sys.argv[2]
    data_dir = sys.argv[3]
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
            for block in result.content:
                data = getattr(block, "data", None)
                mime = getattr(block, "mimeType", None)
                print(
                    "block type:",
                    type(block).__name__,
                    "mime:",
                    mime,
                    "data_is_str:",
                    isinstance(data, str),
                )
                if isinstance(data, str):
                    png = base64.b64decode(data)
                    with open(out_path, "wb") as fh:
                        fh.write(png)
                    print("saved", out_path, len(png), "bytes")
                elif isinstance(data, (bytes, bytearray)):
                    with open(out_path, "wb") as fh:
                        fh.write(data)
                    print("saved raw", out_path, len(data), "bytes")


asyncio.run(main())
