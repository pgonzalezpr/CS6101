"""
6.101 Lab:
Snekoban Game
"""

# import json # optional import for loading test_levels
from typing import Dict, List, Tuple, FrozenSet, Optional
from collections import deque
# from multiprocessing.dummy import current_process
# from turtledemo.clock import current_day

# import pprint # optional import

# NO ADDITIONAL IMPORTS!


DIRECTION_VECTOR: Dict[str, Tuple[int, int]] = {
    "up": (-1, 0),
    "down": (+1, 0),
    "left": (0, -1),
    "right": (0, +1),
}


def make_new_game(
        level_description: List[List[List[str]]]
) -> Dict:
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


def victory_check(
        game: Dict
) -> bool:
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
        if "target" in objects and "computer" not in objects:
            return False

    return True


def copy_game(
        game: Dict
) -> Dict:
    """
    Return a deep copy of a game representation.
    """
    tiles: Dict[Tuple[int, int], List[str]] = {}
    for row in range(game["height"]):
        for col in range(game["width"]):
            tiles[(row, col)] = game["tiles"][(row, col)].copy()

    return {
        "height": game["height"],
        "width": game["width"],
        "targets": game["targets"],
        "computers": game["computers"],
        "tiles": tiles,
        "player_pos": game["player_pos"],
    }


def move_object(
        game: Dict,
        position: Tuple[int, int],
        object_type: str,
        direction: str
) -> Tuple[bool, Dict]:
    """
    Move an object of the given type ('player' or 'computer') in the given direction.

    Returns a tuple:
        (True/False depending on whether the move was successful, new game state)
    """
    new_game = copy_game(game)

    next_position = (position[0] + DIRECTION_VECTOR[direction][0],
                     position[1] + DIRECTION_VECTOR[direction][1])

    if (next_position[0] < 0 or next_position[0] >= new_game["height"] or
        next_position[1] < 0 or next_position[1] >= new_game["width"]):
        return False, new_game

    next_objects = new_game["tiles"][next_position]

    if object_type == "computer":
        if "wall" in next_objects or "computer" in next_objects:
            return False, new_game

        new_game["tiles"][position].remove("computer")
        new_game["tiles"][next_position].append("computer")
        new_game["tiles"][next_position].sort()

        return True, new_game

    elif object_type == "player":
        if "wall" in next_objects:
            return False, new_game
        if "computer" in next_objects:
            has_moved, new_game = move_object(new_game, next_position,
                                "computer", direction)
            if not has_moved:
                return False, new_game

            return move_object(new_game, position, "player", direction)

        new_game["tiles"][position].remove("player")
        new_game["tiles"][next_position].append("player")
        new_game["tiles"][next_position].sort()
        new_game["player_pos"] = next_position

        return True, new_game

    return False, new_game


def step_game(
        game: Dict,
        direction: str
) -> Dict:
    """
    Given a game representation (of the form returned from make_new_game),
    return a game representation (of that same form), representing the
    updated game after running one step of the game. The user's input is given
    by direction, which is one of {'up', 'down', 'left', 'right'}.

    This function should not mutate its input.
    """
    return move_object(game, game["player_pos"], "player", direction)[1]


def dump_game(
        game: Dict
) -> List[List[List[str]]]:
    """
    Given a game representation (of the form returned from make_new_game),
    convert it back into a level description that would be a suitable input to
    make_new_game (a list of lists of lists of strings).

    This function should not mutate the game.
    """
    height = game["height"]
    width = game["width"]
    level_description = []

    for row in range(height):
        row_description: List[List[str]] = []
        for col in range(width):
            row_description.append(game["tiles"][(row, col)].copy())
        level_description.append(row_description)

    return level_description


def game_signature(
        game: Dict
) -> Tuple[Tuple[int, int], FrozenSet[Tuple[int, int]]]:
    """
    Return a hashable signature of a game state.

    Includes:
    - player position as a tuple
    - positions of all computers as a frozenset
    """
    # Player position
    player_pos = game["player_pos"]

    # Positions containing "computer"
    computer_positions = frozenset(
        pos for pos, objects in game["tiles"].items() if "computer" in objects
    )

    # Return a tuple of (player_pos, computer_positions)
    return (player_pos, computer_positions)


def find_game_neighbors(
        game: Dict
) -> Dict[str, Dict]:
    """
    Generate all valid neighbor game states from the current game.

    Returns:
        dict[str, dict]: mapping of direction -> new game state
    """
    neighbors = {}
    player_pos = game["player_pos"]

    for direction in DIRECTION_VECTOR:
        moved, new_game = move_object(game, player_pos, "player", direction)
        # Only consider moves that actually change the game state
        if moved and new_game != game:
            neighbors[direction] = new_game

    return neighbors


def solve_puzzle(
        game: Dict
) -> Optional[List[str]]:
    """
    Optimized BFS solver for the game puzzle.

    Returns a list of moves ("up", "down", "left", "right") to reach victory,
    or None if unsolvable.
    """
    if victory_check(game):
        return []

    visited = {game_signature(game)}
    queue = deque([(game, ())])  # (current_game, moves_so_far)

    while queue:
        current_game, moves = queue.popleft()  # O(1) FIFO pop

        for direction, neighbor in find_game_neighbors(current_game).items():
            sig_neighbor = game_signature(neighbor)
            if sig_neighbor not in visited:
                if victory_check(neighbor):
                    return list(moves + (direction,))
                visited.add(sig_neighbor)
                queue.append((neighbor, moves + (direction,)))

    return None


if __name__ == "__main__":
    pass
