def all_caps_list(words):
    return [w.upper() for w in words]

def all_caps_list_recursive(words):
    if len(words) == 1:
        return words[0].upper()
    else:
        return [words[0].upper()] + all_caps_list_recursive(words[1:])


# for j in range(5):
#     print('hello', j)

def repeat_n_times(n, func):
    if n == 0:
        return
    func(n)
    repeat_n_times(n - 1, func)

# repeat_n_times(20, lambda i: print('hello', i))


class Bank:
    def __init__(self):
        self.accounts = {}

    def balance_of(self, account):
        return self.accounts.get(account, 0)

    def deposit(self, account, amount):
        self.accounts[account] = self.balance_of(account) + amount

# b = Bank()
# b.deposit('Steve', 3)
# b.deposit('Magdalena', 4)
# b.deposit('Steve', 5)
# print(b.balance_of('Steve'))
# print(b.balance_of('Magdalena'))


def bank():
    accounts = {}

    def balance_of(account):
        return accounts.get(account, 0)

    def deposit(account, amount):
        accounts[account] = balance_of(account) + amount

    return balance_of, deposit

# balance_of, deposit = bank()
# deposit('Steve', 3)
# deposit('Magdalena', 4)
# deposit('Steve', 5)
# print(balance_of('Steve'))
# print(balance_of('Magdalena'))


def counter():
    tally = 0

    def increment():
        nonlocal tally
        tally += 1
        return tally

    return increment

# inc = counter()
# inc()
# inc()

# def factorial(n):
#     cache = {}
#
#     def _actual_factorial(n):
#         if n not in cache:
#             if n < 2:
#                 cache[n] = 1
#             else:
#                 cache[n] = n * factorial(n - 1)
#         return cache[n]
#     return _actual_factorial(n)
#
#
# def fib(n):
#     cache = {}
#
#     def _actual_fib(n):
#         if n not in cache:
#             if n < 2:
#                 cache[n] = n
#             else:
#                 cache[n] = _actual_fib(n - 2) + _actual_fib(n - 1)
#         return cache[n]
#     return _actual_fib(n)


class MemoizedFunction:
    def __init__(self, func):
        self.func = func
        self.cache = {}

    def __call__(self, *args):
        if args not in self.cache:
            self.cache[args] = self.func(*args)
        return self.cache[args]

# def fib(n):
#     if n < 2:
#         return n
#     return fib(n-1) + fib(n-2)

# fib = MemoizedFunction(fib)
# print(fib(100))


def memoize(func):
    cache = {}

    def _mfunc(*args):
        if args not in cache:
            cache[args] = func(*args)
        return cache[args]

    return _mfunc

# fib = memoize(fib)
# print(fib(100))

@memoize
def fib(n):
    if n < 2:
        return n
    return fib(n-1) + fib(n-2)

# print(fib(100))
