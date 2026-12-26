# ORCA - Parser
# Converts tokens into an Abstract Syntax Tree (AST).

from lexer import TokenType, Token, Lexer
from errors import OrcaSyntaxError


COMPOUND_OPERATORS = {
    TokenType.PLUS_EQ: "+",
    TokenType.MINUS_EQ: "-",
    TokenType.MUL_EQ: "*",
    TokenType.DIV_EQ: "/",
    TokenType.MOD_EQ: "%",
}


class ASTNode:
    pass


class NumberNode(ASTNode):
    def __init__(self, value: int | float, line: int, column: int = 1):
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Number({self.value})"


class StringNode(ASTNode):
    def __init__(self, value: str, line: int, column: int = 1):
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"String({self.value!r})"


class NullNode(ASTNode):
    def __init__(self, line: int, column: int = 1):
        self.line = line
        self.column = column

    def __repr__(self):
        return "Null()"


class BooleanNode(ASTNode):
    def __init__(self, value: bool, line: int, column: int = 1):
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Boolean({self.value})"


class ListNode(ASTNode):
    def __init__(self, elements: list, line: int, column: int = 1):
        self.elements = elements
        self.line = line
        self.column = column

    def __repr__(self):
        return f"List({self.elements})"


class DictionaryNode(ASTNode):
    def __init__(self, entries: list, line: int, column: int = 1):
        self.entries = entries
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Dictionary({self.entries})"


class IndexNode(ASTNode):
    def __init__(self, collection: ASTNode, index: ASTNode, line: int, column: int = 1):
        self.collection = collection
        self.index = index
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Index({self.collection}, {self.index})"


class SliceNode(ASTNode):
    def __init__(
        self,
        collection: ASTNode,
        start: ASTNode = None,
        end: ASTNode = None,
        line: int = 1,
        column: int = 1,
    ):
        self.collection = collection
        self.start = start
        self.end = end
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Slice({self.collection}, {self.start}, {self.end})"


class IndexAssignNode(ASTNode):
    def __init__(self, collection: ASTNode, index: ASTNode, value: ASTNode, line: int, column: int = 1):
        self.collection = collection
        self.index = index
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"IndexAssign({self.collection}, {self.index}, {self.value})"


class InstancePropertyAssignNode(ASTNode):
    def __init__(self, object_name, property_name, value, line, column=1):
        self.object_name = object_name
        self.property_name = property_name
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return (
            f"InstancePropertyAssign("
            f"{self.object_name}.{self.property_name} = {self.value})"
        )


class InstancePropertyAccessNode(ASTNode):
    def __init__(self, collection, property_name, line, column=1):
        self.collection = collection
        self.property_name = property_name
        self.line = line
        self.column = column

    def __repr__(self):
        return f"PropertyAccess({self.collection}, {self.property_name!r})"


class ThisNode(ASTNode):
    def __init__(self, line: int, column: int = 1):
        self.line = line
        self.column = column

    def __repr__(self):
        return "This"


class ParentNode(ASTNode):
    def __init__(self, line: int, column: int = 1):
        self.line = line
        self.column = column

    def __repr__(self):
        return "Parent()"


class MethodCallNode(ASTNode):
    def __init__(
        self,
        collection: ASTNode,
        method_name: str,
        arguments: list,
        line: int,
        column: int = 1,
    ):
        self.collection = collection
        self.method_name = method_name
        self.arguments = arguments
        self.line = line
        self.column = column

    def __repr__(self):
        return f"MethodCall({self.collection}, {self.method_name!r}, {self.arguments})"


class VarAccessNode(ASTNode):
    def __init__(self, name: str, line: int, column: int = 1):
        self.name = name
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Var({self.name})"


class UnaryOpNode(ASTNode):
    def __init__(self, op: str, operand: ASTNode, line: int, column: int = 1):
        self.op = op
        self.operand = operand
        self.line = line
        self.column = column

    def __repr__(self):
        return f"UnaryOp({self.op!r}, {self.operand})"


class BinOpNode(ASTNode):
    def __init__(
        self, left: ASTNode, op: str, right: ASTNode, line: int, column: int = 1
    ):
        self.left = left
        self.op = op
        self.right = right
        self.line = line
        self.column = column

    def __repr__(self):
        return f"BinOp({self.left}, {self.op!r}, {self.right})"


class VarAssignNode(ASTNode):
    def __init__(
        self, name: str, value_expr: ASTNode, line: int, column: int = 1
    ):
        self.name = name
        self.value_expr = value_expr
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Assign({self.name} = {self.value_expr})"


class DisplayNode(ASTNode):
    def __init__(self, expr: ASTNode, line: int, column: int = 1):
        self.expr = expr
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Display({self.expr})"


