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

class Call(Expr):
    def __init__(self, callee, paren, arguments):
        self.callee = callee      # Expr
        self.paren = paren        # Token (the closing parenthesis)
        self.arguments = arguments  # list[Expr]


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

class FunctionStmt(Stmt):
    def __init__(self, name, params, body):
        self.name = name          # Token
        self.params = params      # list[Token]
        self.body = body          # list[Stmt]

class ReturnStmt(Stmt):
    def __init__(self, keyword, value):
        self.keyword = keyword    # Token
        self.value = value        # Expr or None