# ORCA - Parser
# Converts tokens into an Abstract Syntax Tree (AST).

from lexer import TokenType, Token, Lexer
from errors import OrcaSyntaxError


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


class NonlocalNode(ASTNode):
    def __init__(self, names: list, line: int, column: int = 1):
        self.names = names
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Nonlocal({self.names})"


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

        if self.current_token.type == TokenType.FN:
            return self.function_definition()

        if self.current_token.type == TokenType.RETURN:
            return self.return_statement()

        if self.current_token.type == TokenType.NONLOCAL:
            return self.nonlocal_statement()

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

        if self.current_token.type == TokenType.IDENTIFIER:
            identifier = self.current_token
            next_token = self.peek_next()

            if next_token.type == TokenType.EQUALS:
                self.advance()  # identifier
                self.advance()  # '='
                expr = self.expression()
                return VarAssignNode(
                    identifier.value, expr, identifier.line, identifier.column
                )

            node = self.primary()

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

    def nonlocal_statement(self) -> NonlocalNode:
        token = self.consume(TokenType.NONLOCAL, "Expected 'nonlocal'")

        names = []
        name = self.consume(
            TokenType.IDENTIFIER,
            "Expected variable name after 'nonlocal'"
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
                    f"ORCA Syntax Error: Duplicate nonlocal name '{name.value}'",
                    line=name.line,
                    column=name.column
                )

            names.append(name.value)

        return NonlocalNode(names, token.line, token.column)

    def if_statement(self) -> IfNode:
        if_token = self.consume(TokenType.IF, "Expected 'if'")
        branches = []
        else_body = []

        condition = self.expression()
        branches.append((condition, self.block()))

        while self.current_token.type == TokenType.ELIF:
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
                method_token = self.consume(
                    TokenType.IDENTIFIER, "Expected method name after '.'"
                )
                self.consume(TokenType.LPAREN, "Expected '(' after method name")

                args = []
                if self.current_token.type != TokenType.RPAREN:
                    args.append(self.expression())
                    while self.current_token.type == TokenType.COMMA:
                        self.advance()
                        args.append(self.expression())

                self.consume(TokenType.RPAREN, "Expected ')' after method arguments")
                node = MethodCallNode(
                    node, method_token.value, args, dot_token.line, dot_token.column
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

    # Nonlocal declarations
    assert parse_stmts("nonlocal count, total")[0].names == ["count", "total"]

    # Syntax error validations
    invalid_cases = (
        "(10 + 20",
        "if true display(1)",
        "fn test(a = 10, b) { display(a) }",
        "fn greet(name, name) { display(name) }",
        "fn greet(name, age = 18, age = 20) { display(name) }",
        'student(name = "A", name = "B")',
        'student(name = "A", 24)',
        "nonlocal",
        "nonlocal count, count",
    )
    for bad in invalid_cases:
        try:
            parse_stmts(bad) if bad.startswith(("fn ", "if ", "nonlocal", "(")) else parse_expr(bad)
        except OrcaSyntaxError as err:
            assert err.line is not None and err.column is not None
        else:
            raise AssertionError(f"Expected OrcaSyntaxError for: {bad}")

    print("All parser tests passed!")


if __name__ == "__main__":
    run_parser_tests()