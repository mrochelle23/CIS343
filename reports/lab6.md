# Lab 6 – Control Flow

## 1. Introduction

The purpose of Lab 6 was to implement control-flow functionality in the Nova programming language. The implementation includes `if` and `else` statements, `while` loops, `for` loops, and the logical operators `and` and `or`.

The implementation extends the existing scanner, parser, abstract syntax tree (AST), and interpreter while preserving the functionality completed in previous labs.

## 2. If and Else Statements

The `if` and `else` statements allow the program to execute different statements depending on whether a condition evaluates to true or false.

The parser checks for the opening and closing parentheses, parses the condition, and then parses the statement that follows. An optional `else` branch is also supported.

### Example 1: If statement

```javascript
if (true) print "If works!";
```

**Output:**

```text
If works!
```

### Example 2: If and else

```javascript
if (false) print "Wrong"; else print "Else works!";
```

**Output:**

```text
Else works!
```

### Variable declarations as an if body

In this implementation, a variable declaration cannot directly serve as the body of an `if` statement without braces.

For example:

```javascript
if (true) var x = 10;
```

Produces the following syntax error:

```text
[line 1] Syntax error at 'var': Expected an expression.
```

A variable declaration can be used inside a block, however:

```javascript
if (true) {
    var x = 10;
    print x;
}
```

**Output:**

```text
10
```

This behavior is based on the grammar implemented in the parser. Variable declarations are parsed separately from statements, while a block allows declarations to be included inside the conditional body.

### Dangling else problem

The dangling else problem occurs when nested `if` statements make it unclear which `if` statement an `else` belongs to.

The parser resolves this by associating the `else` with the nearest unmatched `if`.

Example:

```javascript
if (true)
    if (false)
        print "Inner if";
    else
        print "Inner else";
```

**Output:**

```text
Inner else
```

This demonstrates that the `else` belongs to the inner `if` statement.

An additional test using braces confirmed that an outer `else` is handled correctly.

```javascript
if (false) {
    if (true) print "Inner if";
} else {
    print "Outer else";
}
```

**Output:**

```text
Outer else
```

## 3. While Statements

The `while` statement repeatedly executes its body as long as its condition evaluates to true.

The interpreter evaluates the condition before each iteration. When the condition becomes false, the loop terminates.

Example:

```javascript
var i = 1;

while (i <= 3) {
    print i;
    i = i + 1;
}
```

**Output:**

```text
1
2
3
```

A separate test confirmed that a while loop with an initially false condition does not execute its body.

## 4. For Statements and Desugaring

The `for` statement was implemented as syntactic sugar by desugaring it into a `while` statement.

Instead of creating a separate execution mechanism for `for` loops, the parser converts the loop into existing AST structures that the interpreter already knows how to execute.

### For statement parsing code

The following code handles the parsing and desugaring of a `for` statement:

```python
def for_statement(self):
    self.consume("LEFT_PAREN", "Expected '(' after 'for'.")

    # Parse the initializer.
    if self.match("SEMICOLON"):
        initializer = None
    elif self.match("VAR"):
        initializer = self.var_declaration()
    else:
        initializer = self.expression_statement()

    # Parse the condition.
    condition = None
    if not self.check("SEMICOLON"):
        condition = self.expression()
    self.consume("SEMICOLON", "Expected ';' after loop condition.")

    # Parse the increment.
    increment = None
    if not self.check("RIGHT_PAREN"):
        increment = self.expression()
    self.consume("RIGHT_PAREN", "Expected ')' after for clauses.")

    body = self.statement()

    # Place the increment at the end of the loop body.
    if increment is not None:
        body = BlockStmt([
            body,
            ExprStmt(increment)
        ])

    # A missing condition means the loop condition is always true.
    if condition is None:
        condition = Literal(True)

    # Desugar the for loop into a while loop.
    body = WhileStmt(condition, body)

    # Keep the initializer in its own scope.
    if initializer is not None:
        body = BlockStmt([
            initializer,
            body
        ])

    return body
```

### Explanation of desugaring

The parser converts the three parts of a `for` loop into existing AST structures:

1. The initializer is placed before the loop.
2. The condition becomes the condition of a `while` loop.
3. The increment expression is placed at the end of the loop body.
4. If the condition is omitted, it defaults to `true`.
5. If an initializer exists, a block is created around the initializer and loop to maintain its scope.

### Example 1: Standard for loop

```javascript
for (var i = 1; i <= 5; i = i + 1) {
    print i;
}
```

**Output:**

```text
1
2
3
4
5
```

### Example 2: For loop without an initializer

```javascript
var j = 1;

for (; j <= 3; j = j + 1) {
    print j;
}
```

**Output:**

```text
1
2
3
```

### Example 3: For loop without an increment

```javascript
var k = 1;

for (; k <= 3;) {
    print k;
    k = k + 1;
}
```

**Output:**

```text
1
2
3
```

### Example 4: For loop with a false initial condition

```javascript
for (var n = 10; n < 5; n = n + 1) {
    print n;
}
```

**Output:**

```text
```

No output is produced because the condition is false before the