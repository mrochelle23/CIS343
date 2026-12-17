try:
    from . import ast_nodes as nodes
except ImportError:
    import ast_nodes as nodes


class AstPrinter:
    """Prints the original Lab 3 visitor AST and the Lab 5 AST nodes."""

    def print_expr(self, expression):
        # Lab 3 nodes implement accept(); Lab 5 nodes use direct type checks.
        if hasattr(expression, "accept"):
            return expression.accept(self)
        if isinstance(expression, nodes.Binary):
            return self.parenthesize(expression.operator.lexeme, expression.left, expression.right)
        if isinstance(expression, nodes.Unary):
            return self.parenthesize(expression.operator.lexeme, expression.right)
        if isinstance(expression, nodes.Grouping):
            return self.parenthesize("group", expression.expression)
        if isinstance(expression, nodes.Literal):
            return self._literal(expression.value)
        if isinstance(expression, nodes.Variable):
            return expression.name.lexeme
        if isinstance(expression, nodes.Call):
            return self.parenthesize("call", expression.callee, *expression.arguments)
        if isinstance(expression, nodes.Assign):
            return self.parenthesize("=", nodes.Variable(expression.name), expression.value)
        raise TypeError(f"Unsupported expression node: {type(expression).__name__}")

    def visit_binary_expr(self, expression):
        return self.parenthesize(expression.operator.lexeme, expression.left, expression.right)

    def visit_unary_expr(self, expression):
        return self.parenthesize(expression.operator.lexeme, expression.right)

    def visit_grouping_expr(self, expression):
        return self.parenthesize("group", expression.expression)

    def visit_literal_expr(self, expression):
        return self._literal(expression.value)

    def _literal(self, value):
        if value is None:
            return "nil"
        if value is True:
            return "true"
        if value is False:
            return "false"
        return str(value)

    def parenthesize(self, name, *expressions):
        return "(" + " ".join([name] + [self.print_expr(expr) for expr in expressions]) + ")"
