import subprocess
import sys
from pathlib import Path


ORCA_DIR = Path(__file__).resolve().parent

TEST_FILES = [
    "lexer.py",
    "parser.py",
    "interpreter.py",
    "test_errors.py",
]


def run_test_file(filename):
    print(f"\nRunning {filename}...")

    result = subprocess.run(
        [sys.executable, filename],
        cwd=ORCA_DIR,
        capture_output=True,
        text=True,
        timeout=60,
    )

    if result.stdout:
        print(result.stdout)

    if result.stderr:
        print(result.stderr)

    if result.returncode == 0:
        print(f"PASSED: {filename}")
        return True

    print(f"FAILED: {filename}")
    return False


def main():
    print("========== ORCA TEST RUNNER ==========")

    passed = 0
    failed = 0

    for filename in TEST_FILES:
        if run_test_file(filename):
            passed += 1
        else:
            failed += 1

    print("\n========== TEST SUMMARY ==========")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total:  {passed + failed}")

    if failed:
        raise SystemExit(1)

    print("\nAll ORCA tests passed!")


if __name__ == "__main__":
    main()