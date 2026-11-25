class RuntimeErrorLox(Exception):
    def __init__(self, token, message):
        super().__init__(message)
        self.token = token
        self.message = message


class Environment:
    def __init__(self, enclosing=None):
        self.values = {}
        self.enclosing = enclosing

    def define(self, name_token, value):
        name = name_token.lexeme

        if name in self.values:
            raise RuntimeErrorLox(
                name_token, f"Variable '{name}' is already declared in this scope."
            )
        self.values[name] = value

    def get(self, name_token):
        name = name_token.lexeme
        if name in self.values:
            return self.values[name]
        if self.enclosing is not None:
            return self.enclosing.get(name_token)
        raise RuntimeErrorLox(name_token, f"Undefined variable '{name}'.")

    def assign(self, name_token, value):
        name = name_token.lexeme
        if name in self.values:
            self.values[name] = value
            return value
        if self.enclosing is not None:
            return self.enclosing.assign(name_token, value)
        raise RuntimeErrorLox(name_token, f"Undefined variable '{name}'.")
