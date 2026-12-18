# ORCA V1 Language Reference

Every syntax rule, operator, built-in function, method, and behavior in this reference is verified against the current ORCA V1 source files (`lexer.py`, `parser.py`, `interpreter.py`, `environment.py`, `errors.py`, and `orca.py`, version `0.1.0`).

---

## Table of Contents

1. [Comments](#1-comments)
2. [Variables and Assignment](#2-variables-and-assignment)
3. [Data Types](#3-data-types)
4. [Numbers and Strings](#4-numbers-and-strings)
5. [Boolean Values](#5-boolean-values)
6. [Null](#6-null)
7. [Arithmetic Operators](#7-arithmetic-operators)
8. [Comparison Operators](#8-comparison-operators)
9. [Logical Operators](#9-logical-operators)
10. [Equality and Type Behavior](#10-equality-and-type-behavior)
11. [Conditional Statements: `if`, `elif`, `else`](#11-conditional-statements-if-elif-else)
12. [Loops: `repeat`, `while`, `each`](#12-loops-repeat-while-each)
13. [`break` and `continue`](#13-break-and-continue)
14. [Functions](#14-functions)
15. [Parameters and Arguments](#15-parameters-and-arguments)
16. [Default Parameters](#16-default-parameters)
17. [Keyword Arguments](#17-keyword-arguments)
18. [Return Statements](#18-return-statements)
19. [Local and Global Scope Behavior](#19-local-and-global-scope-behavior)
20. [Lexical Scoping and Closures](#20-lexical-scoping-and-closures)
21. [`nonlocal`](#21-nonlocal)
22. [Lists](#22-lists)
23. [List Indexing and Slicing](#23-list-indexing-and-slicing)
24. [List Methods](#24-list-methods)
25. [Dictionaries](#25-dictionaries)
26. [Dictionary Methods](#26-dictionary-methods)
27. [String Indexing and Slicing](#27-string-indexing-and-slicing)
28. [String Methods](#28-string-methods)
29. [Built-in Functions and `display`](#29-built-in-functions-and-display)
30. [Input Handling](#30-input-handling)
31. [Type Conversions](#31-type-conversions)
32. [Error Handling and Error Messages](#32-error-handling-and-error-messages)
33. [Operator Precedence](#33-operator-precedence)

---

## 1. Comments

**Syntax:** `// comment text`

ORCA supports single-line comments starting with `//` and continuing until the end of the line.

```text
// This is a comment
x = 42 // Inline comment
display(x)
```

Expected output:

```text
42
```

**Limitations:** Multi-line comments (such as `/* ... */`) and `#` comments are not supported. Using `#` raises `ORCA Syntax Error: Unexpected character: '#'`.

---

## 2. Variables and Assignment

**Syntax:** `identifier = expression`

Identifiers must begin with an ASCII letter (`a-z`, `A-Z`) or underscore (`_`), followed by letters, digits (`0-9`), or underscores. Variables are created on first assignment with no declaration keyword.

```text
name = "ORCA"
count = 10
count = count + 5
display(name)
display(count)
```

Expected output:

```text
ORCA
15
```

**Limitations:**
- Compound assignment operators (`+=`, `-=`, `*=`, `/=`, `%=`) are not supported.
- Indexed assignment (`collection[index] = value`) works only on lists and dictionaries, not strings.

---

## 3. Data Types

ORCA has six runtime value types returned by `type(value)`:

| Type name | Description | Example |
|---|---|---|
| `"number"` | Integer or floating-point number | `10`, `3.14` |
| `"string"` | Double-quoted text | `"hello"` |
| `"boolean"` | Logical truth value | `true`, `false` |
| `"null"` | Absence of a value | `null` |
| `"list"` | Ordered, mutable sequence | `[1, 2, 3]` |
| `"dictionary"` | Ordered key-value mapping | `{"a": 1}` |

```text
display(type(10))
display(type(3.14))
display(type("hi"))
display(type(true))
display(type(null))
display(type([1, 2]))
display(type({"a": 1}))
```

Expected output:

```text
number
number
string
boolean
null
list
dictionary
```

**Limitations:**
- Calling `type()` on a user-defined function raises `ORCA Type Error: Unsupported value type`.
- Calling `str()` on a user-defined function does not raise an error; it falls back to Python's default `str(value)` representation (e.g., `<interpreter.ORCAFunction object at 0x...>`).

---

## 4. Numbers and Strings

**Numbers** are unsigned integer or decimal literals (negative numbers use unary `-`).

**Strings** are enclosed in double quotes (`"`). Supported escape sequences:
- `\n` (newline)
- `\t` (tab)
- `\"` (double quote)
- `\\` (backslash)

```text
a = 10
b = 2.5
greeting = "Hello\n\"ORCA\"!"
display(a + b)
display(greeting)
```

Expected output:

```text
12.5
Hello
"ORCA"!
```

**Limitations:**
- Decimal literals must have at least one digit after `.` (for example, `10.` raises `OrcaSyntaxError`, except before the `..` range operator).
- Single-quoted strings (`'...'`) and unescaped multi-line strings are not supported.
- Any escape sequence other than `\n`, `\t`, `\"`, or `\\` raises `OrcaSyntaxError`.

---

## 5. Boolean Values

**Syntax:** `true`, `false`

Booleans are lowercase keywords representing logical truth values.

```text
is_ready = true
is_done = false
display(is_ready)
display(is_done)
```

Expected output:

```text
true
false
```

**Limitations:** Booleans are strictly distinct from numbers (`true == 1` is `false`, and `int(true)` raises `OrcaTypeError`).

---

## 6. Null

**Syntax:** `null`

Represents an empty or missing value. Functions that finish without executing a `return` statement return `null`.

```text
value = null
display(value)
display(type(value))
```

Expected output:

```text
null
null
```

**Limitations:** `null` cannot be used as a dictionary key or as a boolean condition.

---

## 7. Arithmetic Operators

| Operator | Description | Example |
|---|---|---|
| `+` | Addition (numbers) or concatenation (strings) | `5 + 3`, `"a" + "b"` |
| `-` | Subtraction (or unary negation) | `5 - 3`, `-5` |
| `*` | Multiplication | `4 * 3` |
| `/` | Division (returns float via Python `/`) | `10 / 4` |
| `%` | Modulo (remainder) | `10 % 3` |
| `+x` | Unary plus (numbers only) | `+5` |

```text
display(10 + 2 * 3)
display(10 / 4)
display(10 % 3)
display("OR" + "CA")
```

Expected output:

```text
16
2.5
1
ORCA
```

**Limitations:**
- No exponentiation (`**`) or floor division (`//` begins a comment).
- String repetition (`"a" * 3`) and adding a string to a number (`"a" + 1`) raise `OrcaTypeError`.
- Division or modulo by zero raises `OrcaRuntimeError`.

---

## 8. Comparison Operators

| Operator | Description |
|---|---|
| `==` | Equal (strict type and value match) |
| `!=` | Not equal (strict type and value match) |
| `<` | Less than (numbers only) |
| `>` | Greater than (numbers only) |
| `<=` | Less than or equal (numbers only) |
| `>=` | Greater than or equal (numbers only) |
| `in` | Membership test (list, string, or dictionary key) |
| `not in` | Negated membership test |

```text
display(5 < 10)
display(5 >= 5)
display(2 in [1, 2, 3])
display("x" not in "ORCA")
display("age" in {"name": "Nikhil", "age": 24})
```

Expected output:

```text
true
true
true
true
true
```

**Limitations:**
- Ordering operators (`<`, `>`, `<=`, `>=`) work only on numbers (not strings).
- String membership (`in`, `not in`) requires the left operand to be a string.
- Dictionary membership checks keys only and requires the key to be a string, number, or boolean.

---

## 9. Logical Operators

| Operator | Description |
|---|---|
| `not` | Logical negation (unary) |
| `and` | Short-circuit logical AND |
| `or` | Short-circuit logical OR |

```text
a = true
b = false
display(a and b)
display(a or b)
display(not b)
```

Expected output:

```text
false
true
true
```

**Behavior & Limitations:**
- `and` short-circuits and returns `false` without evaluating the right side when the left side is `false`.
- `or` short-circuits and returns `true` without evaluating the right side when the left side is `true`.
- Both operands must evaluate strictly to booleans; non-boolean truthiness/falsiness is not supported.
- In parser precedence, `not` binds **lower** than comparison operators (`==`, `!=`, `<`, `>`, `<=`, `>=`, `in`, `not in`) and **higher** than `and` and `or`. See [Section 33](#33-operator-precedence).

---

## 10. Equality and Type Behavior

ORCA uses strict type equality for `==`, `!=`, list membership (`in`, `not in`, `remove`, `index`), and dictionary keys:

`type(a) is type(b) and a == b`

```text
display(1 == 1)
display(1 == 1.0)
display(true == 1)
display(false == 0)
display("1" == 1)
```

Expected output:

```text
true
false
false
false
false
```

**Limitations:** Integer `1` and float `1.0` are treated as unequal because their runtime types differ (`int` vs `float`).

---

## 11. Conditional Statements: `if`, `elif`, `else`

**Syntax:**

```text
if condition {
    statements
} elif other_condition {
    statements
} else {
    statements
}
```

Each condition must evaluate to a boolean. Each branch body runs in its own block scope.

```text
score = 82

if score >= 90 {
    display("A")
} elif score >= 75 {
    display("B")
} else {
    display("C")
}
```

Expected output:

```text
B
```

**Limitations:** Braces `{ ... }` are mandatory; single-line braceless bodies raise `OrcaSyntaxError`.

---

## 12. Loops: `repeat`, `while`, `each`

### `repeat`

**Syntax:** `repeat count_expr { statements }`

Runs the body `count_expr` times. `count_expr` must be a non-negative integer.

```text
repeat 3 {
    display("hi")
}
```

### `while`

**Syntax:** `while condition { statements }`

Repeats the body while `condition` evaluates to `true` (must be a boolean).

```text
i = 1
while i <= 3 {
    display(i)
    i = i + 1
}
```

### `each` (Range and List)

**Syntax:**
- `each var in start_expr..end_expr { statements }` (inclusive integer range)
- `each var in list_expr { statements }` (iterates over a shallow copy created via `list(iterable)`, so mutating the original list with `append`/`pop` during the loop does not change the current iteration sequence)

```text
each n in 1..3 {
    display(n)
}

each item in ["a", "b"] {
    display(item)
}
```

**Limitations:**
- `each` iterates only over lists or inclusive integer ranges (`..`), not strings or dictionaries directly (use `dict.keys()` or `dict.values()` for dictionaries).
- Negative `repeat` counts raise `OrcaRuntimeError`.

---

## 13. `break` and `continue`

**Syntax:** `break` / `continue`

- `break` exits the nearest enclosing loop.
- `continue` skips to the next iteration of the nearest enclosing loop.

```text
each i in 1..5 {
    if i == 2 {
        continue
    }
    if i == 4 {
        break
    }
    display(i)
}
```

Expected output:

```text
1
3
```

**Limitations:** Using `break` or `continue` outside a loop (including inside a function called from a loop) raises `OrcaRuntimeError`.

---

## 14. Functions

**Syntax:**

```text
fn name(param1, param2) {
    statements
}
```

Functions are defined with `fn` and stored in the current environment as `ORCAFunction` objects.

```text
fn add(a, b) {
    return a + b
}

display(add(3, 4))
```

Expected output:

```text
7
```

**Limitations:**
- Anonymous functions / lambdas are not supported.
- Functions stored in variables can be called by variable name (e.g., `add10 = make_adder(10)` followed by `add10(5)`). However, chained calls (`make_fn()()`) and indexed calls (`funcs[0]()`) are not supported by the parser because `(` is only parsed immediately after an identifier token.
- Maximum call/recursion depth is capped at `100` (`max_call_depth = 100`).

---

## 15. Parameters and Arguments

Duplicate parameter names in a function definition raise `OrcaSyntaxError`. Passing more positional arguments than parameters or omitting required arguments raises `OrcaTypeError`.

```text
fn describe(name, role) {
    display(name + " - " + role)
}

describe("Nikhil", "Developer")
```

Expected output:

```text
Nikhil - Developer
```

---

## 16. Default Parameters

**Syntax:** `fn name(required, optional = default_expr) { statements }`

Default expressions are evaluated in the function's local scope when the argument is omitted.

```text
fn greet(name, greeting = "Hello") {
    return greeting + ", " + name
}

display(greet("Nikhil"))
display(greet("Nikhil", "Hi"))
```

Expected output:

```text
Hello, Nikhil
Hi, Nikhil
```

**Limitations:** Required parameters cannot follow default parameters (`OrcaSyntaxError`).

---

## 17. Keyword Arguments

**Syntax:** `func_name(pos_arg, param = value)`

User-defined functions support keyword arguments. Duplicate keyword arguments and positional arguments following keyword arguments raise `OrcaSyntaxError`. Supplying both a positional and keyword value for the same parameter, or an unknown keyword, raises `OrcaTypeError`.

```text
fn student(name, age = 18, city = "Noida") {
    return name + " (" + str(age) + ") - " + city
}

display(student("Nikhil", city = "Delhi", age = 24))
```

Expected output:

```text
Nikhil (24) - Delhi
```

**Limitations:** Built-in functions (`input`, `int`, `float`, `str`, `type`, `length`) do **not** support keyword arguments.

---

## 18. Return Statements

**Syntax:** `return expr` or `return` (when immediately followed by `}`)

Exits the current function and returns the evaluated value (or `null` for bare `return` immediately before `}`).

```text
fn check_sign(n) {
    if n < 0 {
        return "negative"
    }
    if n == 0 {
        return "zero"
    }
    return "positive"
}

display(check_sign(-3))
```

Expected output:

```text
negative
```

**Limitations:**
- Using `return` outside a function raises `OrcaRuntimeError`.
- In `parser.py`, bare `return` is accepted only when the next token is `}`.

---

## 19. Local and Global Scope Behavior

ORCA uses three scope types in `environment.py`: `"global"`, `"function"`, and `"block"`.

- Reading a variable checks the current scope first, then walks up parent scopes.
- Assigning inside a `"block"` scope updates an existing variable in the current function's block chain (or delegates to the function scope if declared `nonlocal`); otherwise it defines the variable in that block.
- Assigning inside a `"function"` scope creates or updates a local variable unless the name was declared `nonlocal`.

```text
x = 10

fn shadow() {
    x = 99
    display(x)
}

shadow()
display(x)
```

Expected output:

```text
99
10
```

**Limitations:** There is no `global` keyword. Functions cannot reassign top-level global variables directly.

---

## 20. Lexical Scoping and Closures

Functions capture the environment in which they are defined (`function.closure`). Returned inner functions retain access to variables from their enclosing function scopes.

```text
fn make_adder(base) {
    fn add(n) {
        return base + n
    }
    return add
}

add10 = make_adder(10)
display(add10(5))
```

Expected output:

```text
15
```

---

## 21. `nonlocal`

**Syntax:** `nonlocal name` or `nonlocal name1, name2`

Declares that assignments to the listed names inside a function modify the nearest enclosing **function** scope that already defines that name.

```text
fn make_counter() {
    count = 0

    fn inc() {
        nonlocal count
        count = count + 1
        return count
    }

    return inc
}

counter = make_counter()
display(counter())
display(counter())
```

Expected output:

```text
1
2
```

**Limitations:**
- Can only be used inside a function (`OrcaRuntimeError` otherwise).
- Must reference a variable in an enclosing `"function"` scope (not global scope).
- Duplicate names in the same `nonlocal` statement raise `OrcaSyntaxError`.
- Declaring a name as `nonlocal` after it has already been assigned in the same function raises an unhandled `ValueError` in `environment.py` rather than a formatted `OrcaRuntimeError`.

---

## 22. Lists

**Syntax:** `[elem1, elem2, ...]` or `[]`

Lists are ordered, mutable collections that may hold mixed types. Circular references are safely formatted as `[...]` by `format_nested()`.

```text
items = [1, "two", true, null]
display(items)
```

Expected output:

```text
[1, 'two', true, null]
```

**Limitations:** Trailing commas in list literals (e.g., `[1, 2,]`) are not supported by the parser.

---

## 23. List Indexing and Slicing

**Syntax:**
- Read: `list[index]`
- Write: `list[index] = value`
- Slice: `list[start:end]`, `list[start:]`, `list[:end]`, `list[:]`

Indices are 0-based non-negative integers.

```text
nums = [10, 20, 30, 40]
nums[1] = 25
display(nums[0])
display(nums[1:3])
display(nums[:2])
```

Expected output:

```text
10
[25, 30]
[10, 25]
```

**Slice bounds behavior (shared by lists and strings):**
- Omitted `start` defaults to `0`; omitted `end` defaults to `len(collection)`.
- Non-integer or boolean `start`/`end` raises `OrcaTypeError: Slice indexes must be integers`.
- Negative `start` or `end` raises `OrcaRuntimeError: Slice indexes cannot be negative`.
- `start > len(collection)` or `end > len(collection)` raises `OrcaRuntimeError: Slice index out of range`. (`start == len` and `end == len` are valid.)
- `start > end` does not raise an error; it returns an empty list (`[]`) or empty string (`""`).

**Limitations:** Negative indexing, negative slice bounds, and slice steps (`[start:end:step]`) are not supported.

---

## 24. List Methods

| Method | Description | Return Value |
|---|---|---|
| `append(value)` | Adds an item to the end | `null` |
| `pop()` / `pop(index)` | Removes and returns last item or item at `index` | Removed element |
| `insert(index, value)` | Inserts `value` at `index` (`0 <= index <= len`) | `null` |
| `remove(value)` | Removes first strictly equal match | `null` |
| `clear()` | Removes all elements | `null` |
| `reverse()` | Reverses list in place | `null` |
| `index(value)` | Returns index of first strictly equal match | `number` |
| `copy()` | Returns a shallow copy | `list` |
| `length()` | Returns element count | `number` |

```text
nums = [3, 1, 2]
nums.append(4)
nums.reverse()
display(nums)
display(nums.pop())
display(nums.length())
```

Expected output:

```text
[4, 2, 1, 3]
3
3
```

---

## 25. Dictionaries

**Syntax:** `{key1: value1, key2: value2}` or `{}`

Dictionaries preserve insertion order and support trailing commas (e.g., `{"a": 1,}` is valid; `{,}` is invalid). Keys must be strings, numbers, or booleans, and are matched strictly by both type and value (`1` and `1.0` are distinct keys). Circular references are safely formatted as `{...}`.

```text
user = {"name": "Nikhil", "age": 24,}
user["city"] = "Noida"
display(user["name"])
display(user)
```

Expected output:

```text
Nikhil
{'name': 'Nikhil', 'age': 24, 'city': 'Noida'}
```

**Limitations:** Using `null`, lists, or dictionaries as keys raises `OrcaTypeError`. Missing key lookup raises `OrcaRuntimeError`.

---

## 26. Dictionary Methods

| Method | Description | Return Value |
|---|---|---|
| `keys()` | Returns keys in insertion order | `list` |
| `values()` | Returns values in insertion order | `list` |
| `length()` | Returns number of entries | `number` |
| `contains(key)` | Checks if `key` exists (strict type match) | `boolean` |
| `remove(key)` | Removes entry for `key` (error if missing) | `null` |
| `clear()` | Removes all entries | `null` |

```text
d = {"a": 1, "b": 2}
display(d.keys())
display(d.contains("a"))
d.remove("a")
display(d.length())
```

Expected output:

```text
['a', 'b']
true
1
```

---

## 27. String Indexing and Slicing

**Syntax:** `text[index]`, `text[start:end]`, `text[start:]`, `text[:end]`, `text[:]`

Strings support 0-based non-negative indexing and slicing, following the same slice bounds rules documented in [Section 23](#23-list-indexing-and-slicing).

```text
word = "ORCA"
display(word[0])
display(word[1:3])
display(word[:2])
```

Expected output:

```text
O
RC
OR
```

**Limitations:** Strings are immutable; `word[0] = "A"` raises `OrcaTypeError`. Negative indices and out-of-range slice bounds raise `OrcaRuntimeError`.

---

## 28. String Methods

| Method | Description | Return Value |
|---|---|---|
| `upper()` | Converts to uppercase | `string` |
| `lower()` | Converts to lowercase | `string` |
| `trim()` | Strips leading and trailing whitespace | `string` |
| `split(sep)` | Splits by non-empty string separator | `list` |
| `replace(old, new)` | Replaces occurrences of `old` with `new` | `string` |
| `contains(val)` | Checks if substring `val` is present | `boolean` |
| `count(val)` | Counts non-overlapping occurrences of `val` | `number` |
| `length()` | Returns string length | `number` |

```text
text = "  Hello ORCA  "
display(text.trim().upper())
display("a,b,c".split(","))
display("banana".count("a"))
```

Expected output:

```text
HELLO ORCA
['a', 'b', 'c']
3
```

**Limitations:** Passing an empty string separator (`split("")`) raises `ORCA Type Error: split() separator cannot be empty`. Passing a non-string separator raises `ORCA Type Error: split() separator must be a string`.

---

## 29. Built-in Functions and `display`

`display(expr)` is a language statement keyword that prints a formatted value to stdout.

Built-in functions (none accept keyword arguments):

| Function | Arguments | Description |
|---|---|---|
| `input([prompt])` | 0 or 1 string | Reads a line from stdin as a string |
| `int(value)` | 1 number or string | Converts to integer (rejects booleans) |
| `float(value)` | 1 number or string | Converts to float (rejects booleans) |
| `str(value)` | 1 value | Formats any supported value as a string |
| `type(value)` | 1 value | Returns type name string |
| `length(value)` | 1 string, list, or dict | Returns length as integer |

```text
display(length("ORCA"))
display(length([1, 2, 3]))
display(type(42))
```

Expected output:

```text
4
3
number
```

---

## 30. Input Handling

**Syntax:** `input()` or `input("Prompt: ")`

Reads a line of text from standard input and always returns a `string`. If EOF is encountered, raises `OrcaRuntimeError: Unable to read input`.

```text
name = input("Enter your name: ")
display("Hello, " + name)
```

---

## 31. Type Conversions

Use `int()`, `float()`, and `str()` to convert values explicitly:

```text
display(int("42") + 8)
display(int(3.9))
display(float("3.14"))
display("Value: " + str(100))
display(str(true))
display(str(null))
```

Expected output:

```text
50
3
3.14
Value: 100
true
null
```

**Limitations:**
- `int(true)` / `int(false)` and `float(true)` / `float(false)` raise `OrcaTypeError`.
- Invalid numeric strings raise `OrcaTypeError`.
- `bool()` and `list()` conversion functions do not exist.

---

## 32. Error Handling and Error Messages

ORCA defines a base error class `OrcaError` and four subclasses in `errors.py`:

| Class | Formatted Label | Purpose |
|---|---|---|
| `OrcaError` | `ORCA Error` | Base exception class |
| `OrcaSyntaxError` | `ORCA Syntax Error` | Invalid tokens or grammar |
| `OrcaNameError` | `ORCA Name Error` | Undefined variable, function, or method |
| `OrcaTypeError` | `ORCA Type Error` | Invalid operand, argument, index, or condition type |
| `OrcaRuntimeError` | `ORCA Runtime Error` | Division by zero, out-of-range index, missing key, call depth, etc. |

When running via `orca.py`, errors include the location, source line, and caret pointer:

```text
ORCA Runtime Error [Line 1, Column 12]: Division by zero

display(10 / 0)
           ^
```

**CLI & REPL Error Behavior:**
- Non-`.orca` file arguments print `ORCA Error: Please provide a .orca file.` and exit with status `1`.
- File read failures print `ORCA File Error: <details>`.
- Unexpected non-`OrcaError` exceptions in file mode print `ORCA Internal Error: An unexpected error occurred. Please report this issue.` and exit with status `1`.
- Unexpected non-`OrcaError` exceptions in REPL mode print `DEBUG ERROR: <ExceptionType>: <message>` without closing the session.

---

## 33. Operator Precedence

Verified directly from the recursive-descent methods in `parser.py` (highest to lowest):

| Priority | Operators / Constructs | Parser Method |
|---|---|---|
| Highest | Parentheses `(...)`, function calls `name(...)`, indexing `[i]`, slicing `[start:end]`, method calls `.method(...)` | `primary()` |
| 2 | Unary `+`, unary `-` | `unary()` |
| 3 | `*`, `/`, `%` | `factor()` |
| 4 | `+`, `-` | `term()` |
| 5 | `==`, `!=`, `<`, `>`, `<=`, `>=`, `in`, `not in` (all same precedence, left-associative) | `comparison()` |
| 6 | Unary `not` | `logical_not()` |
| 7 | `and` (short-circuit) | `logical_and()` |
| Lowest | `or` (short-circuit) | `logical_or()` |