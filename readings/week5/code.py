import doctest

def sum_list(
        x: list[int]
) -> int:
    """
    Compute the sum of a list of numbers, recursively.

    >>> sum_list([1, 2, 3, 4, 5])
    15
    >>> sum_list([])
    0
    """
    if not x:
        return 0
    else:
        return x[0] + sum_list(x[1:])

def sum_nested(
        x: list[int]
) -> int:
    """
    >>> sum_nested([[1, 2], [3, [4, 5]], [[[[[6]]]]]])
    21
    """
    if not x:
        return 0
    elif isinstance(x[0], list):
        return sum_nested(x[0]) + sum_nested(x[1:])
    else:
        return x[0] + sum_nested(x[1:])

def subsequences(seq):
    """
    Given a tuple or list or other iterable, return a set of tuples
    consisting of all its subsequences.
    A subsequence is a sequence of  elements from seq that are in the same
    order as in  seq but not necessarily adjacent
    >>> sorted(subsequences([4, 2, 3]))
    [(), (2,), (2, 3), (3,), (4,), (4, 2), (4, 2, 3), (4, 3)]
    """
    if not seq:
        return {()}
    else:
        first = seq[0]
        rest = seq[1:]

        rest_seq = subsequences(rest)
        first_seq = {(first,) + sub_seq for sub_seq in rest_seq}

        return first_seq | rest_seq


def number_to_string(
        n: int,
        b: int
) -> str:
    """
    Given an integer n and base b (where 2 <= b <= 10),
    returns n represented as a string in base-b notation,
    without any unnecessary leading zeros.

    >>> number_to_string(-829, 10)
    '-829'
    >>> number_to_string(5, 2)
    '101'
    >>> number_to_string(0, 10)
    '0'
    """
    digits = "0123456789"
    if n < 0:
        return "-" + number_to_string(-n, b)
    if n < b:
        return digits[n]
    else:
        return number_to_string(n // b, b) + digits[n % b]



if __name__ == "__main__":
    doctest.testmod(verbose=True)
