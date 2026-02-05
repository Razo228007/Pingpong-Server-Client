"""
Script Name:        Async_PingPong_Server.py

Description:        This script implements an asynchronous TCP
server using Python asyncio. The server accepts
connections from multiple clients, processes
PING requests with randomized delays, and sends
PONG responses. A 10% packet drop simulation
is included to emulate unreliable networking.

```
                 The server also broadcasts periodic keepalive
                 messages to all connected clients and maintains
                 a structured log file recording all requests,
                 responses, timestamps, and ignored messages.
```

Author:             Razmik Bazeyan

Created On:         04.02.2026
Last Modified:      05.02.2026
Version:            1.0
Python Version:     3.10+

Usage:
python server.py

Dependencies:
- asyncio
- random
- pathlib
- datetime

Notes:
- Communication uses TCP over localhost (127.0.0.1).
- Messages are ASCII text terminated by newline
- Server assigns sequential IDs to all outgoing responses
- Logs are saved to server.log
-------------------------------
"""



import asyncio
import random
from pathlib import Path
from common import now_date, now_time, make_log_line

HOST = "127.0.0.1"
PORT = 8888


class Server:
    def __init__(self):
        self.clients = {}
        self.client_counter = 0
        self.response_counter = 0
        self.lock = asyncio.Lock()

        self.log_file = Path("server.log").open("w", encoding="utf-8")

    async def next_response_id(self):
        async with self.lock:
            rid = self.response_counter
            self.response_counter += 1
            return rid

    async def log(self, req_time, req_text, resp_time, resp_text):
        self.log_file.write(
            make_log_line(
                now_date(),
                req_time,
                req_text,
                resp_time,
                resp_text,
            )
        )
        self.log_file.flush()

    async def handle_client(self, reader, writer):
        self.client_counter += 1
        cid = self.client_counter
        self.clients[cid] = writer

        print(f"Client {cid} connected")

        try:
            while True:
                data = await reader.readline()
                if not data:
                    break

                req_time = now_time()
                req_text = data.decode().strip()

                # 10% ignore
                if random.random() < 0.1:
                    await self.log(
                        req_time,
                        req_text,
                        "(проигнорировано)",
                        "(проигнорировано)",
                    )
                    continue

                await asyncio.sleep(random.uniform(0.1, 1.0))

                req_id = req_text.split("]")[0][1:]
                resp_id = await self.next_response_id()

                resp_text = f"[{resp_id}/{req_id}] PONG ({cid})"

                writer.write((resp_text + "\n").encode())
                await writer.drain()

                resp_time = now_time()

                await self.log(
                    req_time,
                    req_text,
                    resp_time,
                    resp_text,
                )

        finally:
            print(f"Client {cid} disconnected")
            self.clients.pop(cid, None)
            writer.close()
            await writer.wait_closed()

    async def keepalive(self):
        while True:
            await asyncio.sleep(5)

            if not self.clients:
                continue

            rid = await self.next_response_id()
            msg = f"[{rid}] keepalive\n"

            for w in self.clients.values():
                w.write(msg.encode())

            await asyncio.gather(
                *(w.drain() for w in self.clients.values()),
                return_exceptions=True,
            )

    async def run(self):
        server = await asyncio.start_server(
            self.handle_client,
            HOST,
            PORT,)

        print(f"Server running on {HOST}:{PORT}")

        asyncio.create_task(self.keepalive())

        async with server:
            await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(Server().run())
    except KeyboardInterrupt:
        print("Server stopped")
