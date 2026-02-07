# x = [100, 200, 300, 400]
# y = [9, 8, 7, 6]
# z = [3, 5, 8, 7]

# print(zip(x, y, z))

# for element in zip(x, y, z):
#     print(element)

# for x_value, y_value in zip(x, y):
#     print(x_value + y_value)

# def subtract_lists(list1, list2):
#     assert len(list1) == len(list2)
#     out = []
#     for i, j in zip(list1, list2):
#         out.append(i - j)
#     return out
#
# print(subtract_lists(x, y))

# y = [2, 4, 6, 8, 10]
# squares = [x**2 for x in y]
# print(squares)


# x = [-3, 5, 6, -8]
# out = []
# for val in x:
#     if val < 0:
#         out.append(-val)
#
# print(out)
# print([-val for val in x if val < 0])


# x = [100, 200, 300, 400]
# y = [9, 8, 7, 6]
#
# def subtract_lists(list1, list2):
#     assert len(list1) == len(list2)
#     return [i - j for i, j in zip(list1, list2)]
# print(subtract_lists(x, y))


