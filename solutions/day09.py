"""Advent of Code 2025 - Day XX"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable

from shapely import Polygon

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from aoc_utils import fetch_input, get_day_from_filename


def parse_input(raw: str) -> list[tuple[int, int]]:
    """Convert the raw puzzle input into a structured representation."""
    lines = raw.strip().splitlines()
    coordinates = []
    for coordinate in lines:
        x, y = coordinate.split(',')
        coordinates.append((int(x), int(y)))
    return coordinates


def solve_part1(data: Iterable[tuple[int, int]]) -> int:
    """Solve part 1 of the puzzle."""
    coordinates = list(data)
    # Go over each coordinate and find the distance to all the other coordinates
    areas = []
    for i, coord1 in enumerate(coordinates):
        for j, coord2 in enumerate(coordinates):
            if i != j:  # Don't compare a coordinate with itself
                x, y = coord1
                x1, y1 = coord2
                distancex = abs(x - x1)+1
                distancey = abs(y - y1)+1
                area = distancex * distancey
                areas.append(area)
    
    return max(areas) if areas else 0


def solve_part2(data: Iterable[tuple[int, int]]) -> int:
    """Solve part 2 of the puzzle."""
    coordinates = list(data)
    
    # Create master polygon from coordinates in order
    # The coordinates form a polygon boundary where each point connects to the next
    # (and the last connects back to the first, wrapping around)
    # Shapely Polygon automatically closes the ring if first != last
    master_polygon = Polygon(coordinates)
    
    # Go through each pair of coordinates and check if their rectangle is within the master polygon
    trusted_rectangles = []
    for i, coord1 in enumerate(coordinates):
        for j, coord2 in enumerate(coordinates):
            if i < j:  # Only check each pair once
                x1, y1 = coord1
                x2, y2 = coord2
                
                # Build rectangle from opposite corners
                # Get min/max to ensure we have the correct rectangle bounds
                min_x = min(x1, x2)
                max_x = max(x1, x2)
                min_y = min(y1, y2)
                max_y = max(y1, y2)
                
                # Create rectangle polygon with all four corners
                # Note: Polygon requires the first and last point to be the same (closed ring)
                rectangle = Polygon([
                    (min_x, min_y),
                    (max_x, min_y),
                    (max_x, max_y),
                    (min_x, max_y)
                ])
                
                # Check if rectangle is fully contained within master polygon
                # Using contains() checks if the rectangle is completely inside
                if rectangle.covered_by(master_polygon):    
                    # Calculate area of the rectangle
                    area = abs((max_x - min_x)+1) * abs((max_y - min_y)+1)
                    trusted_rectangles.append(area)
    
    return max(trusted_rectangles) if trusted_rectangles else 0


def main() -> None:
    day = get_day_from_filename(__file__)
    raw = fetch_input(day)
    data = parse_input(raw)
    # print(list(data))
    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
