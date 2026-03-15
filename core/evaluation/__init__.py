"""
Evaluerings-modul for analyse av solver-ytelse.
Analyserer replays og genererer metrikker etter hver kjøring.
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Optional


@dataclass
class EvaluationResult:
    """Resultat av en evaluering."""
    idle_time: float = 0.0
    collision_count: int = 0
    path_inefficiency: float = 0.0
    inventory_waste: float = 0.0
    late_pickups: int = 0
    delivery_delays: float = 0.0
    total_score: float = 0.0
    completion_rate: float = 0.0


class Evaluator:
    """Evaluerer solver-ytelse basert på replay-data."""

    def evaluate_replay(self, replay_data: List[Dict[str, Any]]) -> EvaluationResult:
        """Analyser en replay og generer metrikker."""
        result = EvaluationResult()

        total_rounds = len(replay_data)
        if total_rounds == 0:
            return result

        idle_rounds = 0
        total_collisions = 0
        total_path_length = 0
        optimal_path_length = 0

        for frame in replay_data:
            actions = frame.get("actions", [])
            bots = frame.get("bots", [])

            # Tell idle-tid (runder uten handlinger)
            if not actions or all(a.get("type") == "idle" for a in actions):
                idle_rounds += 1

            # Tell kollisjoner
            total_collisions += sum(1 for a in actions if a.get("collision", False))

            # Scorer
            result.total_score = frame.get("score", result.total_score)

        result.idle_time = idle_rounds / max(total_rounds, 1)
        result.collision_count = total_collisions

        return result

    def compare_policies(self, baseline: EvaluationResult,
                         candidate: EvaluationResult) -> Dict[str, Any]:
        """Sammenlign to policies og avgjør om kandidaten er bedre."""
        return {
            "score_improvement": candidate.total_score - baseline.total_score,
            "collision_reduction": baseline.collision_count - candidate.collision_count,
            "idle_reduction": baseline.idle_time - candidate.idle_time,
            "is_better": (
                candidate.total_score > baseline.total_score
                and candidate.collision_count <= baseline.collision_count
            ),
        }
