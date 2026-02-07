"""
6.101 Lab:
LISP Interpreter Part 1
"""

#!/usr/bin/env python3


from typing import List, Union # optional import
# import pprint  # optional import
import doctest
import os
import sys

from scheme_utils import (
    number_or_symbol,
    SchemeEvaluationError,
    SchemeNameError,
    # SchemeSyntaxError, # uncomment in LISP part 2!
    SchemeREPL,
)
sys.setrecursionlimit(20_000)
# NO ADDITIONAL IMPORTS!

####################################################################
# region                  Tokenization
####################################################################

def tokenize(source: str) -> list[str]:
    r"""
    Takes source, a string, and returns a list of individual token strings.
    Ignores comments and whitespace.

    >>> tokenize(' + ')
    ['+']
    >>> tokenize('-867.5309')
    ['-867.5309']
    >>> s = "((parse   these \n tokens) ;but ignore comments\n here );)"
    >>> tokenize(s)
    ['(', '(', 'parse', 'these', 'tokens', ')', 'here', ')']
    """
    tokens = []
    current = ""
    is_comment = False

    for ch in source:
        # Inside comment → ignore until newline
        if is_comment:
            if ch == "\n":
                is_comment = False
            continue

        # Start of comment
        if ch == ";":
            is_comment = True
            continue

        # Whitespace ends a token
        if ch.isspace():
            if current:
                tokens.append(current)
                current = ""
            continue

        # Parentheses are standalone tokens
        if ch in "()":
            if current:
                tokens.append(current)
                current = ""
            tokens.append(ch)
            continue

        # Normal character → append to current token
        current += ch

    # Final token
    if current:
        tokens.append(current)

    return tokens

Symbol = Union[int | float | str]
Expression = List[Union[Symbol, "Expression"]]

# endregion
####################################################################
# region                  Parsing
####################################################################

def parse(tokens: list[str]) -> Symbol | Expression:
    """
    Parses a list of token strings and outputs a tree-like representation where:
        * symbols are represented as Python strings
        * numbers are represented as Python ints or floats
        * S-expressions are represented as Python lists

    Hint: Make use of number_or_symbol imported from scheme_utils

    >>> parse(['+'])
    '+'
    >>> parse(['-867.5309'])
    -867.5309
    >>> parse(['(', '(', 'parse', 'these', 'tokens', ')', 'here', ')'])
    [['parse', 'these', 'tokens'], 'here']
    """

    def parse_expression(start):
        result = []
        i = start + 1  # skip the opening '('

        while tokens[i] != ")":
            token = tokens[i]

            if token == "(":
                subexpr, consumed = parse_expression(i)
                result.append(subexpr)
                i += consumed
            else:
                result.append(number_or_symbol(token))
                i += 1

        return result, (i - start + 1)  # total tokens consumed

    # Top-level expression
    first = tokens[0]
    return parse_expression(0)[0] if first == "(" else number_or_symbol(first)


# endregion
####################################################################
# region                       Evaluation
####################################################################

