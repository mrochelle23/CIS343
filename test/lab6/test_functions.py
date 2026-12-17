import unittest
from unittest.mock import patch
from io import StringIO

from src.scanner import Scanner
from src.parser import Parser
from src.interpreter import Interpreter
from src.ast_nodes import Call, FunctionStmt, ReturnStmt
from src.ast_printer import AstPrinter
from src.lox import Lox


class TestFunctions(unittest.TestCase):

    def run_program(self, source, interpreter=None):
        scanner = Scanner(source)
        tokens = scanner.scan_tokens()

        self.assertEqual(scanner.errors, [])

        parser = Parser(tokens)
        statements = parser.parse()

        self.assertEqual(parser.errors, [])

        if interpreter is None:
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

    # FUNCTION SCANNER TEST

    def test_scanner_function_tokens(self):
        source = "fun add(a, b) { return a + b; }"

        scanner = Scanner(source)
        tokens = scanner.scan_tokens()

        self.assertEqual(scanner.errors, [])

        token_types = [
            token.token_type for token in tokens
        ]

        self.assertEqual(token_types, [
            "FUN",
            "IDENTIFIER",
            "LEFT_PAREN",
            "IDENTIFIER",
            "COMMA",
            "IDENTIFIER",
            "RIGHT_PAREN",
            "LEFT_BRACE",
            "RETURN",
            "IDENTIFIER",
            "PLUS",
            "IDENTIFIER",
            "SEMICOLON",
            "RIGHT_BRACE",
            "EOF"
        ])

    # FUNCTION AST TEST

    def test_function_ast(self):
        source = """
        fun addOne(n) {
            return n + 1;
        }

        print addOne(5);
        """

        scanner = Scanner(source)
        tokens = scanner.scan_tokens()

        self.assertEqual(scanner.errors, [])

        parser = Parser(tokens)
        statements = parser.parse()

        self.assertEqual(parser.errors, [])
        self.assertEqual(len(statements), 2)

        declaration = statements[0]

        self.assertIsInstance(declaration, FunctionStmt)
        self.assertEqual(declaration.name.lexeme, "addOne")
        self.assertEqual(len(declaration.params), 1)
        self.assertEqual(declaration.params[0].lexeme, "n")
        self.assertIsInstance(declaration.body[0], ReturnStmt)

        call = statements[1].expression

        self.assertIsInstance(call, Call)

        self.assertEqual(
            AstPrinter().print_expr(call),
            "(call addOne 5.0)"
        )

    # FUNCTION DECLARATION AND CALL TESTS

    def test_multiple_arguments_precedence(self):
        source = """
        fun add(a, b) {
            return a + b;
        }

        print 2 * add(3, 4);
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "14")
        self.assertIsNone(error)

    def test_no_arguments_and_no_return(self):
        source = """
        fun showNumber() {
            print 1;
        }

        print showNumber();
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "1\nnil")
        self.assertIsNone(error)

    # RETURN STATEMENT TESTS

    def test_bare_return(self):
        source = """
        fun stop() {
            return;
            print 9;
        }

        print stop();
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "nil")
        self.assertIsNone(error)

    def test_nested_early_return(self):
        source = """
        fun findTwo(n) {
            for (var i = 0; i < n; i = i + 1) {
                if (i == 2) return i;
            }

            return -1;
        }

        print findTwo(5);
        print findTwo(1);
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "2\n-1")
        self.assertIsNone(error)

    # FUNCTION SCOPE TESTS

    def test_local_scope_and_environment_restoration(self):
        source = """
        var x = 99;

        fun addOne(x) {
            {
                var y = x + 1;
                return y;
            }
        }

        print addOne(3);
        print x;
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "4\n99")
        self.assertIsNone(error)

    def test_recursion(self):
        source = """
        fun factorial(n) {
            if (n <= 1) return 1;

            return n * factorial(n - 1);
        }

        print factorial(5);
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "120")
        self.assertIsNone(error)

    def test_closure_and_first_class_function(self):
        source = """
        fun makeAdder(a) {
            fun add(b) {
                return a + b;
            }

            return add;
        }

        var plusTwo = makeAdder(2);

        print plusTwo(5);
        print makeAdder(10)(4);
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "7\n14")
        self.assertIsNone(error)

    def test_declaration_environment_not_caller(self):
        source = """
        var x = "global";

        fun readX() {
            return x;
        }

        {
            var x = "local";
            print readX();
        }
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "global")
        self.assertIsNone(error)

    def test_global_assignment_from_function(self):
        source = """
        var x = 1;

        fun setX() {
            x = 8;
        }

        setX();

        print x;
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "8")
        self.assertIsNone(error)

    # NATIVE FUNCTION TESTS
    # isInteger and mod are registered automatically
    # inside Interpreter.__init__().

    def test_is_integer(self):
        source = """
        print isInteger(99);
        print isInteger(99.0);
        print isInteger(3.14);
        print isInteger("42");
        print isInteger(true);
        print isInteger(nil);
        print isInteger(-3);
        print isInteger(0);
        """

        output, error = self.run_program(source)

        self.assertEqual(
            output,
            "true\ntrue\nfalse\nfalse\nfalse\nfalse\ntrue\ntrue"
        )

        self.assertIsNone(error)

    def test_mod(self):
        source = """
        print mod(1023, 3);
        print mod(83, 9);
        print mod(10, 3);
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "0\n2\n1")
        self.assertIsNone(error)

    # INTENTIONAL RUNTIME ERROR TESTS

    def test_mod_zero(self):
        output, error = self.run_program(
            "print mod(1, 0);"
        )

        self.assertEqual(output, "")
        self.assertIsNotNone(error)
        self.assertIn("Modulo by zero", error)

    def test_mod_type_error(self):
        output, error = self.run_program(
            'print mod("5", 2);'
        )

        self.assertEqual(output, "")
        self.assertIsNotNone(error)
        self.assertIn("Operands must be numbers", error)

    def test_user_function_arity(self):
        source = """
        fun identity(a) {
            return a;
        }

        print identity();
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "")
        self.assertIsNotNone(error)

        self.assertIn(
            "Expected 1 arguments but got 0",
            error
        )

    def test_native_function_arity(self):
        output, error = self.run_program(
            "print mod(9);"
        )

        self.assertEqual(output, "")
        self.assertIsNotNone(error)

        self.assertIn(
            "Expected 2 arguments but got 1",
            error
        )

    def test_call_nonfunction(self):
        source = """
        var x = 99;

        x();
        """

        output, error = self.run_program(source)

        self.assertEqual(output, "")
        self.assertIsNotNone(error)
        self.assertIn("Can only call functions", error)

    def test_undefined_function(self):
        # The function is intentionally not declared.
        # This test verifies undefined-function error handling.

        output, error = self.run_program(
            "print missingFunction();"
        )

        self.assertEqual(output, "")
        self.assertIsNotNone(error)

        self.assertIn(
            "Undefined variable 'missingFunction'",
            error
        )

    # INTENTIONAL SYNTAX ERROR TESTS

    def test_return_outside_function(self):
        errors = self.get_parser_errors(
            "return 1;"
        )

        self.assertTrue(
            any("Cannot return from top-level code" in error
                for error in errors)
        )

    def test_duplicate_parameters(self):
        errors = self.get_parser_errors(
            "fun duplicate(x, x) { return x; }"
        )

        self.assertTrue(
            any("Duplicate parameter name" in error
                for error in errors)
        )

    def test_missing_call_parenthesis(self):
        errors = self.get_parser_errors(
            "print mod(9, 3;"
        )

        self.assertTrue(
            any("Expected ')' after arguments" in error
                for error in errors)
        )

    # PRIME NUMBER TESTS

    def test_prime_numbers(self):
        source = """
        fun isPrime(n) {
            if (!isInteger(n) or n <= 0) {
                return "Error: Expected a positive integer.";
            }

            if (n == 1) return false;

            for (var i = 2; i * i <= n; i = i + 1) {
                if (mod(n, i) == 0) return false;
            }

            return true;
        }

        // Required presentation tests
        print isPrime(2);
        print isPrime(1021);
        print isPrime(1023);
        print isPrime(9);
        print isPrime(3.14);
        print isPrime(0);
        print isPrime(-3);
        print isPrime("42");

        // Additional tests
        print isPrime(83);
        print isPrime(81);
        print isPrime(57);
        print isPrime(3.1);
        print isPrime(1);
        print isPrime(49);
        print isPrime(97);
        print isPrime(true);
        print isPrime(nil);
        """

        expected = (
            "true\n"
            "true\n"
            "false\n"
            "false\n"
            "Error: Expected a positive integer.\n"
            "Error: Expected a positive integer.\n"
            "Error: Expected a positive integer.\n"
            "Error: Expected a positive integer.\n"
            "true\n"
            "false\n"
            "false\n"
            "Error: Expected a positive integer.\n"
            "false\n"
            "false\n"
            "true\n"
            "Error: Expected a positive integer.\n"
            "Error: Expected a positive integer."
        )

        output, error = self.run_program(source)

        self.assertEqual(output, expected)
        self.assertIsNone(error)

    # REPL PERSISTENCE TEST

    def test_repl_persistence(self):
        lox = Lox()
        output = StringIO()

        with patch("sys.stdout", output):
            lox.run("fun double(n) { return n * 2; }")
            lox.run("print double(5);")
            lox.run("print double(8);")

        self.assertEqual(
            output.getvalue().strip(),
            "10\n16"
        )

        self.assertFalse(lox.had_error)
        self.assertFalse(lox.had_runtime_error)

    # ENVIRONMENT RESTORATION TEST

    def test_runtime_error_does_not_lose_global_environment(self):
        interpreter = Interpreter()

        source = """
        var x = 99;

        fun fail() {
            var y = 1;
            print mod(y, 0);
        }
        """

        output, error = self.run_program(
            source, interpreter
        )

        self.assertEqual(output, "")
        self.assertIsNone(error)

        output, error = self.run_program(
            "fail();", interpreter
        )

        self.assertEqual(output, "")
        self.assertIsNotNone(error)
        self.assertIn("Modulo by zero", error)

        output, error = self.run_program(
            "print x;", interpreter
        )

        self.assertEqual(output, "99")
        self.assertIsNone(error)


if __name__ == "__main__":
    unittest.main()