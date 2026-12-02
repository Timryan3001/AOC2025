"""Advent of Code 2025 - Day 07 - robot did today because I had to catchup and had no time to solve it"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from aoc_utils import fetch_input, get_day_from_filename


def parse_input(raw: str) -> list[str]:
    """Convert the raw puzzle input into a structured representation."""
    return raw.strip().splitlines()


def solve_part1(data: Iterable[str], debug: bool = False) -> int:
    """Solve part 1 of the puzzle."""
    grid = list(data)
    rows = len(grid)
    cols = len(grid[0]) if grid else 0
    
    # Find starting position
    start_row, start_col = -1, -1
    for r, row in enumerate(grid):
        if 'S' in row:
            start_row = r
            start_col = row.index('S')
            break
    
    # Precompute splitter positions for each column for fast lookup
    # splitters_by_col[col] = sorted list of row indices where splitters exist
    splitters_by_col: dict[int, list[int]] = {}
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '^':
                if c not in splitters_by_col:
                    splitters_by_col[c] = []
                splitters_by_col[c].append(r)
    
    # Sort each column's splitter list for binary search
    for col in splitters_by_col:
        splitters_by_col[col].sort()
    
    # Track unique splitters hit
    unique_splitters = set()
    
    # Track processed beam starting positions to avoid duplicate work
    processed_beams = set()
    
    # Queue of beam positions to process
    # Each beam is represented by its starting position (row, col)
    beams = [(start_row, start_col)]
    
    while beams:
        new_beams = []
        
        for beam_row, beam_col in beams:
            # Skip if we've already processed this beam starting position
            beam_key = (beam_row, beam_col)
            if beam_key in processed_beams:
                continue
            processed_beams.add(beam_key)
            
            # Find the next splitter in this column starting from beam_row
            # Use binary search to find the first splitter at or below beam_row
            if beam_col in splitters_by_col:
                splitter_rows = splitters_by_col[beam_col]
                # Find first splitter row >= beam_row
                next_splitter_row = None
                for splitter_row in splitter_rows:
                    if splitter_row >= beam_row:
                        next_splitter_row = splitter_row
                        break
                
                if next_splitter_row is not None:
                    # Beam hits this splitter
                    unique_splitters.add((next_splitter_row, beam_col))
                    
                    # Create two new beams at left and right
                    left_col = beam_col - 1
                    right_col = beam_col + 1
                    
                    # Add left beam if valid
                    if left_col >= 0 and left_col < cols:
                        # Check if left position is not a splitter (should be empty)
                        if grid[next_splitter_row][left_col] != '^':
                            new_beams.append((next_splitter_row, left_col))
                    
                    # Add right beam if valid
                    if right_col >= 0 and right_col < cols:
                        # Check if right position is not a splitter (should be empty)
                        if grid[next_splitter_row][right_col] != '^':
                            new_beams.append((next_splitter_row, right_col))
            # If no splitter in this column, beam goes to the end (no new beams)
    
        beams = new_beams
    
    return len(unique_splitters)


def solve_part2(data: Iterable[str], debug: bool = False) -> int:
    """Solve part 2 of the puzzle."""
    grid = list(data)
    rows = len(grid)
    cols = len(grid[0]) if grid else 0
    
    # Find starting position
    start_row, start_col = -1, -1
    for r, row in enumerate(grid):
        if 'S' in row:
            start_row = r
            start_col = row.index('S')
            break
    
    if start_row == -1:
        return 0
    
    # Precompute splitter positions for each column for fast lookup
    splitters_by_col: dict[int, list[int]] = {}
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '^':
                if c not in splitters_by_col:
                    splitters_by_col[c] = []
                splitters_by_col[c].append(r)
    
    # Sort each column's splitter list
    for col in splitters_by_col:
        splitters_by_col[col].sort()
    
    # Count number of timelines (paths) that reach each end position
    # Use memoization: cache the number of timelines from each position
    memo: dict[tuple[int, int], int] = {}
    
    def count_timelines(beam_row: int, beam_col: int) -> int:
        """Count number of timelines (paths) from (beam_row, beam_col) to any end position."""
        # Check memo
        key = (beam_row, beam_col)
        if key in memo:
            return memo[key]
        
        if beam_row >= rows:
            memo[key] = 1
            return 1
        
        timeline_count = 0
        
        # Find the next splitter in this column starting from beam_row
        if beam_col in splitters_by_col:
            splitter_rows = splitters_by_col[beam_col]
            # Find first splitter row >= beam_row
            next_splitter_row = None
            for splitter_row in splitter_rows:
                if splitter_row >= beam_row:
                    next_splitter_row = splitter_row
                    break
            
            if next_splitter_row is not None:
                # Beam hits this splitter, take BOTH paths
                left_col = beam_col - 1
                right_col = beam_col + 1
                
                # Left path: if valid, count timelines from there
                if left_col >= 0 and left_col < cols:
                    if grid[next_splitter_row][left_col] != '^':
                        timeline_count += count_timelines(next_splitter_row, left_col)
                
                # Right path: if valid, count timelines from there
                if right_col >= 0 and right_col < cols:
                    if grid[next_splitter_row][right_col] != '^':
                        timeline_count += count_timelines(next_splitter_row, right_col)
            else:
                # No splitter found below, beam goes to the bottom (1 timeline)
                timeline_count = 1
        else:
            # No splitters in this column, beam goes to the bottom (1 timeline)
            timeline_count = 1
        
        # Memoize result
        memo[key] = timeline_count
        return timeline_count
    
    # Count total timelines from starting position
    total_timelines = count_timelines(start_row, start_col)
    
    if debug:
        print(f"Total timelines: {total_timelines}")
    
    return total_timelines


def main() -> None:
    day = get_day_from_filename(__file__)
    raw = fetch_input(day)
    data = parse_input(raw)
    
    # Enable debug for small inputs
    debug = len(data) <= 20
    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
