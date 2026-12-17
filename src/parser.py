from typing import NoReturn

try:
    from .ast_nodes import (
        Assign, Binary, BlockStmt, ExprStmt, Grouping, IfStmt, Literal,
        PrintStmt, Unary, VarStmt, Variable, WhileStmt, Call, FunctionStmt, ReturnStmt
    )
except ImportError:
    from ast_nodes import (
        Assign, Binary, BlockStmt, ExprStmt, Grouping, IfStmt, Literal,
        PrintStmt, Unary, VarStmt, Variable, WhileStmt, Call, FunctionStmt, ReturnStmt
    )


class ParseError(Exception):
    """Signals a syntax error that the parser can recover from."""


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.errors = []
        self.function_depth = 0  # Track the depth of nested function definitions

    # program -> declaration* EOF
    def parse(self):
        statements = []
        while not self.is_at_end():
            # A right brace at top level has no matching left brace.
            if self.check("RIGHT_BRACE"):
                token = self.advance()
                self._report(token, "Unmatched '}' without opening '{'.")
                continue

            statement = self.declaration()
            if statement is not None:
                statements.append(statement)

        return statements

    # declaration -> varDecl | statement
    def declaration(self):
        try:
            if self.match("VAR"):
                return self.var_declaration()

            if self.match("FUN"):
                return self.function_declaration()
            return self.statement()
        except ParseError:
            self.synchronize()
            return None

    def function_declaration(self):
        name = self.consume("IDENTIFIER", "Expected function name.")
        self.consume("LEFT_PAREN", "Expected '(' after function name.")

        params = []
        names = set()  # Track parameter names to detect duplicates

        if not self.check("RIGHT_PAREN"):
            while True:
                param = self.consume("IDENTIFIER", "Expected parameter name.")

                if param.lexeme in names:
                    self._report(param, "Duplicate parameter name.")

                names.add(param.lexeme)
                params.append(param)

                if not self.match("COMMA"):
                    break
        self.consume("RIGHT_PAREN", "Expected ')' after parameters.")

        self.consume("LEFT_BRACE", "Expected '{' before function body.")

        self.function_depth += 1  # Entering a function definition

        try:
            body = self.block()
        finally:
            self.function_depth -= 1  # Exiting the function definition
        return FunctionStmt(name, params, body)

    # varDecl -> "var" IDENTIFIER ( "=" expression )? ";"
    def var_declaration(self):
        name = self.consume("IDENTIFIER", "Expected variable name.")
        initializer = None

        if self.match("EQUAL"):
            initializer = self.expression()

        self.consume("SEMICOLON", "Expected ';' after variable declaration.")
        return VarStmt(name, initializer)

    # statement -> ifStmt | whileStmt | forStmt | printStmt | block | expressionStmt
    def statement(self):
        if self.match("IF"):
            return self.if_statement()

        if self.match("WHILE"):
            return self.while_statement()

        if self.match("FOR"):
            return self.for_statement()

        if self.match("PRINT"):
            return self.print_statement()

        if self.match("LEFT_BRACE"):
            return BlockStmt(self.block())

        if self.match("RETURN"):
            return self.return_statement()

        return self.expression_statement()

    # block -> "{" declaration* "}"
    def block(self):
        statements = []

        while not self.check("RIGHT_BRACE") and not self.is_at_end():
            statement = self.declaration()
            if statement is not None:
                statements.append(statement)

        self.consume("RIGHT_BRACE", "Expected '}' after block.")
        return statements

    # ifStmt -> "if" "(" expression ")" statement ( "else" statement )?
    def if_statement(self):
        self.consume("LEFT_PAREN", "Expected '(' after 'if'.")
        condition = self.expression()
        self.consume("RIGHT_PAREN", "Expected ')' after if condition.")

        then_branch = self.statement()
        else_branch = None

        # The else attaches to the nearest unmatched if.
        if self.match("ELSE"):
            else_branch = self.statement()

        return IfStmt(condition, then_branch, else_branch)

    # whileStmt -> "while" "(" expression ")" statement
    def while_statement(self):
        self.consume("LEFT_PAREN", "Expected '(' after 'while'.")
        condition = self.expression()
        self.consume("RIGHT_PAREN", "Expected ')' after while condition.")

        body = self.statement()

        return WhileStmt(condition, body)

    # forStmt -> "for" "(" ( varDecl | expressionStmt | ";" )
    #            expression? ";"
    #            expression? ")" statement
    def for_statement(self):
        self.consume("LEFT_PAREN", "Expected '(' after 'for'.")

        # Parse the initializer.
        if self.match("SEMICOLON"):
            initializer = None
        elif self.match("VAR"):
            initializer = self.var_declaration()
        else:
            initializer = self.expression_statement()

        # Parse the condition.
        condition = None

        if not self.check("SEMICOLON"):
            condition = self.expression()

        self.consume("SEMICOLON", "Expected ';' after loop condition.")

        # Parse the increment.
        increment = None

        if not self.check("RIGHT_PAREN"):
            increment = self.expression()

        self.consume("RIGHT_PAREN", "Expected ')' after for clauses.")

        body = self.statement()

        # Place the increment at the end of the loop body.
        if increment is not None:
            body = BlockStmt([
                body,
                ExprStmt(increment)
            ])

        # A missing condition means the loop condition is always true.
        if condition is None:
            condition = Literal(True)

        # Desugar the for loop into a while loop.
        body = WhileStmt(condition, body)

        # Keep the initializer in its own scope.
        if initializer is not None:
            body = BlockStmt([
                initializer,
                body
            ])

        return body

    def print_statement(self):
        expression = self.expression()
        self.consume("SEMICOLON", "Expected ';' after value.")
        return PrintStmt(expression)

    def return_statement(self):
        keyword = self.previous()

        if self.function_depth == 0:
            self._report(keyword, "Cannot return from top-level code.")

        value = None

        if not self.check("SEMICOLON"):
            value = self.expression()

        self.consume("SEMICOLON", "Expected ';' after return value.")
        return ReturnStmt(keyword, value)

    def expression_statement(self):
        expression = self.expression()
        self.consume("SEMICOLON", "Expected ';' after expression.")
        return ExprStmt(expression)

    # expression -> assignment
    def expression(self):
        return self.assignment()

    # assignment -> IDENTIFIER "=" assignment | logic_or
    def assignment(self):
        expression = self.or_expression()

        if self.match("EQUAL"):
            equals = self.previous()
            value = self.assignment()

            if isinstance(expression, Variable):
                return Assign(expression.name, value)

            self.error(equals, "Invalid assignment target.")

        return expression

    def or_expression(self):
        expression = self.and_expression()

        while self.match("OR"):
            operator = self.previous()
            right = self.and_expression()
            expression = Binary(expression, operator, right)

        return expression

    def and_expression(self):
        expression = self.equality()

        while self.match("AND"):
            operator = self.previous()
            right = self.equality()
            expression = Binary(expression, operator, right)

        return expression

    def equality(self):
        expression = self.comparison()

        while self.match("BANG_EQUAL", "EQUAL_EQUAL"):
            operator = self.previous()
            right = self.comparison()
            expression = Binary(expression, operator, right)

        return expression

    def comparison(self):
        expression = self.term()

        while self.match("GREATER", "GREATER_EQUAL", "LESS", "LESS_EQUAL"):
            operator = self.previous()
            right = self.term()
            expression = Binary(expression, operator, right)

        return expression

    def term(self):
        expression = self.factor()

        while self.match("MINUS", "PLUS"):
            operator = self.previous()
            right = self.factor()
            expression = Binary(expression, operator, right)

        return expression

    def factor(self):
        expression = self.unary()

        while self.match("SLASH", "STAR"):
            operator = self.previous()
            right = self.unary()
            expression = Binary(expression, operator, right)

        return expression

    def unary(self):
        if self.match("BANG", "MINUS"):
            operator = self.previous()
            return Unary(operator, self.unary())

        return self.call()

    def call(self):
        expression = self.primary()

        while self.match("LEFT_PAREN"):
            arguments = []

            if not self.check("RIGHT_PAREN"):
                while True:
                    arguments.append(self.expression())

                    if not self.match("COMMA"):
                        break

            paren = self.consume(
                "RIGHT_PAREN",
                "Expected ')' after arguments."
            )

            expression = Call(expression, paren, arguments)

        return expression

    def primary(self):
        if self.match("FALSE"):
            return Literal(False)

        if self.match("TRUE"):
            return Literal(True)

        if self.match("NIL"):
            return Literal(None)

        if self.match("NUMBER", "STRING"):
            return Literal(self.previous().literal)

        if self.match("IDENTIFIER"):
            return Variable(self.previous())

        if self.match("LEFT_PAREN"):
            expression = self.expression()
            self.consume("RIGHT_PAREN", "Expected ')' after expression.")
            return Grouping(expression)

        self.error(self.peek(), "Expected an expression.")

    def consume(self, token_type, message):
        if self.check(token_type):
            return self.advance()

        self.error(self.peek(), message)

    def match(self, *token_types):
        for token_type in token_types:
            if self.check(token_type):
                self.advance()
                return True

        return False

    def check(self, token_type):
        if self.is_at_end():
            return token_type == "EOF"

        return self.peek().token_type == token_type

    def advance(self):
        if not self.is_at_end():
            self.current += 1

        return self.previous()

    def is_at_end(self):
        return self.peek().token_type == "EOF"

    def peek(self):
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def _report(self, token, message):
        location = (
            " at end"
            if token.token_type == "EOF"
            else f" at '{token.lexeme}'"
        )

        self.errors.append(
            f"[line {token.line}] Syntax error{location}: {message}"
        )

    def error(self, token, message) -> NoReturn:
        self._report(token, message)
        raise ParseError()

    # Panic-mode recovery: skip to a statement boundary or a
    # beginning of a statement supported by this parser.
    # Leave '}' for block().
    def synchronize(self):
        if self.previous().token_type == "SEMICOLON":
            return

        while not self.is_at_end():
            if self.check("RIGHT_BRACE"):
                return

            if self.peek().token_type in ("VAR", "PRINT", "IF", "WHILE", "FOR", "FUN", "RETURN"):
                return

            if self.advance().token_type == "SEMICOLON":
                return