class IfNode(ASTNode):
    def __init__(self, branches: list, else_body: list, line: int, column: int = 1):
        self.branches = branches
        self.else_body = else_body
        self.line = line
        self.column = column

    def __repr__(self):
        branches = ", ".join(f"({cond}, {body})" for cond, body in self.branches)
        return f"If(branches=[{branches}], else_body={self.else_body})"


class RepeatNode(ASTNode):
    def __init__(self, count_expr: ASTNode, body: list, line: int, column: int = 1):
        self.count_expr = count_expr
        self.body = body
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Repeat({self.count_expr}, body={self.body})"


class EachNode(ASTNode):
    def __init__(
        self,
        variable_name: str,
        start_expr: ASTNode = None,
        end_expr: ASTNode = None,
        body: list = None,
        line: int = 1,
        column: int = 1,
        iterable_expr: ASTNode = None,
    ):
        self.variable_name = variable_name
        self.start_expr = start_expr
        self.end_expr = end_expr
        self.iterable_expr = iterable_expr
        self.body = body if body is not None else []
        self.line = line
        self.column = column

    def __repr__(self):
        if self.iterable_expr is not None:
            return f"Each({self.variable_name} in {self.iterable_expr}, body={self.body})"
        return f"Each({self.variable_name}, {self.start_expr}..{self.end_expr}, body={self.body})"


class WhileNode(ASTNode):
    def __init__(self, condition: ASTNode, body: list, line: int, column: int = 1):
        self.condition = condition
        self.body = body
        self.line = line
        self.column = column

    def __repr__(self):
        return f"While(condition={self.condition}, body={self.body})"


class FunctionDefNode(ASTNode):
    def __init__(
        self,
        name: str,
        parameters: list,
        body: list,
        line: int,
        column: int = 1,
        default_values: dict = None,
    ):
        self.name = name
        self.parameters = parameters
        self.default_values = default_values or {}
        self.body = body
        self.line = line
        self.column = column

    def __repr__(self):
        return (
            f"FunctionDef({self.name}, "
            f"parameters={self.parameters}, "
            f"default_values={self.default_values}, "
            f"body={self.body})"
        )


class FunctionCallNode(ASTNode):
    def __init__(
        self,
        name: str,
        arguments: list,
        line: int,
        column: int = 1,
        keyword_arguments: dict = None,
    ):
        self.name = name
        self.arguments = arguments
        self.keyword_arguments = keyword_arguments or {}
        self.line = line
        self.column = column

    def __repr__(self):
        return (
            f"FunctionCall({self.name}, "
            f"arguments={self.arguments}, "
            f"keyword_arguments={self.keyword_arguments})"
        )


class ReturnNode(ASTNode):
    def __init__(self, value_expr: ASTNode, line: int, column: int = 1):
        self.value_expr = value_expr
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Return({self.value_expr})"


class OuterNode(ASTNode):
    def __init__(self, names: list, line: int, column: int = 1):
        self.names = names
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Outer({self.names})"


class ImportNode(ASTNode):
    def __init__(self, module_name: str, line: int, column: int = 1):
        self.module_name = module_name
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Import({self.module_name!r})"


class ClassNode(ASTNode):
    def __init__(
        self,
        name: str,
        body: list,
        line: int,
        column: int = 1,
        parent_name: str = None,
    ):
        self.name = name
        self.parent_name = parent_name
        self.body = body
        self.line = line
        self.column = column

    def __repr__(self):
        return (
            f"Class({self.name!r}, "
            f"parent={self.parent_name!r}, "
            f"body={self.body})"
        )


class BreakNode(ASTNode):
    def __init__(self, line: int, column: int = 1):
        self.line = line
        self.column = column

    def __repr__(self):
        return "Break()"


class ContinueNode(ASTNode):
    def __init__(self, line: int, column: int = 1):
        self.line = line
        self.column = column

    def __repr__(self):
        return "Continue()"


class TryNode(ASTNode):
    def __init__(
        self,
        try_body: list,
        catch_name: str = None,
        catch_body: list = None,
        finally_body: list = None,
        line: int = None,
        column: int = 1,
    ):
        self.try_body = try_body
        self.catch_name = catch_name
        self.catch_body = catch_body
        self.finally_body = finally_body
        self.line = line
        self.column = column

    def __repr__(self):
        return (
            f"Try(try_body={self.try_body}, "
            f"catch_name={self.catch_name!r}, "
            f"catch_body={self.catch_body}, "
            f"finally_body={self.finally_body})"
        )


class ThrowNode(ASTNode):
    def __init__(self, value_expr: ASTNode, line: int, column: int = 1):
        self.value_expr = value_expr
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Throw({self.value_expr})"


