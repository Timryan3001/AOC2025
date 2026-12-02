"""Advent of Code 2025 - Day 10"""

from __future__ import annotations

import re
import sys
from functools import cache
from itertools import combinations
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from aoc_utils import fetch_input, get_day_from_filename

# A machine is (target light pattern, list of buttons, joltage targets).
# Each button is a tuple of the counter/light indexes it affects.
Machine = tuple[tuple[int, ...], list[tuple[int, ...]], tuple[int, ...]]


def parse_input(raw: str) -> list[Machine]:
    """Convert the raw puzzle input into a structured representation."""
    machines = []
    for line in raw.strip().splitlines():
        lights = re.search(r"\[([.#]+)\]", line).group(1)
        buttons = [tuple(map(int, b.split(","))) for b in re.findall(r"\(([\d,]+)\)", line)]
        joltage = tuple(map(int, re.search(r"\{([\d,]+)\}", line).group(1).split(",")))
        target = tuple(1 if c == "#" else 0 for c in lights)
        machines.append((target, buttons, joltage))
    return machines


def button_combos(buttons: list[tuple[int, ...]], n: int) -> dict[tuple[int, ...], list[tuple[int, tuple[int, ...]]]]:
    """Every subset of buttons pressed once each, grouped by the parity pattern it produces.

    Returns {parity_pattern: [(presses, effect_vector), ...]}.
    Pressing a button twice is the same as not pressing it (for parity), so
    these subsets cover every possible parity outcome.
    """
    combos: dict[tuple[int, ...], list[tuple[int, tuple[int, ...]]]] = {}
    for k in range(len(buttons) + 1):
        for subset in combinations(buttons, k):
            effect = [0] * n
            for button in subset:
                for i in button:
                    effect[i] += 1
            parity = tuple(e % 2 for e in effect)
            combos.setdefault(parity, []).append((k, tuple(effect)))
    return combos


def min_presses_lights(machine: Machine) -> int:
    """Fewest presses to toggle the lights into the target pattern."""
    target, buttons, _ = machine
    combos = button_combos(buttons, len(target))
    return min(presses for presses, _ in combos[target])


def min_presses_joltage(machine: Machine) -> int:
    """Fewest presses to bring every counter to exactly its joltage target.

    Any solution splits into: one press of each button in some subset S
    (fixing the parity of every counter), plus an even number of extra
    presses of each button. So
        f(t) = min over subsets S with parity(S) == t % 2 and S <= t
               of |S| + 2 * f((t - S) / 2)
    which halves the targets each step, so the recursion stays shallow.
    """
    _, buttons, joltage = machine
    combos = button_combos(buttons, len(joltage))

    @cache
    def solve(target: tuple[int, ...]) -> float:
        if not any(target):
            return 0
        best = float("inf")
        parity = tuple(t % 2 for t in target)
        for presses, effect in combos.get(parity, []):
            if all(e <= t for e, t in zip(effect, target)):
                half = tuple((t - e) // 2 for t, e in zip(target, effect))
                best = min(best, presses + 2 * solve(half))
        return best

    result = solve(joltage)
    if result == float("inf"):
        raise ValueError(f"No solution for machine {machine}")
    return int(result)


def solve_part1(data: list[Machine]) -> int:
    """Solve part 1 of the puzzle."""
    return sum(min_presses_lights(m) for m in data)


def solve_part2(data: list[Machine]) -> int:
    """Solve part 2 of the puzzle."""
    return sum(min_presses_joltage(m) for m in data)


EXAMPLE = """\
[.##.] (3) (1,3) (2) (2,3) (0,2) (0,1) {3,5,4,7}
[...#.] (0,2,3,4) (2,3) (0,4) (0,1,2) (1,2,3,4) {7,5,12,7,2}
[.###.#] (0,1,2,3,4) (0,3,4) (0,1,2,4,5) (1,2) {10,11,11,5,10,5}
"""


def main() -> None:
    example = parse_input(EXAMPLE)
    assert solve_part1(example) == 7, solve_part1(example)
    assert solve_part2(example) == 33, solve_part2(example)

    day = get_day_from_filename(__file__)
    raw = fetch_input(day)
    data = parse_input(raw)
    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
