"""
Replay Analysis — Analyserer replays for å identifisere forbedringsområder.

Analyserer:
    idle time, collision count, path inefficiency,
    inventory waste, late pickups, delivery delays
"""

from typing import Dict, Any, List
from core.replay import Replay


class ReplayAnalyzer:
    """Analyserer replays for å finne forbedringsmuligheter."""

    def analyze(self, replay: Replay) -> Dict[str, Any]:
        """Analyser en replay og generer innsikt."""
        if not replay.frames:
            return {"error": "No frames to analyze"}

        total_frames = len(replay.frames)
        idle_count = 0
        collision_count = 0
        total_actions = 0

        for frame in replay.frames:
            actions = frame.actions
            total_actions += len(actions)

            for action in actions:
                if action.get("type") == "idle":
                    idle_count += 1
                if action.get("collision", False):
                    collision_count += 1

        return {
            "total_rounds": total_frames,
            "total_actions": total_actions,
            "idle_rate": idle_count / max(total_actions, 1),
            "collision_rate": collision_count / max(total_frames, 1),
            "final_score": replay.frames[-1].score if replay.frames else 0,
            "recommendations": self._generate_recommendations(
                idle_count / max(total_actions, 1),
                collision_count / max(total_frames, 1),
            ),
        }

    def _generate_recommendations(
        self, idle_rate: float, collision_rate: float
    ) -> List[str]:
        """Generer anbefalinger basert på analyse."""
        recommendations = []

        if idle_rate > 0.2:
            recommendations.append("Høy idle-rate: Vurder bedre target-prioritering")
        if collision_rate > 0.1:
            recommendations.append("Mange kollisjoner: Forbedre collision avoidance")

        return recommendations
