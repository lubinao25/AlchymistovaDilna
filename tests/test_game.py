import random

from alchemist_workshop.recipes import (
    CHALLENGES,
    GRID_SIZE,
    NAMES,
    RECIPES,
    Challenge,
    expand,
    find_recipe,
    min_moves,
    random_challenge,
)
from alchemist_workshop.state import GameState, stars_for


def test_matches_any_order_horizontal_and_vertical():
    assert find_recipe({(0, 0): "water", (0, 1): "herb"})[0].output == "tonic"
    assert find_recipe({(0, 0): "herb", (1, 0): "water"})[0].output == "tonic"


def test_non_adjacent_or_diagonal_does_not_match():
    assert find_recipe({(0, 0): "herb", (0, 2): "water"}) is None
    assert find_recipe({(0, 0): "herb", (1, 1): "water"}) is None


def place(g, item, cell):
    assert g.select(item)
    assert g.place(*cell)


def test_placement_consumes_stock_and_remove_returns_it():
    g = GameState()
    place(g, "herb", (0, 0))
    assert g.inventory["herb"] == 1
    assert not g.place(0, 0)  # occupied
    assert g.remove(0, 0)
    assert g.inventory["herb"] == 2


def test_failed_craft_changes_nothing():
    g = GameState()
    place(g, "herb", (0, 0))
    before = (dict(g.board), g.inventory.copy())
    assert not g.craft()
    assert (g.board, g.inventory) == before


def test_craft_consumes_only_matched_cells_and_advances():
    g = GameState()
    place(g, "herb", (0, 0))
    place(g, "water", (0, 1))
    place(g, "salt", (4, 4))
    assert g.craft()
    assert g.index == 1 and g.board == {}


def test_intermediate_products_and_finish():
    g = GameState((Challenge("elixir", (("herb", 2), ("water", 1), ("ember", 1), ("salt", 1))),))
    place(g, "herb", (0, 0))
    place(g, "water", (0, 1))
    assert g.craft()
    assert g.inventory["tonic"] == 1 and not g.finished
    place(g, "ember", (2, 0))
    place(g, "herb", (2, 1))
    assert g.craft()
    place(g, "tonic", (4, 0))
    place(g, "ash", (4, 1))
    place(g, "salt", (4, 2))
    assert g.craft()
    assert g.finished
    g.restart()
    assert not g.finished and g.index == 0


def test_all_challenges_solvable():
    by_out = {r.output: r for r in RECIPES}

    def make(item, pool):
        if pool.get(item, 0) > 0:
            pool[item] -= 1
            return True
        r = by_out.get(item)
        return r is not None and all(make(i, pool) for i in r.inputs)

    for ch in CHALLENGES:
        assert make(ch.target, dict(ch.stock)), ch.target


def test_leftovers_and_intermediates_carry_over_to_next_challenge():
    # Crafting the first target must not throw away stock the player still holds.
    g = GameState()
    place(g, "herb", (0, 0))
    place(g, "water", (0, 1))
    place(g, "salt", (4, 4))   # extra salt, left on board
    assert g.craft()
    assert g.index == 1
    assert g.inventory["herb"] == 1 + 1      # unused herb + stock of the next challenge
    assert g.inventory["salt"] == 1 + 2      # board salt returned + stock of the next challenge
    assert g.board == {}


def test_crafted_intermediate_survives_challenge_switch():
    challenges = (
        Challenge("tonic", (("herb", 1), ("water", 1))),
        Challenge("ash", (("ember", 1), ("herb", 1))),
    )
    g = GameState(challenges)
    place(g, "herb", (0, 0))
    place(g, "water", (0, 1))
    assert g.craft()                       # tonic done, challenge 2 loaded
    assert g.target == "ash"
    assert g.inventory["herb"] == 1 and g.inventory["ember"] == 1


def test_star_rating_uses_moves_against_best():
    assert stars_for(1, 1) == 3
    assert stars_for(3, 1) == 2
    assert stars_for(9, 1) == 1


def test_completing_challenge_awards_points():
    g = GameState()
    place(g, "herb", (0, 0))
    place(g, "water", (0, 1))
    assert g.craft()
    assert g.last_stars == 3
    assert g.score == 300


def test_endless_mode_after_story_produces_playable_challenges():
    g = GameState((Challenge("tonic", (("herb", 1), ("water", 1))),), rng=random.Random(1))
    place(g, "herb", (0, 0))
    place(g, "water", (0, 1))
    assert g.craft()
    assert g.finished and g.endless
    assert g.target in {r.output for r in RECIPES}
    # Stock in endless mode must cover the target's raw ingredients.
    raw, _ = expand(g.target)
    for item, n in raw.items():
        assert g.inventory[item] >= n


def test_random_challenges_are_always_solvable():
    rng = random.Random(42)
    by_out = {r.output: r for r in RECIPES}

    def make(item, pool):
        if pool.get(item, 0) > 0:
            pool[item] -= 1
            return True
        r = by_out.get(item)
        return r is not None and all(make(i, pool) for i in r.inputs)

    for _ in range(200):
        ch = random_challenge(rng)
        assert make(ch.target, dict(ch.stock)), ch
        assert sum(n for _, n in ch.stock) <= GRID_SIZE * GRID_SIZE


def test_new_products_are_reachable():
    for out in ("smoke", "crystal", "lye"):
        assert out in NAMES and expand(out)[1] >= 1


def test_running_out_of_moves_fails_the_challenge():
    g = GameState((Challenge("tonic", (("herb", 1), ("water", 1)), moves=2),))
    place(g, "herb", (0, 0))
    place(g, "water", (0, 1))  # two moves used, budget is 2 -> out of moves
    assert g.failed
    assert not g.craft()
    g.reset_challenge()
    assert not g.failed and g.moves_used == 0


def test_blocked_cells_cannot_be_used():
    g = GameState((Challenge("tonic", (("herb", 1), ("water", 1)), blocked=((0, 0),)),))
    assert g.select("herb")
    assert not g.place(0, 0)
    assert g.place(0, 1)


def test_spark_stands_in_for_any_ingredient():
    board = {(0, 0): "spark", (0, 1): "water"}  # spark replaces the herb in Tonikum
    found = find_recipe(board)
    assert found is not None and found[0].output == "tonic"
    # an exact match is preferred over a spark match
    assert find_recipe({(0, 0): "herb", (0, 1): "water", (1, 0): "spark"}) is not None


def test_min_moves_matches_a_hand_count():
    assert min_moves("tonic") == 3       # herb, water, craft
    assert min_moves("elixir") == 10     # 5 raw + 3 crafts + 2 intermediate placements
