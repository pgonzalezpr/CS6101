"""
6.101 Lab:
Symbolic Algebra
"""
from string import ascii_letters
# import doctest # optional import
# import typing # optional import
from typing import Any, Self
# import pprint # optional import
# import string # optional import
# import abc # optional import

# NO ADDITIONAL IMPORTS ALLOWED!
# You are welcome to modify the classes below, as well as to implement new
# classes and helper functions as necessary.


class Expr:
    precedences = {
        "Var": 3,
        "Num": 3,
        "Mul": 2,
        "Div": 2,
        "Add": 1,
        "Sub": 1
    }

    @property
    def precedence(self):
        return self.precedences[self.__class__.__name__]

    def __add__(self, other: Any) -> Self:
        return Add(self, other)

    def __radd__(self, other: Any) -> Self:
        return Add(other, self)

    def __sub__(self, other: Any) -> Self:
        return Sub(self, other)

    def __rsub__(self, other: Any) -> Self:
        return Sub(other, self)

    def __mul__(self, other: Any) -> Self:
        return Mul(self, other)

    def __rmul__(self, other: Any) -> Self:
        return Mul(other, self)

    def __truediv__(self, other: Any) -> Self:
        return Div(self, other)

    def __rtruediv__(self, other: Any) -> Self:
        return Div(other, self)

    def evaluate(self, mapping: dict[str, int | float]):
        raise NotImplementedError("Expr does not override evaluate")

    def deriv(self, var: str) -> Self:
        raise NotImplementedError("Expr does not override deriv")

    def simplify(self) -> Self:
        raise NotImplementedError("Expr does not override simplify")


class Var(Expr):
    def __init__(self, name: str) -> None:
        """
        Initializer.  Store an instance variable called `name`, containing the
        value passed in to the initializer.
        """
        self.name = name

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return f"Var('{self.name}')"

    def __eq__(self, other: Any) -> bool:
        return isinstance(other, Var) and self.name == other.name

    def evaluate(self, mapping: dict[str, int | float]) -> int | float:
        if self.name in mapping:
            return mapping[self.name]
        raise SymbolicEvaluationError(f"Mapping does not contain value for {self.name}")

    def deriv(self, var: str) -> Expr:
        if var == self.name:
            return Num(1)
        return Num(0)

    def simplify(self) -> Expr:
        return Var(self.name)

class Num(Expr):
    def __init__(self, n: float | int) -> None:
        """
        Initializer.  Store an instance variable called `n`, containing the
        value passed in to the initializer.
        """
        self.n = n

    def __str__(self) -> str:
        return str(self.n)

    def __repr__(self) -> str:
        return f"Num({self.n})"

    def __eq__(self, other: Any) -> bool:
        return isinstance(other, Num) and self.n == other.n

    def evaluate(self, mapping: dict[str, int | float]) -> int | float:
        return self.n

    def deriv(self, var: str) -> Expr:
        return Num(0)

    def simplify(self) -> Expr:
        return Num(self.n)


class BinOp(Expr):
    def __init__(self, left: Any, right: Any) -> None:
        self.left = get_expr(left)
        self.right = get_expr(right)

    def __str__(self) -> str:
        left_str = str(self.left)
        right_str = str(self.right)

        if self.left.precedence < self.precedence:
            left_str = f"({left_str})"

        if (self.right.precedence < self.precedence or
            (self.right.precedence == self.precedence and self.paren_right_on_equal())):
            right_str = f"({right_str})"

        return f"{left_str} {self.operator} {right_str}"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({repr(self.left)}, {repr(self.right)})"

    def operator(self):
        raise NotImplementedError("Expr didn't implement _operator")

    def paren_right_on_equal(self) -> bool:
        return False


class Add(BinOp):
    @property
    def operator(self) -> str:
        return "+"

    def __eq__(self, other: Any) -> bool:
        return (isinstance(other, Add)
                and self.left == other.left
                and self.right == other.right)

    def evaluate(self, mapping: dict[str, int | float]) -> int | float:
        return self.left.evaluate(mapping) + self.right.evaluate(mapping)

    def deriv(self, var: str) -> Expr:
        return self.left.deriv(var) + self.right.deriv(var)

    def simplify(self) -> Expr:
        left_simp = self.left.simplify()
        right_simp = self.right.simplify()

        if isinstance(left_simp, Num) and isinstance(right_simp, Num):
            return Num(left_simp.n + right_simp.n)

        zero = Num(0)
        if left_simp == zero:
            return right_simp
        elif right_simp == zero:
            return left_simp

        return left_simp + right_simp


