"""
Computer Vision Task Adapter — Stub for fremtidige CV-oppgaver.
Oversetter mellom CV competition format og intern API.
"""

from typing import Dict, Any
from adapters import BaseAdapter


class CVTaskAdapter(BaseAdapter):
    """Adapter for Computer Vision-oppgaver i NM i AI."""

    def get_task_type(self) -> str:
        return "cv_task"

    def parse_state(self, raw_state: Dict[str, Any]) -> Dict[str, Any]:
        """Oversett rå CV-tilstand til internt format."""
        # TODO: Implementer når CV-oppgave er kjent
        return raw_state

    def format_actions(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        """Oversett interne CV-handlinger til server-format."""
        # TODO: Implementer når CV-oppgave er kjent
        return actions
