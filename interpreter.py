# ORCA - Interpreter
# Evaluates AST nodes and executes program statements.

from parser import (
    NumberNode,
    StringNode,
    BooleanNode,
    ListNode,
    IndexNode,
    IndexAssignNode,
    VarAccessNode,
    UnaryOpNode,
    BinOpNode,
    VarAssignNode,
    DisplayNode,
    IfNode,
    RepeatNode,
    EachNode,
    WhileNode,
    FunctionDefNode,
    FunctionCallNode,
    ReturnNode,
    NonlocalNode,
    BreakNode,
    ContinueNode,
    MethodCallNode,
    SliceNode,
    DictionaryNode,
    NullNode
)
from errors import (
    OrcaNameError,
    OrcaTypeError,
    OrcaRuntimeError,
)
from environment import Environment


class ReturnSignal(Exception):
    """Internal control-flow signal for function returns."""

    def __init__(self, value):
        super().__init__()
        self.value = value


class BreakSignal(Exception):
    """Internal signal to exit the nearest loop."""


class ContinueSignal(Exception):
    """Internal signal to skip the current loop iteration."""


class ORCAFunction:
    """User-defined function with its closure environment."""

    def __init__(self, declaration, closure):
        self.declaration = declaration
        self.closure = closure

    @property
    def parameters(self):
        return self.declaration.parameters

    @property
    def default_values(self):
        return self.declaration.default_values

    @property
    def body(self):
        return self.declaration.body


class ORCADictionary:
    """Ordered dictionary with strict key type matching."""

    def __init__(self):
        self.entries = []

    @staticmethod
    def keys_equal(a, b):
        return type(a) is type(b) and a == b

    def set(self, key, value):
        for i, (existing_key, _) in enumerate(self.entries):
            if self.keys_equal(existing_key, key):
                self.entries[i] = (existing_key, value)
                return
        self.entries.append((key, value))

    def get(self, key):
        for existing_key, value in self.entries:
            if self.keys_equal(existing_key, key):
                return value
        raise KeyError(key)

    def contains(self, key):
        return any(
            self.keys_equal(existing_key, key)
            for existing_key, _ in self.entries
        )

    def remove(self, key):
        for i, (existing_key, _) in enumerate(self.entries):
            if self.keys_equal(existing_key, key):
                self.entries.pop(i)
                return
        raise KeyError(key)

    def keys(self):
        return [key for key, _ in self.entries]

    def values(self):
        return [value for _, value in self.entries]

    def __len__(self):
        return len(self.entries)


