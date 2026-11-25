

import unittest
from unittest.mock import patch
from io import StringIO

from src.scanner import Scanner
from src.parser import Parser
from src.interpreter import Interpreter


class TestVariables(unittest.TestCase):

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

    def test_variable_declaration_and_access(self):
        output, error = self.run_program(
            "var x = 10; print x;"
        )
        self.assertEqual(output, "10")
        self.assertIsNone(error)

    def test_variable_assignment(self):
        output, error = self.run_program(
            "var x = 10; x = 25; print x;"
        )
        self.assertEqual(output, "25")
        self.assertIsNone(error)

    def test_uninitialized_variable(self):
        output, error = self.run_program(
            "var x; print x;"
        )
        self.assertEqual(output, "nil")
        self.assertIsNone(error)

    def test_undefined_variable(self):
        output, error = self.run_program(
            "print missing;"
        )
        self.assertIn("Undefined variable 'missing'", error)

    def test_assignment_to_undefined_variable(self):
        output, error = self.run_program(
            "missing = 10;"
        )
        self.assertIn("Undefined variable 'missing'", error)

    def test_redeclaration_in_same_scope(self):
        output, error = self.run_program(
            "var x = 10; var x = 20;"
        )
        self.assertIn("already declared in this scope", error)

    def test_block_execution(self):
        output, error = self.run_program(
            "{ var x = 20; print x; }"
        )
        self.assertEqual(output, "20")
        self.assertIsNone(error)

    def test_block_scope(self):
        output, error = self.run_program(
            "{ var x = 20; } print x;"
        )
        self.assertIn("Undefined variable 'x'", error)

    def test_variable_shadowing(self):
        output, error = self.run_program(
            "var x = 25; { var x = 100; print x; } print x;"
        )
        self.assertEqual(output, "100\n25")
        self.assertIsNone(error)

    def test_invalid_assignment_target(self):
        parser = Parser(
            Scanner("(10 + 5) = 20;").scan_tokens()
        )
        parser.parse()

        self.assertTrue(
            any("Invalid assignment target" in error
                for error in parser.errors)
        )

    def test_unmatched_closing_brace(self):
        parser = Parser(Scanner("}").scan_tokens())
        parser.parse()

        self.assertTrue(
            any("Unmatched '}'" in error
                for error in parser.errors)
        )

    def test_unmatched_opening_brace(self):
        parser = Parser(
            Scanner("{ var x = 10;").scan_tokens()
        )
        parser.parse()

        self.assertTrue(
            any("Expected '}' after block" in error
                for error in parser.errors)
        )


if __name__ == "__main__":
    unittest.main()


