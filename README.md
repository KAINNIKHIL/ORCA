# ORCA

**ORCA** is an independently designed programming language and interpreter implemented in Python. It combines a handwritten lexer, a recursive-descent parser, an Abstract Syntax Tree (AST), and a tree-walking interpreter.

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

## What is ORCA?

ORCA is a dynamically typed, interpreted language with its own syntax, scoping rules, data types, and error reporting. Every program goes through the same pipeline:

1. **Lexer (`lexer.py`)** scans source code into tokens with line and column metadata.
2. **Parser (`parser.py`)** transforms tokens into an AST using recursive descent.
3. **Interpreter (`interpreter.py`)** walks and evaluates the AST directly against scoped `Environment` objects (`environment.py`).

ORCA does **not** transpile code into JavaScript and does **not** use Python's `eval()` to execute ORCA programs.

## Design Philosophy

- **Explicit and strict types:** Conditions must be booleans, equality (`==`, `!=`) compares both type and value, and logical operators (`and`, `or`, `not`) accept only booleans.
- **Readable syntax:** Uses `fn` for functions, `display(...)` for output, `each ... in ...` and `repeat` for loops, and `//` for single-line comments.
- **Clear diagnostics:** Syntax and runtime errors report line and column numbers with a source-line snippet and caret (`^`).
- **Simple, zero-dependency implementation:** Runs using only Python's standard library.

## Features

- Single-line comments (`//`)
- Data types: `number` (integer and float), `string`, `boolean` (`true`, `false`), `null`, `list`, and `dictionary`
- Arithmetic (`+`, `-`, `*`, `/`, `%`), comparison (`==`, `!=`, `<`, `>`, `<=`, `>=`), membership (`in`, `not in`), and short-circuit logical operators (`and`, `or`, `not`)
- Conditionals: `if`, `elif`, `else`
- Loops: `repeat`, `while`, `each` (over lists or inclusive integer ranges `start..end`), with `break` and `continue`
- User-defined functions (`fn`) with default parameters, keyword arguments, and recursion (up to call depth 100)
- Lexical scoping and closures that retain and mutate enclosing function variables via `nonlocal`
- Non-negative indexing and slicing on lists and strings, plus index assignment on lists and dictionaries
- Ordered dictionaries with strict key-type matching
- Circular list and dictionary display protection (renders self-references as `[...]` or `{...}`)
- Built-in functions: `input`, `int`, `float`, `str`, `type`, `length`
- Output statement: `display(...)`
- Built-in methods for strings, lists, and dictionaries
- Interactive REPL with multiline brace-based block input and error recovery (errors do not terminate the session)

## Example ORCA Program

```text
// hello.orca
fn greet(name = "World") {
    return "Hello, " + name + "!"
}

display(greet())
display(greet("Nikhil"))
```

Expected output:

```text
Hello, World!
Hello, Nikhil!
```

## Installation and Setup

ORCA has no external package dependencies. You only need Python 3.10+ installed (the codebase uses union type annotation syntax such as `int | float` in `parser.py`).

1. Clone or download the ORCA project directory containing the source files.
2. Open a terminal in the project directory.

## Running an ORCA File

Source files must use the `.orca` extension (checked case-insensitively):

```bash
python orca.py path/to/program.orca
```

Check the interpreter version:

```bash
python orca.py --version
```

## Starting the Interactive REPL

Run `orca.py` without a file argument to start the interactive shell:

```bash
python orca.py
```

Example session:

```text
ORCA 0.1.0
Type 'exit' or 'quit' to quit.

orca> x = 10
orca> if x > 5 {
...     display("big")
... }
big
orca> exit
Goodbye!
```

Multiline continuation prompts with `... ` whenever the number of `{` tokens exceeds `}` tokens (it tracks unmatched braces rather than general incomplete expressions). Errors during execution are printed without closing the session. Type `exit` or `quit` (or press `Ctrl+C` / `EOF`) to leave.

## Running Tests

Run the top-level test runner to execute all configured test scripts:

```bash
python test_orca.py
```

`test_orca.py` runs the following files sequentially (with a 60-second timeout per file) and prints a pass/fail summary, exiting with status `1` if any file fails:

1. `lexer.py` — runs `run_lexer_tests()`
2. `parser.py` — runs `run_parser_tests()`
3. `interpreter.py` — invoked by the runner, though it currently contains no `__main__` test block
4. `test_errors.py` — runs `run_all_tests()` (6 subprocess CLI error tests)

You can also run individual test files directly:

```bash
python lexer.py
python parser.py
python test_errors.py
```

## Project Structure

```text
.
├── orca.py          # CLI entry point, version constant, error formatter, and REPL
├── lexer.py         # Tokenizer, Token/TokenType definitions, and lexer tests
├── parser.py        # AST node classes, recursive-descent Parser, and parser tests
├── interpreter.py   # Tree-walking Interpreter, ORCAFunction, and ORCADictionary
├── environment.py   # Environment class for global, function, and block scopes
├── errors.py        # OrcaError base class and error subclasses
├── test_errors.py   # Integrated CLI error-formatting tests (6 cases)
└── test_orca.py     # Top-level test runner for lexer, parser, interpreter, and errors
```

## Current Version

`ORCA 0.1.0` (defined as `ORCA_VERSION = "0.1.0"` in `orca.py`).

## Known Limitations

- No `try`/`except` error handling in ORCA code; runtime errors terminate program execution.
- No negative indexing or negative slice indices on lists or strings.
- No slice step syntax (`[start:end:step]`).
- No compound assignment operators (`+=`, `-=`, etc.).
- No random number generator built-in function.
- No file I/O, module imports, or classes/objects.
- Maximum function call depth is capped at `100` (`max_call_depth = 100`).
- Bare `return` (without an expression) is only parsed when immediately followed by `}`.
- In `orca.py`, unexpected non-`OrcaError` exceptions in REPL mode print a `DEBUG ERROR:` line instead of the generic `ORCA Internal Error:` message used in file mode.
- Declaring `nonlocal` after a variable has already been assigned in the same function triggers an unhandled `ValueError` in `environment.py` rather than a formatted `OrcaRuntimeError`.

## Future Roadmap (Planned — Not Yet Implemented)

The following features are planned for V2 and are **not** available in V1:

- File handling
- `try`/`except`
- Modules and imports
- Classes and objects
- Inheritance
- Bytecode compiler and Virtual Machine
- Performance optimization
- Possible C++ implementation

## Contribution Guidance

When contributing to ORCA:

1. Keep the lexer, parser, AST, environment, and interpreter cleanly separated.
2. Add corresponding checks to `run_lexer_tests()` (`lexer.py`), `run_parser_tests()` (`parser.py`), and `test_errors.py` when modifying tokens, grammar, or error formatting.
3. Verify error messages raise the appropriate `OrcaError` subclass with `line` and `column` information whenever possible.
4. Update documentation (`README.md`, `ORCA_LANGUAGE.md`, `EXAMPLES.md`, `CHANGELOG.md`) to match implemented behavior only.