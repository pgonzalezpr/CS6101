x = "dog"

class A:
    x = "cat"

class B(A):
    x = "ferret"
    def __init__(self):
        self.x = x

class C(B):
    x = "fish"
    def __init__(self):
        pass

# print(A.x)
# print(B.x)

# b = B()
# print(b.x)

# print(C.x)
c = C()
print(c.x)