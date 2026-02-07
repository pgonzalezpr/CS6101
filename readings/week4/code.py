def find_path(graph_dict, start, goal_test):
    if goal_test(start):
        return (start,)

    agenda = [(start,)]
    visited = {start}

    while agenda:
        this_path = agenda.pop()
        last_state = this_path[-1]

        for neighbour in graph_dict.get(last_state, []):
            if neighbour not in visited:
                new_path = this_path + (neighbour,)

                if goal_test(neighbour):
                    return new_path

                agenda.append(new_path)
                visited.add(neighbour)

    return None

def find_path_func(neighbors_function, start, goal_test):
    if goal_test(start):
        return (start,)

    agenda = [(start,)]
    visited = {start}

    while agenda:
        this_path = agenda.pop()
        last_state = this_path[-1]

        for neighbour in neighbors_function(last_state):
            if neighbour not in visited:
                new_path = this_path + (neighbour,)

                if goal_test(neighbour):
                    return new_path

                agenda.append(new_path)
                visited.add(neighbour)

    return None

if __name__ == '__main__':
    test_graph = {
         13: [77, 43, 0],
         77: [-32, 28],
        -32: [215],
         28: [42],
        215: [-32, 42],
         42: [215],
          0: [108],
    }

    print(find_path(test_graph, 13, lambda state: state == -32)) # (13, 77, -32)
    print(find_path(test_graph, 13, lambda state: -32)) # (13,)
    # print(find_path(test_graph, 13, -32)) #error
    print(find_path(test_graph, 0, lambda x: x == 215)) # None