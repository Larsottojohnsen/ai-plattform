"""ML Solver — Stub for fremtidige Machine Learning-oppgaver."""

from typing import Dict, Any
from solvers import BaseSolver


class MLSolver(BaseSolver):
    def get_name(self) -> str:
        return "ml_solver"

    def solve(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("ML Solver er ikke implementert ennå")
