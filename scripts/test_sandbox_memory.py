from app.sandbox.executor import run_code_against_tests
import time

print("--- MEMORY-HOG CODE (should be killed for exceeding memory limit) ---")
memory_hog_code = """
data = []
while True:
    data.append("x" * 10_000_000)  # allocate ~10MB chunks repeatedly
"""
start = time.time()
result = run_code_against_tests(
    memory_hog_code,
    [{"input": "", "expected_output": "anything"}],
    timeout_seconds=10,       # generous timeout, so memory limit triggers first
    memory_limit_mb=50,        # low memory cap to trigger quickly
)
elapsed = time.time() - start
print(f"Score: {result['score']} ({result['passed']}/{result['total']})  |  took {elapsed:.1f}s")
for r in result["results"]:
    print(" ", r)