<div align="center">

# ORCA

**An independently designed, dynamically typed programming language and tree-walking interpreter written in Python.**

![Release](https://img.shields.io/badge/release-v2.0.0-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

*Handwritten Lexer · Recursive-Descent Parser · AST · Tree-Walking Interpreter*

</div>

---

## Table of Contents

- [What is ORCA?](#what-is-orca)
- [Design Philosophy](#design-philosophy)
- [Features](#features)
- [Code Examples](#code-examples)
- [Installation and Requirements](#installation-and-requirements)
- [Running an ORCA File](#running-an-orca-file)
- [Interactive REPL](#interactive-repl)
- [Language & Built-in Reference](#language--built-in-reference)
- [Project Architecture](#project-architecture)
- [Running Tests](#running-tests)
- [Known Limitations](#known-limitations)
- [Future Roadmap (V3 — Planned)](#future-roadmap-v3--planned)
- [Contributing](#contributing)

---

## What is ORCA?

**ORCA** is a dynamically typed, interpreted programming language with its own syntax, lexical scoping rules, object-oriented system, module loader, file I/O built-ins, and structured error reporting. Every program executes through the same three-stage pipeline:

1. **Lexer (`lexer.py`)** — Scans source code into tokens with line and column metadata.
2. **Parser (`parser.py`)** — Converts tokens into an Abstract Syntax Tree (AST) using recursive descent.
3. **Interpreter (`interpreter.py`)** — Walks and evaluates the AST directly against scoped `Environment` objects (`environment.py`).

ORCA does **not** transpile code into JavaScript and does **not** use Python's `eval()` to execute programs.

---

## Design Philosophy

- **Explicit and strict types:** Conditions must evaluate to booleans, equality (`==`, `!=`) compares both type and value, and logical operators (`and`, `or`, `not`) accept only booleans.
- **Readable syntax:** Uses `fn` for functions, `display(...)` for output, `orif` for chained conditionals, `outer` for enclosing-function bindings, `each ... in ...` / `repeat` for loops, and `//` for single-line comments.
- **Clear diagnostics:** Syntax and runtime errors report line and column numbers along with the offending source line and a caret (`^`).
- **Zero external dependencies:** Implemented entirely with Python's standard library.

---

## Features

### Core Language
- Single-line comments (`//`) and string escape sequences (`\n`, `\t`, `\"`, `\\`)
- Data types: `number` (`int` and `float`), `string`, `boolean` (`true`, `false`), `null`, `list`, `dictionary`, `class`, and `instance`
- Arithmetic (`+`, `-`, `*`, `/`, `%`), comparison (`==`, `!=`, `<`, `>`, `<=`, `>=`), membership (`in`, `not in`), and short-circuit logical operators (`and`, `or`, `not`)
- **Compound assignments:** `+=`, `-=`, `*=`, `/=`, `%=` (on variables, `this.prop`, and `obj.prop`)
- **Postfix increment / decrement:** `++`, `--` (on variables, `this.prop`, and `obj.prop`)
- Conditionals: `if`, `orif`, `else`
- Loops: `repeat`, `while`, `each` (over lists or inclusive integer ranges `start..end`), with `break` and `continue`
- Ordered dictionaries with strict key-type matching (`string`, `number`, or `boolean` keys)
- **Negative indexing** on lists and strings (plus non-negative slicing `[start:end]` and indexed assignment on lists and dictionaries)
- Circular list and dictionary display protection (renders self-references as `[...]` or `{...}`)

### Functions & Closures
- User-defined functions (`fn`) with default parameters, keyword arguments, and recursion (capped at `max_call_depth = 100`)
- Lexical scoping and **closures** that retain and mutate enclosing function variables via `outer`

### Object-Oriented Programming (OOP)
- Classes (`class`) with `init` constructors and instance methods
- Instance property access and assignment via `this` inside methods and `obj.prop` outside
- Single **inheritance** with `extends` and parent method/constructor invocation via `parent`

### Modules
- Module loading via `import <module_name>` (loads `<module_name>.orca` relative to the current working directory)
- Module caching (`module_cache`) and **circular import detection** (`loading_modules`)
- Isolated module global environment; call exported functions with `module.func(...)`

### Exception Handling
- Structured error handling with `try`, `catch <err>`, `finally`, and explicit `throw <expr>`
- Catches both thrown ORCA values and runtime errors (`OrcaNameError`, `OrcaTypeError`, `OrcaRuntimeError`)

### File & Directory Operations
- Sandboxed to the current working directory (blocks path traversal outside `cwd`)
- Built-ins for reading, writing, appending, replacing text, renaming, copying, deleting, checking existence, and managing directories

### Interactive Shell
- Built-in REPL with multiline brace-based block input and session-preserving error recovery

---

## Code Examples

### Hello World & Default Parameters

```text
// hello.orca
fn greet(name = "World") {
    return "Hello, " + name + "!"
}

display(greet())
display(greet("Nikhil"))
```

Output:
```text
Hello, World!
Hello, Nikhil!
```

### Conditionals (`if` / `orif` / `else`), Compound Assignment & `++` / `--`

```text
score = 80
score += 5
score++

if score >= 90 {
    display("A")
} orif score >= 80 {
    display("B")
} else {
    display("C")
}

score--
display(score)
```

### Closures with `outer`

```text
fn make_counter() {
    count = 0
    fn increment() {
        outer count
        count++
        return count
    }
    return increment
}

counter = make_counter()
display(counter())
display(counter())
```

### Negative Indexing

```text
items = ["alpha", "beta", "gamma"]
display(items[-1])     // gamma
items[-2] = "BETA"
display(items)         // ['alpha', 'BETA', 'gamma']
display("ORCA"[-1])    // A
```

### OOP & Inheritance (`class`, `extends`, `this`, `parent`)

```text
class Animal {
    fn init(name) {
        this.name = name
    }

    fn speak() {
        display(this.name + " speaks")
    }
}

class Dog extends Animal {
    fn init(name) {
        parent.init(name)
        this.treats = 0
    }

    fn speak() {
        parent.speak()
        this.treats++
        display(this.name + " barks")
    }
}

d = Dog("Rex")
d.speak()
display(d.treats)
```

### Modules (`import`)

```text
import maths

display(maths.add(2, 3))         // 5
display(maths.sqrt(16))          // 4.0
display(maths.round(3.14159, 2)) // 3.14
```

*(Loads `maths.orca` from the current working directory.)*

### Exception Handling (`try` / `catch` / `finally` / `throw`)

```text
try {
    throw "Something went wrong"
} catch err {
    display("Caught: " + err)
} finally {
    display("Done")
}
```

### File Operations

```text
write("demo.txt", "Hello ORCA")
append("demo.txt", " V2!")
replace("demo.txt", "V2", "V2.0.0")
display(read("demo.txt"))
display(exists("demo.txt"))
delete("demo.txt")
```

---

## Installation and Requirements

- **Python 3.10+** (required for union type annotations such as `int | float` in `parser.py`)
- **No external dependencies** (uses Python standard library only)

```bash
git clone <your-repo-url>
cd ORCA
```

---

## Running an ORCA File

Source files must use the `.orca` extension (checked case-insensitively):

```bash
python orca.py path/to/program.orca
```

Check the CLI version string:

```bash
python orca.py --version
```

---

## Interactive REPL

Launch the interactive shell by running `orca.py` with no file argument:

```bash
python orca.py
```

Example session:

```text
ORCA 2.0.0
Type 'exit' or 'quit' to quit.

orca> x = 10
orca> if x > 5 {
...     display("big")
... }
big
orca> exit
Goodbye!
```

- Enter `... ` continuation lines automatically whenever `{` tokens outnumber `}` tokens.
- Errors are printed without exiting the session.
- Type `exit` or `quit` (or press `Ctrl+C` / `EOF`) to leave.

---

## Language & Built-in Reference

<details>
<summary><b>Keywords</b></summary>

`display` · `if` · `orif` · `else` · `fn` · `return` · `outer` · `try` · `catch` · `throw` · `finally` · `repeat` · `while` · `each` · `in` · `true` · `false` · `break` · `continue` · `and` · `or` · `not` · `null` · `import` · `class` · `this` · `extends` · `parent`

</details>

<details>
<summary><b>Built-in Functions</b></summary>

| Category | Functions |
| :--- | :--- |
| **I/O & Conversion** | `input([prompt])`, `int(x)`, `float(x)`, `str(x)`, `type(x)`, `length(x)` |
| **Random** | `random(min, max)` |
| **File Operations** | `read(path)`, `write(path, content)`, `append(path, content)`, `replace(path, old, new)`, `rename(old, new)`, `copy(src, dst)`, `delete(path)`, `exists(path)` |
| **Directories** | `create_dir(path)`, `list_dir(path)`, `remove_dir(path)` |

*(Built-in functions do not support keyword arguments. Output uses the `display(expr)` statement.)*

</details>

<details>
<summary><b>Collection & String Methods</b></summary>

| Type | Methods |
| :--- | :--- |
| **String** | `upper()`, `lower()`, `trim()`, `split(sep)`, `replace(old, new)`, `contains(sub)`, `count(sub)`, `length()` |
| **List** | `copy()`, `append(val)`, `pop([idx])`, `length()`, `insert(idx, val)`, `remove(val)`, `clear()`, `reverse()`, `index(val)` |
| **Dictionary** | `keys()`, `values()`, `length()`, `contains(key)`, `remove(key)`, `clear()` |

</details>

<details>
<summary><b>Standard Module: <code>maths.orca</code></b></summary>

| Function | Behavior / Notes |
| :--- | :--- |
| `maths.add(a, b)` | Returns `a + b` |
| `maths.subtract(a, b)` | Returns `a - b` |
| `maths.multiply(a, b)` | Returns `a * b` |
| `maths.divide(a, b)` | Returns `a / b`; throws `"Cannot divide by zero"` if `b == 0` |
| `maths.square(n)` | Returns `n * n` |
| `maths.cube(n)` | Returns `n * n * n` |
| `maths.abs(n)` | Returns absolute value of `n` |
| `maths.max(a, b)` | Returns the larger of `a` and `b` |
| `maths.min(a, b)` | Returns the smaller of `a` and `b` |
| `maths.power(base, exp)` | Computes `base` raised to non-negative integer `exp`; throws if `exp < 0` |
| `maths.factorial(n)` | Returns `n!` for non-negative integer `n`; throws if `n < 0` |
| `maths.pi()` | Returns `3.14159265359` |
| `maths.sqrt(n)` | Approximates $\sqrt{n}$ via 20 iterations; returns `0` for `0`, throws if `n < 0` |
| `maths.round(n, decimals = 0)` | Rounds `n` to `decimals` places (returns a float due to `/`) |

</details>

---

## Project Architecture

```text
.
├── orca.py                 # CLI entry point, ORCA_VERSION, error formatter, and REPL
├── lexer.py                # Tokenizer, Token/TokenType definitions, and lexer tests
├── parser.py               # AST node classes, recursive-descent Parser, and parser tests
├── interpreter.py          # Tree-walking Interpreter, ORCAFunction, ORCAModule, ORCAClass,
│                           # ORCAInstance, ORCAParent, ORCADictionary, and built-ins
├── environment.py          # Environment class for global, function, and block scopes
├── errors.py               # OrcaError base class and subclasses (Name, Type, Runtime, Syntax)
├── maths.orca              # Sample/standard math module
├── hello.orca              # Sample ORCA program
├── ORCA_LANGUAGE.md        # Language specification
├── EXAMPLES.md             # Additional usage examples
├── CHANGELOG.md            # Release history
├── test_orca.py            # Top-level test runner
├── test_errors.py          # CLI error-formatting tests
├── test_file_handling.py   # File/directory operation tests
└── test_oop.py             # OOP and inheritance tests
```

---

## Running Tests

Run the top-level test runner:

```bash
python test_orca.py
```

Or run individual test suites directly:

```bash
python lexer.py
python parser.py
python test_errors.py
python test_file_handling.py
python test_oop.py
```

---

## Known Limitations

- Negative indices are supported for indexing and list index assignment, **not** for slicing (`[start:end]`).
- No slice step syntax (`[start:end:step]`).
- Compound assignments (`+=`, `-=`, etc.) and `++`/`--` are not supported on indexed expressions (`list[i] += 1`).
- File and directory operations are restricted to the current working directory.
- Maximum function call depth is capped at `100` (`max_call_depth = 100`).
- Bare `return` (without an expression) is only parsed when immediately followed by `}`.
- Declaring `outer` after a variable has already been assigned in the same function raises an unhandled `ValueError` in `environment.py` rather than a formatted `OrcaRuntimeError`.
- In `orca.py`, unexpected non-`OrcaError` exceptions in REPL mode print a `DEBUG ERROR:` line instead of the generic `ORCA Internal Error:` message used in file mode.
- Module member access currently supports calling module functions (`mod.fn(...)`), not accessing non-function module variables.
- Keyword arguments are supported on user-defined function and class constructor calls, not on built-in functions or method calls.

---

## Future Roadmap (V3 — Planned)

The following items are **not** yet implemented:

- Bytecode compiler and Virtual Machine
- Performance optimizations
- Possible C++ implementation

---

## Contributing

1. Keep the lexer, parser, AST, environment, and interpreter cleanly separated.
2. Add corresponding tests in `lexer.py`, `parser.py`, and the relevant `test_*.py` suites when modifying tokens, grammar, or runtime behavior.
3. Raise the appropriate `OrcaError` subclass (`OrcaSyntaxError`, `OrcaNameError`, `OrcaTypeError`, `OrcaRuntimeError`) with `line` and `column` metadata wherever possible.
4. Keep documentation (`README.md`, `ORCA_LANGUAGE.md`, `EXAMPLES.md`, `CHANGELOG.md`) aligned with implemented behavior only.