def evaluate(tree: Symbol | Expression, frame: "Frame" = None):
    """
    Evaluate a parsed Scheme expression using the given environment frame.
    """

    if frame is None:
        frame = make_initial_frame()

    # ----------------------------------------------------------------------
    # 1. Literals: numbers evaluate to themselves
    # ----------------------------------------------------------------------
    if isinstance(tree, (int, float)):
        return tree

    # ----------------------------------------------------------------------
    # 2. Symbols (variable references)
    # ----------------------------------------------------------------------
    if isinstance(tree, str):
        return frame.lookup(tree)

    # ----------------------------------------------------------------------
    # 3. Lists (S-expressions)
    # ----------------------------------------------------------------------
    if isinstance(tree, list):
        if not tree:
            raise SchemeEvaluationError("Cannot evaluate an empty list")

        first = tree[0]

        # ------------------------------------------------------------
        # 3A. Special forms (do NOT evaluate all arguments)
        # ------------------------------------------------------------
        if first == "define":
            if len(tree) != 3:
                raise SchemeEvaluationError("define requires exactly 2 arguments")

            name = tree[1]
            if not (isinstance(name, list) or isinstance(name, str)):
                raise SchemeEvaluationError("First argument to define must be a symbol")

            if isinstance(name, list):
                value = Function(name[1:], tree[2], frame)
                frame.bind(name[0], value)
            else:
                value = evaluate(tree[2], frame)
                frame.bind(name, value)
            return value

        if first == "lambda":
            if len(tree) != 3:
                raise SchemeEvaluationError("lambda requires exactly 2 arguments")

            params = tree[1]
            if not isinstance(params, list):
                raise SchemeEvaluationError("First lambda argument must be a list")

            body = tree[2]
            if not isinstance(params, list):
                raise SchemeEvaluationError("Second lambda argument must be an expression")

            return Function(params, body, frame)


        # ------------------------------------------------------------
        # 3B. Function call: evaluate operator and operands
        # ------------------------------------------------------------
        # Evaluate the operator
        func = evaluate(first, frame)

        if not callable(func):
            raise SchemeEvaluationError(f"{first} is not a function")

        # Evaluate operands
        args = [evaluate(arg, frame) for arg in tree[1:]]

        if isinstance(func, Function):
            params = func.params
            if len(params) != len(args):
                raise SchemeEvaluationError(f"{func} requires {len(params)} arguments")

            new_frame = Frame(parent=func.parent_frame)
            for param, arg in zip(func.params, args):
                new_frame.bind(param, arg)

            return evaluate(func.body, new_frame)
        else:
            return func(*args)

    # ----------------------------------------------------------------------
    # 4. Anything else is invalid syntax
    # ----------------------------------------------------------------------
    raise SchemeEvaluationError(f"Invalid expression: {tree}")



# endregion
####################################################################
# region                      Built-ins
####################################################################

def builtin_mul(*args):
    """
    Computes the product of two or more evaluated numeric args.
    >>> builtin_mul(1, 2)
    2
    >>> builtin_mul(1, 2, -3)
    -6
    """
    if len(args) == 2:
        return args[0] * args[1]

    first_num, *rest_nums = args
    return first_num * builtin_mul(*rest_nums)

def bultin_sub(*args):
    if len(args) == 2:
        return args[0] - args[1]

    first_num, *rest_nums = args
    return first_num - sum(rest_nums)

def builtin_div(*args):
    if len(args) == 2:
        return args[0] / args[1]

    first_num, second_num, *rest = args
    return builtin_div(first_num / second_num, *rest)


SCHEME_BUILTINS = {
    "+": lambda *args: sum(args),
    "*": builtin_mul,
    "-": bultin_sub,
    "/": builtin_div,
}


# endregion
####################################################################
# region                       Frames
####################################################################

class Frame:
    def __init__(self, parent=None):
        self.names = {}
        self.parent = parent

    def __str__(self):
        return f"(Names:\n{self.names}\nParent:\n{self.parent})"

    def __iter__(self):
        yield from self.names

    def bind(self, name, value):
        self.names[name] = value

    def lookup(self, name):
        if name in self.names:
            return self.names[name]
        elif self.parent is None:
            raise SchemeNameError(f"Undefined symbol: {name}")
        else:
            return self.parent.lookup(name)


def make_initial_frame():
    builtin_frame = Frame()
    for name, value in SCHEME_BUILTINS.items():
        builtin_frame.bind(name, value)
    return Frame(builtin_frame)


# endregion
####################################################################
# region                       Frames
####################################################################

class Function:
    def __init__(self, params, body, parent_frame):
        self.params = params
        self.body = body
        self.parent_frame = parent_frame

    def __call__(self, *args):
        pass


# endregion
####################################################################
# region                       REPL
####################################################################

if __name__ == "__main__":
    run_doctest = True
    run_repl = True

    if run_doctest:
        _doctest_flags = doctest.NORMALIZE_WHITESPACE | doctest.ELLIPSIS
        doctest.run_docstring_examples(tokenize, globals(), optionflags=_doctest_flags)
        #doctest.testmod(optionflags=_doctest_flags)  # runs ALL doctests

    if run_repl:
        sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
        SchemeREPL(sys.modules[__name__], verbose=True, repl_frame=make_initial_frame()).cmdloop()

# endregion

    # frame = make_initial_frame()
    # evaluate(["define", "x", 5], frame)
    # result = evaluate(["define", "x2", ["*", "x", "x"]], frame)
    # print(result)
