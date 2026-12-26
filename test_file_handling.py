import os
import tempfile
from pathlib import Path

from lexer import Lexer
from parser import Parser
from interpreter import Interpreter
from errors import OrcaRuntimeError, OrcaTypeError


def run_orca(source):
    interpreter = Interpreter()
    statements = Parser(Lexer(source).tokenize()).parse()
    interpreter.execute_program(statements)
    return interpreter


def expect_error(source, error_class, expected_message):
    try:
        run_orca(source)
    except error_class as error:
        assert expected_message in str(error), (
            f"Expected '{expected_message}' in '{error}'"
        )
    else:
        raise AssertionError(
            f"Expected {error_class.__name__} containing '{expected_message}'"
        )


def run_file_handling_tests():
    print("=== ORCA File Handling Tests ===")

    with tempfile.TemporaryDirectory() as temp_dir:
        test_dir = Path(temp_dir)
        original_dir = Path.cwd()

        try:
            os.chdir(test_dir)

            # Test 1: Write and read
            run_orca('write("data.txt", "Hello ORCA!")')
            assert Path("data.txt").read_text(encoding="utf-8") == "Hello ORCA!"
            assert run_orca('display(read("data.txt"))').output_log == [
                "Hello ORCA!"
            ]
            print("PASSED: Write and read")

            # Test 2: Append
            run_orca('append("data.txt", " Again")')
            assert Path("data.txt").read_text(encoding="utf-8") == (
                "Hello ORCA! Again"
            )
            print("PASSED: Append")

            # Test 3: Unicode
            run_orca('write("unicode.txt", "नमस्ते ")')
            assert run_orca('display(read("unicode.txt"))').output_log == [
                "नमस्ते "
            ]
            print("PASSED: Unicode support")

            # Test 4: Missing file
            expect_error(
                'read("missing.txt")',
                OrcaRuntimeError,
                "does not exist"
            )
            print("PASSED: Missing file")

            # Test 5: Invalid path type
            expect_error(
                "read(123)",
                OrcaTypeError,
                "File path must be a string"
            )
            print("PASSED: Invalid path type")

            # Test 6: Invalid content type
            expect_error(
                'write("data.txt", 123)',
                OrcaTypeError,
                "content must be a string"
            )
            print("PASSED: Invalid content type")

            # Test 7: Wrong argument count
            expect_error(
                'append("data.txt")',
                OrcaTypeError,
                "requires exactly 2 arguments"
            )
            print("PASSED: Wrong argument count")

            # Test 8: Outside directory access
            expect_error(
                'read("../outside.txt")',
                OrcaRuntimeError,
                "outside the working directory"
            )
            print("PASSED: Outside directory restriction")

            # Test 9: Return values
            interpreter = run_orca('''
write("return.txt", "Test")
result = append("return.txt", " Again")
display(type(result))
''')
            assert interpreter.output_log == ["null"]
            print("PASSED: Null return value")

            # Test 10: Replace content
            run_orca('write("replace.txt", "Apple Banana Apple")')
            run_orca('replace("replace.txt", "Apple", "Mango")')
            assert Path("replace.txt").read_text(encoding="utf-8") == (
                "Mango Banana Mango"
            )
            print("PASSED: Replace multiple occurrences")

            # Test 11: Replace missing text
            run_orca('replace("replace.txt", "Python", "Java")')
            assert Path("replace.txt").read_text(encoding="utf-8") == (
                "Mango Banana Mango"
            )
            print("PASSED: Replace text not found")

            # Test 12: Replace wrong argument count
            expect_error(
                'replace("replace.txt", "Hello")',
                OrcaTypeError,
                "requires exactly 3 arguments"
            )
            print("PASSED: Replace wrong argument count")

            # Test 13: Rename file successfully
            run_orca('write("old.txt", "Hello ORCA")')
            run_orca('rename("old.txt", "new.txt")')
            assert Path("new.txt").read_text(encoding="utf-8") == "Hello ORCA"
            assert not Path("old.txt").exists()
            print("PASSED: Rename file")

            # Test 14: Rename missing file
            expect_error(
                'rename("missing.txt", "new.txt")',
                OrcaRuntimeError,
                "does not exist"
            )
            print("PASSED: Rename missing file")

            # Test 15: Rename to existing destination
            run_orca('write("source.txt", "Source")')
            run_orca('write("destination.txt", "Destination")')
            expect_error(
                'rename("source.txt", "destination.txt")',
                OrcaRuntimeError,
                "already exists"
            )
            assert Path("source.txt").read_text(encoding="utf-8") == "Source"
            assert Path("destination.txt").read_text(encoding="utf-8") == (
                "Destination"
            )
            print("PASSED: Rename to existing destination")

            # Test 16: Rename with wrong argument count
            expect_error(
                'rename("old.txt")',
                OrcaTypeError,
                "exactly 2 arguments"
            )
            print("PASSED: Rename wrong argument count")

            # Test 17: Delete file successfully
            run_orca('write("delete_test.txt", "Temporary content")')
            run_orca('delete("delete_test.txt")')
            assert not Path("delete_test.txt").exists()
            print("PASSED: Delete file")

            # Test 18: Delete missing file
            expect_error(
                'delete("missing_delete.txt")',
                OrcaRuntimeError,
                "does not exist"
            )
            print("PASSED: Delete missing file")

            # Test 19: Delete invalid path type
            expect_error(
                "delete(123)",
                OrcaTypeError,
                "must be a string"
            )
            print("PASSED: Delete invalid path type")

            # Test 20: Delete wrong argument count
            expect_error(
                'delete("a.txt", "b.txt")',
                OrcaTypeError,
                "exactly 1 argument"
            )
            print("PASSED: Delete wrong argument count")

            # Test 21: Delete directory protection
            expect_error(
                'delete(".")',
                OrcaRuntimeError,
                "is not a file"
            )
            print("PASSED: Delete directory protection")

            # Test 22: Exists - existing file
            run_orca('write("exists_test.txt", "Hello ORCA")')
            assert run_orca(
                'display(exists("exists_test.txt"))'
            ).output_log == ["true"]
            print("PASSED: Exists existing file")

            # Test 23: Exists - missing file
            assert run_orca(
                'display(exists("missing_exists.txt"))'
            ).output_log == ["false"]
            print("PASSED: Exists missing file")

            # Test 24: Exists - existing directory
            assert run_orca('display(exists("."))').output_log == ["true"]
            print("PASSED: Exists directory")

            # Test 25: Exists - invalid type
            expect_error(
                "exists(123)",
                OrcaTypeError,
                "must be a string"
            )
            print("PASSED: Exists invalid type")

            # Test 26: Exists - wrong argument count
            expect_error(
                'exists("a.txt", "b.txt")',
                OrcaTypeError,
                "exactly 1 argument"
            )
            print("PASSED: Exists wrong argument count")

        finally:
            os.chdir(original_dir)

    print("All file handling tests passed!")


if __name__ == "__main__":
    run_file_handling_tests()