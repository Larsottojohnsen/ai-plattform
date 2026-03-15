"""
Telemetri-modul for innsamling av kjøretidsmetrikker.
Samler inn data om simuleringer, trening og solver-ytelse.
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List, Any


@dataclass
class SimulationMetrics:
    """Metrikker fra en enkelt simulering."""
    total_score: float = 0.0
    orders_completed: int = 0
    orders_total: int = 0
    total_rounds: int = 0
    idle_time: float = 0.0
    collision_count: int = 0
    path_inefficiency: float = 0.0
    inventory_waste: float = 0.0
    late_pickups: int = 0
    delivery_delays: float = 0.0
    solver_time_ms: float = 0.0


@dataclass
class TelemetryCollector:
    """Samler inn og aggregerer telemetri-data."""
    metrics_history: List[SimulationMetrics] = field(default_factory=list)
    _start_time: float = field(default_factory=time.time)

    def record(self, metrics: SimulationMetrics) -> None:
        """Registrer metrikker fra en simulering."""
        self.metrics_history.append(metrics)

    def summary(self) -> Dict[str, Any]:
        """Generer oppsummering av alle innsamlede metrikker."""
        if not self.metrics_history:
            return {}

        scores = [m.total_score for m in self.metrics_history]
        return {
            "total_runs": len(self.metrics_history),
            "mean_score": sum(scores) / len(scores),
            "max_score": max(scores),
            "min_score": min(scores),
            "variance": sum((s - sum(scores)/len(scores))**2 for s in scores) / len(scores),
            "mean_collisions": sum(m.collision_count for m in self.metrics_history) / len(self.metrics_history),
            "completion_rate": sum(m.orders_completed for m in self.metrics_history) / max(sum(m.orders_total for m in self.metrics_history), 1),
        }

    def reset(self) -> None:
        """Nullstill alle metrikker."""
        self.metrics_history.clear()
        self._start_time = time.time()


# Global telemetri-instans
telemetry = TelemetryCollector()
