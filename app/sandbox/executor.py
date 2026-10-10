import ctypes
import ctypes.wintypes as wintypes
import subprocess
import sys
import tempfile
from pathlib import Path
import os

DEFAULT_TIMEOUT_SECONDS = 5
DEFAULT_MEMORY_LIMIT_MB = 512

# --- Windows Job Object bindings (via ctypes) --------------------------------
# We enforce memory limits using a Windows Job Object instead of external
# psutil polling. Polling proved unreliable on this setup (verified via
# test_sandbox_memory_debug.py - the external view of the process's RSS never
# updated even once across 5+ seconds, while the child's own self-reported
# RSS climbed past 490MB in the same window). A Job Object limit is enforced
# by the OS kernel itself: once the process's committed memory exceeds the
# cap, its own memory-allocation calls fail immediately - a hard guarantee,
# not a sampled approximation.

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

_JobObjectExtendedLimitInformation = 9
_JOB_OBJECT_LIMIT_PROCESS_MEMORY = 0x00000100


class _IO_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("ReadOperationCount", ctypes.c_ulonglong),
        ("WriteOperationCount", ctypes.c_ulonglong),
        ("OtherOperationCount", ctypes.c_ulonglong),
        ("ReadTransferCount", ctypes.c_ulonglong),
        ("WriteTransferCount", ctypes.c_ulonglong),
        ("OtherTransferCount", ctypes.c_ulonglong),
    ]


class _JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("PerProcessUserTimeLimit", ctypes.c_longlong),
        ("PerJobUserTimeLimit", ctypes.c_longlong),
        ("LimitFlags", wintypes.DWORD),
        ("MinimumWorkingSetSize", ctypes.c_size_t),
        ("MaximumWorkingSetSize", ctypes.c_size_t),
        ("ActiveProcessLimit", wintypes.DWORD),
        ("Affinity", ctypes.c_size_t),
        ("PriorityClass", wintypes.DWORD),
        ("SchedulingClass", wintypes.DWORD),
    ]


class _JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("BasicLimitInformation", _JOBOBJECT_BASIC_LIMIT_INFORMATION),
        ("IoInfo", _IO_COUNTERS),
        ("ProcessMemoryLimit", ctypes.c_size_t),
        ("JobMemoryLimit", ctypes.c_size_t),
        ("PeakProcessMemoryUsed", ctypes.c_size_t),
        ("PeakJobMemoryUsed", ctypes.c_size_t),
    ]


def _create_memory_limited_job(memory_limit_bytes: int):
    hJob = kernel32.CreateJobObjectW(None, None)
    if not hJob:
        raise ctypes.WinError(ctypes.get_last_error())

    info = _JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
    info.BasicLimitInformation.LimitFlags = _JOB_OBJECT_LIMIT_PROCESS_MEMORY
    info.ProcessMemoryLimit = memory_limit_bytes

    ok = kernel32.SetInformationJobObject(
        hJob,
        _JobObjectExtendedLimitInformation,
        ctypes.byref(info),
        ctypes.sizeof(info),
    )
    if not ok:
        raise ctypes.WinError(ctypes.get_last_error())

    return hJob


def _assign_process_to_job(hJob, process_handle):
    ok = kernel32.AssignProcessToJobObject(hJob, process_handle)
    if not ok:
        raise ctypes.WinError(ctypes.get_last_error())


# --- Execution ----------------------------------------------------------------

class ExecutionResult:
    def __init__(self, stdout, stderr, timed_out, memory_exceeded, exit_code):
        self.stdout = stdout
        self.stderr = stderr
        self.timed_out = timed_out
        self.memory_exceeded = memory_exceeded
        self.exit_code = exit_code


def _run_single(code: str, stdin_input: str, timeout_seconds: float, memory_limit_mb: float) -> ExecutionResult:
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(code)
        script_path = f.name

    env = os.environ.copy()
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["OMP_NUM_THREADS"] = "1"
    env["MKL_NUM_THREADS"] = "1"

    process = subprocess.Popen(
    [sys.executable, script_path],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    env=env,
    )

    try:
        hJob = _create_memory_limited_job(int(memory_limit_mb * 1024 * 1024))
        _assign_process_to_job(hJob, int(process._handle))
    except OSError as e:
        process.kill()
        process.wait()
        Path(script_path).unlink(missing_ok=True)
        raise RuntimeError(f"Failed to set up memory-limited sandbox: {e}")

    timed_out = False
    try:
        stdout, stderr = process.communicate(input=stdin_input, timeout=timeout_seconds)
    except subprocess.TimeoutExpired:
        process.kill()
        stdout, stderr = process.communicate()
        timed_out = True
    finally:
        Path(script_path).unlink(missing_ok=True)

    # The OS-enforced job limit causes the child's own allocator to fail once
    # it exceeds the cap - in CPython this surfaces as a MemoryError traceback
    # on stderr with a non-zero exit code.
    memory_exceeded = (not timed_out) and process.returncode != 0 and "MemoryError" in (stderr or "")

    return ExecutionResult(
        stdout=stdout,
        stderr=stderr,
        timed_out=timed_out,
        memory_exceeded=memory_exceeded,
        exit_code=process.returncode,
    )


def run_code_against_tests(
    code: str,
    test_cases: list[dict],
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    memory_limit_mb: float = DEFAULT_MEMORY_LIMIT_MB,
) -> dict:
    results = []
    passed_count = 0

    for i, case in enumerate(test_cases):
        exec_result = _run_single(code, case["input"], timeout_seconds, memory_limit_mb)

        if exec_result.timed_out:
            status = "timeout"
        elif exec_result.memory_exceeded:
            status = "memory_limit_exceeded"
        elif exec_result.exit_code != 0:
            status = "runtime_error"
        elif exec_result.stdout.strip() == case["expected_output"].strip():
            status = "passed"
            passed_count += 1
        else:
            status = "wrong_output"

        results.append({
            "test_case_index": i,
            "status": status,
            "expected_output": case["expected_output"],
            "actual_output": exec_result.stdout.strip(),
            "stderr": exec_result.stderr.strip() if exec_result.stderr else None,
        })

    total = len(test_cases)
    score = passed_count / total if total > 0 else 0.0

    return {
        "score": round(score, 4),
        "passed": passed_count,
        "total": total,
        "results": results,
    }