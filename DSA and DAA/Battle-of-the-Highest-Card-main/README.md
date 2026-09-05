# Battle of the Highest Card

A multiplayer card game where players compete to capture every card by playing the highest one each round — built on a **hand-implemented Red-Black Tree** rather than a library data structure.

Roughly 1,000 lines of Python across seven modules, with a Tkinter GUI.

---

## The Idea

The game rule is simple: every player reveals one card per round, and whoever plays the highest card takes the whole pile. Play continues until one player holds all the cards.

The interesting part isn't the rules — it's the data structure underneath. Each player's hand needs fast insertion (winning a pile adds many cards at once), fast maximum lookup (finding the highest card), and sorted traversal (displaying the hand in order). A self-balancing binary search tree gives all three in **O(log n)**, and a Red-Black Tree is the classic choice.

So instead of using a Python list and calling `sort()`, this project implements the Red-Black Tree from scratch — including the rotation and recolouring logic that makes it work.

---

## The Red-Black Tree

`red_black_tree.py` is a full implementation, not a wrapper:

| Operation | Complexity | Method |
|---|---|---|
| Insert with rebalancing | O(log n) | `insert()` → `_rb_insert()` → `_rb_insert_fixup()` |
| Left / right rotation | O(1) | `_left_rotate()`, `_right_rotate()` |
| Find highest card | O(log n) | `find_max()` |
| Find lowest card | O(log n) | `find_min()` |
| Range query | O(log n + k) | `search_range(low, high)` |
| Sorted hand output | O(n) | `get_sorted_cards()` via in-order traversal |
| Tree height | O(n) | `get_tree_height()` |

`_rb_insert_fixup()` handles all the standard recolouring and rotation cases that restore the red-black properties after an insertion, keeping the tree height bounded at 2·log(n+1) so no operation degrades to a linear scan.

The `get_tree_height()` method is exposed to the UI, so you can watch the tree stay balanced as hands grow and shrink during play.

---

## Architecture

```
main.py                Entry point
gui_interface.py       Tkinter GUI — board, controls, live game log
game_engine.py         Round orchestration and game state
game_logic.py          Card comparison, round resolution, win detection
player_manager.py      Player entity, turn rotation, elimination
card_game_engine.py    Deck construction and dealing
red_black_tree.py      Red-Black Tree implementation
```

**Separation of concerns:** the tree knows nothing about cards-as-a-game, the game logic knows nothing about Tkinter, and the GUI holds no game state of its own. Each layer can be tested or swapped independently.

---

## Features

- **Multiplayer** — add any number of players; turn order rotates automatically
- **Won-pile mechanic** — when a hand empties, `refill_hand_from_won_pile()` reloads captured cards back into play
- **Elimination** — players with no cards left are removed; the last player standing wins
- **Game history** — the last several rounds are recorded and displayed in a live log
- **Tkinter GUI** — dark-themed board with player panels, a scrollable event log, and controls for dealing and playing rounds

---

## Running It

**Prerequisites:** Python 3.x. Tkinter ships with most Python installations.

```bash
git clone https://github.com/Pranava-M/DSA-and-DAA.git
cd "DSA-and-DAA/DSA and DAA/Battle-of-the-Highest-Card-main"
python main.py
```

---

## What I'd Explain in an Interview

The honest reason a Red-Black Tree is here: for a 52-card deck a sorted list would be perfectly fast, and this is over-engineering by design. The point was to implement the rebalancing logic correctly rather than to hit a performance target — `_rb_insert_fixup` and the two rotation methods are the parts worth reading. The structure only starts to earn its keep at large hand sizes or with repeated range queries, which is exactly the trade-off worth being able to articulate.

---

## Possible Next Steps

- Unit tests asserting the red-black invariants hold after randomised insertion sequences
- Benchmark tree insertion against `list.sort()` across deck sizes to show where the crossover actually is
- Add deletion with rebalancing (currently only insertion is implemented)
- Network multiplayer over sockets
