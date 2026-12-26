# ORCA - Lexer
# Scans source code and produces tokens.

from errors import OrcaSyntaxError


class TokenType:
    # Literals and identifiers
    NUMBER = "NUMBER"
    STRING = "STRING"
    BOOLEAN = "BOOLEAN"
    NULL = "NULL"
    IDENTIFIER = "IDENTIFIER"

    # Keywords
    DISPLAY = "DISPLAY"
    IF = "IF"
    ORIF = "ORIF"
    ELSE = "ELSE"
    FN = "FN"
    RETURN = "RETURN"
    OUTER = "OUTER"
    TRY = "TRY"
    CATCH = "CATCH"
    THROW = "THROW"
    FINALLY = "FINALLY"
    REPEAT = "REPEAT"
    WHILE = "WHILE"
    EACH = "EACH"
    IN = "IN"
    BREAK = "BREAK"
    CONTINUE = "CONTINUE"
    AND = "AND"
    OR = "OR"
    NOT = "NOT"
    IMPORT = "IMPORT"
    CLASS = "CLASS"
    THIS = "THIS"
    EXTENDS = "EXTENDS"
    PARENT = "PARENT"

    # Arithmetic and comparison operators
    EQUALS = "EQUALS"
    PLUS = "PLUS"
    MINUS = "MINUS"
    MUL = "MUL"
    DIV = "DIV"
    EQ_EQ = "EQ_EQ"
    NOT_EQ = "NOT_EQ"
    LT = "LT"
    GT = "GT"
    LT_EQ = "LT_EQ"
    GT_EQ = "GT_EQ"
    MOD = "MOD"
    PLUS_EQ = "PLUS_EQ"
    MINUS_EQ = "MINUS_EQ"
    MUL_EQ = "MUL_EQ"
    DIV_EQ = "DIV_EQ"
    MOD_EQ = "MOD_EQ"
    INCREMENT = "INCREMENT"
    DECREMENT = "DECREMENT"

    # Delimiters and range operator
    DOT_DOT = "DOT_DOT"
    COMMA = "COMMA"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    LBRACE = "LBRACE"
    RBRACE = "RBRACE"
    EOF = "EOF"
    LBRACKET = "LBRACKET"
    RBRACKET = "RBRACKET"
    DOT = "DOT"
    COLON = "COLON"


KEYWORDS = {
    "display": TokenType.DISPLAY,
    "if": TokenType.IF,
    "orif": TokenType.ORIF,
    "else": TokenType.ELSE,
    "fn": TokenType.FN,
    "return": TokenType.RETURN,
    "outer": TokenType.OUTER,
    "try": TokenType.TRY,
    "catch": TokenType.CATCH,
    "throw": TokenType.THROW,
    "finally": TokenType.FINALLY,
    "repeat": TokenType.REPEAT,
    "while": TokenType.WHILE,
    "each": TokenType.EACH,
    "in": TokenType.IN,
    "true": TokenType.BOOLEAN,
    "false": TokenType.BOOLEAN,
    "break": TokenType.BREAK,
    "continue": TokenType.CONTINUE,
    "and": TokenType.AND,
    "or": TokenType.OR,
    "not": TokenType.NOT,
    "null": TokenType.NULL,
    "import": TokenType.IMPORT,
    "class": TokenType.CLASS,
    "this": TokenType.THIS,
    "extends": TokenType.EXTENDS,
    "parent": TokenType.PARENT,
}

two_char_tokens = {
    "==": TokenType.EQ_EQ,
    "!=": TokenType.NOT_EQ,
    "<=": TokenType.LT_EQ,
    ">=": TokenType.GT_EQ,
    "..": TokenType.DOT_DOT,
    "+=": TokenType.PLUS_EQ,
    "-=": TokenType.MINUS_EQ,
    "*=": TokenType.MUL_EQ,
    "/=": TokenType.DIV_EQ,
    "%=": TokenType.MOD_EQ,
    "++": TokenType.INCREMENT,
    "--": TokenType.DECREMENT,
}


class Token:
    def __init__(self, type_: str, value, line: int, column: int = 1):
        self.type = type_
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return (
            f"Token({self.type}, {self.value!r}, "
            f"line={self.line}, column={self.column})"
        )

    def __eq__(self, other):
        return (
            isinstance(other, Token)
            and self.type == other.type
            and self.value == other.value
            and self.line == other.line
            and self.column == other.column
        )


