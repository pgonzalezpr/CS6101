# Sleeping Bag Constants:
HORIZONTAL = "H"
VERTICAL = "V"
OFFSETS = {
    HORIZONTAL: [(0, 0), (0, 1), (0, 2)],
    VERTICAL: [(0, 0), (1, 0), (2, 0)]
}

def pack(tent_size, missing_squares):
    """
    Attempt to cover all available spaces in a rectangular tent grid
    using 3x1 sleeping bags placed either horizontally or vertically without
    overlapping missing squares.

    Args:
        tent_size (tuple[int, int]): (rows, cols) giving the dimensions of the tent.

        missing_squares (set[tuple[int, int]]):
            A set of (row, col) coordinates representing squares that
            cannot be occupied (e.g., rocks, sleeping bags).

    Returns:
        list[dict] | None:
            If a complete packing is possible, returns a list of sleeping
            bag placements, where each placement is a dictionary with:
                - "anchor": (row, col) — the top-left coordinate of the bag
                - "orientation": either "H" (horizontal) or "V" (vertical)
            Returns None if no valid configuration exists.
    """
    raise NotImplementedError()





################# TESTING FUNCTIONS

def print_tent(tent_size, result):
    import pprint
    grid = [[" X " for _ in range(tent_size[1])] for _ in range(tent_size[0])]
    print(f"Solution for {tent_size=} ({result = })")
    for i, bag in enumerate(result):
        row, col = bag["anchor"]
        val = f'{bag["orientation"]}{i} '
        for r, c in ((row + dr, col + dc) for dr, dc in OFFSETS[bag["orientation"]]):
            grid[r][c] = val[:3]


    pprint.pp(grid)

def check_solution(tent_size, missing_squares, result):
    all_squares = set((r, c) for r in range(tent_size[0]) for c in range(tent_size[1]))
    all_squares -= missing_squares
    for bag in result:
        row, col = bag["anchor"]
        bag_squares = {(row + dr, col + dc) for dr, dc in OFFSETS[bag["orientation"]]}
        for sq in bag_squares:
            if sq not in all_squares:
                assert False, f"{sq} not in remaining squares for {tent_size=} {missing_squares=} {result=}"

            all_squares.remove(sq)

    assert len(all_squares) == 0, f"Expected no remaining squares for {tent_size=} {missing_squares=} {result=} but found\n {all_squares=}"

def test_pack_solvable_1():
    tent_size = (1, 3)
    missing_squares = set()
    result = pack(tent_size, set(missing_squares))
    expected_len = 1
    assert len(result) == expected_len, f"Expected solution of {expected_len}, got {len(result)=}"
    check_solution(tent_size, missing_squares, result)


def test_pack_solvable_2():
    tent_size = (3, 3)
    missing_squares = set()
    result = pack(tent_size, set(missing_squares))
    expected_len = 3
    assert len(result) == expected_len, f"Expected solution of {expected_len}, got {len(result)=}"
    check_solution(tent_size, missing_squares, result)


def test_pack_solvable_3():
    tent_size = (5, 5)
    missing_squares = {(2, 2)}
    result = pack(tent_size, set(missing_squares))
    expected_len = 8
    assert len(result) == expected_len, f"Expected solution of {expected_len}, got {len(result)=}"
    check_solution(tent_size, missing_squares, result)


def test_pack_unsolvable_4():
    tent_size = (2, 5)
    missing_squares = {(0, 4)}
    result = pack(tent_size, set(missing_squares))
    assert result is None, f"Expected no solution, got {result=}"


def test_pack_solvable_5():
    tent_size = (6, 5)
    missing_squares = {(3, 2), (0, 4), (3, 0)}
    result = pack(tent_size, set(missing_squares))
    expected_len = 9
    assert len(result) == expected_len, f"Expected solution of {expected_len}, got {len(result)=}"
    check_solution(tent_size, missing_squares, result)


def test_pack_solvable_6():
    tent_size = (6, 6)
    missing_squares = set()
    result = pack(tent_size, set(missing_squares))
    expected_len = 12
    assert len(result) == expected_len, f"Expected solution of {expected_len}, got {len(result)=}"
    check_solution(tent_size, missing_squares, result)


def test_pack_solvable_7():
    tent_size = (7, 9)
    missing_squares = {(4, 3), (5, 4), (2, 0), (4, 2), (2, 2), (4, 7)}
    result = pack(tent_size, set(missing_squares))
    expected_len = 19
    assert len(result) == expected_len, f"Expected solution of {expected_len}, got {len(result)=}"
    check_solution(tent_size, missing_squares, result)


def test_pack_unsolvable_8():
    tent_size = (9, 10)
    missing_squares = {(7, 6)}
    result = pack(tent_size, set(missing_squares))
    assert result is None, f"Expected no solution, got {result=}"


def test_pack_solvable_9():
    tent_size = (7, 8)
    missing_squares = {(0, 7), (2, 2), (5, 4), (5, 0), (3, 6)}
    result = pack(tent_size, set(missing_squares))
    expected_len = 17
    assert len(result) == expected_len, f"Expected solution of {expected_len}, got {len(result)=}"
    check_solution(tent_size, missing_squares, result)


def test_pack_unsolvable_10():
    tent_size = (8, 8)
    missing_squares = {(2, 4), (0, 4), (5, 0), (5, 2)}
    result = pack(tent_size, set(missing_squares))
    assert result is None, f"Expected no solution, got {result=}"



if __name__ == "__main__":
    pass
    # can also run pytest rec.py

    # example
    # tent_size = (3, 6)
    # missing_squares = {(2, 1),(0, 4),(1, 4)}
    # result = pack(tent_size, missing_squares)
    # print_tent(tent_size, result)

    # print_tent((3,3), pack((3,3), set()))


    # alternative to running pytest:
    # import time
    # start = time.time()
    # test_pack_solvable_1()
    # test_pack_solvable_2()
    # test_pack_solvable_3()
    # test_pack_unsolvable_4()
    # test_pack_solvable_5()
    # test_pack_solvable_6()
    # test_pack_solvable_7()
    # test_pack_unsolvable_8()
    # test_pack_solvable_9()
    # test_pack_unsolvable_10()
    # end = time.time()
    # print(f"Passed 10 test cases after {end-start} seconds!")



