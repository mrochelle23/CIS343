import unittest

from src.scanner import Scanner
from src.parser import Parser
from src.ast_nodes import ExprStmt
from src.ast_printer import AstPrinter


class TestParser(unittest.TestCase):

    def parse_expression(self, source):
        scanner = Scanner(source)
        tokens = scanner.scan_tokens()

        self.assertEqual(scanner.errors, [])

        parser = Parser(tokens)
        statements = parser.parse()

        self.assertEqual(parser.errors, [])
        self.assertEqual(len(statements), 1)
        self.assertIsInstance(statements[0], ExprStmt)

        expression = statements[0].expression

        return AstPrinter().print_expr(expression)

    def get_parser_errors(self, source):
        scanner = Scanner(source)
        tokens = scanner.scan_tokens()

        self.assertEqual(scanner.errors, [])

        parser = Parser(tokens)
        statements = parser.parse()

        self.assertEqual(statements, [])

        return parser.errors

    def test_operator_precedence(self):
        self.assertEqual(
            self.parse_expression("1 + 2 * 3;"),
            "(+ 1.0 (* 2.0 3.0))"
        )

    def test_grouping(self):
        self.assertEqual(
            self.parse_expression("(1 + 2) * 3;"),
            "(* (group (+ 1.0 2.0)) 3.0)"
        )

    def test_left_associativity(self):
        self.assertEqual(
            self.parse_expression("1 - 2 - 3;"),
            "(- (- 1.0 2.0) 3.0)"
        )

    def test_unary_operators(self):
        self.assertEqual(
            self.parse_expression("-5;"),
            "(- 5.0)"
        )

        self.assertEqual(
            self.parse_expression("!true;"),
            "(! true)"
        )

    def test_literal_types(self):
        self.assertEqual(
            self.parse_expression("true;"), "true"
        )

        self.assertEqual(
            self.parse_expression("false;"), "false"
        )

        self.assertEqual(
            self.parse_expression("nil;"), "nil"
        )

        self.assertEqual(
            self.parse_expression('"hello";'), "hello"
        )

        self.assertEqual(
            self.parse_expression("42;"), "42.0"
        )

    def test_equality_and_comparison(self):
        self.assertEqual(
            self.parse_expression("1 < 2 == true;"),
            "(== (< 1.0 2.0) true)"
        )

    def test_logical_operators(self):
        self.assertEqual(
            self.parse_expression("true or false and true;"),
            "(or true (and false true))"
        )

    def test_missing_operand(self):
        errors = self.get_parser_errors("1 + ;")

        self.assertTrue(
            any("Expected an expression" in error
                for error in errors)
        )

    def test_missing_right_parenthesis(self):
        errors = self.get_parser_errors("(1 + 2;")

        self.assertTrue(
            any("Expected ')' after expression" in error
                for error in errors)
        )

    def test_unexpected_trailing_token(self):
        errors = self.get_parser_errors("1 2;")

        self.assertTrue(
            any("Expected ';' after expression" in error
                for error in errors)
        )

    def test_unexpected_operator(self):
        errors = self.get_parser_errors("* 2;")

        self.assertTrue(
            any("Expected an expression" in error
                for error in errors)
        )


if __name__ == "__main__":
    unittest.main()