class Lexer:
    def __init__(self, source_code: str):
        self.source = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.current_char = source_code[0] if source_code else None

    def advance(self):
        if self.current_char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        self.pos += 1
        self.current_char = (
            self.source[self.pos]
            if self.pos < len(self.source)
            else None
        )

    def peek(self):
        next_pos = self.pos + 1
        if next_pos < len(self.source):
            return self.source[next_pos]
        return None

    def skip_whitespace(self):
        while self.current_char in (" ", "\t", "\r", "\n"):
            self.advance()

    def skip_comment(self):
        while self.current_char is not None and self.current_char != "\n":
            self.advance()

    def read_number(self):
        start_line = self.line
        start_column = self.column
        digits = []
        is_decimal = False

        while (
            self.current_char is not None
            and "0" <= self.current_char <= "9"
        ):
            digits.append(self.current_char)
            self.advance()

        if self.current_char == "." and self.peek() != ".":
            is_decimal = True
            digits.append(self.current_char)
            self.advance()

            if (
                self.current_char is None
                or not ("0" <= self.current_char <= "9")
            ):
                raise OrcaSyntaxError(
                    "Invalid decimal number",
                    line=start_line,
                    column=start_column,
                )

            while (
                self.current_char is not None
                and "0" <= self.current_char <= "9"
            ):
                digits.append(self.current_char)
                self.advance()

        number_text = "".join(digits)
        value = float(number_text) if is_decimal else int(number_text)

        return Token(
            TokenType.NUMBER,
            value,
            start_line,
            start_column,
        )

    def read_identifier_or_keyword(self):
        start_line = self.line
        start_column = self.column
        chars = []

        while self.current_char is not None:
            char = self.current_char
            is_letter = "a" <= char <= "z" or "A" <= char <= "Z"
            is_digit = "0" <= char <= "9"

            if not (is_letter or is_digit or char == "_"):
                break

            chars.append(char)
            self.advance()

        name = "".join(chars)
        token_type = KEYWORDS.get(name, TokenType.IDENTIFIER)

        if token_type == TokenType.BOOLEAN:
            return Token(
                TokenType.BOOLEAN,
                name == "true",
                start_line,
                start_column,
            )

        if token_type == TokenType.NULL:
            return Token(
                TokenType.NULL,
                None,
                start_line,
                start_column,
            )

        return Token(token_type, name, start_line, start_column)

    def read_string(self):
        start_line = self.line
        start_column = self.column

        self.advance()  # Opening quote
        chars = []

        escape_sequences = {
            "n": "\n",
            "t": "\t",
            '"': '"',
            "\\": "\\",
        }

        while self.current_char is not None and self.current_char != '"':
            if self.current_char == "\n":
                raise OrcaSyntaxError(
                    "Unterminated string literal",
                    line=start_line,
                    column=start_column,
                )

            if self.current_char == "\\":
                self.advance()

                if self.current_char is None:
                    raise OrcaSyntaxError(
                        "Unterminated escape sequence",
                        line=self.line,
                        column=self.column,
                    )

                escaped_char = self.current_char

                if escaped_char not in escape_sequences:
                    raise OrcaSyntaxError(
                        f"Invalid escape sequence '\\{escaped_char}'",
                        line=self.line,
                        column=self.column,
                    )

                chars.append(escape_sequences[escaped_char])
                self.advance()
            else:
                chars.append(self.current_char)
                self.advance()

        if self.current_char is None:
            raise OrcaSyntaxError(
                "Unterminated string literal",
                line=start_line,
                column=start_column,
            )

        self.advance()  # Closing quote

        return Token(
            TokenType.STRING,
            "".join(chars),
            start_line,
            start_column,
        )

    def tokenize(self):
        tokens = []

        single_char_tokens = {
            "=": TokenType.EQUALS,
            "+": TokenType.PLUS,
            "-": TokenType.MINUS,
            "*": TokenType.MUL,
            "/": TokenType.DIV,
            "<": TokenType.LT,
            ">": TokenType.GT,
            ",": TokenType.COMMA,
            "(": TokenType.LPAREN,
            ")": TokenType.RPAREN,
            "{": TokenType.LBRACE,
            "}": TokenType.RBRACE,
            "%": TokenType.MOD,
            "[": TokenType.LBRACKET,
            "]": TokenType.RBRACKET,
            ".": TokenType.DOT,
            ":": TokenType.COLON,
        }

        while self.current_char is not None:
            char = self.current_char

            if char in (" ", "\t", "\r", "\n"):
                self.skip_whitespace()
                continue

            if char == "/" and self.peek() == "/":
                self.skip_comment()
                continue

            if "0" <= char <= "9":
                tokens.append(self.read_number())
                continue

            is_letter = "a" <= char <= "z" or "A" <= char <= "Z"
            if is_letter or char == "_":
                tokens.append(self.read_identifier_or_keyword())
                continue

            if char == '"':
                tokens.append(self.read_string())
                continue

            pair = char + (self.peek() or "")

            if pair in two_char_tokens:
                tokens.append(
                    Token(
                        two_char_tokens[pair],
                        pair,
                        self.line,
                        self.column,
                    )
                )
                self.advance()
                self.advance()
                continue

            if char in single_char_tokens:
                tokens.append(
                    Token(
                        single_char_tokens[char],
                        char,
                        self.line,
                        self.column,
                    )
                )
                self.advance()
                continue

            raise OrcaSyntaxError(
                f"Unexpected character: {char!r}",
                line=self.line,
                column=self.column,
            )

        tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return tokens


