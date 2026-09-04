"""
Tests for the sandboxed code execution engine - focused on the two safety
properties that matter most: timeout enforcement and memory limit enforcement.
"""
import time
from app.sandbox.executor import run_code_against_tests


class TestSandboxCorrectness:
    def test_correct_code_passes_all_cases(self):
        code = "a, b = map(int, input().split())\nprint(a + b)"
        test_cases = [
            {"input": "2 3", "expected_output": "5"},
            {"input": "10 20", "expected_output": "30"},
        ]
        result = run_code_against_tests(code, test_cases)
        assert result["score"] == 1.0
        assert result["passed"] == 2

    def test_wrong_code_fails_with_correct_actual_output(self):
        code = "a, b = map(int, input().split())\nprint(a - b)"
        test_cases = [{"input": "2 3", "expected_output": "5"}]
        result = run_code_against_tests(code, test_cases)
        assert result["score"] == 0.0
        assert result["results"][0]["status"] == "wrong_output"
        assert result["results"][0]["actual_output"] == "-1"


class TestSandboxSafety:
    def test_infinite_loop_is_killed_by_timeout(self):
        code = "while True:\n    pass"
        start = time.time()
        result = run_code_against_tests(
            code, [{"input": "", "expected_output": "x"}], timeout_seconds=2
        )
        elapsed = time.time() - start

        assert result["results"][0]["status"] == "timeout"
        assert elapsed < 5  # must not hang indefinitely

    def test_memory_hog_is_killed_by_memory_limit(self):
        code = (
            "data = []\n"
            "while True:\n"
            "    data.append('x' * 10_000_000)\n"
        )
        start = time.time()
        result = run_code_against_tests(
            code,
            [{"input": "", "expected_output": "x"}],
            timeout_seconds=10,
            memory_limit_mb=50,
        )
        elapsed = time.time() - start

        assert result["results"][0]["status"] == "memory_limit_exceeded"
        assert elapsed < 5  # OS-level limit should kill it fast, well before timeout