"""
6.101 Lab:
Recipes
"""

import pickle
import sys
from typing import Optional, Iterable

# import typing # optional import
# import pprint # optional import

sys.setrecursionlimit(20_000)
# NO ADDITIONAL IMPORTS!

IngredientList = list[tuple[str, int]]
Recipe = tuple[str, str, int | IngredientList]
RecipesDB = list[Recipe]

def atomic_ingredient_costs(
        recipes_db: RecipesDB,
) -> dict[str, int]:
    """
    Given a recipes database, a list containing compound and atomic food tuples,
    make and return a dictionary mapping each atomic food name to its cost.
    """
    return {recipe[1]: recipe[2] for recipe in recipes_db if recipe[0] == "atomic"}


def compound_ingredient_possibilities(
        recipes_db: RecipesDB,
) -> dict[str, list[IngredientList]]:
    """
    Given a recipes database, a list containing compound and atomic food tuples,
    make and return a dictionary that maps each compound food name to a
    list of all the ingredient lists associated with that name.
    """
    result = {}

    for recipe in recipes_db:
        if recipe[0] == "compound":
            if recipe[1] not in result:
                result[recipe[1]] = []
            result[recipe[1]].append(recipe[2].copy())

    return result


def lowest_cost(
        recipes_db: RecipesDB,
        food_name: str,
        forbidden: Optional[Iterable[str]] = None,
) -> int | None:
    """
    Given a recipes database and the name of a food, return the lowest
    cost of a full recipe for the given food item, or None if it cannot be made.
    """
    atomic_costs = atomic_ingredient_costs(recipes_db)
    compounds = compound_ingredient_possibilities(recipes_db)

    def lowest_cost_helper(name: str) -> int | None:
        if forbidden and name in forbidden:
            return None
        if name in atomic_costs:
            return atomic_costs[name]
        if name not in compounds:
            return None

        costs = []
        for ingredients in compounds[name]:
            total = 0
            for ingredient, qty in ingredients:
                cost = lowest_cost_helper(ingredient)
                if cost is None:
                    break
                total += cost * qty
            else:
                costs.append(total)

        return min(costs, default=None)

    return lowest_cost_helper(food_name)



def scaled_recipe(
        recipe_dict: dict[str, int],
        n: int,
) -> dict[str, int]:
    """
    Given a dictionary of ingredients mapped to quantities needed, returns a
    new dictionary with the quantities scaled by n.
    """
    return {item: qty * n for item, qty in recipe_dict.items()}


def add_recipes(
        recipe_dicts: list[dict[str, int]],
) -> dict[str, int]:
    """
    Given a list of recipe dictionaries that map atomic food items to quantities,
    return a new dictionary that maps each ingredient name
    to the sum of its quantities across the given recipe dictionaries.

    For example,
        add_recipes([{'milk':1, 'chocolate':1}, {'sugar':1, 'milk':2}])
    should return:
        {'milk':3, 'chocolate': 1, 'sugar': 1}
    """
    result = {}

    for recipe_dict in recipe_dicts:
        for item, qty in recipe_dict.items():
            if item not in result:
                result[item] = 0
            result[item] += qty

    return result


def cheapest_flat_recipe(
    recipes_db: RecipesDB,
    food_name: str,
    forbidden: Optional[Iterable[str]] = None,
) -> dict[str, int] | None:
    """
    Return the cheapest flat recipe (mapping atomic ingredients to quantities)
    for the given food, or None if no valid recipe exists.
    """
    atomic_costs = atomic_ingredient_costs(recipes_db)
    compounds = compound_ingredient_possibilities(recipes_db)

    def helper(name: str) -> tuple[dict[str, int], int] | None:
        if forbidden and name in forbidden:
            return None
        if name in atomic_costs:
            return {name: 1}, atomic_costs[name]
        if name not in compounds:
            return None

        best_recipe, min_cost = None, float('inf')

        for ingredients in compounds[name]:
            total_cost, partials = 0, []

            for ingredient, qty in ingredients:
                res = helper(ingredient)
                if res is None:
                    break
                sub_recipe, sub_cost = res
                partials.append(scaled_recipe(sub_recipe, qty))
                total_cost += sub_cost * qty
            else:
                if total_cost < min_cost:
                    min_cost = total_cost
                    best_recipe = add_recipes(partials)

        return (best_recipe, min_cost) if best_recipe else None

    result = helper(food_name)
    return result[0] if result else None



def combine_recipes(
        nested_recipes: list[list[dict[str, int]]],
) -> list[dict[str, int]]:
    """
    Given a list of lists of recipe dictionaries, where each inner list
    represents all the recipes for a certain ingredient, compute and return a
    list of recipe dictionaries that represent all the possible combinations of
    ingredient recipes.
    """
    if not nested_recipes:
        return [{}]
    rest = combine_recipes(nested_recipes[1:])

    return [
        add_recipes([recipe, combination]) for recipe in nested_recipes[0]
            for combination in rest
    ]


def all_flat_recipes(
    recipes_db: RecipesDB,
    food_name: str,
    forbidden: Optional[Iterable[str]] = None,
) -> list[dict[str, int]]:
    """
    Return all possible flat recipe dictionaries for the given food.
    Returns an empty list if none exist.
    """
    atomic_costs = atomic_ingredient_costs(recipes_db)
    compounds = compound_ingredient_possibilities(recipes_db)

    if forbidden and food_name in forbidden:
        return []
    if food_name in atomic_costs:
        return [{food_name: 1}]
    if food_name not in compounds:
        return []

    results = []
    for ingredients in compounds[food_name]:
        nested = [
            [scaled_recipe(r, qty) for r in all_flat_recipes(recipes_db, name, forbidden)]
            for name, qty in ingredients
        ]
        results.extend(combine_recipes(nested))
    return results


if __name__ == "__main__":
    # load recipe databases from the write-up
    with open("test_recipes/example_recipes.pickle", "rb") as f:
        example_recipes_db = pickle.load(f)

    with open("test_recipes/dairy_recipes.pickle", "rb") as f:
        dairy_recipes_db = pickle.load(f)

    with open("test_recipes/cookie_recipes.pickle", "rb") as f:
        cookie_recipes_db = pickle.load(f)

    # atomics = atomic_ingredient_costs(example_recipes_db)
    # for k, v in atomics.items():
    #     print(f"{k}: {v}")

    # compounds = compound_ingredient_possibilities(example_recipes_db)
    # for k, v in compounds.items():
    #     print(f"{k}: {v}")

    # print(lowest_cost(example_recipes_db, "protein", ("cow",)))
    # print(cheapest_flat_recipe(dairy_recipes_db, 'cheese'))

    # for recipe in example_recipes_db:
    #     print(recipe)

    for i in all_flat_recipes(example_recipes_db, 'burger', ('milk',)):
        print(i)