class Parser:
    def __init__(self, tokens: list):
        if not tokens:
            raise ValueError("Parser requires a token list")

        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[0]

    def advance(self) -> Token:
        token = self.current_token
        if self.pos + 1 < len(self.tokens):
            self.pos += 1
            self.current_token = self.tokens[self.pos]
        return token

    def peek_next(self) -> Token:
        if self.pos + 1 < len(self.tokens):
            return self.tokens[self.pos + 1]
        return self.tokens[-1]

    def consume(self, expected_type: str, error_msg: str) -> Token:
        if self.current_token.type == expected_type:
            return self.advance()

        raise OrcaSyntaxError(
            f"ORCA Syntax Error: {error_msg} "
            f"(got {self.current_token.value!r}, type {self.current_token.type})",
            line=self.current_token.line,
            column=self.current_token.column,
        )

    def parse(self) -> list:
        statements = []
        while self.current_token.type != TokenType.EOF:
            statements.append(self.statement())
        return statements

    def parse_expression_only(self) -> ASTNode:
        node = self.expression()
        if self.current_token.type != TokenType.EOF:
            raise OrcaSyntaxError(
                f"ORCA Syntax Error: Unexpected token {self.current_token.value!r} after expression",
                line=self.current_token.line,
                column=self.current_token.column,
            )
        return node

    def statement(self) -> ASTNode:
        if self.current_token.type == TokenType.DISPLAY:
            display_token = self.advance()
            self.consume(TokenType.LPAREN, "Expected '(' after 'display'")
            expr = self.expression()
            self.consume(TokenType.RPAREN, "Expected ')' after display expression")
            return DisplayNode(expr, display_token.line, display_token.column)

        if self.current_token.type == TokenType.IMPORT:
            return self.import_statement()

        if self.current_token.type == TokenType.CLASS:
            return self.class_definition()

        if self.current_token.type == TokenType.FN:
            return self.function_definition()

        if self.current_token.type == TokenType.RETURN:
            return self.return_statement()

        if self.current_token.type == TokenType.TRY:
            return self.try_statement()

        if self.current_token.type == TokenType.THROW:
            return self.throw_statement()

        if self.current_token.type == TokenType.OUTER:
            return self.outer_statement()

        if self.current_token.type == TokenType.IF:
            return self.if_statement()

        if self.current_token.type == TokenType.REPEAT:
            return self.repeat_statement()

        if self.current_token.type == TokenType.EACH:
            return self.each_statement()

        if self.current_token.type == TokenType.WHILE:
            return self.while_statement()

        if self.current_token.type == TokenType.BREAK:
            token = self.advance()
            return BreakNode(token.line, token.column)

        if self.current_token.type == TokenType.CONTINUE:
            token = self.advance()
            return ContinueNode(token.line, token.column)

        if self.current_token.type in (TokenType.THIS, TokenType.PARENT):
            start_token = self.current_token
            node = self.primary()

            # Property assignment, compound assignment, and increment/decrement
            if (
                isinstance(node, InstancePropertyAccessNode)
                and isinstance(node.collection, ThisNode)
            ):
                value = None

                if self.current_token.type in (TokenType.INCREMENT, TokenType.DECREMENT):
                    op_token = self.advance()

                    old_value = InstancePropertyAccessNode(
                        node.collection,
                        node.property_name,
                        start_token.line,
                        start_token.column,
                    )

                    value = BinOpNode(
                        old_value,
                        "+" if op_token.type == TokenType.INCREMENT else "-",
                        NumberNode(1, op_token.line, op_token.column),
                        op_token.line,
                        op_token.column,
                    )

                elif self.current_token.type == TokenType.EQUALS:
                    self.advance()
                    value = self.expression()

                elif self.current_token.type in COMPOUND_OPERATORS:
                    op_token = self.advance()

                    old_value = InstancePropertyAccessNode(
                        node.collection,
                        node.property_name,
                        start_token.line,
                        start_token.column,
                    )

                    value = BinOpNode(
                        old_value,
                        COMPOUND_OPERATORS[op_token.type],
                        self.expression(),
                        op_token.line,
                        op_token.column,
                    )

                if value is not None:
                    return InstancePropertyAssignNode(
                        "this",
                        node.property_name,
                        value,
                        start_token.line,
                        start_token.column,
                    )

            # Method calls: this.method() or parent.method()
            if isinstance(node, MethodCallNode):
                return node

        if self.current_token.type == TokenType.IDENTIFIER:
            identifier = self.current_token
            next_token = self.peek_next()

            if next_token.type in (
                TokenType.INCREMENT,
                TokenType.DECREMENT,
            ):
                self.advance()  # identifier
                operator_token = self.advance()

                old_value = VarAccessNode(
                    identifier.value,
                    identifier.line,
                    identifier.column,
                )

                expression = BinOpNode(
                    old_value,
                    "+" if operator_token.type == TokenType.INCREMENT else "-",
                    NumberNode(1, operator_token.line, operator_token.column),
                    operator_token.line,
                    operator_token.column,
                )

                return VarAssignNode(
                    identifier.value,
                    expression,
                    identifier.line,
                    identifier.column,
                )

            if next_token.type in COMPOUND_OPERATORS:
                self.advance()  # identifier
                op_token = self.advance()  # compound operator

                value_expr = BinOpNode(
                    VarAccessNode(
                        identifier.value,
                        identifier.line,
                        identifier.column,
                    ),
                    COMPOUND_OPERATORS[op_token.type],
                    self.expression(),
                    op_token.line,
                    op_token.column,
                )

                return VarAssignNode(
                    identifier.value,
                    value_expr,
                    identifier.line,
                    identifier.column,
                )

            if next_token.type == TokenType.EQUALS:
                self.advance()  # identifier
                self.advance()  # '='
                expr = self.expression()
                return VarAssignNode(
                    identifier.value, expr, identifier.line, identifier.column
                )

            node = self.primary()

            # Instance property assignment, compound assignment and increment/decrement
            if (
                isinstance(node, InstancePropertyAccessNode)
                and isinstance(node.collection, VarAccessNode)
            ):
                if self.current_token.type in (
                    TokenType.INCREMENT,
                    TokenType.DECREMENT,
                ):
                    op_token = self.advance()

                    old_value = InstancePropertyAccessNode(
                        node.collection,
                        node.property_name,
                        identifier.line,
                        identifier.column,
                    )

                    value = BinOpNode(
                        old_value,
                        "+" if op_token.type == TokenType.INCREMENT else "-",
                        NumberNode(1, op_token.line, op_token.column),
                        op_token.line,
                        op_token.column,
                    )

                elif self.current_token.type == TokenType.EQUALS:
                    self.advance()
                    value = self.expression()

                elif self.current_token.type in COMPOUND_OPERATORS:
                    op_token = self.advance()

                    old_value = InstancePropertyAccessNode(
                        node.collection,
                        node.property_name,
                        identifier.line,
                        identifier.column,
                    )

                    value = BinOpNode(
                        old_value,
                        COMPOUND_OPERATORS[op_token.type],
                        self.expression(),
                        op_token.line,
                        op_token.column,
                    )

                else:
                    value = None

                if value is not None:
                    return InstancePropertyAssignNode(
                        node.collection.name,
                        node.property_name,
                        value,
                        identifier.line,
                        identifier.column,
                    )

            # Indexed assignment
            if (
                isinstance(node, IndexNode)
                and self.current_token.type == TokenType.EQUALS
            ):
                self.advance()  # '='
                value = self.expression()

                return IndexAssignNode(
                    node.collection,
                    node.index,
                    value,
                    identifier.line,
                    identifier.column,
                )

            if isinstance(node, (FunctionCallNode, MethodCallNode)):
                return node

        raise OrcaSyntaxError(
            f"ORCA Syntax Error: Invalid statement starting with {self.current_token.value!r}",
            line=self.current_token.line,
            column=self.current_token.column,
        )

    def import_statement(self) -> ImportNode:
        import_token = self.consume(TokenType.IMPORT, "Expected 'import'")
        module_token = self.consume(
            TokenType.IDENTIFIER,
            "Expected module name after 'import'"
        )
        return ImportNode(
            module_token.value,
            import_token.line,
            import_token.column,
        )

    def class_definition(self) -> ClassNode:
        class_token = self.consume(TokenType.CLASS, "Expected 'class'")

        name = self.consume(
            TokenType.IDENTIFIER,
            "Expected class name"
        )

        parent_name = None

        if self.current_token.type == TokenType.EXTENDS:
            self.advance()

            parent = self.consume(
                TokenType.IDENTIFIER,
                "Expected parent class name after 'extends'"
            )

            parent_name = parent.value

        body = self.block()

        return ClassNode(
            name.value,
            body,
            class_token.line,
            class_token.column,
            parent_name
        )

    def function_definition(self) -> FunctionDefNode:
        fn_token = self.consume(TokenType.FN, "Expected 'fn'")
        name = self.consume(TokenType.IDENTIFIER, "Expected function name")
        self.consume(TokenType.LPAREN, "Expected '(' after function name")

        parameters = []
        default_values = {}
        has_default = False

        while self.current_token.type != TokenType.RPAREN:
            param_token = self.consume(
                TokenType.IDENTIFIER,
                "Expected parameter name"
            )

            if param_token.value in parameters:
                raise OrcaSyntaxError(
                    f"ORCA Syntax Error: Duplicate parameter '{param_token.value}'",
                    line=param_token.line,
                    column=param_token.column
                )

            parameters.append(param_token.value)

            if self.current_token.type == TokenType.EQUALS:
                self.advance()
                has_default = True
                default_values[param_token.value] = self.expression()
            elif has_default:
                raise OrcaSyntaxError(
                    "ORCA Syntax Error: Required parameter cannot follow a default parameter",
                    line=param_token.line,
                    column=param_token.column
                )

            if self.current_token.type != TokenType.COMMA:
                break

            self.advance()

        self.consume(TokenType.RPAREN, "Expected ')' after parameters")

        body = self.block()

        return FunctionDefNode(
            name.value,
            parameters,
            body,
            fn_token.line,
            fn_token.column,
            default_values
        )

    def return_statement(self) -> ReturnNode:
        return_token = self.consume(TokenType.RETURN, "Expected 'return'")

        if self.current_token.type == TokenType.RBRACE:
            return ReturnNode(
                NullNode(return_token.line, return_token.column),
                return_token.line,
                return_token.column
            )

        return ReturnNode(
            self.expression(),
            return_token.line,
            return_token.column
        )

    def try_statement(self) -> TryNode:
        try_token = self.consume(
            TokenType.TRY,
            "Expected 'try'"
        )

        try_body = self.block()

        catch_name = None
        catch_body = None
        finally_body = None

        # Optional catch block
        if self.current_token.type == TokenType.CATCH:
            self.advance()

            catch_name = self.consume(
                TokenType.IDENTIFIER,
                "Expected error variable after 'catch'"
            )

            catch_body = self.block()

        # Optional finally block
        if self.current_token.type == TokenType.FINALLY:
            self.advance()
            finally_body = self.block()

        # At least catch or finally is required
        if catch_body is None and finally_body is None:
            raise OrcaSyntaxError(
                "ORCA Syntax Error: Expected 'catch' or 'finally' after try block",
                line=self.current_token.line,
                column=self.current_token.column,
            )

        return TryNode(
            try_body=try_body,
            catch_name=catch_name.value if catch_name else None,
            catch_body=catch_body,
            finally_body=finally_body,
            line=try_token.line,
            column=try_token.column,
        )

    def throw_statement(self) -> ThrowNode:
        throw_token = self.consume(TokenType.THROW, "Expected 'throw'")

        value_expr = self.expression()

        return ThrowNode(
            value_expr,
            throw_token.line,
            throw_token.column,
        )

    def outer_statement(self) -> OuterNode:
        token = self.consume(TokenType.OUTER, "Expected 'outer'")

        names = []
        name = self.consume(
            TokenType.IDENTIFIER,
            "Expected variable name after 'outer'"
        )
        names.append(name.value)

        while self.current_token.type == TokenType.COMMA:
            self.advance()

            name = self.consume(
                TokenType.IDENTIFIER,
                "Expected variable name after ','"
            )

            if name.value in names:
                raise OrcaSyntaxError(
                    f"ORCA Syntax Error: Duplicate outer name '{name.value}'",
                    line=name.line,
                    column=name.column
                )

            names.append(name.value)

        return OuterNode(names, token.line, token.column)

    def if_statement(self) -> IfNode:
        if_token = self.consume(TokenType.IF, "Expected 'if'")
        branches = []
        else_body = []

        condition = self.expression()
        branches.append((condition, self.block()))

        while self.current_token.type == TokenType.ORIF:
            self.advance()
            branches.append((self.expression(), self.block()))

        if self.current_token.type == TokenType.ELSE:
            self.advance()
            else_body = self.block()

        return IfNode(branches, else_body, if_token.line, if_token.column)

    def repeat_statement(self) -> RepeatNode:
        repeat_token = self.consume(TokenType.REPEAT, "Expected 'repeat'")
        count_expr = self.expression()
        body = self.block()
        return RepeatNode(count_expr, body, repeat_token.line, repeat_token.column)

    def each_statement(self) -> EachNode:
        each_token = self.consume(TokenType.EACH, "Expected 'each'")
        variable = self.consume(TokenType.IDENTIFIER, "Expected variable name after 'each'")
        self.consume(TokenType.IN, "Expected 'in' after loop variable")
        source_expr = self.expression()

        if self.current_token.type == TokenType.DOT_DOT:
            self.advance()
            end_expr = self.expression()
            body = self.block()
            return EachNode(
                variable.value,
                source_expr,
                end_expr,
                body,
                each_token.line,
                each_token.column,
            )

        body = self.block()
        return EachNode(
            variable_name=variable.value,
            body=body,
            line=each_token.line,
            column=each_token.column,
            iterable_expr=source_expr,
        )

    def while_statement(self) -> WhileNode:
        while_token = self.consume(TokenType.WHILE, "Expected 'while'")
        condition = self.expression()
        body = self.block()
        return WhileNode(condition, body, while_token.line, while_token.column)

    def block(self) -> list:
        self.consume(TokenType.LBRACE, "Expected '{' to start block")
        statements = []
        while self.current_token.type not in (TokenType.RBRACE, TokenType.EOF):
            statements.append(self.statement())
        self.consume(TokenType.RBRACE, "Expected '}' to close block")
        return statements

    def expression(self) -> ASTNode:
        return self.logical_or()

    def logical_or(self) -> ASTNode:
        node = self.logical_and()
        while self.current_token.type == TokenType.OR:
            op = self.advance()
            node = BinOpNode(node, op.value, self.logical_and(), op.line, op.column)
        return node

    def logical_and(self) -> ASTNode:
        node = self.logical_not()
        while self.current_token.type == TokenType.AND:
            op = self.advance()
            node = BinOpNode(node, op.value, self.logical_not(), op.line, op.column)
        return node

    def logical_not(self) -> ASTNode:
        if self.current_token.type == TokenType.NOT:
            op = self.advance()
            return UnaryOpNode(op.value, self.logical_not(), op.line, op.column)
        return self.comparison()

    def comparison(self) -> ASTNode:
        node = self.term()
        operators = (
            TokenType.EQ_EQ,
            TokenType.NOT_EQ,
            TokenType.LT,
            TokenType.GT,
            TokenType.LT_EQ,
            TokenType.GT_EQ,
        )

        while True:
            op_line = self.current_token.line
            op_col = self.current_token.column

            if self.current_token.type in operators or self.current_token.type == TokenType.IN:
                op = self.advance().value
            elif (
                self.current_token.type == TokenType.NOT
                and self.peek_next().type == TokenType.IN
            ):
                self.advance()  # 'not'
                self.advance()  # 'in'
                op = "not in"
            else:
                break

            right = self.term()
            node = BinOpNode(node, op, right, op_line, op_col)

        return node

    def term(self) -> ASTNode:
        node = self.factor()
        while self.current_token.type in (TokenType.PLUS, TokenType.MINUS):
            op = self.advance()
            node = BinOpNode(node, op.value, self.factor(), op.line, op.column)
        return node

    def factor(self) -> ASTNode:
        node = self.unary()
        while self.current_token.type in (TokenType.MUL, TokenType.DIV, TokenType.MOD):
            op = self.advance()
            node = BinOpNode(node, op.value, self.unary(), op.line, op.column)
        return node

    def unary(self) -> ASTNode:
        if self.current_token.type in (TokenType.PLUS, TokenType.MINUS):
            op = self.advance()
            return UnaryOpNode(op.value, self.unary(), op.line, op.column)
        return self.primary()

    def primary(self) -> ASTNode:
        token = self.current_token

        if token.type == TokenType.NUMBER:
            self.advance()
            node = NumberNode(token.value, token.line, token.column)

        elif token.type == TokenType.STRING:
            self.advance()
            node = StringNode(token.value, token.line, token.column)

        elif token.type == TokenType.BOOLEAN:
            self.advance()
            node = BooleanNode(token.value, token.line, token.column)

        elif token.type == TokenType.NULL:
            self.advance()
            node = NullNode(token.line, token.column)

        elif token.type == TokenType.THIS:
            self.advance()
            node = ThisNode(token.line, token.column)

        elif token.type == TokenType.PARENT:
            self.advance()
            node = ParentNode(token.line, token.column)

        elif token.type == TokenType.IDENTIFIER:
            self.advance()
            name = token.value
            node = VarAccessNode(name, token.line, token.column)

            if self.current_token.type == TokenType.LPAREN:
                self.advance()

                arguments = []
                keyword_arguments = {}
                has_keyword_argument = False

                while self.current_token.type != TokenType.RPAREN:
                    if (
                        self.current_token.type == TokenType.IDENTIFIER
                        and self.peek_next().type == TokenType.EQUALS
                    ):
                        has_keyword_argument = True
                        name_token = self.advance()
                        self.advance()  # '='
                        param_name = name_token.value

                        if param_name in keyword_arguments:
                            raise OrcaSyntaxError(
                                f"ORCA Syntax Error: Duplicate keyword argument '{param_name}'",
                                line=name_token.line,
                                column=name_token.column,
                            )

                        keyword_arguments[param_name] = self.expression()
                    else:
                        if has_keyword_argument:
                            raise OrcaSyntaxError(
                                "ORCA Syntax Error: Positional argument cannot follow keyword argument",
                                line=self.current_token.line,
                                column=self.current_token.column,
                            )

                        arguments.append(self.expression())

                    if self.current_token.type != TokenType.COMMA:
                        break

                    self.advance()

                    if self.current_token.type == TokenType.RPAREN:
                        break

                self.consume(TokenType.RPAREN, "Expected ')' after function arguments")

                node = FunctionCallNode(
                    name,
                    arguments,
                    token.line,
                    token.column,
                    keyword_arguments,
                )

        elif token.type == TokenType.LBRACKET:
            self.advance()
            elements = []
            if self.current_token.type != TokenType.RBRACKET:
                elements.append(self.expression())
                while self.current_token.type == TokenType.COMMA:
                    self.advance()
                    elements.append(self.expression())
            self.consume(TokenType.RBRACKET, "Expected ']' after list elements")
            node = ListNode(elements, token.line, token.column)

        elif token.type == TokenType.LBRACE:
            self.advance()
            entries = []

            if self.current_token.type != TokenType.RBRACE:
                while True:
                    key = self.expression()
                    self.consume(
                        TokenType.COLON,
                        "Expected ':' between dictionary key and value"
                    )
                    value = self.expression()
                    entries.append((key, value))

                    if self.current_token.type != TokenType.COMMA:
                        break

                    self.advance()

                    if self.current_token.type == TokenType.RBRACE:
                        break

            self.consume(TokenType.RBRACE, "Expected '}' after dictionary entries")
            node = DictionaryNode(entries, token.line, token.column)

        elif token.type == TokenType.LPAREN:
            self.advance()
            node = self.expression()
            self.consume(TokenType.RPAREN, "Expected ')' after expression")

        else:
            raise OrcaSyntaxError(
                f"ORCA Syntax Error: Expected a value, variable, or '(', got {token.value!r}",
                line=token.line,
                column=token.column,
            )

        while True:
            if self.current_token.type == TokenType.LBRACKET:
                idx_token = self.advance()
                start = None
                end = None

                if self.current_token.type != TokenType.COLON:
                    start = self.expression()

                if self.current_token.type == TokenType.COLON:
                    self.advance()
                    if self.current_token.type != TokenType.RBRACKET:
                        end = self.expression()
                    self.consume(TokenType.RBRACKET, "Expected ']' after slice")
                    node = SliceNode(node, start, end, idx_token.line, idx_token.column)
                else:
                    if start is None:
                        raise OrcaSyntaxError(
                            "ORCA Syntax Error: Expected an index or slice",
                            line=idx_token.line,
                            column=idx_token.column,
                        )
                    self.consume(TokenType.RBRACKET, "Expected ']' after list index")
                    node = IndexNode(node, start, idx_token.line, idx_token.column)

            elif self.current_token.type == TokenType.DOT:
                dot_token = self.advance()

                property_token = self.consume(
                    TokenType.IDENTIFIER,
                    "Expected property or method name after '.'"
                )

                if self.current_token.type == TokenType.LPAREN:
                    self.advance()

                    args = []
                    if self.current_token.type != TokenType.RPAREN:
                        args.append(self.expression())

                        while self.current_token.type == TokenType.COMMA:
                            self.advance()
                            args.append(self.expression())

                    self.consume(
                        TokenType.RPAREN,
                        "Expected ')' after method arguments"
                    )

                    node = MethodCallNode(
                        node,
                        property_token.value,
                        args,
                        dot_token.line,
                        dot_token.column
                    )

                else:
                    node = InstancePropertyAccessNode(
                        node,
                        property_token.value,
                        dot_token.line,
                        dot_token.column
                    )

            else:
                break

        return node


