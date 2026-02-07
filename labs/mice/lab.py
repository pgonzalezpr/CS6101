#!/usr/bin/env python3
"""
6.101 Lab:
Mice-sleeper
"""
import copy

# import pprint  # optional import

# NO ADDITIONAL IMPORTS ALLOWED!


def dump(game, all_keys=False):
    """
    Prints a human-readable version of a game (provided as a dictionary)

    By default uses only "board", "dimensions", "state", "visible" keys (used
    by doctests). Setting all_keys=True shows all game keys.
    """
    if all_keys:
        keys = sorted(game)
    else:
        keys = ("board", "dimensions", "state", "visible")
        # Use only default game keys. If you modify this you will need
        # to update the docstrings in other functions!

    for key in keys:
        val = game[key]
        if isinstance(val, list) and val and isinstance(val[0], list):
            print(f"{key}:")
            for inner in val:
                print(f"    {inner}")
        else:
            print(f"{key}:", val)


# 2-D IMPLEMENTATION


def new_game_2d(nrows, ncolumns, num_mice):
    """
    Start a new game.

    Return a game state dictionary, with the 'dimensions', 'state', 'board' and
    'visible' fields adequately initialized.

    Parameters:
       nrows (int): Number of rows
       ncolumns (int): Number of columns
       num_mice (int): The number of mice to be added to the board

    Returns:
       A game state dictionary

    >>> dump(new_game_2d(2, 4, 3))
    board:
        [0, 0, 0, 0]
        [0, 0, 0, 0]
    dimensions: (2, 4)
    state: ongoing
    visible:
        [False, False, False, False]
        [False, False, False, False]
    """

    return {
        'dimensions': (nrows, ncolumns),
        'board': [[0] * ncolumns for _ in range(nrows)],
        'state': 'ongoing',
        'visible': [[False] * ncolumns for _ in range(nrows)],
        'beds': [[False] * ncolumns for _ in range(nrows)],
        'num_mice': num_mice,
        'mice_placed': False,
        'revealed_safe_squares_count': 0
    }

    # return new_game_nd((nrows, ncolumns), num_mice)


def place_mice_2d(game, num_mice, disallowed):
    """
    Add mice to the given game, subject to limitations on where they may be
    placed.  The first num_mice valid locations from an appropriate
    random_coordinates generator should be used.

    Parameters:
       game (dict): game state
       num_mice (int): the number of mice to be added
       disallowed (set): a set of (r, c) locations where mice cannot be placed

    This function works by mutating the given game, and it always returns None

    >>> g = new_game_2d(2, 2, 2)
    >>> place_mice_2d(g, 2, set())
    >>> dump(g)
    board:
        [2, 'm']
        [2, 'm']
    dimensions: (2, 2)
    state: ongoing
    visible:
        [False, False]
        [False, False]

    >>> g = new_game_2d(2, 2, 2)
    >>> place_mice_2d(g, 2, {(0, 1), (1, 0)})
    >>> dump(g)
    board:
        ['m', 2]
        [2, 'm']
    dimensions: (2, 2)
    state: ongoing
    visible:
        [False, False]
        [False, False]
    """
    board = game["board"]
    nrows, ncols = game["dimensions"]
    coordinates = random_coordinates(game["dimensions"])

    placed = 0
    while placed < num_mice:
        r, c = next(coordinates)

        # Skip invalid or occupied spots
        if (r, c) in disallowed or board[r][c] == "m":
            continue

        # Place mouse
        board[r][c] = "m"
        placed += 1

        # Update adjacent cells’ counts
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < nrows and 0 <= nc < ncols and board[nr][nc] != "m":
                    board[nr][nc] += 1

    # place_mice_nd(game, num_mice, disallowed)


