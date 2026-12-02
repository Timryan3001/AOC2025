"""Advent of Code 2025 - Day 11"""

from __future__ import annotations

import sys
from functools import cache
from pathlib import Path
from typing import Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from aoc_utils import fetch_input, get_day_from_filename


def parse_input(raw: str) -> dict[str, list[str]]:
    """Convert the raw puzzle input into a graph representation.
    
    Returns a dictionary where keys are device names and values are lists
    of devices that the key device outputs to.
    """
    graph: dict[str, list[str]] = {}
    
    for line in raw.strip().splitlines():
        if ":" not in line:
            continue
        
        device, outputs_str = line.split(":", 1)
        device = device.strip()
        outputs = outputs_str.strip().split()
        
        graph[device] = outputs
    
    return graph


def find_all_paths(graph: dict[str, list[str]], start: str, end: str) -> list[list[str]]:
    """Find all paths from start to end in the directed graph.
    
    Uses Depth-First Search (DFS) to explore all possible paths.
    Since data can't flow backwards, we don't need to worry about cycles,
    but we still track visited nodes in the current path to avoid loops.
    
    Args:
        graph: Dictionary mapping devices to their output devices
        start: Starting device name
        end: Target device name
        
    Returns:
        List of all paths, where each path is a list of device names
    """
    all_paths: list[list[str]] = []
    
    def dfs(current: str, path: list[str]) -> None:
        """Recursive DFS helper function."""
        # Add current node to path
        path.append(current)
        
        # If we've reached the target, save this path
        if current == end:
            all_paths.append(path.copy())
            path.pop()  # Backtrack
            return
        
        # Explore all neighbors (output devices)
        if current in graph:
            for neighbor in graph[current]:
                # Only visit if not already in current path (avoid cycles)
                if neighbor not in path:
                    dfs(neighbor, path)
        
        # Backtrack: remove current node from path
        path.pop()
    
    # Start DFS from the starting node
    dfs(start, [])
    
    return all_paths


def solve_part1(data: Iterable[str] | dict[str, list[str]]) -> int:
    """Solve part 1: Count all paths from 'you' to 'out'."""

    graph = data
    
    # Find all paths from 'you' to 'out'
    paths = find_all_paths(graph, "you", "out")
    
    return len(paths)


def count_paths(graph: dict[str, list[str]], start: str, end: str) -> int:
    """Count paths from start to end without listing them.

    Data only flows forwards (no cycles), so the number of paths from a
    device to `end` never changes - work it out once per device and cache it.
    """
    @cache
    def paths_from(device: str) -> int:
        if device == end:
            return 1
        return sum(paths_from(nxt) for nxt in graph.get(device, []))

    return paths_from(start)


def solve_part2(graph: dict[str, list[str]]) -> int:
    """Solve part 2: Count paths from 'svr' to 'out' that visit both 'dac' and 'fft'.

    A valid path passes through dac and fft in one of two orders. Each order
    splits into three independent legs, so multiply the path counts of the legs.
    Only one order can be non-zero (otherwise there'd be a cycle).
    """
    def via(*stops: str) -> int:
        total = 1
        for a, b in zip(stops, stops[1:]):
            total *= count_paths(graph, a, b)
        return total

    return via("svr", "dac", "fft", "out") + via("svr", "fft", "dac", "out")


EXAMPLE_PART2 = """\
svr: aaa bbb
aaa: fft
fft: ccc
bbb: tty
tty: ccc
ccc: ddd eee
ddd: hub
hub: fff
eee: dac
dac: fff
fff: ggg hhh
ggg: out
hhh: out
"""


def main() -> None:
    assert solve_part2(parse_input(EXAMPLE_PART2)) == 2

    day = get_day_from_filename(__file__)
    raw = fetch_input(day)
    graph = parse_input(raw)
    print(f"Part 1: {solve_part1(graph)}")
    print(f"Part 2: {solve_part2(graph)}")


if __name__ == "__main__":
    # Uncomment to test with example first:
    # test_example()
    main()
