# Data Structures and Algorithms Projects

Six projects from my Data Structures and Algorithms (DSA) and Design and Analysis of Algorithms (DAA) coursework.
Each one is built around a specific data structure or algorithm design technique, implemented by hand rather
than taken from a library, so the behaviour and complexity of the technique are visible in the code.

| Project | What it demonstrates | Language |
| --- | --- | --- |
| [Battle of the Highest Card](DSA%20and%20DAA/Battle-of-the-Highest-Card-main) | A multiplayer card game whose hands are stored in a **Red-Black Tree** written from scratch, with rotations and recolouring for O(log n) insertion and min/max lookup. Tkinter GUI. | Python |
| [Flood-It Algorithm Solver](DSA%20and%20DAA/Flood-it/Flood_it_final-main) | The Flood-It puzzle solved four ways — **greedy (bucket sort + BFS), divide and conquer, backtracking and dynamic programming** — side by side, with an algorithm report and a visual decision tree. | Java (Swing) |
| [Flood-It, Simon style](DSA%20and%20DAA/Flood-it%20(basic)/Flood-it-main) | The playable version of the puzzle: BFS flood fill, move counter, win detection and configurable grid size. | Java (Swing) |
| [Quantum-Secure Network Threat Analyzer](DSA%20and%20DAA/Quantum%20Secure%20Network%20Threat/Quantum-Secure-Network-Threat-Analyzer-main) | A Tkinter dashboard that simulates network traffic and flags threats, with **graphs (NetworkX), hash tables, stacks, queues and trees** each in its own module. | Python |
| [Sleep Detector](DSA%20and%20DAA/Sleep%20_%20Detector/Sleep-Detector-main) | Real-time drowsiness detection from a webcam using MediaPipe face landmarks and the **eye aspect ratio**, smoothed with a **deque** sliding window. | Python, Flask, OpenCV |
| [Event Management System](DSA%20and%20DAA/event-management/event-management-system-main) | A Tkinter app for running workshops, registrations, certificates and payments, built on hand-written **Bloom filter, linked list, AVL tree, priority queue, trie, cache and graph** structures, with Matplotlib charts. | Python |

## Running a project

Each folder is self-contained and has its own README with details. In general:

```bash
git clone https://github.com/Pranava-M/DSA-and-DAA.git
cd "DSA-and-DAA/DSA and DAA/<project folder>"

# Python projects
pip install -r requirements.txt   # where present; the Sleep Detector needs Python 3.9–3.12
python main.py                    # or app.py / event_management.py

# Java projects — each solver file is a standalone program, so compile one at a time
javac FloodItPro.java && java FloodItPro    # also FloodItAll, FloodItBt, FloodItDP, FloodItSimonStyle
```

## Tests

```bash
pip install -r requirements-dev.txt     # Python 3.9–3.12
python -m pytest -q
```

The tests check the hand-written data structures against their definitions — Red-Black Tree properties over
thousands of random insertions, AVL balance through inserts and deletes, Bloom filter, trie, LRU cache, priority
queue and the workshop waitlist — plus deadlock regressions for the threat analyzer and the sleep detector's
eye-aspect-ratio maths. CI also compiles every Java program.

## Repository structure

```text
DSA and DAA/
├── Battle-of-the-Highest-Card-main/      Red-Black Tree card game
├── Flood-it/Flood_it_final-main/         four algorithmic Flood-It solvers + report
├── Flood-it (basic)/Flood-it-main/       playable Flood-It
├── Quantum Secure Network Threat/        DSA-based threat analyzer
├── Sleep _ Detector/                     webcam drowsiness detection
└── event-management/                     event management system
```

---

### Author

**Pranav Machireddy** — B.Tech Computer Science and Engineering, Amrita Vishwa Vidyapeetham  
[Portfolio](https://pranav-machireddy.netlify.app) · [LinkedIn](https://www.linkedin.com/in/pranav-machireddy-554163311) · [GitHub](https://github.com/Pranava-M)