def reveal_2d(game, row, col):
    """
    Reveal the cell at (row, col), and, in some cases, recursively reveal its
    neighboring squares.

    Update game['visible'] to reveal (row, col).  Then, if (row, col) has no
    adjacent mice (including diagonally), then recursively reveal its eight
    neighbors.  Return an integer indicating how many new squares were revealed
    in total, including neighbors, and neighbors of neighbors, and so on.

    If this is the first reveal performed in a game, then before performing
    the reveal operation, we add the appropriate number of mice to the game
    (the number given at initialization time).  No mice should be placed in
    the location to be revealed, nor in any of its neighbors.

    The state of the game should be changed to 'lost' when at least one mouse
    is visible on the board, 'won' when all safe squares (squares that do not
    contain a mouse) and no mice are visible, and 'ongoing' otherwise.

    If the game is not ongoing, or if the given square has already been
    revealed, reveal_2d should not reveal any squares.

    Parameters:
       game (dict): Game state
       row (int): Where to start revealing cells (row)
       col (int): Where to start revealing cells (col)

    Returns:
       int: the number of new squares revealed

    >>> game = new_game_2d(2, 4, 3)
    >>> reveal_2d(game, 0, 3)
    4
    >>> dump(game)
    board:
        [3, 'm', 2, 0]
        ['m', 'm', 2, 0]
    dimensions: (2, 4)
    state: ongoing
    visible:
        [False, False, True, True]
        [False, False, True, True]
    >>> reveal_2d(game, 0, 0)
    1
    >>> dump(game)
    board:
        [3, 'm', 2, 0]
        ['m', 'm', 2, 0]
    dimensions: (2, 4)
    state: won
    visible:
        [True, False, True, True]
        [False, False, True, True]
    """
    if (game["state"] != "ongoing" or
        game["visible"][row][col] or
        game["beds"][row][col]):
        return 0

    # Lazy mouse placement: first reveal triggers placement
    if not game["mice_placed"]:
        disallowed = {(row + dr, col + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1)}
        place_mice_2d(game, game["num_mice"], disallowed)
        game["mice_placed"] = True

    board, visible = game["board"], game["visible"]
    nrows, ncols = game["dimensions"]
    content = board[row][col]

    visible[row][col] = True

    # Mouse revealed → lost
    if content == "m":
        game["state"] = "lost"
        return 1

    # Safe square revealed
    game["revealed_safe_squares_count"] += 1
    total_revealed = 1

    # Auto-reveal neighbors if empty (0)
    if content == 0:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < nrows and 0 <= nc < ncols:
                    total_revealed += reveal_2d(game, nr, nc)

    # Check win condition
    safe_squares = nrows * ncols - game["num_mice"]
    if game["revealed_safe_squares_count"] == safe_squares and game["state"] != "lost":
        game["state"] = "won"

    return total_revealed

    # return reveal_nd(game, (row, col))


def render_2d(game, all_visible=False):
    """
    Prepare a game for display.

    Returns a two-dimensional array (list of lists) of '_' (hidden squares),
    'm' (mice), ' ' (empty squares), or '1', '2', etc. (squares neighboring
    mice).  game['visible'] indicates which squares should be visible.  If
    all_visible is True (the default is False), game['visible'] is ignored and
    all cells are shown.

    Parameters:
       game (dict): Game state
       all_visible (bool): Whether to reveal all tiles or just the ones allowed
                    by game['visible']

    Returns:
       A 2D array (list of lists)

    >>> game = new_game_2d(2, 4, 3)
    >>> reveal_2d(game, 0, 0)
    4
    >>> render_2d(game, False)
    [[' ', '1', '_', '_'], [' ', '1', '_', '_']]
    >>> render_2d(game, True)
    [[' ', '1', 'm', 'm'], [' ', '1', '3', 'm']]
    >>> reveal_2d(game, 0, 3)
    1
    >>> render_2d(game, False)
    [[' ', '1', '_', 'm'], [' ', '1', '_', '_']]
    """
    board = game["board"]
    visible = game["visible"]
    beds = game["beds"]
    nrows, ncols = game["dimensions"]

    def display_value(r: int, c: int) -> str:
        """Return the display character for a given cell."""
        cell = board[r][c]
        bed = beds[r][c]
        if not all_visible and not visible[r][c]:
            if bed:
                return "B"
            return "_"
        if cell == 0:
            return " "
        return str(cell)

    return [[display_value(r, c) for c in range(ncols)] for r in range(nrows)]

    # return render_nd(game, all_visible=all_visible)

