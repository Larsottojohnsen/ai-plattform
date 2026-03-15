"""
Eksperiment-manager for sporing av policies og resultater.
"""

import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional
from datetime import datetime


@dataclass
class Policy:
    """En solver-policy med tilhørende parametere og resultater."""
    name: str
    version: int = 1
    parameters: Dict[str, float] = field(default_factory=dict)
    mean_score: float = 0.0
    variance: float = 0.0
    num_evaluations: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    is_active: bool = False


class ExperimentManager:
    """Administrerer eksperimenter og policies."""

    def __init__(self, storage_dir: str = "experiments"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.policies: List[Policy] = []
        self._load_policies()

    def _load_policies(self) -> None:
        """Last alle lagrede policies."""
        policy_file = self.storage_dir / "policies.json"
        if policy_file.exists():
            with open(policy_file) as f:
                data = json.load(f)
            self.policies = [Policy(**p) for p in data]

    def _save_policies(self) -> None:
        """Lagre alle policies til disk."""
        policy_file = self.storage_dir / "policies.json"
        with open(policy_file, "w") as f:
            json.dump([asdict(p) for p in self.policies], f, indent=2)

    def register_policy(self, policy: Policy) -> None:
        """Registrer en ny policy."""
        self.policies.append(policy)
        self._save_policies()

    def get_active_policy(self) -> Optional[Policy]:
        """Hent den aktive policyen."""
        for policy in self.policies:
            if policy.is_active:
                return policy
        return None

    def promote_policy(self, name: str) -> None:
        """Promoter en policy til aktiv."""
        for policy in self.policies:
            policy.is_active = (policy.name == name)
        self._save_policies()

    def get_leaderboard(self) -> List[Dict[str, Any]]:
        """Hent rangert liste over policies."""
        sorted_policies = sorted(self.policies, key=lambda p: p.mean_score, reverse=True)
        return [
            {
                "rank": i + 1,
                "name": p.name,
                "version": p.version,
                "score": p.mean_score,
                "variance": p.variance,
                "evaluations": p.num_evaluations,
                "active": p.is_active,
            }
            for i, p in enumerate(sorted_policies)
        ]
