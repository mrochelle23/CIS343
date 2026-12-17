import math

try:
    from .environment import Environment, RuntimeErrorLox
except ImportError:
    from environment import Environment, RuntimeErrorLox


class ReturnSignal(Exception):
    def __init__(self, value):
        super().__init__()
        self.value = value


class NovaCallable:
    def arity(self):
        raise NotImplementedError

    def call(self, interpreter, arguments, token):
        raise NotImplementedError


class NovaFunction(NovaCallable):
    def __init__(self, declaration, closure):
        self.declaration = declaration
        self.closure = closure

    def arity(self):
        return len(self.declaration.params)

    def call(self, interpreter, arguments, token):
        local = Environment(self.closure)

        for parameter, argument in zip(
            self.declaration.params, arguments
        ):
            local.define(parameter, argument)

        try:
            interpreter._execute_block(
                self.declaration.body, local
            )
        except ReturnSignal as signal:
            return signal.value

        return None

    def __str__(self):
        return f"<fun {self.declaration.name.lexeme}>"


class NativeFunction(NovaCallable):
    def __init__(self, name, arity, implementation):
        self.name = name
        self._arity = arity
        self.implementation = implementation

    def arity(self):
        return self._arity

    def call(self, interpreter, arguments, token):
        return self.implementation(
            interpreter, arguments, token
        )

    def __str__(self):
        return f"<native fun {self.name}>"


def native_is_integer(interpreter, arguments, token):
    value = arguments[0]

    if not interpreter._is_number(value):
        return False

    return isinstance(value, int) or value.is_integer()


def native_mod(interpreter, arguments, token):
    left, right = arguments

    interpreter._check_number_operands(token, left, right)

    if not math.isfinite(left) or not math.isfinite(right):
        raise RuntimeErrorLox(
            token, "Modulo operands must be finite numbers."
        )

    if right == 0:
        raise RuntimeErrorLox(token, "Modulo by zero.")

    return left % right


def builtins():
    return (
        NativeFunction("isInteger", 1, native_is_integer),
        NativeFunction("mod", 2, native_mod),
    )