def toggle_bed_2d(game, row, col):
    """
    Toggle a bed (flag) at the given cell if the game is ongoing and the cell is hidden.

    Places a bed if none exists, or removes it if already present.
    Does nothing if the cell is visible or the game is not ongoing.

    Returns True if a bed was placed, False if removed, or None if unchanged.
    """
    if game["state"] != "ongoing":
        return None

    if game["visible"][row][col]:
        return None

    if game["beds"][row][col]:
        game["beds"][row][col] = False
        return False
    else:
        game["beds"][row][col] = True
        return True

    # return toggle_bed_nd(game, (row, col))


# N-D IMPLEMENTATION

def init_board_nd(dimensions, value):
    """
    Recursively create an N-dimensional board initialized with the given value.

    Parameters
    ----------
    dimensions : sequence of int
        Sizes of each dimension (e.g., (2, 3, 4))
    value : any
        Initial value to fill each cell with

    Returns
    -------
    list or value
        A nested list structure representing the N-dimensional board

    Examples
    --------
    >>> init_board_nd((2, 2), 0)
    [[0, 0], [0, 0]]
    >>> init_board_nd((2, 2, 2), False)
    [[[False, False], [False, False]], [[False, False], [False, False]]]
    """
    if not dimensions:
        return value
    return [copy.deepcopy(init_board_nd(dimensions[1:], value))
            for _ in range(dimensions[0])]


def new_game_nd(dimensions, num_mice):
    """
    Start a new N-dimensional Minesweeper game.

    Returns a dictionary containing the initial game state, including:
    - 'dimensions': tuple of dimensions
    - 'board': N-dimensional grid initialized to 0
    - 'visible': same shape as board, all set to False
    - 'state': "ongoing"
    - 'num_mice': total mice to be placed
    - 'mice_placed': whether mice have been placed yet
    - 'revealed_safe_squares_count': number of safe cells revealed so far

    Parameters
    ----------
    dimensions : sequence of int
        Sizes of each dimension
    num_mice : int
        Number of mice to place

    Returns
    -------
    dict
        Initialized game state
    """
    return {
        "dimensions": tuple(dimensions),
        "board": init_board_nd(dimensions, 0),
        "visible": init_board_nd(dimensions, False),
        "beds": init_board_nd(dimensions, False),
        "state": "ongoing",
        "num_mice": num_mice,
        "mice_placed": False,
        "revealed_safe_squares_count": 0,
    }


def get_adjacent_cells(game, coordinate):
    """
    Return a list of coordinates adjacent to the given coordinate in all dimensions.

    Includes all neighboring positions differing by -1, 0, or +1 in any dimension,
    excluding the coordinate itself. Out-of-bounds neighbors are excluded.

    Parameters
    ----------
    game : dict
        Game state containing 'board' and 'dimensions'
    coordinate : tuple[int]
        Coordinate of the target cell

    Returns
    -------
    list[tuple[int]]
        Valid neighboring coordinates
    """
    def helper(dimensions, coordinate):
        if not dimensions:
            return [()]

        result = []
        for delta in (-1, 0, 1):
            pos = coordinate[0] + delta
            if 0 <= pos < dimensions[0]:
                for rest in helper(dimensions[1:], coordinate[1:]):
                    result.append((pos,) + rest)
        return result

    neighbors = helper(game["dimensions"], coordinate)
    neighbors.remove(coordinate)
    return neighbors


def get_value(lists, coordinate):
    """
    Get the value stored at the given coordinate in the N-dimensional board.

    Parameters
    ----------
    game : dict
        Game state
    coordinate : tuple[int]
        Target coordinate

    Returns
    -------
    any
        Value stored in the board at the given coordinate
    """
    for idx in coordinate:
        lists = lists[idx]
    return lists


def set_value(lists, coordinate, value):
    """
    Set a value in the board at the specified N-dimensional coordinate.

    Parameters
    ----------
    game : dict
        Game state
    coordinate : tuple[int]
    coordinate : tuple[int]
        Target coordinate
    value : any
        Value to assign
    """
    for idx in coordinate[:-1]:
        lists = lists[idx]
    lists[coordinate[-1]] = value


