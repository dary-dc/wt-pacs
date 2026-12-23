"""TCP on 127.0.0.1:FROM to 127.0.0.1:TO, all addresses listened on, nothing on UDP: tcp_forward.py FROM TO.

The fallback arm's WebSocket door: docs/native/evidence/viewer-over-its-own-webtransport.md §The fixture and the arms.
"""
import asyncio
import sys


async def pipe(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    finally:
        writer.close()


async def main(listen, to):
    async def accept(r, w):
        tr, tw = await asyncio.open_connection("127.0.0.1", to)
        await asyncio.gather(pipe(r, tw), pipe(tr, w), return_exceptions=True)

    server = await asyncio.start_server(accept, "0.0.0.0", listen)
    async with server:
        await server.serve_forever()


asyncio.run(main(int(sys.argv[1]), int(sys.argv[2])))
