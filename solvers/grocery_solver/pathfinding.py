"""
Pathfinding — A* algoritme med Manhattan distance heuristikk.

Algoritme: A*
Heuristikk: Manhattan distance
Cache: path_cache[(start, target)]
"""

import heapq
from typing import Dict, Any, List, Tuple, Optional, Set


class Pathfinder:
    """A* pathfinding med caching for Grocery Bot grid."""

    def __init__(self):
        self.path_cache: Dict[Tuple[Tuple[int, int], Tuple[int, int]], List[Tuple[int, int]]] = {}

    def find_path(
        self,
        start: Tuple[int, int],
        target: Tuple[int, int],
        grid: List[List[int]],
        blocked: Optional[Set[Tuple[int, int]]] = None,
    ) -> List[Tuple[int, int]]:
        """
        Finn korteste vei fra start til target med A*.

        Args:
            start: Startposisjon (x, y)
            target: Målposisjon (x, y)
            grid: 2D grid der 0 = åpent, 1 = vegg
            blocked: Ekstra blokkerte posisjoner (andre bots)

        Returns:
            Liste av posisjoner fra start til target
        """
        cache_key = (start, target)
        if cache_key in self.path_cache and blocked is None:
            return self.path_cache[cache_key]

        path = self._astar(start, target, grid, blocked or set())

        # Cache kun hvis ingen dynamiske blokkeringer
        if blocked is None and path:
            self.path_cache[cache_key] = path

        return path

    def _astar(
        self,
        start: Tuple[int, int],
        target: Tuple[int, int],
        grid: List[List[int]],
        blocked: Set[Tuple[int, int]],
    ) -> List[Tuple[int, int]]:
        """A* implementasjon."""
        if not grid or start == target:
            return [start]

        rows = len(grid)
        cols = len(grid[0]) if rows > 0 else 0

        # Priority queue: (f_score, g_score, position)
        open_set = [(self._heuristic(start, target), 0, start)]
        came_from: Dict[Tuple[int, int], Tuple[int, int]] = {}
        g_score: Dict[Tuple[int, int], float] = {start: 0}

        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]  # opp, ned, høyre, venstre

        while open_set:
            f, g, current = heapq.heappop(open_set)

            if current == target:
                return self._reconstruct_path(came_from, current)

            for dx, dy in directions:
                neighbor = (current[0] + dx, current[1] + dy)

                # Sjekk grenser
                if not (0 <= neighbor[0] < cols and 0 <= neighbor[1] < rows):
                    continue

                # Sjekk vegger
                if grid[neighbor[1]][neighbor[0]] == 1:
                    continue

                # Sjekk blokkerte posisjoner
                if neighbor in blocked:
                    continue

                tentative_g = g + 1

                if tentative_g < g_score.get(neighbor, float("inf")):
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + self._heuristic(neighbor, target)
                    heapq.heappush(open_set, (f_score, tentative_g, neighbor))

        return []  # Ingen vei funnet

    def _heuristic(self, a: Tuple[int, int], b: Tuple[int, int]) -> int:
        """Manhattan distance heuristikk."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def _reconstruct_path(
        self,
        came_from: Dict[Tuple[int, int], Tuple[int, int]],
        current: Tuple[int, int],
    ) -> List[Tuple[int, int]]:
        """Rekonstruer stien fra came_from-map."""
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path

    def clear_cache(self) -> None:
        """Tøm path-cachen."""
        self.path_cache.clear()