def place_mice_nd(game, num_mice, disallowed):
    """
    Place mice randomly on an N-dimensional board, skipping disallowed positions.

    Updates the board in place by adding 'm' markers and incrementing the
    surrounding cells' counts for each placed mouse.

    Parameters
    ----------
    game : dict
        Game state
    num_mice : int
        Number of mice to place
    disallowed : set[tuple[int]]
        Coordinates where mice cannot be placed

    Returns
    -------
    None
    """
    coordinates = random_coordinates(game["dimensions"])
    placed = 0
    board = game["board"]

    while placed < num_mice:
        coord = next(coordinates)

        if coord in disallowed or get_value(board, coord) == "m":
            continue

        set_value(board, coord, "m")
        placed += 1

        for neighbor in get_adjacent_cells(game, coord):
            val = get_value(board, neighbor)
            if val != "m":
                set_value(board, neighbor, val + 1)



def reveal_nd(game, coordinates):
    """
    Recursively reveal square at coords and neighboring squares.

    Update the visible to reveal square at the given coordinates; then
    recursively reveal its neighbors, as long as coords does not contain and is
    not adjacent to a mouse.  Return a number indicating how many squares were
    revealed.  No action should be taken (and 0 should be returned) if the
    incoming state of the game is not 'ongoing', or if the given square has
    already been revealed.

    If this is the first reveal performed in a game, then before performing
    the reveal operation, we add the appropriate number of mice to the game
    (the number given at initialization time).  No mice should be placed in
    the location to be revealed, nor in any of its neighbors.


    The updated state is 'lost' when at least one mouse is visible on the
    board, 'won' when all safe squares (squares that do not contain a mouse)
    and no mice are visible, and 'ongoing' otherwise.

    Parameters:
       coordinates (tuple): Where to start revealing squares

    Returns:
       int: number of squares revealed

    >>> g = new_game_nd((2, 4, 2), 3)
    >>> reveal_nd(g, (0, 3, 0))
    8
    >>> dump(g)
    board:
        [['m', 3], ['m', 3], [1, 1], [0, 0]]
        [['m', 3], [3, 3], [1, 1], [0, 0]]
    dimensions: (2, 4, 2)
    state: ongoing
    visible:
        [[False, False], [False, False], [True, True], [True, True]]
        [[False, False], [False, False], [True, True], [True, True]]
    >>> reveal_nd(g, (0, 0, 1))
    1
    >>> dump(g)
    board:
        [['m', 3], ['m', 3], [1, 1], [0, 0]]
        [['m', 3], [3, 3], [1, 1], [0, 0]]
    dimensions: (2, 4, 2)
    state: ongoing
    visible:
        [[False, True], [False, False], [True, True], [True, True]]
        [[False, False], [False, False], [True, True], [True, True]]
    >>> reveal_nd(g, (0, 0, 0))
    1
    >>> dump(g)
    board:
        [['m', 3], ['m', 3], [1, 1], [0, 0]]
        [['m', 3], [3, 3], [1, 1], [0, 0]]
    dimensions: (2, 4, 2)
    state: lost
    visible:
        [[True, True], [False, False], [True, True], [True, True]]
        [[False, False], [False, False], [True, True], [True, True]]
    """
    if (game["state"] != "ongoing" or
            get_value(game["visible"], coordinates) or
            get_value(game["beds"], coordinates)):
        return 0

    if not game["mice_placed"]:
        disallowed = set(get_adjacent_cells(game, coordinates))
        disallowed.add(coordinates)
        place_mice_nd(game, game["num_mice"], disallowed)
        game["mice_placed"] = True

    board, visible = game["board"], game["visible"]
    dimensions = game["dimensions"]
    content = get_value(board, coordinates)

    set_value(visible, coordinates, True)

    if content == "m":
        game["state"] = "lost"
        return 1

    game["revealed_safe_squares_count"] += 1
    total_revealed = 1

    if content == 0:
        for adjacent in get_adjacent_cells(game, coordinates):
            total_revealed += reveal_nd(game, adjacent)

    size = 1
    for dim in dimensions:
        size *= dim

    safe_squares = size - game["num_mice"]
    if game["revealed_safe_squares_count"] == safe_squares and game["state"] != "lost":
        game["state"] = "won"

    return total_revealed


