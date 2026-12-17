import sys

try:
    from .scanner import Scanner
    from .parser import Parser
    from .interpreter import Interpreter
except ImportError:
    from scanner import Scanner
    from parser import Parser
    from interpreter import Interpreter


class Lox:
    def __init__(self):
        self.interpreter = Interpreter()
        self.had_error = False
        self.had_runtime_error = False

    def run(self, source):
        if not source.strip():
            return

        scanner = Scanner(source)
        tokens = scanner.scan_tokens()
        if scanner.errors:
            for message in scanner.errors:
                print(message)
            self.had_error = True
            return

        parser = Parser(tokens)
        statements = parser.parse()
        if parser.errors:
            for message in parser.errors:
                print(message)
            self.had_error = True
            return

        runtime_error = self.interpreter.interpret(statements)
        if runtime_error is not None:
            print(runtime_error)
            self.had_runtime_error = True

    def run_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as file:
                self.run(file.read())
        except OSError as error:
            print(f"Could not read file '{path}': {error}")
            sys.exit(74)

    def run_prompt(self):
        while True:
            try:
                line = input("nova> ")
            except (EOFError, KeyboardInterrupt):
                print()
                break

            self.had_error = False
            self.had_runtime_error = False
            self.run(line)

    def main(self):
        if len(sys.argv) == 3 and sys.argv[1] == "--repl":
            self.run_file(sys.argv[2])
            if self.had_error:
                sys.exit(65)
            if self.had_runtime_error:
                sys.exit(70)
            self.run_prompt()
            return
        if len(sys.argv) > 2:
            print("Usage: python -m src.lox [script]")
            sys.exit(64)
        if len(sys.argv) == 2:
            self.run_file(sys.argv[1])
            if self.had_error:
                sys.exit(65)
            if self.had_runtime_error:
                sys.exit(70)
        else:
            self.run_prompt()


if __name__ == "__main__":
    Lox().main()
