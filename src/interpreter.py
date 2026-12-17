
try:
    from .ast_nodes import (
        Assign, Binary, BlockStmt, ExprStmt, Grouping, Literal,
        PrintStmt, Unary, Variable, VarStmt,
        IfStmt, WhileStmt, Call, FunctionStmt, ReturnStmt
    )
    from .environment import Environment, RuntimeErrorLox

    from.nova_callable import (
        NovaCallable, NovaFunction, ReturnSignal, builtins
    )

    from .nova_token import Token

except ImportError:
    from ast_nodes import (
        Assign, Binary, BlockStmt, ExprStmt, Grouping, Literal,
        PrintStmt, Unary, Variable, VarStmt,
        IfStmt, WhileStmt, Call, FunctionStmt, ReturnStmt
    )
    from environment import Environment, RuntimeErrorLox

    from nova_callable import (
        NovaCallable, NovaFunction, ReturnSignal, builtins
    )

    from nova_token import Token


class Interpreter:
    def __init__(self):
        self.globals = Environment()
        self.environment = self.globals

        for function in builtins():
            name = Token("IDENTIFIER", function.name, None, 0)
            self.globals.define(name, function)

    def interpret(self, statements):
        try:
            for statement in statements:
                self._execute(statement)
            return None
        except RuntimeErrorLox as error:
            line = getattr(error.token, "line", "?")
            return f"[line {line}] Runtime error: {error.message}"

    def _execute(self, statement):
        if isinstance(statement, VarStmt):
            value = None if statement.initializer is None else self._evaluate(statement.initializer)
            self.environment.define(statement.name, value)
        elif isinstance(statement, FunctionStmt):
            function = NovaFunction(statement, self.environment)
            self.environment.define(statement.name, function)

        elif isinstance(statement, ReturnStmt):
            value = None if statement.value is None else self._evaluate(statement.value)
            raise ReturnSignal(value)

        elif isinstance(statement, PrintStmt):
            print(self._stringify(self._evaluate(statement.expression)))

        elif isinstance(statement, ExprStmt):
            self._evaluate(statement.expression)

        elif isinstance(statement, BlockStmt):
            self._execute_block(statement.statements, Environment(self.environment))


        elif isinstance(statement, IfStmt):
            if self._is_truthy(self._evaluate(statement.condition)):
                self._execute(statement.then_branch)
            elif statement.else_branch is not None:
                self._execute(statement.else_branch)

        elif isinstance(statement, WhileStmt):
            while self._is_truthy(self._evaluate(statement.condition)):
                self._execute(statement.body)


    def _execute_block(self, statements, block_environment):
        previous = self.environment
        try:
            self.environment = block_environment
            for statement in statements:
                self._execute(statement)
        finally:
            # Restore the enclosing scope even if a runtime error occurs.
            self.environment = previous

    def _evaluate(self, expression):
        if isinstance(expression, Literal):
            return expression.value

        if isinstance(expression, Grouping):
            return self._evaluate(expression.expression)

        if isinstance(expression, Variable):
            return self.environment.get(expression.name)

        if isinstance(expression, Assign):
            value = self._evaluate(expression.value)
            return self.environment.assign(expression.name, value)

        if isinstance(expression, Call):
            callee = self._evaluate(expression.callee)
            arguements = [self._evaluate(arg) for arg in expression.arguments]
            if not isinstance(callee, NovaCallable):
                raise RuntimeErrorLox(
                    expression.paren,
                    "Can only call functions."
                )
            expected = callee.arity()

            if len(arguements) != expected:
                raise RuntimeErrorLox(
                    expression.paren,
                    f"Expected {expected} arguments but got {len(arguements)}."
                )

            return callee.call(self, arguements, expression.paren)

        if isinstance(expression, Unary):
            right = self._evaluate(expression.right)
            operator_type = expression.operator.token_type

            if operator_type == "MINUS":
                self._check_number_operand(expression.operator, right)
                return -right

            if operator_type == "BANG":
                return not self._is_truthy(right)

        if isinstance(expression, Binary):
            operator_type = expression.operator.token_type

            # Logical operators short-circuit, so the right side is evaluated
            # only when necessary.
            if operator_type == "OR":
                left = self._evaluate(expression.left)
                if self._is_truthy(left):
                    return left
                return self._evaluate(expression.right)

            if operator_type == "AND":
                left = self._evaluate(expression.left)
                if not self._is_truthy(left):
                    return left
                return self._evaluate(expression.right)

            left = self._evaluate(expression.left)
            right = self._evaluate(expression.right)

            if operator_type == "PLUS":
                if self._is_number(left) and self._is_number(right):
                    return left + right
                if isinstance(left, str) and isinstance(right, str):
                    return left + right
                raise RuntimeErrorLox(
                    expression.operator,
                    "Operands must be two numbers or two strings."
                )

            if operator_type == "MINUS":
                self._check_number_operands(expression.operator, left, right)
                return left - right

            if operator_type == "STAR":
                self._check_number_operands(expression.operator, left, right)
                return left * right

            if operator_type == "SLASH":
                self._check_number_operands(expression.operator, left, right)
                if right == 0:
                    raise RuntimeErrorLox(expression.operator, "Division by zero.")
                return left / right

            if operator_type == "GREATER":
                self._check_number_operands(expression.operator, left, right)
                return left > right

            if operator_type == "GREATER_EQUAL":
                self._check_number_operands(expression.operator, left, right)
                return left >= right

            if operator_type == "LESS":
                self._check_number_operands(expression.operator, left, right)
                return left < right

            if operator_type == "LESS_EQUAL":
                self._check_number_operands(expression.operator, left, right)
                return left <= right

            if operator_type == "EQUAL_EQUAL":
                return self._is_equal(left, right)

            if operator_type == "BANG_EQUAL":
                return not self._is_equal(left, right)

        return None

    @staticmethod
    def _is_number(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    def _check_number_operand(self, operator, operand):
        if self._is_number(operand):
            return
        raise RuntimeErrorLox(operator, "Operand must be a number.")

    def _check_number_operands(self, operator, left, right):
        if self._is_number(left) and self._is_number(right):
            return
        raise RuntimeErrorLox(operator, "Operands must be numbers.")

    @staticmethod
    def _is_truthy(value):
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        return True

    @staticmethod
    def _is_equal(left, right):
        if left is None and right is None:
            return True
        if left is None or right is None:
            return False
        if isinstance(left, bool) != isinstance(right, bool):
            return False
        return left == right

    @staticmethod
    def _stringify(value):
        if value is None:
            return "nil"
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)

