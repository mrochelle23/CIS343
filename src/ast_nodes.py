class Expr:
    pass


class Assign(Expr):
    def __init__(self, name, value):
        self.name = name    # Token (identifier)
        self.value = value   # Expr


class Variable(Expr):
    def __init__(self, name):
        self.name = name    # Token (identifier)


class Binary(Expr):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right


class Unary(Expr):
    def __init__(self, operator, right):
        self.operator = operator
        self.right = right


class Literal(Expr):
    def __init__(self, value):
        self.value = value


class Grouping(Expr):
    def __init__(self, expression):
        self.expression = expression


class Stmt:
    pass


class VarStmt(Stmt):
    def __init__(self, name, initializer):
        self.name = name              # Token
        self.initializer = initializer  # Expr or None


class PrintStmt(Stmt):
    def __init__(self, expression):
        self.expression = expression


class ExprStmt(Stmt):
    def __init__(self, expression):
        self.expression = expression


class BlockStmt(Stmt):
    def __init__(self, statements):
        self.statements = statements  # list[Stmt]

class IfStmt(Stmt):
    def __init__(self, condition, then_branch, else_branch):
        self.condition = condition        # Expr
        self.then_branch = then_branch      # Stmt
        self.else_branch = else_branch    # Stmt or None

class WhileStmt(Stmt):
    def __init__(self, condition, body):
        self.condition = condition       # Expr
        self.body = body                 # Stmt