def toggle_bed_nd(game, coordinates):
    """
    Toggle a bed (flag) at the given N-dimensional coordinate.

    Places a bed if none exists, or removes it if already present.
    Does nothing if the cell is visible or the game is not ongoing.

    Returns True if a bed was placed, False if removed, or None if unchanged.
    """
    if game["state"] != "ongoing":
        return None

    if get_value(game["visible"], coordinates):
        return None

    if get_value(game["beds"], coordinates) == 1:
        set_value(game["beds"], coordinates, False)
        return False
    else:
        set_value(game["beds"], coordinates, True)
        return True


def render_nd(game, all_visible=False):
    """
    Prepare the N-dimensional Minesweeper game for display.

    Returns an N-dimensional array (nested lists) of:
      - '_' for hidden squares
      - 'm' for mice
      - ' ' for empty (0-value) squares
      - '1', '2', ... for numbered squares adjacent to mice

    Parameters
    ----------
    game : dict
        Game state containing 'board', 'visible', and 'dimensions'.
    all_visible : bool, optional
        Whether to reveal all tiles or only those allowed by game['visible'].

    Returns
    -------
    list
        N-dimensional nested lists of strings representing the visible board.

    Examples
    --------
    >>> g = new_game_nd((2, 4, 2), 3)
    >>> reveal_nd(g, (0, 3, 0))
    8
    >>> render_nd(g, False)
    [[['_', '_'], ['_', '_'], ['1', '1'], [' ', ' ']],
     [['_', '_'], ['_', '_'], ['1', '1'], [' ', ' ']]]
    >>> render_nd(g, True)
    [[['m', '3'], ['m', '3'], ['1', '1'], [' ', ' ']],
     [['m', '3'], ['3', '3'], ['1', '1'], [' ', ' ']]]
    """
    dimensions = game["dimensions"]

    def render_recursive(dimensions, prefix=()):
        """Recursively render each sub-array of the board."""
        if not dimensions:
            cell = get_value(game["board"], prefix)
            bed = get_value(game["beds"], prefix)
            if not all_visible and not get_value(game["visible"], prefix):
                if bed:
                    return "B"
                return "_"
            if cell == 0:
                return " "
            return str(cell)

        return [render_recursive(dimensions[1:], prefix + (i,))
                for i in range(dimensions[0])]

    return render_recursive(dimensions)


def random_coordinates(dimensions):
    """
    Given a tuple representing the dimensions of a game board, return an
    infinite generator that yields pseudo-random coordinates within the board.
    For a given tuple of dimensions and seed, the output sequence will always
    be the same.
    """

    def prng(state):
        # see https://en.wikipedia.org/wiki/Lehmer_random_number_generator
        while True:
            yield (state := state * 48271 % 0x7FFFFFFF) / 0x7FFFFFFF

    prng_gen = prng(
        seed
        if (seed := getattr(random_coordinates, "seed", None)) is not None
        else (sum(dimensions) + 61016101)
    )
    while True:
        yield tuple(int(dim * val) for val, dim in zip(prng_gen, dimensions))


if __name__ == "__main__":
    # Test with doctests. Helpful to debug individual lab.py functions.
    # _doctest_flags = doctest.NORMALIZE_WHITESPACE | doctest.ELLIPSIS
    # doctest.testmod(optionflags=_doctest_flags)  # runs ALL doctests

    # Alternatively, can run the doctests JUST for specified function/methods,
    # e.g., for render_2d or any other function you might want.  To do so,
    # comment out the above line, and uncomment the below line of code.  This
    # may be useful as you write/debug individual doctests or functions.  Also,
    # the verbose flag can be set to True to see all test results, including
    # those that pass.
    #
    # doctest.run_docstring_examples(
    #    render_2d,
    #    globals(),
    #    optionflags=_doctest_flags,
    #    verbose=False
    # )
    pass
