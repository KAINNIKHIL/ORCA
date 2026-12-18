
import subprocess
import sys
import tempfile
from pathlib import Path


ORCA_DIR = Path(__file__).resolve().parent
ORCA_SCRIPT = ORCA_DIR / "orca.py"


TEST_CASES = [
    {
        "name": "Invalid character",
        "code": "display(@)",
        "expected": "Unexpected character",
    },
    {
        "name": "Missing closing bracket",
        "code": "display(10",
        "expected": "Expected ')' after display expression",
    },
    {
        "name": "Undefined variable",
        "code": "display(power)",
        "expected": "Undefined variable 'power'",
    },
    {
        "name": "Division by zero",
        "code": "display(10 / 0)",
        "expected": "Division by zero",
    },
    {
        "name": "Invalid condition type",
        "code": 'if 10 {\n    display("Hello")\n}',
        "expected": "Condition must evaluate to a boolean",
    },
    {
        "name": "Undefined function",
        "code": "unknown()",
        "expected": "Undefined function 'unknown'",
    },
]


def run_test(test_case):
    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = Path(temp_dir) / "test.orca"
        file_path.write_text(
            test_case["code"],
            encoding="utf-8",
        )

        result = subprocess.run(
            [
                sys.executable,
                str(ORCA_SCRIPT),
                str(file_path),
            ],
            capture_output=True,
            text=True,
            cwd=ORCA_DIR,
            timeout=10,
        )

        output = result.stdout + result.stderr

        assert result.returncode != 0, (
            f"{test_case['name']}: Expected an error, "
            "but program succeeded."
        )

        assert test_case["expected"] in output, (
            f"{test_case['name']}: Expected message not found.\n"
            f"Expected: {test_case['expected']}\n"
            f"Actual output:\n{output}"
        )

        assert "ORCA " in output and " Error" in output, (
            f"{test_case['name']}: ORCA error formatter "
            "was not used.\n"
            f"{output}"
        )

        assert "^" in output, (
            f"{test_case['name']}: Source caret was not displayed.\n"
            f"{output}"
        )

        print(f"PASSED: {test_case['name']}")


def run_all_tests():
    print("=== ORCA Integrated Error Tests ===\n")

    for test_case in TEST_CASES:
        run_test(test_case)

    print("\nAll integrated error tests passed!")


if __name__ == "__main__":
    run_all_tests()
