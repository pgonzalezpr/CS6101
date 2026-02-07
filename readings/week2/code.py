# x = 500
#
# def foo(y):
#     return x + y
#
# z = foo(307)
#
# print('x: ', x) #500
# print('z: ', z) # 807
# print('foo: ', foo) # <function foo at {address}>
#
# def bar(x):
#     x = 1000
#     return foo(308)
#
# w = bar(349)
#
# print('x: ', x) # 500
# print('w: ', w) # 808



# def square(x):
#     return x * x
# foo = square
# x = [square, foo]
#
# r = square(2)
# print(f'r: {r}, type: {type(r)}') # 4, int
#
# r = foo(0.7)
# print(f'r: {r}, type: {type(r)}') # 0.49, float
#
# r = foo
# print(f'r: {r}, type: {type(r)}') # <function square at {address}>, function
#
# r = x
# print(f'r: {r}, type: {type(r)}') # [funct..., funct...], list
#
# r = foo[1] # error: not subscriptable
#
# r = x[0]
# print(f'r: {r}, type: {type(r)}') # <function square at {address}>, function
#
# r = square() # error: missing argument
#
# r = x[1](3.1)
# print(f'r: {r}, type: {type(r)}') # 9.61, float
#
# r = (square + foo)(7) # error: unsupported + operand



# def apply_n_times(f, n, x):
#     out = x
#     for _ in range(n):
#         out = f(out)
#     return out
#
# def double(y):
#     return y * 2
#
# double_lambda = lambda x: x * 2
#
# print(apply_n_times(double, 4, 3))
# print(apply_n_times(double_lambda, 4, 3))
# print(apply_n_times(lambda x: x * 2, 4, 3))



# functions = []
# for i in range(5):
#     def func(x):
#         return x + i
#     functions.append(func)
#
# for f in functions:
#     print(f(12))


# x = 0
#
# def outer():
#     x = 1
#     def inner():
#         print('inner: ', x)
#     inner()
#     print('outer: ', x)
#
# print('global: ', x)
# outer()
# inner()
# print('gglobal: ', x)



# def add_n(n):
#     def inner(x):
#         return x + n
#     return inner
#
# add1 = add_n(1)
# add2 = add_n(2)
#
# print(add2(3))
# print(add1(7))
# print(add_n(8)(9))



# def make_adder(n):
#     return lambda x: x + n
#
# functions = []
# for i in range(5):
#     functions.append(make_adder(i))
#
# for f in functions:
#     print(f(12))