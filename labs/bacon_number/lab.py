"""
6.101 Lab:
Bacon Number
"""

#!/usr/bin/env python3

import pickle
from typing import List, Tuple, Dict, Callable  # optional import

# import pprint # optional import

# NO ADDITIONAL IMPORTS ALLOWED!

def add_link(
        data: dict[int, dict[int, set[int]]],
        a1: int,
        a2: int,
        film_id: int,
) -> None:
    """
    Add a bidirectional link between two actors for a given film.

    If `a1` is not yet present in the main dictionary `data`, a new entry
    is created. If `a2` is not a known neighbor of `a1`, a new set of film
    IDs is initialized. The `film_id` is then added to that set.

    This function only updates one direction (a1 → a2); to maintain
    bidirectionality, it should be called again with reversed arguments.

    Args:
        data: A nested dictionary representing actor relationships, where
            keys are actor IDs and values are dictionaries mapping neighbor
            actor IDs to sets of shared film IDs.
        a1: The ID of the first actor (source).
        a2: The ID of the second actor (neighbor).
        film_id: The ID of the film in which both actors appear.

    Returns:
        None. The function mutates `data` in place.
    """
    if a1 not in data:
        data[a1] = {}
    if a2 not in data[a1]:
        data[a1][a2] = set()
    data[a1][a2].add(film_id)


def transform_data(
        raw_data: list[tuple[int, int, int]],
) -> dict[int, dict[int, set[int]]]:
    """
    Transform raw actor–film relationships into a bidirectional graph structure.

    Each tuple in `raw_data` represents a collaboration between two actors
    (`actor_1_id`, `actor_2_id`) in a specific film (`film_id`). The result
    is a nested dictionary where each actor maps to their co-actors, and
    each co-actor maps to the set of films they have worked on together.

    Args:
        raw_data: A list of tuples, where each tuple contains:
            - actor_1_id: The ID of the first actor.
            - actor_2_id: The ID of the second actor.
            - film_id: The ID of the film they both appear in.

    Returns:
        A nested dictionary in the form:
        {
            actor_id: {
                neighbor_actor_id: {film_id_1, film_id_2, ...},
                ...
            },
            ...
        }
    """
    data = {}

    for (actor_1_id, actor_2_id, film_id) in raw_data:
        add_link(data, actor_1_id, actor_2_id, film_id)
        add_link(data, actor_2_id, actor_1_id, film_id)

    return data


def acted_together(
        transformed_data: dict[int, dict[int, set[int]]],
        actor_id_1: int,
        actor_id_2: int,
) -> bool:
    return (actor_id_1 in transformed_data
                and actor_id_2 in transformed_data[actor_id_1])


def actors_with_bacon_number(
        transformed_data: dict[int, dict[int, set[int]]],
        num: int,
) -> set[int]:
    """
    Return the set of actor IDs that have the given Bacon number, using only lists.

    Args:
        transformed_data: A nested dictionary mapping actor IDs to neighbors:
            {actor_id: {neighbor_actor_id: {film_ids, ...}}}
        num: Non-negative integer representing the desired Bacon number.

    Returns:
        A set of actor IDs with exactly `num` degrees of separation from Kevin Bacon (4724).
    """
    queue = [4724]
    visited = {4724}

    for _ in range(num):

        if len(queue) == 0:
            break

        # Capture current level size
        start_index = 0
        end_index = len(queue)
        new_nodes = []

        # Process current level
        for i in range(start_index, end_index):
            actor_id = queue[i]
            for neighbor in transformed_data.get(actor_id, {}):
                if neighbor not in visited:
                    visited.add(neighbor)
                    new_nodes.append(neighbor)

        # Move to next level
        queue.extend(new_nodes)
        queue = queue[end_index:]

    return set(queue)


def bacon_path(
        transformed_data: dict[int, dict[int, set[int]]],
        actor_id: int,
) -> list[int] | None:
    """
    Find the shortest path of actor IDs from Kevin Bacon (4724) to the given actor.

    Uses a breadth-first search (BFS) to traverse the actor collaboration graph
    represented by `transformed_data`. Each actor maps to a dictionary of neighbors.

    Args:
        transformed_data: dict mapping actor IDs to neighbor dictionaries
            {actor_id: {neighbor_actor_id: {film_ids}}}.
        actor_id: int, the target actor ID to find a path to.

    Returns:
        A list of actor IDs representing the path from 4724 to `actor_id`,
        including both endpoints. Returns None if no path exists.
    """
    return actor_to_actor_path(transformed_data, 4724, actor_id)