class Interpreter:
    def __init__(self):
        self.global_environment = Environment()
        self.environment = self.global_environment
        self.output_log = []
        self.functions = {}
        self.loop_depth = 0
        self.function_depth = 0
        self.call_depth = 0
        self.max_call_depth = 100

    @staticmethod
    def raise_error(error_class, message, node=None):
        line = getattr(node, "line", None)
        column = getattr(node, "column", None)

        raise error_class(message, line, column)

    def execute_program(self, statements: list):
        for statement in statements:
            self.execute_statement(statement)

    def execute_block(self, statements: list, create_scope=True):
        previous_environment = self.environment

        if create_scope:
            self.environment = Environment(
                parent=previous_environment, scope_type="block"
            )

        try:
            for statement in statements:
                self.execute_statement(statement)
        finally:
            self.environment = previous_environment

    def execute_statement(self, node):
        if isinstance(node, VarAssignNode):
            value = self.evaluate(node.value_expr)
            self.environment.assign(node.name, value)

        elif isinstance(node, IndexAssignNode):
            collection = self.evaluate(node.collection)
            index = self.evaluate(node.index)
            value = self.evaluate(node.value)

            if isinstance(collection, list):
                if not isinstance(index, int) or isinstance(index, bool):
                    self.raise_error(
                        OrcaTypeError,
                        "List index must be an integer",
                        node
                    )

                if index < 0 or index >= len(collection):
                    self.raise_error(
                        OrcaRuntimeError,
                        f"List index {index} is out of range",
                        node
                    )

                collection[index] = value

            elif isinstance(collection, ORCADictionary):
                self.validate_dictionary_key(index, node)
                collection.set(index, value)

            else:
                self.raise_error(
                    OrcaTypeError,
                    "Indexed assignment requires a list or dictionary",
                    node
                )

        elif isinstance(node, DisplayNode):
            value = self.evaluate(node.expr)
            formatted = self.format_value(value)
            self.output_log.append(formatted)
            print(formatted)

        elif isinstance(node, (FunctionCallNode, MethodCallNode)):
            self.evaluate(node)

        elif isinstance(node, IfNode):
            for condition, body in node.branches:
                result = self.evaluate(condition)
                if not isinstance(result, bool):
                    self.raise_error(
                        OrcaTypeError,
                        "Condition must evaluate to a boolean",
                        node
                    )
                if result:
                    self.execute_block(body)
                    return

            if node.else_body:
                self.execute_block(node.else_body)

        elif isinstance(node, RepeatNode):
            count = self.evaluate(node.count_expr)
            if not isinstance(count, int) or isinstance(count, bool):
                self.raise_error(
                    OrcaTypeError,
                    "Repeat count must be an integer",
                    node
                )
            if count < 0:
                self.raise_error(
                    OrcaRuntimeError,
                    "Repeat count cannot be negative",
                    node
                )

            self.loop_depth += 1
            try:
                for _ in range(count):
                    try:
                        self.execute_block(node.body)
                    except ContinueSignal:
                        continue
                    except BreakSignal:
                        break
            finally:
                self.loop_depth -= 1

        elif isinstance(node, WhileNode):
            self.loop_depth += 1
            try:
                while True:
                    condition = self.evaluate(node.condition)
                    if not isinstance(condition, bool):
                        self.raise_error(
                            OrcaTypeError,
                            "While condition must evaluate to a boolean",
                            node
                        )
                    if not condition:
                        break
                    try:
                        self.execute_block(node.body)
                    except ContinueSignal:
                        continue
                    except BreakSignal:
                        break
            finally:
                self.loop_depth -= 1

        elif isinstance(node, EachNode):
            if node.iterable_expr is not None:
                iterable = self.evaluate(node.iterable_expr)
                if not isinstance(iterable, list):
                    self.raise_error(
                        OrcaTypeError,
                        "Each loop requires a list",
                        node
                    )
                values = list(iterable)
            else:
                start = self.evaluate(node.start_expr)
                end = self.evaluate(node.end_expr)
                if (
                    not isinstance(start, int)
                    or isinstance(start, bool)
                    or not isinstance(end, int)
                    or isinstance(end, bool)
                ):
                    self.raise_error(
                        OrcaTypeError,
                        "Range bounds must be integers",
                        node
                    )
                values = range(start, end + 1)

            self.loop_depth += 1
            try:
                for value in values:
                    prev_env = self.environment
                    iter_env = Environment(parent=prev_env, scope_type="block")
                    iter_env.define(node.variable_name, value)
                    self.environment = iter_env
                    try:
                        try:
                            self.execute_block(node.body)
                        except ContinueSignal:
                            continue
                        except BreakSignal:
                            break
                    finally:
                        self.environment = prev_env
            finally:
                self.loop_depth -= 1

        elif isinstance(node, FunctionDefNode):
            function = ORCAFunction(node, self.environment)
            self.environment.define(node.name, function)

        elif isinstance(node, NonlocalNode):
            current = self.environment

            # Find the containing function environment.
            while current is not None and current.scope_type != "function":
                current = current.parent

            if current is None:
                self.raise_error(
                    OrcaRuntimeError,
                    "'nonlocal' can only be used inside a function",
                    node
                )

            for name in node.names:
                # Find the variable in an enclosing function scope.
                parent = current.parent
                found = False

                while parent is not None:
                    if parent.scope_type == "function" and name in parent.values:
                        found = True
                        break

                    parent = parent.parent

                if not found:
                    self.raise_error(
                        OrcaRuntimeError,
                        f"No binding for nonlocal '{name}' found",
                        node
                    )

                current.declare_nonlocal(name)

        elif isinstance(node, ReturnNode):
            if self.function_depth == 0:
                self.raise_error(
                    OrcaRuntimeError,
                    "'return' can only be used inside a function",
                    node
                )

            raise ReturnSignal(self.evaluate(node.value_expr))

        elif isinstance(node, BreakNode):
            if self.loop_depth == 0:
                self.raise_error(
                    OrcaRuntimeError,
                    "'break' can only be used inside a loop",
                    node
                )
            raise BreakSignal()

        elif isinstance(node, ContinueNode):
            if self.loop_depth == 0:
                self.raise_error(
                    OrcaRuntimeError,
                    "'continue' can only be used inside a loop",
                    node
                )
            raise ContinueSignal()

        else:
            self.raise_error(
                OrcaRuntimeError,
                f"Unknown statement node '{node}'",
                node
            )

    @staticmethod
    def format_nested(value, seen=None):
        if seen is None:
            seen = set()

        if value is True:
            return "true"
        if value is False:
            return "false"
        if value is None:
            return "null"
        if isinstance(value, str):
            return repr(value)

        if isinstance(value, (list, ORCADictionary)):
            object_id = id(value)

            if object_id in seen:
                return "[...]" if isinstance(value, list) else "{...}"

            seen.add(object_id)

            try:
                if isinstance(value, list):
                    items = [
                        Interpreter.format_nested(v, seen)
                        for v in value
                    ]
                    return "[" + ", ".join(items) + "]"

                items = [
                    f"{Interpreter.format_nested(k, seen)}: "
                    f"{Interpreter.format_nested(v, seen)}"
                    for k, v in value.entries
                ]
                return "{" + ", ".join(items) + "}"

            finally:
                seen.remove(object_id)

        return str(value)

    @staticmethod
    def format_value(value):
        if isinstance(value, (list, ORCADictionary)):
            return Interpreter.format_nested(value)
        if value is True:
            return "true"
        if value is False:
            return "false"
        if value is None:
            return "null"
        return str(value)

    @staticmethod
    def is_number(value) -> bool:
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    def validate_dictionary_key(self, key, node=None):
        if not isinstance(key, (str, int, float, bool)):
            self.raise_error(
                OrcaTypeError,
                "Dictionary keys must be strings, numbers, or booleans",
                node
            )

    def evaluate(self, node):
        if isinstance(node, NumberNode):
            return node.value

        if isinstance(node, StringNode):
            return node.value

        if isinstance(node, BooleanNode):
            return node.value

        if isinstance(node, NullNode):
            return None

        if isinstance(node, ListNode):
            return [self.evaluate(element) for element in node.elements]

        if isinstance(node, DictionaryNode):
            dictionary = ORCADictionary()

            for key_node, value_node in node.entries:
                key = self.evaluate(key_node)
                self.validate_dictionary_key(key, node)
                value = self.evaluate(value_node)
                dictionary.set(key, value)

            return dictionary

        if isinstance(node, IndexNode):
            collection = self.evaluate(node.collection)
            index = self.evaluate(node.index)

            if isinstance(collection, ORCADictionary):
                self.validate_dictionary_key(index, node)

                try:
                    return collection.get(index)
                except KeyError:
                    self.raise_error(
                        OrcaRuntimeError,
                        f"Dictionary key not found: {index}",
                        node
                    )

            if not isinstance(collection, (list, str)):
                self.raise_error(
                    OrcaTypeError,
                    "Indexing requires a list, string or dictionary",
                    node
                )

            if not isinstance(index, int) or isinstance(index, bool):
                self.raise_error(
                    OrcaTypeError,
                    "Index must be an integer",
                    node
                )

            if index < 0 or index >= len(collection):
                self.raise_error(
                    OrcaRuntimeError,
                    "Index out of range",
                    node
                )

            return collection[index]

        if isinstance(node, SliceNode):
            collection = self.evaluate(node.collection)

            if not isinstance(collection, (str, list)):
                self.raise_error(
                    OrcaTypeError,
                    "Slicing requires a string or list",
                    node
                )

            start = self.evaluate(node.start) if node.start is not None else 0
            end = self.evaluate(node.end) if node.end is not None else len(collection)

            if (
                not isinstance(start, int) or isinstance(start, bool)
                or not isinstance(end, int) or isinstance(end, bool)
            ):
                self.raise_error(
                    OrcaTypeError,
                    "Slice indexes must be integers",
                    node
                )

            if start < 0 or end < 0:
                self.raise_error(
                    OrcaRuntimeError,
                    "Slice indexes cannot be negative",
                    node
                )

            if start > len(collection) or end > len(collection):
                self.raise_error(
                    OrcaRuntimeError,
                    "Slice index out of range",
                    node
                )

            return collection[start:end]

        if isinstance(node, MethodCallNode):
            collection = self.evaluate(node.collection)
            method = node.method_name
            args = node.arguments
            arg_count = len(args)

            # String methods
            if isinstance(collection, str):
                if method == "upper":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "upper() takes no arguments",
                            node
                        )
                    return collection.upper()

                elif method == "lower":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "lower() takes no arguments",
                            node
                        )
                    return collection.lower()

                elif method == "trim":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "trim() takes no arguments",
                            node
                        )
                    return collection.strip()

                elif method == "split":
                    if arg_count != 1:
                        self.raise_error(
                            OrcaTypeError,
                            "split() requires exactly 1 argument",
                            node
                        )
                    sep = self.evaluate(args[0])
                    if not isinstance(sep, str):
                        self.raise_error(
                            OrcaTypeError,
                            "split() separator must be a string",
                            node
                        )
                    if sep == "":
                        self.raise_error(
                            OrcaTypeError,
                            "split() separator cannot be empty",
                            node
                        )
                    return collection.split(sep)

                elif method == "replace":
                    if arg_count != 2:
                        self.raise_error(
                            OrcaTypeError,
                            "replace() requires exactly 2 arguments",
                            node
                        )
                    old = self.evaluate(args[0])
                    new = self.evaluate(args[1])
                    if not isinstance(old, str) or not isinstance(new, str):
                        self.raise_error(
                            OrcaTypeError,
                            "replace() arguments must be strings",
                            node
                        )
                    return collection.replace(old, new)

                elif method == "contains":
                    if arg_count != 1:
                        self.raise_error(
                            OrcaTypeError,
                            "contains() requires exactly 1 argument",
                            node
                        )
                    val = self.evaluate(args[0])
                    if not isinstance(val, str):
                        self.raise_error(
                            OrcaTypeError,
                            "contains() argument must be a string",
                            node
                        )
                    return val in collection

                elif method == "count":
                    if arg_count != 1:
                        self.raise_error(
                            OrcaTypeError,
                            "count() requires exactly 1 argument",
                            node
                        )
                    val = self.evaluate(args[0])
                    if not isinstance(val, str):
                        self.raise_error(
                            OrcaTypeError,
                            "count() argument must be a string",
                            node
                        )
                    return collection.count(val)

                elif method == "length":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "length() takes no arguments",
                            node
                        )
                    return len(collection)

                else:
                    self.raise_error(
                        OrcaNameError,
                        f"Unknown string method '{method}'",
                        node
                    )

            # Dictionary methods
            elif isinstance(collection, ORCADictionary):
                if method == "keys":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "keys() takes no arguments",
                            node
                        )
                    return collection.keys()

                elif method == "values":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "values() takes no arguments",
                            node
                        )
                    return collection.values()

                elif method == "length":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "length() takes no arguments",
                            node
                        )
                    return len(collection)

                elif method == "contains":
                    if arg_count != 1:
                        self.raise_error(
                            OrcaTypeError,
                            "contains() requires exactly 1 argument",
                            node
                        )
                    key = self.evaluate(args[0])
                    self.validate_dictionary_key(key, node)
                    return collection.contains(key)

                elif method == "remove":
                    if arg_count != 1:
                        self.raise_error(
                            OrcaTypeError,
                            "remove() requires exactly 1 argument",
                            node
                        )
                    key = self.evaluate(args[0])
                    self.validate_dictionary_key(key, node)

                    try:
                        collection.remove(key)
                    except KeyError:
                        self.raise_error(
                            OrcaRuntimeError,
                            f"Dictionary key not found: {key}",
                            node
                        )
                    return None

                elif method == "clear":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "clear() takes no arguments",
                            node
                        )
                    collection.entries.clear()
                    return None

                else:
                    self.raise_error(
                        OrcaNameError,
                        f"Unknown dictionary method '{method}'",
                        node
                    )

            # List methods
            elif isinstance(collection, list):
                if method == "copy":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "copy() takes no arguments",
                            node
                        )
                    return collection.copy()

                elif method == "append":
                    if arg_count != 1:
                        self.raise_error(
                            OrcaTypeError,
                            "append() requires exactly 1 argument",
                            node
                        )
                    collection.append(self.evaluate(args[0]))
                    return None

                elif method == "pop":
                    if arg_count > 1:
                        self.raise_error(
                            OrcaTypeError,
                            "pop() accepts 0 or 1 argument",
                            node
                        )

                    if not collection:
                        self.raise_error(
                            OrcaRuntimeError,
                            "Cannot pop from an empty list",
                            node
                        )

                    if arg_count == 0:
                        return collection.pop()

                    idx = self.evaluate(args[0])

                    if isinstance(idx, bool) or not isinstance(idx, int):
                        self.raise_error(
                            OrcaTypeError,
                            "pop() index must be an integer",
                            node
                        )

                    if idx < 0 or idx >= len(collection):
                        self.raise_error(
                            OrcaRuntimeError,
                            "pop() index out of range",
                            node
                        )

                    return collection.pop(idx)

                elif method == "length":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "length() takes no arguments",
                            node
                        )
                    return len(collection)

                elif method == "insert":
                    if arg_count != 2:
                        self.raise_error(
                            OrcaTypeError,
                            "insert() requires exactly 2 arguments",
                            node
                        )

                    idx = self.evaluate(args[0])
                    val = self.evaluate(args[1])

                    if isinstance(idx, bool) or not isinstance(idx, int):
                        self.raise_error(
                            OrcaTypeError,
                            "insert() index must be an integer",
                            node
                        )

                    if idx < 0 or idx > len(collection):
                        self.raise_error(
                            OrcaRuntimeError,
                            "insert() index out of range",
                            node
                        )

                    collection.insert(idx, val)
                    return None

                elif method == "remove":
                    if arg_count != 1:
                        self.raise_error(
                            OrcaTypeError,
                            "remove() requires exactly 1 argument",
                            node
                        )

                    val = self.evaluate(args[0])

                    for i, item in enumerate(collection):
                        if type(item) is type(val) and item == val:
                            collection.pop(i)
                            return None

                    self.raise_error(
                        OrcaRuntimeError,
                        "remove() value not found",
                        node
                    )

                elif method == "clear":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "clear() takes no arguments",
                            node
                        )
                    collection.clear()
                    return None

                elif method == "reverse":
                    if arg_count != 0:
                        self.raise_error(
                            OrcaTypeError,
                            "reverse() takes no arguments",
                            node
                        )
                    collection.reverse()
                    return None

                elif method == "index":
                    if arg_count != 1:
                        self.raise_error(
                            OrcaTypeError,
                            "index() requires exactly 1 argument",
                            node
                        )

                    val = self.evaluate(args[0])

                    for i, item in enumerate(collection):
                        if type(item) is type(val) and item == val:
                            return i

                    self.raise_error(
                        OrcaRuntimeError,
                        "index() value not found",
                        node
                    )

                else:
                    self.raise_error(
                        OrcaNameError,
                        f"Unknown list method '{method}'",
                        node
                    )

            else:
                self.raise_error(
                    OrcaTypeError,
                    f"Method calls are not supported on {type(collection).__name__}",
                    node
                )

        if isinstance(node, VarAccessNode):
            try:
                return self.environment.get(node.name)
            except KeyError:
                self.raise_error(
                    OrcaNameError,
                    f"Undefined variable '{node.name}'",
                    node
                )

        if isinstance(node, UnaryOpNode):
            value = self.evaluate(node.operand)

            if node.op == "not":
                if not isinstance(value, bool):
                    self.raise_error(
                        OrcaTypeError,
                        "Unary 'not' requires a boolean",
                        node
                    )
                return not value

            if not self.is_number(value):
                self.raise_error(
                    OrcaTypeError,
                    f"Unary '{node.op}' requires a number",
                    node
                )

            if node.op == "-":
                return -value
            if node.op == "+":
                return +value

            self.raise_error(
                OrcaRuntimeError,
                f"Unknown unary operator '{node.op}'",
                node
            )

        if isinstance(node, FunctionCallNode):
            builtin_names = ("input", "int", "float", "str", "type", "length")

            if node.keyword_arguments and node.name in builtin_names:
                self.raise_error(
                    OrcaTypeError,
                    f"Built-in function '{node.name}' does not support keyword arguments",
                    node
                )

            # Built-in function: input()
            if node.name == "input":
                if len(node.arguments) > 1:
                    self.raise_error(
                        OrcaTypeError,
                        "input() accepts 0 or 1 argument",
                        node
                    )

                if len(node.arguments) == 1:
                    prompt = self.evaluate(node.arguments[0])

                    if not isinstance(prompt, str):
                        self.raise_error(
                            OrcaTypeError,
                            "input() prompt must be a string",
                            node
                        )
                else:
                    prompt = ""

                try:
                    return input(prompt)
                except EOFError:
                    self.raise_error(
                        OrcaRuntimeError,
                        "Unable to read input",
                        node
                    )

            # Built-in function: int()
            if node.name == "int":
                if len(node.arguments) != 1:
                    self.raise_error(
                        OrcaTypeError,
                        "int() requires exactly 1 argument",
                        node
                    )

                value = self.evaluate(node.arguments[0])

                if isinstance(value, bool):
                    self.raise_error(
                        OrcaTypeError,
                        "int() cannot convert a boolean",
                        node
                    )

                if isinstance(value, int):
                    return value

                if isinstance(value, float):
                    try:
                        return int(value)
                    except (ValueError, OverflowError):
                        self.raise_error(
                            OrcaTypeError,
                            "int() requires a valid number",
                            node
                        )

                if isinstance(value, str):
                    try:
                        return int(value.strip())
                    except ValueError:
                        self.raise_error(
                            OrcaTypeError,
                            "int() requires a valid integer string",
                            node
                        )

                self.raise_error(
                    OrcaTypeError,
                    "int() requires a number or numeric string",
                    node
                )

            # Built-in function: float()
            if node.name == "float":
                if len(node.arguments) != 1:
                    self.raise_error(
                        OrcaTypeError,
                        "float() requires exactly 1 argument",
                        node
                    )

                value = self.evaluate(node.arguments[0])

                if isinstance(value, bool):
                    self.raise_error(
                        OrcaTypeError,
                        "float() cannot convert a boolean",
                        node
                    )

                if self.is_number(value):
                    try:
                        return float(value)
                    except OverflowError:
                        self.raise_error(
                            OrcaRuntimeError,
                            "Number is too large to convert to float",
                            node
                        )

                if isinstance(value, str):
                    try:
                        return float(value.strip())
                    except (ValueError, OverflowError):
                        self.raise_error(
                            OrcaTypeError,
                            "float() requires a valid numeric string",
                            node
                        )

                self.raise_error(
                    OrcaTypeError,
                    "float() requires a number or numeric string",
                    node
                )

            # Built-in function: str()
            if node.name == "str":
                if len(node.arguments) != 1:
                    self.raise_error(
                        OrcaTypeError,
                        "str() requires exactly 1 argument",
                        node
                    )

                value = self.evaluate(node.arguments[0])
                return self.format_value(value)

            # Built-in function: type()
            if node.name == "type":
                if len(node.arguments) != 1:
                    self.raise_error(
                        OrcaTypeError,
                        "type() requires exactly 1 argument",
                        node
                    )

                value = self.evaluate(node.arguments[0])

                if isinstance(value, bool):
                    return "boolean"
                elif value is None:
                    return "null"
                elif self.is_number(value):
                    return "number"
                elif isinstance(value, str):
                    return "string"
                elif isinstance(value, list):
                    return "list"
                elif isinstance(value, ORCADictionary):
                    return "dictionary"

                self.raise_error(
                    OrcaTypeError,
                    "Unsupported value type",
                    node
                )

            # Built-in function: length()
            if node.name == "length":
                if len(node.arguments) != 1:
                    self.raise_error(
                        OrcaTypeError,
                        "length() requires exactly 1 argument",
                        node
                    )

                value = self.evaluate(node.arguments[0])

                if not isinstance(value, (str, list, ORCADictionary)):
                    self.raise_error(
                        OrcaTypeError,
                        "length() requires a string, list or dictionary",
                        node
                    )

                return len(value)

            # User-defined functions
            try:
                function = self.environment.get(node.name)
            except KeyError:
                self.raise_error(
                    OrcaNameError,
                    f"Undefined function '{node.name}'",
                    node
                )

            if not isinstance(function, ORCAFunction):
                self.raise_error(
                    OrcaTypeError,
                    f"'{node.name}' is not a function",
                    node
                )

            parameters = function.parameters

            # Validate positional argument count
            if len(node.arguments) > len(parameters):
                self.raise_error(
                    OrcaTypeError,
                    f"Function '{node.name}' expects at most {len(parameters)} "
                    f"positional arguments, got {len(node.arguments)}",
                    node
                )

            # Evaluate positional arguments in caller environment
            provided_values = {}

            for index, argument in enumerate(node.arguments):
                param = parameters[index]
                provided_values[param] = self.evaluate(argument)

            # Handle keyword arguments
            keyword_items = (
                node.keyword_arguments.items()
                if isinstance(node.keyword_arguments, dict)
                else node.keyword_arguments
            )

            for keyword, argument in keyword_items:
                if keyword not in parameters:
                    self.raise_error(
                        OrcaTypeError,
                        f"Function '{node.name}' got an unexpected "
                        f"keyword argument '{keyword}'",
                        node
                    )

                if keyword in provided_values:
                    self.raise_error(
                        OrcaTypeError,
                        f"Multiple values for argument '{keyword}'",
                        node
                    )

                provided_values[keyword] = self.evaluate(argument)

            # Check required arguments
            for param in parameters:
                if (
                    param not in provided_values
                    and param not in function.default_values
                ):
                    self.raise_error(
                        OrcaTypeError,
                        f"Function '{node.name}' missing required "
                        f"argument '{param}'",
                        node
                    )

            if self.call_depth >= self.max_call_depth:
                self.raise_error(
                    OrcaRuntimeError,
                    f"Maximum function call depth ({self.max_call_depth}) exceeded",
                    node
                )

            local_environment = Environment(
                parent=function.closure,
                scope_type="function"
            )

            prev_env = self.environment
            prev_depth = self.loop_depth
            prev_function_depth = self.function_depth

            self.call_depth += 1
            self.environment = local_environment
            self.loop_depth = 0
            self.function_depth += 1

            try:
                for param in parameters:
                    if param in provided_values:
                        value = provided_values[param]
                    else:
                        # Default values evaluate in function scope
                        value = self.evaluate(
                            function.default_values[param]
                        )

                    local_environment.define(param, value)

                self.execute_block(
                    function.body,
                    create_scope=False
                )

            except ReturnSignal as signal:
                return signal.value

            finally:
                self.environment = prev_env
                self.loop_depth = prev_depth
                self.function_depth = prev_function_depth
                self.call_depth -= 1

            return None

        if isinstance(node, BinOpNode):
            op = node.op
            left = self.evaluate(node.left)

            # Short-circuit logical AND / OR
            if op == "and":
                if not isinstance(left, bool):
                    self.raise_error(
                        OrcaTypeError,
                        "Operator 'and' requires booleans",
                        node
                    )
                if not left:
                    return False
                right = self.evaluate(node.right)
                if not isinstance(right, bool):
                    self.raise_error(
                        OrcaTypeError,
                        "Operator 'and' requires booleans",
                        node
                    )
                return left and right

            if op == "or":
                if not isinstance(left, bool):
                    self.raise_error(
                        OrcaTypeError,
                        "Operator 'or' requires booleans",
                        node
                    )
                if left:
                    return True
                right = self.evaluate(node.right)
                if not isinstance(right, bool):
                    self.raise_error(
                        OrcaTypeError,
                        "Operator 'or' requires booleans",
                        node
                    )
                return left or right

            right = self.evaluate(node.right)

            if op in ("in", "not in"):
                if isinstance(right, list):
                    found = any(
                        type(item) is type(left) and item == left
                        for item in right
                    )

                elif isinstance(right, str):
                    if not isinstance(left, str):
                        self.raise_error(
                            OrcaTypeError,
                            "String membership requires a string value",
                            node
                        )
                    found = left in right

                elif isinstance(right, ORCADictionary):
                    self.validate_dictionary_key(left, node)
                    found = right.contains(left)

                else:
                    self.raise_error(
                        OrcaTypeError,
                        f"Operator '{op}' requires a list, string "
                        "or dictionary on the right side",
                        node
                    )

                return not found if op == "not in" else found

            if op == "==":
                return type(left) is type(right) and left == right

            if op == "!=":
                return not (type(left) is type(right) and left == right)

            if op == "+" and isinstance(left, str) and isinstance(right, str):
                return left + right

            if not (self.is_number(left) and self.is_number(right)):
                self.raise_error(
                    OrcaTypeError,
                    f"Operator '{op}' cannot be applied between "
                    f"{type(left).__name__} and {type(right).__name__}",
                    node
                )

            if op == "+":
                return left + right
            if op == "-":
                return left - right
            if op == "*":
                return left * right
            if op == "/":
                if right == 0:
                    self.raise_error(
                        OrcaRuntimeError,
                        "Division by zero",
                        node
                    )
                try:
                    return left / right
                except OverflowError:
                    self.raise_error(
                        OrcaRuntimeError,
                        "Number is too large for division",
                        node
                    )

            if op == "%":
                if right == 0:
                    self.raise_error(
                        OrcaRuntimeError,
                        "Modulo by zero",
                        node
                    )
                return left % right

            if op == "<":
                return left < right
            if op == ">":
                return left > right
            if op == "<=":
                return left <= right
            if op == ">=":
                return left >= right

            self.raise_error(
                OrcaRuntimeError,
                f"Unknown binary operator '{op}'",
                node
            )

        self.raise_error(
            OrcaRuntimeError,
            f"Unknown expression node '{node}'",
            node
        )