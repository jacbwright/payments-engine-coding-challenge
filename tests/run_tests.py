from __future__ import annotations

import difflib
import subprocess
import sys
from pathlib import Path

TEST_CASES = [
    "basic_deposits_withdrawals",
    "dispute_resolve_flow",
    "dispute_chargeback_flow",
    "invalid_rows_and_duplicates",
]


def run_case(project_dir: Path, tests_dir: Path, name: str) -> bool:
    engine = project_dir / "engine.py"
    input_csv = tests_dir / f"{name}.csv"
    expected_file = tests_dir / "expected" / f"{name}.txt"

    if not input_csv.is_file():
        print(f"FAIL: {name} (missing input file: {input_csv})")
        return False

    if not expected_file.is_file():
        print(f"FAIL: {name} (missing expected file: {expected_file})")
        return False

    result = subprocess.run(
        [sys.executable, str(engine), str(input_csv)],
        capture_output=True,
        text=True,
        cwd=project_dir,
    )

    if result.returncode != 0:
        print(f"FAIL: {name} (engine execution failed with exit code {result.returncode})")
        stderr = result.stderr.rstrip()
        if stderr:
            print(stderr)
        return False

    actual = result.stdout
    expected = expected_file.read_text(encoding="utf-8")

    if actual == expected:
        print(f"PASS: {name}")
        return True

    print(f"FAIL: {name}")
    diff = difflib.unified_diff(
        expected.splitlines(),
        actual.splitlines(),
        fromfile=str(expected_file),
        tofile=f"<actual:{name}>",
        lineterm="",
    )
    for line in diff:
        print(line)
    return False


def main() -> int:
    tests_dir = Path(__file__).resolve().parent
    project_dir = tests_dir.parent

    passed = 0
    for name in TEST_CASES:
        if run_case(project_dir, tests_dir, name):
            passed += 1

    if passed != len(TEST_CASES):
        return 1

    print(f"All {passed} tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
