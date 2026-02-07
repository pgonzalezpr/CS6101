"""
6.101 Lab:
Snekoban Game
"""

# import json # optional import for loading test_levels
import typing # optional import
from multiprocessing.dummy import current_process
from turtledemo.clock import current_day

# import pprint # optional import

# NO ADDITIONAL IMPORTS!


DIRECTION_VECTOR = {
    "up": (-1, 0),
    "down": (+1, 0),
    "left": (0, -1),
    "right": (0, +1),
}


def make_new_game(level_description):
    """
    Given a description of a game state, create and return a game
    representation of your choice.

    The given description is a list of lists of lists of strs, representing the
    locations of the objects on the board (as described in the lab writeup).

    For example, a valid level_description is:

    [
        [[], ['wall'], ['computer']],
        [['target', 'player'], ['computer'], ['target']],
    ]

    The exact choice of representation is up to you; but note that what you
    return will be used as input to the other functions. This function should not
    mutate the level_description.
    """
    height = len(level_description)
    width = len(level_description[0]) if height > 0 else 0
    tiles = {}
    player_pos = ()
    targets = 0
    computers = 0

    for row in range(height):
        for col in range(width):
            pos = (row, col)
            objects = level_description[row][col].copy()
            objects.sort()
            if "player" in objects:
                player_pos = pos
            if "target" in objects:
                targets = targets + 1
            if "computer" in objects:
                computers += 1
            tiles[pos] = objects

    return {
        "height": height,
        "width": width,
        "targets": targets,
        "computers": computers,
        "tiles": tiles,
        "player_pos": player_pos,
    }


def victory_check(game):
    """
    Given a game representation (of the form returned from make_new_game), where
    there are the same number of computers and targets, return a Boolean:
    True if all the computers are placed on targets, and False otherwise.

    A game with no computers or targets is unwinnable. This function should not mutate
    the input game.
    """
    if game["targets"] == 0 or game["computers"] == 0 \
        or game["targets"] != game["computers"]:
        return False

    for _, objects in game["tiles"].items():
        if "target" in objects and not "computer" in objects:
            return False

    return True

def move_object(game, position, type, direction):
    assert type in game["tiles"][position]

    curr_row, curr_col = position
    next_row = curr_row + DIRECTION_VECTOR[direction][0]
    next_col = curr_col + DIRECTION_VECTOR[direction][1]

    if (next_row < 0 or next_row >= game["height"] or
        next_col < 0 or next_col >= game["width"]):
        return False

    curr_objects = game["tiles"][position]
    next_objects = game["tiles"][(next_row, next_col)]

    if type == "computer":
        if "wall" in next_objects or "computer" in next_objects:
            return False
        curr_objects.remove("computer")
        next_objects.append("computer")
        return True
    elif type == "player":
        if "wall" in next_objects:
            return False
        if "computer" in next_objects:
            if not move_object(game, (next_row, next_col), "computer", direction):
                return False
        curr_objects.remove("player")
        next_objects.append("player")
        return True

    return False


def step_game(game, direction):
    """
    Given a game representation (of the form returned from make_new_game),
    return a game representation (of that same form), representing the
    updated game after running one step of the game.  The user's input is given
    by direction, which is one of the following:
        {'up', 'down', 'left', 'right'}.

    This function should not mutate its input.
    Hint: you may want to use the DIRECTION_VECTOR
    """
    new_game = make_new_game(dump_game(game))
    move_object(new_game, new_game["player_pos"], "player", direction)

    return new_game


def dump_game(game):
    """
    Given a game representation (of the form returned from make_new_game),
    convert it back into a level description that would be a suitable input to
    make_new_game (a list of lists of lists of strings).

    This function is used by the GUI and the tests to see what your game
    implementation has done, and it can also serve as a rudimentary way to
    print out the current state of your game for testing and debugging on your
    own. This function should not mutate the game.
    """
    height = game["height"]
    width = game["width"]
    level_description = []

    for row in range(height):
        row_description = []
        for col in range(width):
            row_description.append(game["tiles"][(row, col)].copy())
        level_description.append(row_description)

    return level_description

def solve_puzzle(game):
    """
    Given a game representation (of the form returned from make_new_game), find
    a solution.

    Return a list of strings representing the shortest sequence of moves ("up",
    "down", "left", and "right") needed to reach the victory condition.

    If the given level cannot be solved, return None. This function should not mutate
    the input game.
    """
    raise NotImplementedError


if __name__ == "__main__":
    pass