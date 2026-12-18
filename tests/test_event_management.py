"""Tests for the hand-written data structures and workshop rules in the Event Management System."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "DSA and DAA" / "event-management" / "event-management-system-main"))
import event_management as em  # noqa: E402


def workshop(title, seats=2):
    return em.Workshop(title, seats)


def user(n):
    return em.User(f"U{n}", f"User {n}", f"u{n}@example.test")


def avl_height(node):
    return 0 if node is None else 1 + max(avl_height(node.left), avl_height(node.right))


def assert_avl(node):
    if node is None:
        return
    assert abs(avl_height(node.left) - avl_height(node.right)) <= 1, "AVL tree is unbalanced"
    if node.left:
        assert node.left.workshop.title < node.workshop.title
    if node.right:
        assert node.right.workshop.title > node.workshop.title
    assert_avl(node.left)
    assert_avl(node.right)


def test_avl_tree_stays_balanced_through_inserts_and_deletes():
    rng = random.Random(3)
    tree = em.AVLTree()
    titles = [f"Workshop {i:03d}" for i in range(300)]
    rng.shuffle(titles)
    for t in titles:
        tree.insert(workshop(t))
        assert_avl(tree.root)
    assert [w.title for w in tree.inorder()] == sorted(titles)
    for t in titles[:150]:
        tree.delete(t)
        assert_avl(tree.root)
        assert tree.search(t) is None
    assert sorted(w.title for w in tree.inorder()) == sorted(titles[150:])


def test_bloom_filter_has_no_false_negatives():
    bf = em.BloomFilter(size=5000, hash_count=3)
    emails = [f"person{i}@example.test" for i in range(500)]
    for e in emails:
        bf.add(e)
    assert all(bf.contains(e) for e in emails)


def test_trie_finds_workshops_by_prefix_case_insensitively():
    trie = em.Trie()
    python, pandas, java = workshop("Python Basics"), workshop("Pandas"), workshop("Java")
    for w in (python, pandas, java):
        trie.insert(w.title, w)
    assert set(trie.search_prefix("p")) == {python, pandas}
    assert trie.search_prefix("PYTH") == [python]
    assert trie.search_prefix("rust") == []


def test_cache_evicts_the_least_recently_used_entry():
    cache = em.Cache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1          # "b" is now least recently used
    cache.put("c", 3)
    assert cache.get("b") is None and cache.get("a") == 1 and cache.get("c") == 3


def test_priority_queue_pops_lowest_priority_first_and_keeps_insertion_order_on_ties():
    pq = em.PriorityQueue()
    for item, prio in [("x", 2), ("a", 1), ("b", 1), ("z", 3)]:
        pq.push(item, prio)
    assert [pq.pop() for _ in range(4)] == ["a", "b", "x", "z"]


def test_waitlist_is_first_come_first_served():
    w = workshop("Git", seats=1)
    u1, u2, u3 = user(1), user(2), user(3)
    assert w.register_user(u1) == "registered"
    assert w.register_user(u2) == "waitlist_1"
    assert w.register_user(u3) == "waitlist_2"
    assert w.get_waitlist_position(u3) == 2
    w.remove_user(u1)                     # a seat frees up: the first person waiting gets it
    assert w.registered_users == [u2]
    assert w.get_waitlist_position(u3) == 1


def test_workshop_series_do_not_share_their_workshop_lists():
    first, second = em.WorkshopSeries("Series A"), em.WorkshopSeries("Series B")
    first.add_workshop(workshop("Intro"))
    assert second.workshops == []


def test_graph_shortest_path():
    g = em.Graph()
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 1)
    g.add_edge("A", "C", 5)
    result = g.shortest_path("A", "C")
    assert result is not None
    assert "B" in str(result)
