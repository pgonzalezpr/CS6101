"""
6.101 Lab:
LISP Interpreter Part 2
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
    SchemeSyntaxError,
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
        if tokens[start] != "(":
            raise SchemeSyntaxError("Incomplete parenthesis")

        i = start + 1  # skip the opening '('
        result = []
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

    # Syntax check: balanced parentheses
    balance = 0
    for token in tokens:
        if token == "(":
            balance += 1
        elif token == ")":
            balance -= 1
        if balance < 0:
            raise SchemeSyntaxError("Incomplete parenthesis")
    if balance != 0:
        raise SchemeSyntaxError("Incomplete parenthesis")

    # Top-level expression
    if len(tokens) == 1:
        return number_or_symbol(tokens[0])

    result, consumed = parse_expression(0)
    if consumed != len(tokens):
        raise SchemeSyntaxError("Incomplete parenthesis")
    return result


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
            return frame.lookup("()")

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

        if first == "if":
            if len(tree) != 4:
                raise SchemeEvaluationError("if requires exactly 4 arguments")
            pred = evaluate(tree[1], frame)
            if pred:
                return evaluate(tree[2], frame)
            return evaluate(tree[3], frame)

        if first == "and":
            for expr in tree[1:]:
                if not evaluate(expr, frame):
                    return False
            return True

        if first == "or":
            for expr in tree[1:]:
                if evaluate(expr, frame):
                    return True
            return False

        if first == "del":
            if len(tree) != 2:
                raise SchemeEvaluationError("del requires exactly 2 arguments")
            if not isinstance(tree[1], str):
                raise SchemeEvaluationError("del first argument must be a symbol")
            return frame.unbind(tree[1])

        if first == "let":
            if len(tree) != 3:
                raise SchemeEvaluationError("let requires exactly 3 arguments")
            variables = tree[1]
            if not isinstance(variables, list):
                raise SchemeEvaluationError("let first argument must be a list")

            new_frame = Frame(frame)
            for var in variables:
                if not isinstance(var, list) or len(var) != 2:
                    raise SchemeEvaluationError("let variable must be a list of size 2")

                name = var[0]
                if not isinstance(name, str):
                    raise SchemeEvaluationError("let variable name must be a symbol")

                value = evaluate(var[1], frame)
                new_frame.bind(name, value)

            return evaluate(tree[2], new_frame)

        if first == "set!":
            if len(tree) != 3:
                raise SchemeEvaluationError("set requires exactly 3 arguments")

            var = tree[1]
            if not isinstance(var, str):
                raise SchemeEvaluationError("set first argument must be a symbol")

            return frame.update(var, evaluate(tree[2], frame))


        # ------------------------------------------------------------
        # 3B. Function call: evaluate operator and operands
        # ------------------------------------------------------------
        # Evaluate the operator
        func = evaluate(first, frame)

        if not callable(func):
            raise SchemeEvaluationError(f"{func} is not a function")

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
            try:
                return func(*args)
            except TypeError:
                raise SchemeEvaluationError(f"Invalid operand for function: {func}")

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


def apply_comparison(arg1, arg2, operator):
    if operator == "==":
        return arg1 == arg2
    elif operator == "<":
        return arg1 < arg2
    elif operator == ">":
        return arg1 > arg2
    elif operator == "<=":
        return arg1 <= arg2
    elif operator == ">=":
        return arg1 >= arg2
    raise SchemeEvaluationError(f"Undefined operator: {operator}")


def apply_comparison_to_series(operator, *args):
    for i in range(len(args) - 1):
        if not apply_comparison(args[i], args[i + 1], operator):
            return False
    return True


def builtin_equal(*args):
    return apply_comparison_to_series("==", *args)


def builtin_greater_than(*args):
    return apply_comparison_to_series(">", *args)


def builtin_greater_than_or_equal(*args):
    return apply_comparison_to_series(">=", *args)


def builtin_less_than(*args):
    return apply_comparison_to_series("<", *args)


def builtin_less_than_or_equal(*args):
    return apply_comparison_to_series("<=", *args)


def builtin_not(*args):
    if len(args) != 1:
        raise SchemeEvaluationError("Not function requires exactly 1 argument")
    return not args[0]


def builtin_cons(*args):
    if len(args) != 2:
        raise SchemeEvaluationError("Cons function requires exactly 2 arguments")
    return Pair(args[0], args[1])


def retrieve_cons_element(element, *args):
    """Retrieve the car or cdr of a Pair."""
    if len(args) != 1:
        raise SchemeEvaluationError(
            "cons accessor functions require exactly 1 argument"
        )

    pair = args[0]

    if not isinstance(pair, Pair):
        raise SchemeEvaluationError("car/cdr require a cons cell")

    if element == "car":
        return pair.car
    elif element == "cdr":
        return pair.cdr

    raise SchemeEvaluationError(f"Unrecognized cons accessor: {element}")


def builtin_car(*args):
    return retrieve_cons_element("car", *args)


def builtin_cdr(*args):
    return retrieve_cons_element("cdr", *args)


def builtin_list(*args):
    """Builds a proper list from Python args."""
    result = EmptyLinkedList()
    # Build list from right to left, like Scheme's list constructor
    for arg in reversed(args):
        result = Pair(arg, result)
    return result


def builtin_is_list(*args):
    if len(args) != 1:
        raise SchemeEvaluationError("List is_list function requires exactly 1 argument")
    arg = args[0]
    if isinstance(arg, EmptyLinkedList):
        return SCHEME_BUILTINS["#t"]
    elif isinstance(arg, Pair):
        return builtin_is_list(arg.cdr)
    else:
        return SCHEME_BUILTINS["#f"]


def builtin_list_len(*args):
    """Return the length of a proper list."""
    if len(args) != 1:
        raise SchemeEvaluationError("list_len requires exactly 1 argument")

    lst = args[0]

    # Must be a proper list
    if builtin_is_list(lst) is SCHEME_BUILTINS["#f"]:
        raise SchemeEvaluationError("list_len requires a proper list")

    count = 0
    while isinstance(lst, Pair):
        count += 1
        lst = lst.cdr
    return count


def builtin_list_ref(*args):
    """Return the element at index in a proper list."""
    if len(args) != 2:
        raise SchemeEvaluationError("list_ref requires exactly 2 arguments")

    lst, index = args
    if not isinstance(index, int) or index < 0:
        raise SchemeEvaluationError("list_ref index must be a non-negative integer")

    if builtin_is_list(lst) is SCHEME_BUILTINS["#t"]:
        # Iteratively advance index steps
        cur = lst
        for _ in range(index):
            if not isinstance(cur, Pair):
                raise SchemeEvaluationError("list_ref index out of range")
            cur = cur.cdr

        if isinstance(cur, Pair):
            return cur.car

        raise SchemeEvaluationError("list_ref index out of range")

    elif isinstance(lst, Pair):
        if index > 0:
            raise SchemeEvaluationError("list_ref index out of range")
        return lst.car

    else:
        raise SchemeEvaluationError("list_ref requires a proper list")


def add_to_list(lst, element):
    """Append an element to the end of a proper list."""
    if not isinstance(lst, Pair):
        # empty list case
        return Pair(element, EmptyLinkedList())

    # build a new list by copying nodes
    return Pair(lst.car, add_to_list(lst.cdr, element))


def builtin_list_append(*args):
    """Append multiple lists; returns a new proper list."""
    result = EmptyLinkedList()

    for lst in args:
        if builtin_is_list(lst) is SCHEME_BUILTINS["#f"]:
            raise SchemeEvaluationError("append requires proper lists")

        # fold elements into result without repeated list_len / list_ref calls
        cur = lst
        while isinstance(cur, Pair):
            result = add_to_list(result, cur.car)
            cur = cur.cdr

    return result



def builtin_begin(*args):
    if len(args) < 1:
        raise SchemeEvaluationError("Begin function requires at least 1 argument")
    return args[-1]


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

    def unbind(self, name):
        if name not in self.names:
            raise SchemeNameError(f"Unrecognized name: {name}")
        return self.names.pop(name)

    def lookup(self, name):
        if name in self.names:
            return self.names[name]
        elif self.parent is None:
            raise SchemeNameError(f"Undefined symbol: {name}")
        else:
            return self.parent.lookup(name)

    def update(self, name, value):
        if name in self.names:
            self.names[name] = value
            return value
        elif self.parent is None:
            raise SchemeNameError(f"Undefined symbol: {name}")
        else:
            return self.parent.update(name, value)


def make_initial_frame():
    builtin_frame = Frame()
    for name, value in SCHEME_BUILTINS.items():
        builtin_frame.bind(name, value)
    return Frame(builtin_frame)


# endregion
####################################################################
# region                       Functions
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
# region                       Pairs
####################################################################

class Pair:
    def __init__(self, car, cdr):
        self.car = car
        self.cdr = cdr
    def __str__(self):
        return f"(cons {str(self.car)} {self.cdr})"


# endregion
####################################################################
# region                       Lists
####################################################################

class EmptyLinkedList:
    def __eq__(self, other):
        return isinstance(other, EmptyLinkedList)
    def __str__(self):
        return "()"


# endregion
####################################################################
# region                       Files
####################################################################

def evaluate_file(filename, frame=None):
    with open(filename, "r", encoding="utf-8") as f:
        content = f.read()
    return evaluate(parse(tokenize(content)), frame=frame)


SCHEME_BUILTINS = {
    "+": lambda *args: sum(args),
    "*": builtin_mul,
    "-": bultin_sub,
    "/": builtin_div,
    "equal?": builtin_equal,
    ">": builtin_greater_than,
    ">=": builtin_greater_than_or_equal,
    "<": builtin_less_than,
    "<=": builtin_less_than_or_equal,
    "not": builtin_not,
    "cons": builtin_cons,
    "car": builtin_car,
    "cdr": builtin_cdr,
    "list": builtin_list,
    "list?": builtin_is_list,
    "length": builtin_list_len,
    "list-ref": builtin_list_ref,
    "append": builtin_list_append,
    "begin": builtin_begin,
    "()": EmptyLinkedList(),
    "#t": True,
    "#f": False
}

# endregion
####################################################################
# region                       REPL
####################################################################

if __name__ == "__main__":
    run_doctest = False
    run_repl = True

    if run_doctest:
        _doctest_flags = doctest.NORMALIZE_WHITESPACE | doctest.ELLIPSIS
        doctest.run_docstring_examples(tokenize, globals(), optionflags=_doctest_flags)
        #doctest.testmod(optionflags=_doctest_flags)  # runs ALL doctests

    frame = make_initial_frame()
    for arg in sys.argv[1:]:
        evaluate_file(arg, frame)

    if run_repl:
        sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
        SchemeREPL(sys.modules[__name__], verbose=True, repl_frame=frame).cmdloop()

# endregion

