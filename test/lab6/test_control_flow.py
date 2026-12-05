
import unittest
from unittest.mock import patch
from io import StringIO

from src.scanner import Scanner
from src.parser import Parser
from src.interpreter import Interpreter


class TestControlFlow(unittest.TestCase):

    def run_program(self, source):
        scanner = Scanner(source)
        tokens = scanner.scan_tokens()

        self.assertEqual(scanner.errors, [])

        parser = Parser(tokens)
        statements = parser.parse()

        self.assertEqual(parser.errors, [])

        interpreter = Interpreter()
        output = StringIO()

        with patch("sys.stdout", output):
            runtime_error = interpreter.interpret(statements)

        return output.getvalue().strip(), runtime_error

    def get_parser_errors(self, source):
        scanner = Scanner(source)
        tokens = scanner.scan_tokens()

        self.assertEqual(scanner.errors, [])

        parser = Parser(tokens)
        parser.parse()

        return parser.errors

    # IF and ELSE tests

    def test_if_true(self):
        output, error = self.run_program(
            'if (true) print "If works!";'
        )

        self.assertEqual(output, "If works!")
        self.assertIsNone(error)

    def test_if_false(self):
        output, error = self.run_program(
            'if (false) print "Should not appear";'
        )

        self.assertEqual(output, "")
        self.assertIsNone(error)

    def test_if_else(self):
        output, error = self.run_program(
            'if (false) print "Wrong"; else print "Else works!";'
        )

        self.assertEqual(output, "Else works!")
        self.assertIsNone(error)

    def test_dangling_else(self):
        output, error = self.run_program(
            'if (true) if (false) print "Inner if"; '
            'else print "Inner else";'
        )

        self.assertEqual(output, "Inner else")
        self.assertIsNone(error)

    def test_variable_declaration_inside_if_block(self):
        output, error = self.run_program(
            'if (true) { var x = 10; print x; }'
        )

        self.assertEqual(output, "10")
        self.assertIsNone(error)

    def test_unbraced_variable_declaration_is_rejected(self):
        errors = self.get_parser_errors(
            "if (true) var x = 10;"
        )

        self.assertTrue(
            any("Expected an expression" in error for error in errors)
        )

    # WHILE tests

    def test_while_loop(self):
        output, error = self.run_program(
            "var i = 1; "
            "while (i <= 3) { "
            "print i; "
            "i = i + 1; "
            "}"
        )

        self.assertEqual(output, "1\n2\n3")
        self.assertIsNone(error)

    def test_while_false_condition(self):
        output, error = self.run_program(
            'while (false) print "Should not appear";'
        )

        self.assertEqual(output, "")
        self.assertIsNone(error)

    # FOR tests

    def test_for_loop(self):
        output, error = self.run_program(
            "for (var i = 1; i <= 5; i = i + 1) { "
            "print i; "
            "}"
        )

        self.assertEqual(output, "1\n2\n3\n4\n5")
        self.assertIsNone(error)

    def test_for_without_initializer(self):
        output, error = self.run_program(
            "var j = 1; "
            "for (; j <= 3; j = j + 1) { "
            "print j; "
            "}"
        )

        self.assertEqual(output, "1\n2\n3")
        self.assertIsNone(error)

    def test_for_without_increment(self):
        output, error = self.run_program(
            "var k = 1; "
            "for (; k <= 3;) { "
            "print k; "
            "k = k + 1; "
            "}"
        )

        self.assertEqual(output, "1\n2\n3")
        self.assertIsNone(error)

    def test_for_initializer_scope(self):
        output, error = self.run_program(
            "for (var scoped = 1; scoped <= 1; "
            "scoped = scoped + 1) print scoped; "
            "print scoped;"
        )

        self.assertEqual(output, "1")
        self.assertIn("Undefined variable 'scoped'", error)

    # LOGICAL OPERATOR tests

    def test_and_or_precedence(self):
        output, error = self.run_program(
            "print true and false or true; "
            "print false or true and false;"
        )

        self.assertEqual(output, "true\nfalse")
        self.assertIsNone(error)

    def test_and_short_circuit(self):
        output, error = self.run_program(
            "print false and (1 / 0);"
        )

        self.assertEqual(output, "false")
        self.assertIsNone(error)

    def test_or_short_circuit(self):
        output, error = self.run_program(
            "print true or (1 / 0);"
        )

        self.assertEqual(output, "true")
        self.assertIsNone(error)

    # SYNTAX ERROR tests

    def test_if_missing_opening_parenthesis(self):
        errors = self.get_parser_errors(
            'if true print "Missing opening parenthesis";'
        )

        self.assertTrue(
            any("Expected '(' after 'if'" in error for error in errors)
        )

    def test_if_missing_closing_parenthesis(self):
        errors = self.get_parser_errors(
            'if (true print "Missing closing parenthesis";'
        )

        self.assertTrue(
            any("Expected ')' after if condition" in error
                for error in errors)
        )

    def test_while_missing_opening_parenthesis(self):
        errors = self.get_parser_errors(
            "while true print 1;"
        )

        self.assertTrue(
            any("Expected '(' after 'while'" in error for error in errors)
        )

    def test_for_missing_closing_parenthesis(self):
        errors = self.get_parser_errors(
            "for (var i = 0; i < 3; i = i + 1 print i;"
        )

        self.assertTrue(
            any("Expected ')' after for clauses" in error
                for error in errors)
        )


if __name__ == "__main__":
    unittest.main()
