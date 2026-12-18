# Changelog

All notable features in this changelog are documented directly from the current ORCA V1 source files (`ORCA_VERSION = "0.1.0"` in `orca.py`). No release dates are recorded in the inspected source files.

---

## [0.1.0]

### Added

- **Lexer (`lexer.py`)**:
  - Tokenization for integers, decimals, double-quoted strings with escapes (`\n`, `\t`, `\"`, `\\`), booleans (`true`, `false`), `null`, identifiers, keywords, arithmetic/comparison/logical/range (`..`) operators, and delimiters.
  - Line and column tracking on every token.
  - Single-line `//` comment skipping.
  - `OrcaSyntaxError` reporting for invalid decimals, unterminated strings, unterminated/invalid escape sequences, and unexpected characters.
  - Self-contained lexer test function (`run_lexer_tests()`).
- **Parser (`parser.py`)**:
  - Recursive-descent parser building AST nodes for literals, lists, dictionaries (with trailing comma support), indexing, slicing, method calls, operators, variable and index assignment, `display`, `if`/`elif`/`else`, `repeat`, `while`, `each` (list and inclusive integer range), `break`, `continue`, `fn`, `return`, and `nonlocal`.
  - Default parameter definitions and keyword arguments in user-defined function calls.
  - Syntax checks for duplicate parameters, required parameters after defaults, duplicate keyword arguments, positional arguments after keywords, and duplicate `nonlocal` names.
  - Self-contained parser test function (`run_parser_tests()`).
- **Environment & Scoping (`environment.py`)**:
  - `Environment` supporting `"global"`, `"function"`, and `"block"` scope types.
  - Lexical parent-chain lookup (`get`), definition (`define`), scoped assignment (`assign`), and `nonlocal` declarations (`declare_nonlocal`).
- **Interpreter (`interpreter.py`)**:
  - Tree-walking AST interpreter with strict boolean conditions, strict type equality (`type(a) is type(b) and a == b`), and short-circuit `and`/`or`.
  - `ORCAFunction` closures with `max_call_depth = 100`.
  - `ORCADictionary` ordered dictionary with strict key-type matching.
  - Built-in functions: `input`, `int`, `float`, `str`, `type`, `length` (keyword arguments rejected).
  - String methods: `upper`, `lower`, `trim`, `split`, `replace`, `contains`, `count`, `length`.
  - List methods: `copy`, `append`, `pop`, `length`, `insert`, `remove`, `clear`, `reverse`, `index`.
  - Dictionary methods: `keys`, `values`, `length`, `contains`, `remove`, `clear`.
  - Cycle-safe nested formatting for self-referencing lists (`[...]`) and dictionaries (`{...}`).
- **Errors (`errors.py`)**:
  - `OrcaError` base class and subclasses: `OrcaSyntaxError`, `OrcaNameError`, `OrcaTypeError`, and `OrcaRuntimeError`.
- **CLI & REPL (`orca.py`)**:
  - File execution for `.orca` files with UTF-8 reading and error formatting including source line and caret (`^`).
  - `--version` flag outputting `ORCA 0.1.0`.
  - Interactive REPL with multiline brace-based block continuation (`... `) and error recovery.

### Verified Test Coverage

- `test_orca.py`: Top-level test runner executing `lexer.py`, `parser.py`, `interpreter.py`, and `test_errors.py` via `subprocess.run` (60-second timeout per file) with pass/fail summary and exit code `1` on failure.
- `lexer.py` (`run_lexer_tests()`): Tests core operators, comments, ranges, line/column tracking, `nonlocal`, `null`, decimals, string escapes, and `OrcaSyntaxError` cases.
- `parser.py` (`run_parser_tests()`): Tests operator precedence, chained postfix calls/indexing, slicing, dictionaries with trailing commas, default/keyword arguments, `nonlocal` declarations, and `OrcaSyntaxError` cases.
- `test_errors.py` (`run_all_tests()`): 6 subprocess CLI error tests checking non-zero exit code, expected error substring, `ORCA ... Error` header, and `^` caret formatting.

### Known Gaps

- `interpreter.py` is listed in `test_orca.py`, but contains no `__main__` test suite in the current implementation.
- In `orca.py`, unexpected non-`OrcaError` exceptions in REPL mode print `DEBUG ERROR:` instead of the generic `ORCA Internal Error:` message used in file mode.
- Declaring `nonlocal` after a variable has already been assigned in the same function raises an unhandled Python `ValueError` in `environment.py` rather than a formatted `OrcaRuntimeError`.