def run_lexer_tests():
    # Core operators, comments, range, line/column tracking
    tokens = Lexer("x >= 5 == true != false // comment\n1..5").tokenize()
    assert [t.type for t in tokens] == [
        TokenType.IDENTIFIER, TokenType.GT_EQ, TokenType.NUMBER,
        TokenType.EQ_EQ, TokenType.BOOLEAN, TokenType.NOT_EQ, TokenType.BOOLEAN,
        TokenType.NUMBER, TokenType.DOT_DOT, TokenType.NUMBER, TokenType.EOF,
    ]
    assert tokens[-2].line == 2

    loc_tokens = Lexer("display(x)").tokenize()
    assert [t.column for t in loc_tokens[:-1]] == [1, 8, 9, 10]

    # Compound assignment operators
    compound_tokens = Lexer("x += 1 -= 2 *= 3 /= 4 %= 5").tokenize()
    assert [t.type for t in compound_tokens] == [
        TokenType.IDENTIFIER,
        TokenType.PLUS_EQ, TokenType.NUMBER,
        TokenType.MINUS_EQ, TokenType.NUMBER,
        TokenType.MUL_EQ, TokenType.NUMBER,
        TokenType.DIV_EQ, TokenType.NUMBER,
        TokenType.MOD_EQ, TokenType.NUMBER,
        TokenType.EOF,
    ]

    # Keywords & literals
    assert [t.type for t in Lexer("outer count, total").tokenize()] == [
        TokenType.OUTER, TokenType.IDENTIFIER, TokenType.COMMA,
        TokenType.IDENTIFIER, TokenType.EOF,
    ]
    assert Lexer("null").tokenize()[0].value is None
    assert [t.value for t in Lexer("10.5 1..5").tokenize()[:-1]] == [10.5, 1, "..", 5]

    # OOP keywords
    oop_tokens = Lexer("class Dog extends Animal { this parent }").tokenize()
    assert [t.type for t in oop_tokens] == [
        TokenType.CLASS, TokenType.IDENTIFIER, TokenType.EXTENDS,
        TokenType.IDENTIFIER, TokenType.LBRACE, TokenType.THIS,
        TokenType.PARENT, TokenType.RBRACE, TokenType.EOF,
    ]

    # String escapes
    escapes = Lexer('"a\\nb" "x\\ty" "hi \\"z\\"" "c:\\\\d"').tokenize()
    assert [t.value for t in escapes[:-1]] == ["a\nb", "x\ty", 'hi "z"', "c:\\d"]

    # Invalid input error handling
    for bad in ('"Unclosed\n', "number = 10.", '"Bad\\q"', "display(10 @ 5)"):
        try:
            Lexer(bad).tokenize()
        except OrcaSyntaxError as err:
            assert err.line is not None and err.column is not None
        else:
            raise AssertionError(f"Expected OrcaSyntaxError for {bad!r}")

    # Exception handling keywords
    exception_tokens = Lexer("try catch throw").tokenize()
    assert [t.type for t in exception_tokens] == [
        TokenType.TRY,
        TokenType.CATCH,
        TokenType.THROW,
        TokenType.EOF,
    ]

    tokens = Lexer("import maths").tokenize()
    assert tokens[0].type == TokenType.IMPORT
    assert tokens[1].type == TokenType.IDENTIFIER
    assert tokens[1].value == "maths"

    print("All lexer tests passed!")


if __name__ == "__main__":
    run_lexer_tests()