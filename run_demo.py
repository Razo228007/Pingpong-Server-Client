import subprocess
import time
import sys

PYTHON = sys.executable

procs = [
    subprocess.Popen([PYTHON, "server.py"]),
    subprocess.Popen([PYTHON, "client.py", "client1"]),
    subprocess.Popen([PYTHON, "client.py", "client2"]),
]

print("Running for 5 minutes...")

time.sleep(300)

print("Stopping...")

for el in procs:
    el.terminate()
for el in procs:
    el.wait()
print("Finished. Check logs.")
