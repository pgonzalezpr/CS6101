# functions = []
# for i in range(5):
#     def func(x, j=i):
#         return x + j
#     functions.append(func)
#
# for f in functions:
#     print(f(12))


# x = ["baz", 302, 303, 304]
# y = x
#
# x[0] = 342
#
# print(x)
# print(y)


# a = [301, 302, 303]
# b = [a, a, a]
#
# b[0][0] = 304
#
# print(a)
# print(b)


# x = [9, 8, 7, 6, 5, 4, 3, 2]
# print(x[3:6])
# print(x[:4])
# print(x[:-4])
# print(x[5:])
# print(x[-3:])


# x = [[9, 8], [7, 6, 5]]
# y1 = x
# y2 = x[:]
#
# x[0] = 20
# x[1][0] = 30
#
# print(x) # [20, [30, 6, 5]]
# print(y1) # [20, [30, 6, 5]]
# print(y2) # [[9,8], [30, 6, 5]]


# x = [7, 7, 7, 7, 7]
# x.insert(4, 8)
# print(x)


# x = [1, 2, 3]
# x.extend([4, 5])
# print(x)


# x = [1, 2, 3]
# x.append([4, 5])
# print(x)


# x = [6, 8, 9, 7, 1, 2, 4, 5, 0, 3]
# x.pop(1)
# print(x)


# x = [6, 8, 9, 7, 1, 2, 4, 5, 0, 3]
# x.remove(6)
# print(x)


# x = [1, 2, 3, 4, 5, 4, 3, 2, 1]
# x.remove(3)
# print(x) # [1, 2, 4, 5, 4, 3, 2, 1]


# a = [1, 2]
# b = a
# c = b + [3]
# b += [4]
#
# print(a) # [1, 2, 4]
# print(b) # [1, 2, 4]
# print(c) # [1, 2, 3]


# a = [307, [308], [309, 310]]
# c = [[311]]
# a.extend([c[0], c])
# b = c[0]
#
# for elem in a:
#     print(elem)
# print(b)


# c = [0, 1]
# a = [4, 5]
# c.append(a)
# d = [2, 3, c, a]
# c.append(d)
#
# print(f"c: {id(c)}")
# for i in range(len(c)):
#     print(f"c[{i}]: {id(c[i])}")
# print("-----------------")
# print(f"d: {id(d)}")
# for i in range(len(d)):
#     print(f"d[{i}]: {id(d[i])}")


# t = ()
# print(type(t))
#
# t = 6, 1, 0, 1
# print(type(t))
#
# t = 6, 1, 0, 1,
# print(type(t))
#
# t = 6.101,
# print(type(t))
#
# t = (6, 1, 0, 1,)
# print(type(t))


# x = ("baz", [1, 2], (3, 4), 5)
# y = (7, 8)
#
# x[1][0] = 20
# y = x
#
# print(x)
# print(y)


