"""Advent of Code 2025 - Day 6"""

from __future__ import annotations

import math
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from aoc_utils import fetch_input, get_day_from_filename

# A problem is (operator, rows), where rows are the number rows sliced to
# exactly this problem's columns, e.g. ("*", ["123", " 45", "  6"]).
Problem = tuple[str, list[str]]


def parse_input(raw: str) -> list[Problem]:
    """Split the worksheet into problems.

    Column alignment matters for part 2, so lines are padded to the same
    width rather than stripped. Problems are separated by columns that are
    blank in every line.
    """
    lines = raw.rstrip("\r\n").splitlines()
    width = max(len(line) for line in lines)
    lines = [line.ljust(width) for line in lines]
    *number_rows, operator_row = lines

    blank = [all(line[c] == " " for line in lines) for c in range(width)]

    problems = []
    start = 0
    for c in range(width + 1):
        if c == width or blank[c]:
            if c > start:
                operator = operator_row[start:c].strip()
                problems.append((operator, [row[start:c] for row in number_rows]))
            start = c + 1
    return problems


def evaluate(operator: str, numbers: list[int]) -> int:
    return sum(numbers) if operator == "+" else math.prod(numbers)


def solve_part1(problems: list[Problem]) -> int:
    """Each row is a number."""
    return sum(evaluate(op, [int(row) for row in rows]) for op, rows in problems)


def solve_part2(problems: list[Problem]) -> int:
    """Each column is a number, read top to bottom.

    The puzzle reads columns right to left, but + and * don't care about order.
    """
    total = 0
    for op, rows in problems:
        numbers = [int("".join(row[c] for row in rows)) for c in range(len(rows[0]))]
        total += evaluate(op, numbers)
    return total


EXAMPLE = (
    "123 328  51 64 \n"
    " 45 64  387 23 \n"
    "  6 98  215 314\n"
    "*   +   *   +  \n"
)


def main() -> None:
    example = parse_input(EXAMPLE)
    assert solve_part1(example) == 4277556, solve_part1(example)
    assert solve_part2(example) == 3263827, solve_part2(example)

    day = get_day_from_filename(__file__)
    raw = fetch_input(day)
    data = parse_input(raw)
    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
