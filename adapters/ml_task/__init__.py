"""
Machine Learning Task Adapter — Stub for fremtidige ML-oppgaver.
"""

from typing import Dict, Any
from adapters import BaseAdapter


class MLTaskAdapter(BaseAdapter):
    """Adapter for Machine Learning-oppgaver i NM i AI."""

    def get_task_type(self) -> str:
        return "ml_task"

    def parse_state(self, raw_state: Dict[str, Any]) -> Dict[str, Any]:
        # TODO: Implementer når ML-oppgave er kjent
        return raw_state

    def format_actions(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        # TODO: Implementer når ML-oppgave er kjent
        return actions