class Sub(BinOp):
    @property
    def operator(self) -> str:
        return "-"

    def paren_right_on_equal(self) -> bool:
        return True

    def __eq__(self, other: Any) -> bool:
        return (isinstance(other, Sub)
                and self.left == other.left
                and self.right == other.right)

    def evaluate(self, mapping: dict[str, int | float]) -> int | float:
        return self.left.evaluate(mapping) - self.right.evaluate(mapping)

    def deriv(self, var: str) -> Expr:
        return self.left.deriv(var) - self.right.deriv(var)

    def simplify(self) -> Expr:
        left_simp = self.left.simplify()
        right_simp = self.right.simplify()

        if isinstance(left_simp, Num) and isinstance(right_simp, Num):
            return Num(left_simp.n - right_simp.n)

        zero = Num(0)
        if right_simp == zero:
            return left_simp

        return left_simp - right_simp


class Mul(BinOp):
    @property
    def operator(self) -> str:
        return "*"

    def __eq__(self, other: Any) -> bool:
        return (isinstance(other, Mul)
                and self.left == other.left
                and self.right == other.right)

    def evaluate(self, mapping: dict[str, int | float]) -> int | float:
        return self.left.evaluate(mapping) * self.right.evaluate(mapping)

    def deriv(self, var: str) -> Expr:
        return self.left * self.right.deriv(var) + self.right * self.left.deriv(var)

    def simplify(self) -> Expr:
        left_simp = self.left.simplify()
        right_simp = self.right.simplify()

        if isinstance(left_simp, Num) and isinstance(right_simp, Num):
            return Num(left_simp.n * right_simp.n)

        zero = Num(0)
        if left_simp == zero or right_simp == zero:
            return zero

        one = Num(1)
        if left_simp == one:
            return right_simp
        elif right_simp == one:
            return left_simp

        return left_simp * right_simp


class Div(BinOp):
    @property
    def operator(self) -> str:
        return "/"

    def paren_right_on_equal(self) -> bool:
        return True

    def __eq__(self, other: Any) -> bool:
        return (isinstance(other, Div)
                and self.left == other.left
                and self.right == other.right)

    def evaluate(self, mapping: dict[str, int | float]) -> int | float:
        return self.left.evaluate(mapping) / self.right.evaluate(mapping)

    def deriv(self, var: str) -> Expr:
        return (self.right * self.left.deriv(var) - self.left * self.right.deriv(var)) / (
            self.right * self.right
        )

    def simplify(self) -> Expr:
        left_simp = self.left.simplify()
        right_simp = self.right.simplify()

        if isinstance(left_simp, Num) and isinstance(right_simp, Num):
            return Num(left_simp.n / right_simp.n)

        zero = Num(0)
        if left_simp == zero:
            return zero

        if right_simp == Num(1):
            return left_simp

        return left_simp / right_simp


class SymbolicEvaluationError(Exception):
    """
    An expression indicating that something has gone wrong when evaluating a
    symbolic algebra expression.
    """
    pass


def get_expr(expr: Any) -> Expr:
    if type(expr) == int or type(expr) == float:
        return Num(expr)
    elif type(expr) == str:
        return Var(expr)
    else:
        return expr

def try_int(token: str) -> int | None:
    try:
        return int(token)
    except ValueError:
        return None

def try_float(token: str) -> float | None:
    try:
        return float(token)
    except ValueError:
        return None

def parse(tokens: list[str]) -> Expr:
    def parse_expression(index: int) -> tuple[Expr, int]:
        token = tokens[index]

        if token in ascii_letters:
            return Var(token), index + 1

        int_value = try_int(token)
        if int_value is not None:
            return Num(int_value), index + 1

        f_value = try_float(token)
        if f_value is not None:
            return Num(f_value), index + 1

        first, next_idx = parse_expression(index + 1)
        op = tokens[next_idx]
        second, next_idx = parse_expression(next_idx + 1)

        result = None
        if op == "+":
            result = first + second
        elif op == "-":
            result = first - second
        elif op == "*":
            result = first * second
        elif op == "/":
            result = first / second

        return result, next_idx + 1

    parsed_expression, next_index = parse_expression(0)
    return parsed_expression

def tokenize(expr: str) -> list[str]:
    tokens = []
    current = ""
    prev = None   # previous non-space character

    for ch in expr:
        if ch.isspace():
            continue

        if ch in "+-*/()":
            # check if '-' begins a negative number
            if ch == "-":
                if prev in (None, "+", "-", "*", "/", "("):
                    # unary minus → part of number token
                    current += ch
                    prev = ch
                    continue

            # otherwise it's an operator or parenthesis
            if current:
                tokens.append(current)
                current = ""

            tokens.append(ch)
            prev = ch

        else:
            current += ch
            prev = ch

    if current:
        tokens.append(current)

    return tokens

def make_expression(input: str) -> Expr:
    return parse(tokenize(input))

if __name__ == "__main__":
    input = "(0 + x)"

    tokens = tokenize(input)
    # print(tokens)

    expr = parse(tokens)
    print(repr(expr))

