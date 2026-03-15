"""
Solver Engine — Inneholder alle solver-implementasjoner.
Hver solver løser en spesifikk oppgavetype.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseSolver(ABC):
    """Abstrakt base-klasse for alle solvers."""

    @abstractmethod
    def solve(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Beregn handlinger basert på nåværende tilstand."""
        ...

    @abstractmethod
    def get_name(self) -> str:
        """Returner solver-navn."""
        ...

    def update_parameters(self, params: Dict[str, float]) -> None:
        """Oppdater solver-parametere (for tuning)."""
        for key, value in params.items():
            if hasattr(self, key):
                setattr(self, key, value)
