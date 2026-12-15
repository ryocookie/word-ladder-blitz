# word-ladder-blitz

[![make.fun · u-kiencx-word-ladder-blitz-fastest-exact-python-solver-bec26242](https://make.fun/badge/u-kiencx-word-ladder-blitz-fastest-exact-python-solver-bec26242.svg)](https://make.fun/bounty/u-kiencx-word-ladder-blitz-fastest-exact-python-solver-bec26242?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-word-ladder-blitz-fastest-exact-python-solver-bec26242)
[![rank](https://make.fun/badge/u-kiencx-word-ladder-blitz-fastest-exact-python-solver-bec26242/ryocookie/word-ladder-blitz/rank.svg)](https://make.fun/bounty/u-kiencx-word-ladder-blitz-fastest-exact-python-solver-bec26242/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-word-ladder-blitz-fastest-exact-python-solver-bec26242)
[![reward](https://make.fun/badge/u-kiencx-word-ladder-blitz-fastest-exact-python-solver-bec26242/ryocookie/word-ladder-blitz/reward.svg)](https://make.fun/bounty/u-kiencx-word-ladder-blitz-fastest-exact-python-solver-bec26242?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-word-ladder-blitz-fastest-exact-python-solver-bec26242)

Exact solver for the make.fun bounty "Word Ladder Blitz: Fastest Exact
Python Solver". For every case in a batch it prints the fewest one-letter
substitutions that turn the start word into the target word through
dictionary words, or -1 when no chain exists.

## Method

- Words are encoded as integers with one byte per letter
  (`int.from_bytes`), so neighbour generation and pattern keys are plain
  integer operations.
- The search is a level-synchronized bidirectional BFS: whole frontier
  levels are expanded, always the smaller frontier first, and the search
  stops once the two frontier depths prove the best meeting found is
  optimal. Expanding whole levels (never one word at a time) keeps the
  answer exact.
- Neighbours come from two strategies chosen adaptively. While the search
  is small, the 25 one-letter variants per position are generated and
  tested against the dictionary set. Once enough nodes have been expanded
  that it pays off, wildcard buckets are built (words grouped by the code
  with one byte cleared) and neighbours are read from buckets; each bucket
  is scanned at most once per side because the first scan reaches every
  word in it.
- Trivial cases are answered without building anything: start equal to
  target gives 0, and a Hamming distance of 1 (counted with a few integer
  ops) gives 1.

## Run

Python 3.13, standard library only:

```
python3.13 -P -s main.py
```

The program reads the test's cases from the `.in` file in
`MAKEFUN_INPUT_DIR` (default `/input`) and writes the answers to the
matching `.out` file in `MAKEFUN_OUTPUT_DIR` (default `/output`). When no
input file is present it falls back to reading standard input and writing
standard output.
