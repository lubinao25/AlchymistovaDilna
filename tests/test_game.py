from alchemist_workshop.recipes import CHALLENGES, RECIPES, Challenge, find_recipe
from alchemist_workshop.state import GameState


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
