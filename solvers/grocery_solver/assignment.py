"""
Assignment System — Multi-agent matching via Hungarian Algorithm.

Input: cost(bot, item) = path_length
Output: bot → item assignment
Library: scipy.optimize.linear_sum_assignment
"""

from typing import Dict, Any, List, Tuple, Optional
import numpy as np


class AssignmentSystem:
    """Tildeler items til bots ved hjelp av Hungarian Algorithm."""

    def assign(
        self,
        bots: List[Dict[str, Any]],
        targets: List[Dict[str, Any]],
        grid: Optional[List[List[int]]] = None,
    ) -> Dict[int, Dict[str, Any]]:
        """
        Tildel targets til bots basert på minimal total avstand.

        Returns:
            Dict mapping bot_id → target item
        """
        if not bots or not targets:
            return {}

        num_bots = len(bots)
        num_targets = len(targets)

        # Bygg kostmatrise (Manhattan-avstand)
        cost_matrix = np.zeros((num_bots, num_targets))
        for i, bot in enumerate(bots):
            bot_pos = bot["position"]
            for j, target in enumerate(targets):
                target_pos = target["position"]
                cost_matrix[i, j] = (
                    abs(bot_pos[0] - target_pos[0]) +
                    abs(bot_pos[1] - target_pos[1])
                )

        # Løs assignment-problem
        try:
            from scipy.optimize import linear_sum_assignment
            row_indices, col_indices = linear_sum_assignment(cost_matrix)
        except ImportError:
            # Fallback: Greedy assignment
            row_indices, col_indices = self._greedy_assignment(cost_matrix)

        # Bygg resultat
        assignments = {}
        for row, col in zip(row_indices, col_indices):
            if row < num_bots and col < num_targets:
                bot_id = bots[row]["id"]
                assignments[bot_id] = targets[col]

        return assignments

    def _greedy_assignment(
        self, cost_matrix: np.ndarray
    ) -> Tuple[List[int], List[int]]:
        """Fallback greedy assignment hvis scipy ikke er tilgjengelig."""
        rows, cols = [], []
        used_cols = set()
        num_rows, num_cols = cost_matrix.shape

        for i in range(min(num_rows, num_cols)):
            best_cost = float("inf")
            best_row, best_col = -1, -1

            for r in range(num_rows):
                if r in [x for x in rows]:
                    continue
                for c in range(num_cols):
                    if c in used_cols:
                        continue
                    if cost_matrix[r, c] < best_cost:
                        best_cost = cost_matrix[r, c]
                        best_row, best_col = r, c

            if best_row >= 0:
                rows.append(best_row)
                cols.append(best_col)
                used_cols.add(best_col)

        return rows, cols
