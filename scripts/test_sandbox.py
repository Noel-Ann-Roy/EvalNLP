from app.sandbox.executor import run_code_against_tests

print("--- CORRECT CODE (adds two numbers from stdin) ---")
correct_code = """
a, b = map(int, input().split())
print(a + b)
"""
test_cases = [
    {"input": "2 3", "expected_output": "5"},
    {"input": "10 20", "expected_output": "30"},
    {"input": "-5 5", "expected_output": "0"},
]
result = run_code_against_tests(correct_code, test_cases)
print(f"Score: {result['score']} ({result['passed']}/{result['total']})")
for r in result["results"]:
    print(" ", r)

print("\n--- WRONG CODE (subtracts instead of adds) ---")
wrong_code = """
a, b = map(int, input().split())
print(a - b)
"""
result = run_code_against_tests(wrong_code, test_cases)
print(f"Score: {result['score']} ({result['passed']}/{result['total']})")
for r in result["results"]:
    print(" ", r)

print("\n--- INFINITE LOOP (should time out, not hang) ---")
infinite_loop_code = """
while True:
    pass
"""
import time
start = time.time()
result = run_code_against_tests(infinite_loop_code, [{"input": "", "expected_output": "anything"}], timeout_seconds=3)
elapsed = time.time() - start
print(f"Score: {result['score']} ({result['passed']}/{result['total']})  |  took {elapsed:.1f}s")
for r in result["results"]:
    print(" ", r)