def actor_to_actor_path(
        transformed_data: dict[int, dict[int, set[int]]],
        actor_id_1: int,
        actor_id_2: int,
) -> list[int] | None:
    """
    Find the shortest path of actor IDs between two actors in the collaboration graph.

    Each actor is represented by an integer ID. The graph is given as a nested dictionary:
        transformed_data[a][b] = set of film IDs where actor `a` and actor `b` co-starred.

    Uses breadth-first search (BFS) to ensure the shortest path.

    Args:
        transformed_data: dict[int, dict[int, set[int]]]
            Adjacency representation of the actor collaboration graph.
        actor_id_1: int
            Starting actor ID (e.g., Kevin Bacon).
        actor_id_2: int
            Target actor ID.

    Returns:
        list[int] | None
            The ordered list of actor IDs forming the shortest path from `actor_id_1`
            to `actor_id_2`. Returns None if no path exists.
    """
    return actor_path(transformed_data, actor_id_1, lambda a: a == actor_id_2)


def actor_path(
        transformed_data: dict[int, dict[int, set[int]]],
        actor_id_1: int,
        goal_test_function: Callable[[int], bool]
) -> list[int] | None:
    """
    Find the shortest path of actor IDs starting from `actor_id_1` until the
    given `goal_test_function` returns True for some actor.

    Uses breadth-first search (BFS) to ensure the shortest path.

    Args:
        transformed_data: dict[int, dict[int, set[int]]]
            Actor collaboration graph where transformed_data[a][b] is the
            set of film IDs connecting actor `a` and actor `b`.
        actor_id_1: int
            Starting actor ID.
        goal_test_function: Callable[[int], bool]
            A function that returns True when a desired actor is found.

    Returns:
        list[int] | None
            The ordered list of actor IDs forming the shortest path from
            `actor_id_1` to the first actor satisfying `goal_test_function`,
            or None if no such actor exists.
    """
    # BFS initialization
    queue = [actor_id_1]
    start = 0  # O(1) queue traversal pointer
    previous = {actor_id_1: None}

    while start < len(queue):
        curr = queue[start]
        start += 1

        # Goal found → reconstruct path immediately
        if goal_test_function(curr):
            path = [curr]
            while previous[path[-1]] is not None:
                path.append(previous[path[-1]])
            path.reverse()
            return path

        # Explore neighbors
        for neighbor in transformed_data.get(curr, {}):
            if neighbor not in previous:
                previous[neighbor] = curr
                queue.append(neighbor)

    return None

def find_movie_actors(
        transformed_data: dict[int, dict[int, set[int]]],
        film_id: int,
) -> set[int]:
    result = set()

    for actor_id_1, neighbors in transformed_data.items():
        for actor_id_2, film_ids in neighbors.items():
            if film_id in film_ids:
                result.add(actor_id_1)
                result.add(actor_id_2)

    return result


def actors_connecting_films(transformed_data, film1, film2):
    """
    Finds the shortest chain of actors connecting two films through shared appearances.

    Each actor is represented by an integer ID, and `transformed_data` maps actors
    to other actors they have worked with, grouped by the films that connect them.

    For example:
        transformed_data[actor_id][other_actor_id] = {film_id_1, film_id_2, ...}

    The function starts from all actors appearing in `film1` and searches
    for a path of collaborations that leads to any actor appearing in `film2`.

    Args:
        transformed_data: Nested dictionary describing actor collaboration links.
        film1: ID of the first film.
        film2: ID of the second film.

    Returns:
        A list of actor IDs representing the shortest path of collaborations
        connecting the two films, or None if no connection exists.
    """
    starting_actors = find_movie_actors(transformed_data, film1)

    # The goal is to find any actor connected to film2
    def goal(actor_id: int) -> bool:
        for coactor, films in transformed_data.get(actor_id, {}).items():
            if film2 in films:
                return True
        return False

    shortest_path = None
    for actor_id in starting_actors:
        path = actor_path(transformed_data, actor_id, goal)
        if path and (shortest_path is None or len(path) < len(shortest_path)):
            shortest_path = path

    return shortest_path


if __name__ == "__main__":
    with open("resources/tiny.pickle", "rb") as f:
        db = pickle.load(f)

        for record in db:
            print(record)

        # data = transform_data(db)
        #
        # with open("resources/names.pickle", "rb") as fname:
        #     names = pickle.load(fname)
            # actor_ids = actors_with_bacon_number(data, 6)
            # print(actor_ids)
            # actor_names = [n for n in names if names[n] in actor_ids]
            # print(actor_names)

            # print(bacon_path(data, 1204))

            # actor_id = names["Gabriela Ruffo"]  # Get the numeric ID
            # path = bacon_path(data, actor_id)  # Get the path as IDs
            #
            # if path is not None:
            #     path_names = [
            #         name for id_ in path for name, val in names.items() if val == id_
            #     ]
            #     print(path_names)
            # else:
            #     print("No path found.")

    # additional code here will be run only when lab.py is invoked directly
    # (not when imported from test.py), so this is a good place to put code
    # used, for example, to generate the results for the online questions.
    pass
