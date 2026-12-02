"""Advent of Code 2025 - Day 08"""

from __future__ import annotations

import sys
from math import dist
from pathlib import Path
from typing import Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from aoc_utils import fetch_input, get_day_from_filename


def parse_input(raw: str) -> list[str]:
    """Convert the raw puzzle input into a structured representation."""
    return raw.strip().splitlines()


def solve_part1(data: Iterable[str]) -> int:
    """Solve part 1 of the puzzle."""
    grid = list(data)
    coordinates = []
    for coord in grid:
        x,y,z = coord.split(',')
        coordinates.append((int(x),int(y),int(z)))        
    #print(coordinates)

    # Collect all connections as (coord1, coord2, distance) tuples
    # Use i < j to avoid counting the same connection twice (A->B and B->A)
    all_connections = []
    for i, coord1 in enumerate(coordinates):
        for j, coord2 in enumerate(coordinates):
            if i < j:  # Only consider each unique pair once
                distance = dist(coord1, coord2)
                all_connections.append((coord1, coord2, distance))
    
    # Sort by distance and get the 10 shortest
    all_connections.sort(key=lambda x: x[2])  # Sort by distance (3rd element)
    shortest_10 = all_connections[:1000]
    
    # Union-Find data structure to track circuits
    # Each coordinate maps to its parent (initially itself)
    parent = {coord: coord for coord in coordinates}
    
    def find(coord):
        """Find the root of the circuit containing this coordinate."""
        if parent[coord] != coord:
            parent[coord] = find(parent[coord])  # Path compression
        return parent[coord]
    
    def union(coord1, coord2):
        """Merge two circuits if they're different."""
        root1 = find(coord1)
        root2 = find(coord2)
        if root1 != root2:
            parent[root2] = root1  # Merge root2 into root1
    
    # Connect the 10 shortest connections
    for coord1, coord2, distance in shortest_10:
        union(coord1, coord2)
    
    # Count circuit sizes
    circuit_sizes = {}
    for coord in coordinates:
        root = find(coord)
        circuit_sizes[root] = circuit_sizes.get(root, 0) + 1
    
    # Get the 3 largest circuit sizes
    sizes = sorted(circuit_sizes.values(), reverse=True)
    top_3_sizes = sizes[:3]
    
    # Multiply the 3 largest circuit sizes
    result = top_3_sizes[0] * top_3_sizes[1] * top_3_sizes[2]
    
    return result


def solve_part2(data: Iterable[str]) -> int:
    """Solve part 2 of the puzzle.

    Keep connecting the closest pairs until every junction box is in one
    circuit, then multiply the X coordinates of the last pair connected.
    """
    coordinates = [tuple(map(int, line.split(','))) for line in data]

    # Every unique pair, closest first
    pairs = sorted(
        (dist(coordinates[i], coordinates[j]), i, j)
        for i in range(len(coordinates))
        for j in range(i + 1, len(coordinates))
    )

    parent = list(range(len(coordinates)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]  # Path halving
            i = parent[i]
        return i

    circuits = len(coordinates)
    for _, i, j in pairs:
        root_i, root_j = find(i), find(j)
        if root_i == root_j:
            continue  # Already in the same circuit
        parent[root_j] = root_i
        circuits -= 1
        if circuits == 1:
            # This connection joined the last two circuits
            return coordinates[i][0] * coordinates[j][0]

    raise ValueError("Junction boxes never formed a single circuit")


def main() -> None:
    day = get_day_from_filename(__file__)
    raw = fetch_input(day)
    data = parse_input(raw)
    #print(data)
    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
