"""LLM Solver — Stub for fremtidige Language Model-oppgaver."""

from typing import Dict, Any
from solvers import BaseSolver


class LLMSolver(BaseSolver):
    def get_name(self) -> str:
        return "llm_solver"

    def solve(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("LLM Solver er ikke implementert ennå")
