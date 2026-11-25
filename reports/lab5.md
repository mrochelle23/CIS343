# Lab 5: Variables and Scope

## 1. Overview

The purpose of Lab 5 was to extend the Nova Lox interpreter to support variables and lexical scope. This lab builds on the previous implementations by introducing variable declarations, variable access, variable assignment, and block statements.

The interpreter now supports declaring variables with or without initial values, retrieving their values, and updating existing variables. It also supports nested scopes, allowing variables declared inside a block to remain local to that block.

Error handling was extended to identify issues such as accessing undefined variables, redeclaring variables in the same scope, and using invalid assignment targets.

## 2. Grammar

The parser was extended to recognize variable declarations, assignments, and block statements.

The grammar added for this lab includes:

```text
program        → declaration* EOF ;

declaration    → varDecl | statement ;

varDecl        → "var" IDENTIFIER ( "=" expression )? ";" ;

statement      → printStmt | block | expressionStmt ;

block          → "{" declaration* "}" ;

assignment     → IDENTIFIER "=" assignment | logic_or ;
```

Variable declarations may include an initializer. If no initializer is provided, the variable receives the value `nil`.

Assignment expressions allow an existing variable to be updated. Assignments are restricted to valid variable targets.

## 3. Implementation

### Abstract Syntax Tree

The `ast_nodes.py` file was extended with the expression and statement classes needed for variables and scope.

The new expression classes include:

- `Variable`: Represents access to a variable.
- `Assign`: Represents assignment to a variable.

The new statement classes include:

- `VarStmt`: Represents a variable declaration.
- `BlockStmt`: Represents a block containing multiple statements.

These classes allow the parser to represent the new language constructs and pass them to the interpreter.

### Parser

The parser was updated to recognize variable declarations, assignment expressions, and block statements.

The `var_declaration()` method parses variable declarations, including optional initializers. The `assignment()` method recognizes assignments and checks that the assignment target is a variable.

The `block()` method parses declarations and statements between opening and closing braces.

Error handling was also extended to report unmatched closing braces, missing closing braces, and invalid assignment targets.

### Environment

A new `environment.py` file manages variable storage and scope.

Each environment maintains a dictionary of variable names and their values. Environments can also reference an enclosing environment.

The environment supports three main operations:

- `define()`: Creates a variable in the current scope.
- `get()`: Retrieves a variable's value from the current or enclosing scopes.
- `assign()`: Updates an existing variable in the current or enclosing scopes.

Redeclaring a variable in the same scope produces a runtime error. Variables can have the same name in different nested scopes.

### Interpreter

The interpreter was extended to execute variable declarations, assignments, and block statements.

When a variable declaration is executed, its initializer is evaluated and its value is stored in the current environment. A declaration without an initializer receives `nil`.

Variable expressions retrieve values from the environment, while assignment expressions evaluate the assigned value and update the appropriate variable.

When a block is executed, the interpreter creates a new environment linked to the enclosing environment. This provides lexical scope and allows nested blocks to access variables from their enclosing scopes.

The interpreter restores the previous environment after block execution, including when a runtime error occurs.

## 4. Setup and Execution

The project can be executed from the root directory using:

```bash
python3 -m src.lox
```

This starts the Nova Lox interactive prompt.

The Lab 5 automated tests can be executed using:

```bash
python3 -m unittest test.lab5.test_variables -v
```

To run the Lab 2 AST printer tests and Lab 5 variable tests together:

```bash
python3 -m unittest test.lab2.test_ast_printer test.lab5.test_variables -v
```

## 5. Test Cases and Outputs

The Lab 5 test suite contains 12 automated tests covering variable functionality, assignment, scope, and error handling.

| Test Case | Expected Result | Result |
|---|---|---|
| Variable declaration and access | Prints the declared value | Passed |
| Variable assignment | Prints the updated value | Passed |
| Uninitialized variable | Prints `nil` | Passed |
| Undefined variable | Reports a runtime error | Passed |
| Assignment to undefined variable | Reports a runtime error | Passed |
| Redeclaration in the same scope | Reports a runtime error | Passed |
| Block execution | Executes statements inside a block | Passed |
| Block scope | Prevents access to a block-local variable outside its scope | Passed |
| Variable shadowing | Uses the inner variable inside the block and the outer variable afterward | Passed |
| Invalid assignment target | Reports a syntax error | Passed |
| Unmatched closing brace | Reports a syntax error | Passed |
| Unmatched opening brace | Reports a syntax error | Passed |

All 12 Lab 5 automated tests passed.

The combined Lab 2 and Lab 5 test run also completed successfully, with 15 tests passing and no failures.

## 6. Conclusion

Lab 5 extended the Nova Lox interpreter with variable declarations, variable access, assignment, and lexical scope.

The implementation introduced environment management to store variable values and support nested scopes. The parser and interpreter were updated to recognize and execute the new language constructs, while additional error handling identifies invalid variable operations and malformed blocks.

The automated tests confirmed that the new functionality works as expected. All 12 Lab 5 tests passed, and the existing Lab 2 AST printer tests continued to pass.
