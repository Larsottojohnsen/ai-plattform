"""
Promotion System — Promoterer bedre policies til aktiv bruk.

Continuous self-training pipeline:
    Replay → Analysis → Parameter search → Candidate solver → Evaluation → Promotion
"""

from typing import Dict, Any
from core.experiments import ExperimentManager, Policy


class PromotionManager:
    """Håndterer promotering av nye policies."""

    def __init__(self, experiment_manager: ExperimentManager = None):
        self.experiment_manager = experiment_manager or ExperimentManager()

    def promote_if_better(
        self,
        candidate_name: str,
        candidate_params: Dict[str, float],
        candidate_score: float,
        candidate_variance: float,
    ) -> bool:
        """Promoter kandidat hvis den er bedre enn nåværende aktive policy."""
        current = self.experiment_manager.get_active_policy()

        if current is None or candidate_score > current.mean_score:
            policy = Policy(
                name=candidate_name,
                parameters=candidate_params,
                mean_score=candidate_score,
                variance=candidate_variance,
            )
            self.experiment_manager.register_policy(policy)
            self.experiment_manager.promote_policy(candidate_name)
            return True

        return False
