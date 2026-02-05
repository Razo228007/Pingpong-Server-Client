import asyncio
import random
import sys
from pathlib import Path
from common import now_date, now_time, make_log_line

HOST = "127.0.0.1"
PORT = 8888
TIMEOUT = 3


class Client:
    def __init__(self, name):
        self.name = name
        self.req_id = 0
        self.log_file = Path(f"{name}.log").open("w", encoding="utf-8")

    def log(self, send_t, req, recv_t, resp):
        self.log_file.write(
            make_log_line(
                now_date(),
                send_t,
                req,
                recv_t,
                resp,
            )
        )
        self.log_file.flush()

    async def run(self):
        reader, writer = await asyncio.open_connection(HOST, PORT)

        print(f"{self.name} connected")

        try:
            while True:
                await asyncio.sleep(random.uniform(0.3, 3.0))

                req_text = f"[{self.req_id}] PING"
                send_time = now_time()

                writer.write((req_text + "\n").encode())
                await writer.drain()

                try:
                    data = await asyncio.wait_for(
                        reader.readline(),
                        timeout=TIMEOUT,
                    )

                    recv_time = now_time()
                    resp_text = data.decode().strip()

                    if "keepalive" in resp_text:
                        self.log("", "", recv_time, resp_text)
                    else:
                        self.log(
                            send_time,
                            req_text,
                            recv_time,
                            resp_text,
                        )

                except asyncio.TimeoutError:
                    self.log(
                        send_time,
                        req_text,
                        now_time(),
                        "(таймаут)",
                    )

                self.req_id += 1

        finally:
            writer.close()
            await writer.wait_closed()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python client.py client_name")
        sys.exit(1)

    try:
        asyncio.run(Client(sys.argv[1]).run())
    except KeyboardInterrupt:
        print("Client stopped")
