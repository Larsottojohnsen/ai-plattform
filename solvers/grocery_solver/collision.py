"""
Collision Avoidance — Cooperative A* med reservation table.

System: reservation table
Grid reservation: grid[x, y, time]
Algoritme: Cooperative A*
"""

from typing import Dict, Tuple, Set, List, Optional
import heapq


class CollisionAvoidance:
    """Cooperative A* for kollisjonsfri multi-agent pathfinding."""

    def __init__(self):
        # Reservation table: (x, y, time) → bot_id
        self.reservations: Dict[Tuple[int, int, int], int] = {}

    def reserve(self, position: Tuple[int, int], time_step: int, bot_id: int) -> bool:
        """Reserver en posisjon for en bot på et gitt tidssteg."""
        key = (position[0], position[1], time_step)
        if key in self.reservations and self.reservations[key] != bot_id:
            return False
        self.reservations[key] = bot_id
        return True

    def is_reserved(self, position: Tuple[int, int], time_step: int, bot_id: int) -> bool:
        """Sjekk om en posisjon er reservert av en annen bot."""
        key = (position[0], position[1], time_step)
        return key in self.reservations and self.reservations[key] != bot_id

    def find_safe_path(
        self,
        bot_id: int,
        start: Tuple[int, int],
        target: Tuple[int, int],
        grid: List[List[int]],
        start_time: int = 0,
        max_time: int = 100,
    ) -> List[Tuple[int, int]]:
        """
        Finn kollisjonsfri sti med Cooperative A*.

        Tar hensyn til reservation table for å unngå kollisjoner
        med andre bots som allerede har planlagte stier.
        """
        if start == target:
            self.reserve(start, start_time, bot_id)
            return [start]

        rows = len(grid)
        cols = len(grid[0]) if rows > 0 else 0

        # State: (f_score, g_score, x, y, time)
        open_set = [(self._heuristic(start, target), 0, start[0], start[1], start_time)]
        came_from: Dict[Tuple[int, int, int], Tuple[int, int, int]] = {}
        g_score: Dict[Tuple[int, int, int], float] = {(start[0], start[1], start_time): 0}

        directions = [(0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)]  # idle + 4 retninger

        while open_set:
            f, g, x, y, t = heapq.heappop(open_set)

            if (x, y) == target:
                path = self._reconstruct_path(came_from, (x, y, t))
                # Reserver hele stien
                for i, pos in enumerate(path):
                    self.reserve(pos, start_time + i, bot_id)
                return path

            if t >= max_time:
                continue

            for dx, dy in directions:
                nx, ny, nt = x + dx, y + dy, t + 1

                # Sjekk grenser
                if not (0 <= nx < cols and 0 <= ny < rows):
                    continue

                # Sjekk vegger
                if grid[ny][nx] == 1:
                    continue

                # Sjekk reservasjoner
                if self.is_reserved((nx, ny), nt, bot_id):
                    continue

                tentative_g = g + (1 if (dx, dy) != (0, 0) else 0.5)  # Idle koster litt
                state_key = (nx, ny, nt)

                if tentative_g < g_score.get(state_key, float("inf")):
                    came_from[state_key] = (x, y, t)
                    g_score[state_key] = tentative_g
                    f_score = tentative_g + self._heuristic((nx, ny), target)
                    heapq.heappush(open_set, (f_score, tentative_g, nx, ny, nt))

        return []  # Ingen sikker vei funnet

    def _heuristic(self, a: Tuple[int, int], b: Tuple[int, int]) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def _reconstruct_path(
        self,
        came_from: Dict[Tuple[int, int, int], Tuple[int, int, int]],
        current: Tuple[int, int, int],
    ) -> List[Tuple[int, int]]:
        path = [(current[0], current[1])]
        while current in came_from:
            current = came_from[current]
            path.append((current[0], current[1]))
        path.reverse()
        return path

    def clear(self) -> None:
        """Tøm alle reservasjoner."""
        self.reservations.clear()
