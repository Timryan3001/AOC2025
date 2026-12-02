"""Advent of Code 2025 - Day 12"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from aoc_utils import fetch_input, get_day_from_filename


def parse_input_simple(raw: str) -> tuple[list[str], list[str]]:
    """Parse input using simpler approach: split on double newlines."""
    groups = raw.rstrip().split('\n\n')
    # Presents are all groups except the last one
    presents = groups[:-1]
    # Regions are in the last group, split by newlines
    regions = groups[-1].split('\n')
    return presents, regions


def rotate_90(grid: list[list[str]]) -> list[list[str]]:
    """Rotate grid 90 degrees clockwise."""
    rows, cols = len(grid), len(grid[0])
    rotated = [['.' for _ in range(rows)] for _ in range(cols)]
    for r in range(rows):
        for c in range(cols):
            rotated[c][rows - 1 - r] = grid[r][c]
    return rotated


def flip_horizontal(grid: list[list[str]]) -> list[list[str]]:
    """Flip grid horizontally."""
    return [row[::-1] for row in grid]


def flip_vertical(grid: list[list[str]]) -> list[list[str]]:
    """Flip grid vertically."""
    return grid[::-1]


def get_all_transformations(shape: list[list[str]]) -> list[list[list[str]]]:
    """Get all unique rotations and flips of a shape."""
    transformations = []
    seen = set()
    
    # Generate all 8 transformations: 4 rotations × 2 flips
    variants = [shape]
    variants.append(flip_horizontal(shape))
    variants.append(flip_vertical(shape))
    variants.append(flip_horizontal(flip_vertical(shape)))
    
    for variant in variants:
        current = variant
        for _ in range(4):  # 0°, 90°, 180°, 270°
            shape_str = '\n'.join(''.join(row) for row in current)
            if shape_str not in seen:
                seen.add(shape_str)
                transformations.append([row[:] for row in current])
            current = rotate_90(current)
    
    return transformations


def get_shape_cells(shape: list[list[str]]) -> tuple[list[tuple[int, int]], int, int]:
    """Get list of (row, col) positions where shape has '#', and bounding box."""
    cells = []
    min_r, min_c = float('inf'), float('inf')
    max_r, max_c = -1, -1
    for r, row in enumerate(shape):
        for c, cell in enumerate(row):
            if cell == '#':
                cells.append((r, c))
                min_r = min(min_r, r)
                min_c = min(min_c, c)
                max_r = max(max_r, r)
                max_c = max(max_c, c)
    # Normalize to start at (0,0)
    if cells:
        normalized = [(r - min_r, c - min_c) for r, c in cells]
        height = max_r - min_r + 1
        width = max_c - min_c + 1
        return normalized, height, width
    return cells, 0, 0


def can_place(occupied: set[tuple[int, int]], shape_cells: list[tuple[int, int]], 
              start_r: int, start_c: int, shape_h: int, shape_w: int, 
              region_h: int, region_w: int) -> bool:
    """Check if shape can be placed at (start_r, start_c) in region."""
    # Quick bounds check first
    if start_r + shape_h > region_h or start_c + shape_w > region_w:
        return False
    if start_r < 0 or start_c < 0:
        return False
    
    # Check each cell using set lookup (much faster)
    for dr, dc in shape_cells:
        r, c = start_r + dr, start_c + dc
        if (r, c) in occupied:
            return False
    return True


def place_shape(occupied: set[tuple[int, int]], shape_cells: list[tuple[int, int]], 
                start_r: int, start_c: int) -> None:
    """Place shape at (start_r, start_c) in region."""
    for dr, dc in shape_cells:
        r, c = start_r + dr, start_c + dc
        occupied.add((r, c))


def remove_shape(occupied: set[tuple[int, int]], shape_cells: list[tuple[int, int]], 
                 start_r: int, start_c: int) -> None:
    """Remove shape from region."""
    for dr, dc in shape_cells:
        r, c = start_r + dr, start_c + dc
        occupied.remove((r, c))


def solve_region(width: int, height: int, required: list[int], 
                 shape_transformations: dict[int, list[tuple[list[tuple[int, int]], int, int]]],
                 shape_areas: dict[int, int]) -> bool:
    """Try to fit all required presents in the region using backtracking."""
    # Early exit: check if total area exceeds grid area
    total_area = sum(shape_areas[shape_idx] * count for shape_idx, count in enumerate(required))
    grid_area = width * height
    if total_area > grid_area:
        return False
    
    # Create list of presents to place with their areas
    presents_to_place = []
    for shape_idx, count in enumerate(required):
        area = shape_areas[shape_idx]
        for _ in range(count):
            presents_to_place.append((shape_idx, area))
    
    if not presents_to_place:
        return True
    
    # Sort by area (largest first) - this helps prune the search space faster
    presents_to_place.sort(key=lambda x: x[1], reverse=True)
    
    # Use a set for occupied cells (much faster than 2D array lookups)
    occupied = set()
    
    # Precompute remaining areas for each position
    def get_remaining_area(idx: int) -> int:
        return sum(area for _, area in presents_to_place[idx:])
    
    def backtrack(present_idx: int) -> bool:
        if present_idx >= len(presents_to_place):
            return True
        
        shape_idx, shape_area = presents_to_place[present_idx]
        transformations = shape_transformations[shape_idx]
        
        # Early exit: check if remaining area fits
        remaining_area = get_remaining_area(present_idx)
        available_area = grid_area - len(occupied)
        if remaining_area > available_area:
            return False
        
        # Try each transformation
        for trans_cells, trans_h, trans_w in transformations:
            # Only try positions where the shape could fit
            max_r = height - trans_h + 1
            max_c = width - trans_w + 1
            if max_r <= 0 or max_c <= 0:
                continue
            
            # Try positions in a more strategic order (top-left to bottom-right)
            for r in range(max_r):
                for c in range(max_c):
                    if can_place(occupied, trans_cells, r, c, trans_h, trans_w, height, width):
                        # Place the shape
                        place_shape(occupied, trans_cells, r, c)
                        
                        # Recursively try to place remaining presents
                        if backtrack(present_idx + 1):
                            return True
                        
                        # Backtrack: remove the shape
                        remove_shape(occupied, trans_cells, r, c)
        
        return False
    
    return backtrack(0)


def solve_part1(data: Iterable[str]) -> int:
    """Solve part 1: count regions that can fit all presents using heuristic + backtracking."""
    raw = '\n'.join(data)
    presents, regions = parse_input_simple(raw)
    
    # Calculate density (number of '#' cells) for each present shape
    density = [present.count('#') for present in presents]
    
    # Precompute all transformations and areas for each shape (for Maybe cases)
    shape_transformations = {}
    shape_areas = {}
    for shape_idx, present in enumerate(presents):
        # Parse the present shape (skip the "N:" line and get the grid)
        lines = present.strip().split('\n')
        shape_lines = []
        for line in lines[1:]:  # Skip the "N:" line
            if line.strip():
                shape_lines.append(list(line.strip()))
        if shape_lines:
            transformations = get_all_transformations(shape_lines)
            shape_transformations[shape_idx] = [
                get_shape_cells(trans) for trans in transformations
            ]
            shape_areas[shape_idx] = density[shape_idx]
    
    NO, Maybe, Definitely = 0, 1, 2
    results = []
    
    for region in regions:
        if not region.strip():
            continue
        xy, counts_str = region.split(": ")
        counts = [int(x) for x in counts_str.split(' ')]
        x, y = [int(v) for v in xy.split('x')]
        
        # Calculate minimum space needed
        min_space = sum(a * b for a, b in zip(counts, density))
        total_presents = sum(counts)
        grid_area = x * y
        
        # Heuristic 1: If total area needed > grid area, impossible
        if min_space > grid_area:
            results.append(NO)
        # Heuristic 2: If we can fit each present in its own 3x3 space, definitely possible
        elif total_presents <= (x // 3) * (y // 3):
            results.append(Definitely)
        else:
            # Need to actually check with backtracking
            if solve_region(x, y, counts, shape_transformations, shape_areas):
                results.append(Definitely)
            else:
                results.append(NO)
    
    # Count how many regions can fit all presents (Definitely)
    return results.count(Definitely)


def main() -> None:
    day = get_day_from_filename(__file__)
    raw = fetch_input(day)
    data = raw.splitlines()
    print(f"Part 1: {solve_part1(data)}")
    # Day 12 is the final day: there's no part 2 puzzle. The last star is
    # awarded once every other star is collected.
    print("Part 2: free star once all other 23 stars are collected")


if __name__ == "__main__":
    main()