def run_parser_tests():
    def parse_expr(code: str) -> ASTNode:
        return Parser(Lexer(code).tokenize()).parse_expression_only()

    def parse_stmts(code: str) -> list:
        return Parser(Lexer(code).tokenize()).parse()

    # Precedence & chained postfix
    assert repr(parse_expr("10 + 20 * 2")) == (
        "BinOp(Number(10), '+', BinOp(Number(20), '*', Number(2)))"
    )
    assert repr(parse_expr("item in list and item not in other")) == (
        "BinOp(BinOp(Var(item), 'in', Var(list)), 'and', BinOp(Var(item), 'not in', Var(other)))"
    )
    assert isinstance(parse_expr("matrix[0].push(99)[1]"), IndexNode)

    stmts = parse_stmts("numbers[1] = 99\nnumbers.append(10)\ngreet()")
    assert isinstance(stmts[0], IndexAssignNode)
    assert isinstance(stmts[1], MethodCallNode)
    assert isinstance(stmts[2], FunctionCallNode)

    # Slicing & dictionaries
    assert isinstance(parse_expr('"ORCA"[0:2]'), SliceNode)
    assert isinstance(parse_expr('"ORCA"[:]'), SliceNode)
    assert isinstance(parse_expr('{"name": "Nikhil", "age": 24,}'), DictionaryNode)

    # Default, duplicate & keyword arguments
    fn = parse_stmts('fn student(name, age = 18) { display(name) }')[0]
    assert isinstance(fn, FunctionDefNode)
    assert fn.parameters == ["name", "age"]
    assert fn.default_values["age"].value == 18

    call = parse_expr('student("Nikhil", age = 24)')
    assert len(call.arguments) == 1 and call.keyword_arguments.keys() == {"age"}

    # Outer declarations
    assert parse_stmts("outer count, total")[0].names == ["count", "total"]

    # Import statements
    import_stmt = parse_stmts("import math_utils")[0]
    assert isinstance(import_stmt, ImportNode)
    assert import_stmt.module_name == "math_utils"

    # Class declarations
    class_stmt = parse_stmts("class Person {}")[0]
    assert isinstance(class_stmt, ClassNode)
    assert class_stmt.name == "Person"
    assert class_stmt.parent_name is None
    assert class_stmt.body == []

    # Class with instance method, this property assignment, compound assignment, increment/decrement, this method call & inheritance
    class_stmt = parse_stmts("""class Dog extends Animal {
        fn init(name) {
            this.name = name
            this.age += 1
            this.age++
            this.age--
            parent.init(name)
            this.speak()
        }
        fn speak() {
            display(this.name)
        }
    }""")[0]

    assert isinstance(class_stmt, ClassNode)
    assert class_stmt.name == "Dog"
    assert class_stmt.parent_name == "Animal"
    assert len(class_stmt.body) == 2

    init_fn = class_stmt.body[0]
    assert isinstance(init_fn, FunctionDefNode)
    assert isinstance(init_fn.body[0], InstancePropertyAssignNode)
    assert isinstance(init_fn.body[1], InstancePropertyAssignNode)
    assert isinstance(init_fn.body[1].value, BinOpNode)
    assert isinstance(init_fn.body[2], InstancePropertyAssignNode)
    assert init_fn.body[2].value.op == "+"
    assert isinstance(init_fn.body[3], InstancePropertyAssignNode)
    assert init_fn.body[3].value.op == "-"
    assert isinstance(init_fn.body[4], MethodCallNode)
    assert isinstance(init_fn.body[4].collection, ParentNode)
    assert isinstance(init_fn.body[5], MethodCallNode)
    assert isinstance(init_fn.body[5].collection, ThisNode)

    # Instance property increment/decrement on object identifier
    prop_stmts = parse_stmts("player.score++\nplayer.score--")
    assert isinstance(prop_stmts[0], InstancePropertyAssignNode)
    assert prop_stmts[0].object_name == "player"
    assert prop_stmts[0].property_name == "score"
    assert prop_stmts[0].value.op == "+"
    assert isinstance(prop_stmts[1], InstancePropertyAssignNode)
    assert prop_stmts[1].object_name == "player"
    assert prop_stmts[1].property_name == "score"
    assert prop_stmts[1].value.op == "-"

    # Syntax error validations
    invalid_cases = (
        "(10 + 20",
        "if true display(1)",
        "fn test(a = 10, b) { display(a) }",
        "fn greet(name, name) { display(name) }",
        "fn greet(name, age = 18, age = 20) { display(name) }",
        'student(name = "A", name = "B")',
        'student(name = "A", 24)',
        "outer",
        "outer count, count",
        "import",
        "class",
        "class 123 {}",
        "class Person",
    )
    for bad in invalid_cases:
        try:
            parse_stmts(bad) if bad.startswith(("fn ", "if ", "outer", "import", "class", "(")) else parse_expr(bad)
        except OrcaSyntaxError as err:
            assert err.line is not None and err.column is not None
        else:
            raise AssertionError(f"Expected OrcaSyntaxError for: {bad}")

    # Exception handling
    try_code = """
    try {
        display(10)
    }
    catch error {
        display(error)
    }
    """

    try_node = parse_stmts(try_code)[0]

    assert isinstance(try_node, TryNode)
    assert try_node.catch_name == "error"
    assert len(try_node.try_body) == 1
    assert len(try_node.catch_body) == 1

    throw_node = parse_stmts('throw "Something went wrong"')[0]

    assert isinstance(throw_node, ThrowNode)
    assert throw_node.value_expr.value == "Something went wrong"

    print("All parser tests passed!")


if __name__ == "__main__":
    run_parser_tests()