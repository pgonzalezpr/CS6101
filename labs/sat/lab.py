"""
6.101 Lab:
SAT Solver
"""

#!/usr/bin/env python3

# import typing  # optional import
# import pprint  # optional import
import doctest
import sys

sys.setrecursionlimit(10_000)
# NO ADDITIONAL IMPORTS

Literal = tuple[str, bool]
Clause = list[Literal]
Formula = list[Clause]

def update_formula(formula: Formula, assignment: Literal) -> Formula | None:
    """
    Efficiently simplify a CNF formula given an assignment.
    Returns None if a contradiction is detected.

    Does *not* deep-copy the entire formula — only rebuilds the clauses
    that contain the assigned variable.
    """
    variable, value = assignment
    new_formula: Formula = []

    for clause in formula:
        # Clause satisfied → skip
        if any(lit[0] == variable and lit[1] == value for lit in clause):
            continue

        # Remove the negated literal (if present)
        new_clause = [
            lit for lit in clause if not (lit[0] == variable and lit[1] != value)
        ]

        # If clause becomes empty → contradiction
        if not new_clause:
            return None

        new_formula.append(new_clause)

    return new_formula


def satisfying_assignment(formula: Formula) -> dict[str, bool] | None:
    """
    Find a satisfying assignment for a given CNF formula using a
    DPLL-style algorithm with early contradiction detection and
    efficient updates.

    Returns:
        dict[str, bool]: A satisfying assignment, or None if unsatisfiable.

    The formula is not mutated.
    """
    # Base cases
    if not formula:
        return {}
    if formula == [[]]:
        return None

    # Unit propagation with early contradiction detection
    result = {}
    changed = True
    while changed:
        changed = False
        for clause in formula:
            if len(clause) == 1:
                literal = clause[0]
                variable, value = literal

                # Conflict with previous assignment → unsatisfiable
                if variable in result:
                    if result[variable] != value:
                        return None
                    continue

                result[variable] = value
                formula = update_formula(formula, literal)

                # Contradiction in simplification
                if formula is None:
                    return None
                if not formula:  # all satisfied
                    return result

                changed = True
                break  # restart scanning (since formula changed)

    # Choose a branching literal (first one)
    variable, value = formula[0][0]

    # Try assigning True/False and recurse
    for branch_value in (value, not value):
        literal = (variable, branch_value)
        new_formula = update_formula(formula, literal)
        if new_formula is None:
            continue  # immediate contradiction, skip branch
        rest = satisfying_assignment(new_formula)
        if rest is not None:
            return result | {variable: branch_value} | rest

    # No satisfying assignment
    return None


def boolify_scheduling_problem(student_preferences, room_capacities):
    """
    Convert a quiz-room-scheduling problem into a Boolean formula.

    student_preferences: a dictionary mapping a student name (string) to a set
                         of room names (strings) that work for that student

    room_capacities: a dictionary mapping each room name to a positive integer
                     for how many students can fit in that room

    Returns: a CNF formula encoding the scheduling problem which can serve as
        an input to satisfying_assignment, as per the lab write-up

    We assume no student or room names contain underscores. This function
    should not mutate its inputs.
    """
    raise NotImplementedError


if __name__ == "__main__":
    # _doctest_flags = doctest.NORMALIZE_WHITESPACE | doctest.ELLIPSIS
    # doctest.testmod(optionflags=_doctest_flags)

    rule1 = [
        [("maxg", True), ("hope", True), ("bruce", True), ("rob", True), ("tim", True)]
    ]

    rule2 = [
        [("maxg", False), ("hope", False)],
        [("maxg", False), ("bruce", False)],
        [("maxg", False), ("rob", False)],
        [("maxg", False), ("tim", False)],
        [("hope", False), ("bruce", False)],
        [("hope", False), ("rob", False)],
        [("hope", False), ("tim", False)],
        [("bruce", False), ("rob", False)],
        [("bruce", False), ("tim", False)],
        [("rob", False), ("tim", False)],
    ]

    rule3 = [
        [("chocolate", False), ("vanilla", False), ("pickles", False)],
        [("chocolate", True), ("vanilla", True)],
        [("chocolate", True), ("pickles", True)],
        [("vanilla", True), ("pickles", True)],
    ]

    rule4 = [
        [("maxg", False), ("pickles", True)],
        [("maxg", False), ("chocolate", False)],
        [("maxg", False), ("vanilla", False)],
    ]

    rule5 = [[("bruce", False), ("rob", True)], [("rob", False), ("bruce", True)]]

    rule6 = [
        [("hope", False), ("chocolate", True)],
        [("hope", False), ("vanilla", True)],
        [("hope", False), ("pickles", True)],
    ]

    rules = rule1 + rule2 + rule3 + rule4 + rule5 + rule6

    print(satisfying_assignment(rules))
