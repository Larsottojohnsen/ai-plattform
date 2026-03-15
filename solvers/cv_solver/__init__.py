"""CV Solver — Stub for fremtidige Computer Vision-oppgaver."""

from typing import Dict, Any
from solvers import BaseSolver


class CVSolver(BaseSolver):
    def get_name(self) -> str:
        return "cv_solver"

    def solve(self, state: Dict[str, Any]) -> Dict[str, Any]:
        # TODO: Implementer når CV-oppgave er kjent
        raise NotImplementedError("CV Solver er ikke implementert ennå")
