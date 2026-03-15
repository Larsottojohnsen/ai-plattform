"""Tester for Pathfinder."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from solvers.grocery_solver.pathfinding import Pathfinder


def test_simple_path():
    """Test enkel sti uten hindringer."""
    pf = Pathfinder()
    grid = [[0]*5 for _ in range(5)]
    path = pf.find_path((0, 0), (4, 4), grid)
    assert len(path) > 0
    assert path[0] == (0, 0)
    assert path[-1] == (4, 4)


def test_path_with_wall():
    """Test sti med vegg."""
    pf = Pathfinder()
    grid = [[0]*5 for _ in range(5)]
    grid[2][1] = 1
    grid[2][2] = 1
    grid[2][3] = 1
    path = pf.find_path((2, 0), (2, 4), grid)
    assert len(path) > 0
    assert path[-1] == (2, 4)


def test_same_position():
    """Test at start == target gir sti med ett element."""
    pf = Pathfinder()
    grid = [[0]*5 for _ in range(5)]
    path = pf.find_path((2, 2), (2, 2), grid)
    assert path == [(2, 2)]


def test_cache():
    """Test at caching fungerer."""
    pf = Pathfinder()
    grid = [[0]*5 for _ in range(5)]
    path1 = pf.find_path((0, 0), (4, 4), grid)
    path2 = pf.find_path((0, 0), (4, 4), grid)
    assert path1 == path2
    assert ((0, 0), (4, 4)) in pf.path_cache


if __name__ == "__main__":
    test_simple_path()
    test_path_with_wall()
    test_same_position()
    test_cache()
    print("Alle pathfinding-tester bestått!")
