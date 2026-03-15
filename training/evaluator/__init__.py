"""
Evaluator — Evaluerer kandidat-policies mot baseline.

Promotion rules:
    - score > baseline_mean
    - variance < baseline_variance
    - no timeout
    - no invalid actions
"""

from typing import Dict, Any, List
from dataclasses import dataclass


@dataclass
class EvaluationCriteria:
    min_score_improvement: float = 0.0
    max_variance_ratio: float = 1.0
    max_timeouts: int = 0
    max_invalid_actions: int = 0


class PolicyEvaluator:
    """Evaluerer om en kandidat-policy er bedre enn baseline."""

    def __init__(self, criteria: EvaluationCriteria = None):
        self.criteria = criteria or EvaluationCriteria()

    def evaluate(
        self,
        candidate_scores: List[float],
        baseline_scores: List[float],
        candidate_metadata: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        """Evaluer kandidat mot baseline."""
        if not candidate_scores or not baseline_scores:
            return {"passed": False, "reason": "Insufficient data"}

        candidate_mean = sum(candidate_scores) / len(candidate_scores)
        baseline_mean = sum(baseline_scores) / len(baseline_scores)

        candidate_var = sum((s - candidate_mean)**2 for s in candidate_scores) / len(candidate_scores)
        baseline_var = sum((s - baseline_mean)**2 for s in baseline_scores) / len(baseline_scores)

        metadata = candidate_metadata or {}

        # Sjekk promotion rules
        checks = {
            "score_better": candidate_mean > baseline_mean,
            "variance_acceptable": candidate_var <= baseline_var * self.criteria.max_variance_ratio or baseline_var == 0,
            "no_timeouts": metadata.get("timeouts", 0) <= self.criteria.max_timeouts,
            "no_invalid_actions": metadata.get("invalid_actions", 0) <= self.criteria.max_invalid_actions,
        }

        return {
            "passed": all(checks.values()),
            "checks": checks,
            "candidate_mean": candidate_mean,
            "baseline_mean": baseline_mean,
            "candidate_variance": candidate_var,
            "baseline_variance": baseline_var,
            "improvement": candidate_mean - baseline_mean,
        }
