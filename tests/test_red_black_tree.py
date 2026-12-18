"""Property tests for the hand-written Red-Black Tree in Battle of the Highest Card."""
import math
import random
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "DSA and DAA" / "Battle-of-the-Highest-Card-main"))
from red_black_tree import RedBlackTree  # noqa: E402


def card(value):
    return SimpleNamespace(numeric_value=value)


def check_invariants(tree):
    """Assert every Red-Black property and return the tree's black height."""
    nil = tree.NIL
    assert tree.root == nil or tree.root.color == "BLACK", "root must be black"
    assert tree.root == nil or tree.root.parent is None, "root has no parent"

    def walk(node, low, high):
        if node == nil:
            return 1
        v = node.card.numeric_value
        assert low <= v <= high, "binary-search-tree order violated"
        if node.color == "RED":
            assert node.left.color == "BLACK" and node.right.color == "BLACK", "red node with a red child"
        for child in (node.left, node.right):
            if child != nil:
                assert child.parent is node, "broken parent pointer"
        left = walk(node.left, low, v)
        right = walk(node.right, v, high)
        assert left == right, "paths have different black heights"
        return left + (1 if node.color == "BLACK" else 0)

    return walk(tree.root, -math.inf, math.inf)


def test_random_insertions_keep_all_red_black_properties():
    rng = random.Random(7)
    for _ in range(200):
        tree = RedBlackTree()
        values = [rng.randint(1, 60) for _ in range(rng.randint(1, 120))]  # duplicates included
        for v in values:
            tree.insert(card(v))
            check_invariants(tree)
        assert tree.size == len(values)
        assert [c.numeric_value for c in tree.get_sorted_cards()] == sorted(values)
        assert tree.find_min().numeric_value == min(values)
        assert tree.find_max().numeric_value == max(values)
        assert tree.get_tree_height() <= 2 * math.log2(len(values) + 1), "tree is not balanced"


def test_sorted_insertions_stay_balanced():
    tree = RedBlackTree()
    for v in range(1, 1025):
        tree.insert(card(v))
    check_invariants(tree)
    assert tree.get_tree_height() <= 2 * math.log2(1025)


def test_range_search_and_empty_tree():
    tree = RedBlackTree()
    assert tree.find_min() is None and tree.find_max() is None and tree.get_sorted_cards() == []
    for v in [5, 1, 9, 3, 7, 3]:
        tree.insert(card(v))
    assert sorted(c.numeric_value for c in tree.search_range(3, 7)) == [3, 3, 5, 7]
    tree.clear()
    assert tree.size == 0 and tree.get_sorted_cards() == []
