"""
Language Model Task Adapter — Stub for fremtidige LLM-oppgaver.
"""

from typing import Dict, Any
from adapters import BaseAdapter


class LLMTaskAdapter(BaseAdapter):
    """Adapter for Language Model-oppgaver i NM i AI."""

    def get_task_type(self) -> str:
        return "llm_task"

    def parse_state(self, raw_state: Dict[str, Any]) -> Dict[str, Any]:
        # TODO: Implementer når LLM-oppgave er kjent
        return raw_state

    def format_actions(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        # TODO: Implementer når LLM-oppgave er kjent
        return actions
