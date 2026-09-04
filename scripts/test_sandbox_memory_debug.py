import subprocess
import sys
import tempfile
import time
import psutil

# The child script reports its OWN memory usage as it grows, printed to stderr
# in real time, so we can compare against what our external monitor sees.
self_reporting_code = """
import sys
import time
import os
import psutil

proc = psutil.Process(os.getpid())
data = []
for i in range(50):
    data.append("x" * 10_000_000)  # ~10MB per iteration
    mem_mb = proc.memory_info().rss / (1024 * 1024)
    print(f"[CHILD SELF-REPORT] iteration {i}: {mem_mb:.1f} MB", file=sys.stderr, flush=True)
    time.sleep(0.1)
"""

with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
    f.write(self_reporting_code)
    script_path = f.name

process = subprocess.Popen(
    [sys.executable, script_path],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
)

print(f"Spawned PID: {process.pid}")

# External monitor, same as our real executor.py
try:
    ext_proc = psutil.Process(process.pid)
    for _ in range(20):
        try:
            mem_mb = ext_proc.memory_info().rss / (1024 * 1024)
            print(f"[EXTERNAL MONITOR] {mem_mb:.1f} MB")
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            print(f"[EXTERNAL MONITOR] exception: {e}")
            break
        time.sleep(0.3)
except psutil.NoSuchProcess:
    print("Could not attach external monitor - process not found")

stdout, stderr = process.communicate(timeout=10)
print("\n--- CHILD STDERR (self-reported memory) ---")
print(stderr)