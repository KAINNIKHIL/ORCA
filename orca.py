import sys
import argparse
from pathlib import Path

from lexer import Lexer
from parser import Parser
from interpreter import Interpreter
from errors import OrcaError

ORCA_VERSION = "0.1.0"


def format_error(error, source):
    """Format an ORCA error with source line and caret."""

    message = error.message if isinstance(error, OrcaError) else str(error)

    line = getattr(error, "line", None)
    column = getattr(error, "column", None)

    error_type = (
        error.error_type
        if isinstance(error, OrcaError)
        else "ORCA Error"
    )

    if line is None:
        return f"{error_type}: {message}"

    lines = source.splitlines()

    location = f"{error_type} [Line {line}"

    if column is not None:
        location += f", Column {column}"

    location += f"]: {message}"

    if not 1 <= line <= len(lines):
        return location

    source_line = lines[line - 1]
    output = f"{location}\n\n{source_line}"

    if column is not None and column >= 1:
        output += "\n" + " " * (column - 1) + "^"

    return output


def run_repl():
    """Run the interactive ORCA shell with multiline block support."""

    interpreter = Interpreter()

    print(f"ORCA {ORCA_VERSION}")
    print("Type 'exit' or 'quit' to quit.\n")

    while True:
        source = ""

        try:
            source = input("orca> ")

            if source.strip() in ("exit", "quit"):
                print("Goodbye!")
                break

            if not source.strip():
                continue

            # Collect multiline blocks.
            while True:
                tokens = Lexer(source).tokenize()

                open_braces = sum(
                    1 for token in tokens
                    if token.type == "LBRACE"
                )

                close_braces = sum(
                    1 for token in tokens
                    if token.type == "RBRACE"
                )

                if open_braces <= close_braces:
                    break

                source += "\n" + input("... ")

            statements = Parser(tokens).parse()
            interpreter.execute_program(statements)

        except OrcaError as error:
            print(format_error(error, source))

        except EOFError:
            print("\nGoodbye!")
            break

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break

        except Exception as error:
            print(
        f"DEBUG ERROR: {type(error).__name__}: {error}"
    )


def main():
    parser = argparse.ArgumentParser(
        prog="ORCA",
        description="ORCA Programming Language Interpreter"
    )

    parser.add_argument(
        "file",
        nargs="?",
        help="Path to the .orca source file"
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"ORCA {ORCA_VERSION}"
    )

    args = parser.parse_args()

    if not args.file:
        run_repl()
        return

    file_path = Path(args.file)

    if file_path.suffix.lower() != ".orca":
        print("ORCA Error: Please provide a .orca file.")
        raise SystemExit(1)

    try:
        source = file_path.read_text(encoding="utf-8")
    except OSError as error:
        print(f"ORCA File Error: {error}")
        raise SystemExit(1)

    try:
        tokens = Lexer(source).tokenize()
        statements = Parser(tokens).parse()

        interpreter = Interpreter()
        interpreter.execute_program(statements)

    except OrcaError as error:
        print(format_error(error, source))
        raise SystemExit(1)

    except Exception:
        print(
            "ORCA Internal Error: An unexpected error occurred. "
            "Please report this issue."
        )
        raise SystemExit(1)

if __name__ == "__main__":
    main()