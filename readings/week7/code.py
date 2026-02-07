def factorial_recursive(n):
    if n == 0:
        return 1
    else:
        return n * factorial_recursive(n - 1)

def factorial_iterative(n):
    out = 1
    for i in range(1, n + 1):
        out *= i
    return out

# print(factorial_iterative(-1))    1
# print(factorial_recursive(-1))    RecursionError

def sum_list_iterative(x):
    sum_so_far = 0
    for num in x:
        sum_so_far += num
    return sum_so_far

def sum_list_recursive(x):
    if not x:
        return 0
    else:
        return x[0] + sum_list_recursive(x[1:])

def sum_list_recursive_2(x):
    print(x)
    if not x:
        return 0
    else:
        m = len(x) // 2
        return sum_list_recursive_2(x[0:m]) + sum_list_recursive_2(x[m:])

# print(sum_list_recursive_2([1]))    # RecursionError

def sum_list_helper(x):
    def sum_helper(sum_so_far, lst):
        if not lst:
            return sum_so_far
        else:
            return sum_helper(sum_so_far + lst[0], lst[1:])
    return sum_helper(0, x)

# print(sum_list_helper([1, 2, 3]))

def sum_list_helper_2(x, sum_so_far = 0):
    if not x:
        return sum_so_far
    else:
        return sum_list_helper_2(x[1:], sum_so_far + x[0])

# print(sum_list_helper_2([1, 2, 3]))


def sum_nested_iterative(original_x):
    """
    >>> sum_nested_iterative([[1, 2], [3, [4, 5]], [[[[[6]]]]])
    21
    """
    sum_so_far = 0
    agenda = [original_x]
    while agenda:
        x = agenda.pop(-1)
        if not x:
            sum_so_far += 0
        elif isinstance(x[0], list):
            agenda.append(x[0])
            agenda.append(x[1:])
        else:
            sum_so_far += x[0]
            agenda.append(x[1:])
    return sum_so_far

# print(sum_nested_iterative([[1, 2], [3, [4, 5]], [[[[[6]]]]]]))


def list_range(start, stop, step=1):
    assert step >= 1
    out = []
    current = start
    while current < stop:
        out.append(current)
        current += step
    return out

# for i in list_range(1, 1_000_000_000_000_000, 1): # Too slow!
#     if i > 100:
#         break
#     print(i**2)


def gen_range(star, stop, step=1):
    assert step >= 1
    current = star
    while current < stop:
        yield current
        current += step


# g = gen_range(0, 1_000_000_000_000_000, 1)

# print(g)
# print(next(g))
# print(next(g))
# print(next(g))

# for i in gen_range(0, 1_000_000_000_000_000, 1):
#     if i > 100:
#         break
#     print(i**2)


def negate_elements(x):
    out = []
    for val in x:
        out.append(-val)
    return out

def gen_negate_elements(x):
    yield from (-val for val in x)

# for x in gen_negate_elements([2, -3, -4, 1]):
#     print(x)


import math

def sine(period):
    n = 0
    while True:
        yield round(math.sin(n * 2 * math.pi / period), 6)
        n = (n + 1) % period

# for x in sine(5):
#     print(x)


def all_values(tree):
    if not tree:
        yield
        return
    yield tree[0]
    for child in tree[1:]:
        yield from all_values(child)

tree1 = [13, [7], [8, [99], [16, [77]], [42]]]

for node in all_values(tree1):
    print(node)