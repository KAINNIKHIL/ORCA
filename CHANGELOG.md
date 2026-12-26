# Changelog

All notable changes in the ORCA programming language are documented directly from the project source files (`lexer.py`, `parser.py`, `interpreter.py`, `environment.py`, `errors.py`, `orca.py`, and `maths.orca`). No release dates are recorded in the inspected source files.

---

## [2.0.0]

### Added

- **Object-Oriented Programming (`lexer.py`, `parser.py`, `interpreter.py`)**:
  - Added `class`, `extends`, `this`, and `parent` keywords and corresponding AST nodes (`ClassNode`, `ThisNode`, `ParentNode`, `InstancePropertyAccessNode`, `InstancePropertyAssignNode`).
  - Implemented `ORCAClass`, `ORCAInstance`, and `ORCAParent` runtime objects with `init` constructors, instance methods, single inheritance, and parent method/constructor lookup via `parent`.
  - Updated `type()` to return `"class"` for classes and `"instance"` for class instances.
- **Modules and Imports (`lexer.py`, `parser.py`, `interpreter.py`)**:
  - Added `import` keyword and `ImportNode` AST node.
  - Implemented `ORCAModule` and `load_module()` loading `<module_name>.orca` relative to the current working directory into an isolated module environment.
  - Added module caching (`module_cache`) and circular import detection (`loading_modules`).
- **Standard Math Module (`maths.orca`)**:
  - Added `add`, `subtract`, `multiply`, `divide`, `square`, `cube`, `abs`, `max`, `min`, `power`, `factorial`, `pi`, `sqrt`, and `round`.
- **Exception Handling (`lexer.py`, `parser.py`, `interpreter.py`)**:
  - Added `try`, `catch`, `finally`, and `throw` keywords, `TryNode` / `ThrowNode`, and `OrcaThrownSignal`.
  - Supports catching both explicitly thrown ORCA values and runtime errors (`OrcaNameError`, `OrcaTypeError`, `OrcaRuntimeError`).
  - Requires at least one of `catch` or `finally` after a `try` block.
- **File and Directory Built-ins (`interpreter.py`)**:
  - Added sandboxed file operations restricted to the current working directory: `read`, `write`, `append`, `replace`, `rename`, `copy`, `delete`, and `exists`.
  - Added directory operations: `create_dir`, `list_dir`, and `remove_dir`.
- **Random Number Built-in (`interpreter.py`)**:
  - Added `random(min, max)` returning an inclusive random integer.
- **Compound Assignments and Increment/Decrement (`lexer.py`, `parser.py`)**:
  - Added `+=`, `-=`, `*=`, `/=`, and `%=` compound assignment operators.
  - Added postfix `++` and `--` operators.
  - Supported on variables, `this.prop`, and `obj.prop` instance properties (desugared into binary assignment nodes).
- **Negative Indexing (`interpreter.py`)**:
  - Added negative index support for reading lists and strings, assigning list elements, and `list.pop(index)`.

### Changed

- **Conditional Keyword (`lexer.py`, `parser.py`)**:
  - Replaced `elif` with `orif`.
- **Closure Binding Keyword (`lexer.py`, `parser.py`, `environment.py`, `interpreter.py`)**:
  - Replaced `nonlocal` with `outer` (`OuterNode`, `declare_outer()`, `outer_names`).
- **Slice Error Type (`interpreter.py`)**:
  - Negative slice indices raise `OrcaTypeError: Slice indexes cannot be negative`.
- **Parser & Lexer Tests (`lexer.py`, `parser.py`)**:
  - Expanded `run_lexer_tests()` and `run_parser_tests()` to cover `orif`, `outer`, compound assignments, `++`/`--`, `import`, `class`/`extends`/`this`/`parent`, and `try`/`catch`/`throw`.

### Verified Test Files

- `lexer.py` (`run_lexer_tests()`)
- `parser.py` (`run_parser_tests()`)
- `test_orca.py`
- `test_errors.py`
- `test_file_handling.py`
- `test_oop.py`

### Known Gaps

- `interpreter.py` contains no `__main__` test block.
- In `orca.py`, unexpected non-`OrcaError` exceptions in REPL mode print `DEBUG ERROR:` instead of the generic `ORCA Internal Error:` message used in file mode.
- Declaring `outer` after a variable has already been assigned in the same function raises an unhandled Python `ValueError` in `environment.py` rather than a formatted `OrcaRuntimeError`.
- Negative indices are not yet supported for slicing (`[start:end]`), and slice step syntax (`[start:end:step]`) is not implemented.
- Compound assignments and `++`/`--` are not supported on indexed expressions (`list[i] += 1`).
- Module member access currently supports calling module functions (`mod.fn(...)`), not reading non-function variables or passing keyword arguments.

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