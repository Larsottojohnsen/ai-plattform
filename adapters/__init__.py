"""
Environment Adapters — Oversetter mellom konkurranseformat og intern API.
Hver adapter håndterer en spesifikk oppgavetype fra NM i AI.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseAdapter(ABC):
    """Abstrakt base-klasse for alle environment adapters."""

    @abstractmethod
    def parse_state(self, raw_state: Dict[str, Any]) -> Dict[str, Any]:
        """Oversett rå tilstand fra competition server til internt format."""
        ...

    @abstractmethod
    def format_actions(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        """Oversett interne handlinger til competition server-format."""
        ...

    @abstractmethod
    def get_task_type(self) -> str:
        """Returner oppgavetypen denne adapteren håndterer."""
        ...
