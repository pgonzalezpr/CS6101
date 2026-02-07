class Vector2D:
    ndims = 2

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def magnitude(self):
        return (self.x**2 + self.y**2) ** 0.5

v = Vector2D(6, 8)

print(Vector2D.magnitude(v))
print(v.magnitude())

class LinkedList:
    def __init__(self, element, next_node=None):
        self.element = element
        self.next_node = next_node

    def _get_node(self, index):
        if index == 0:
            return self
        elif self.next_node is None:
            raise IndexError('Index out of range!')
        else:
            return self.next_node._get_node(index - 1)

    def __getitem__(self, index):
        return self._get_node(index).element

    def __setitem__(self, index, value):
        self._get_node(index).element = value

    def __len__(self):
        if self.next_node is None:
            return 1
        else:
            return 1 + len(self.next_node)

    def __iter__(self):
        yield self.element
        if self.next_node is not None:
            yield from self.next_node

    def __str__(self):
        return f"LinkedList({self.element}, {self.next_node})"


x = LinkedList(4,
               LinkedList(8,
                          LinkedList(15,
                                      LinkedList(16,
                                                 LinkedList(23, LinkedList(42))))))

print(len(x))
print(x[2])
x[2] = 'cat'
print(x)

for e in x:
    print(e)