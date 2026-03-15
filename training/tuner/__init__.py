"""
Tuner — Automatisk parameteroptimalisering med Optuna.

Search space:
    active_order_weight: [1.0, 20.0]
    preview_order_weight: [0.5, 10.0]
    inventory_fill_target: [1.0, 3.0]
    congestion_penalty: [0.0, 2.0]
    zone_split: [0.5, 3.0]
"""

from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass


@dataclass
class TuningResult:
    """Resultat av en tuning-sesjon."""
    best_params: Dict[str, float]
    best_score: float
    num_trials: int
    study_name: str


class Tuner:
    """Optuna-basert parametertuner."""

    def __init__(self, num_trials: int = 100, study_name: str = "grocery_solver"):
        self.num_trials = num_trials
        self.study_name = study_name

    def tune(
        self,
        objective_fn: Callable[[Dict[str, float]], float],
        search_space: Optional[Dict[str, tuple]] = None,
    ) -> TuningResult:
        """
        Kjør Optuna-optimalisering.

        Args:
            objective_fn: Funksjon som tar parametere og returnerer score
            search_space: Dict med parameter-navn → (min, max) tuples
        """
        try:
            import optuna
            optuna.logging.set_verbosity(optuna.logging.WARNING)
        except ImportError:
            raise ImportError("Optuna er påkrevd: pip install optuna")

        if search_space is None:
            search_space = {
                "active_order_weight": (1.0, 20.0),
                "preview_order_weight": (0.5, 10.0),
                "inventory_fill_target": (1.0, 3.0),
                "congestion_penalty": (0.0, 2.0),
                "zone_split": (0.5, 3.0),
            }

        def optuna_objective(trial):
            params = {}
            for name, (low, high) in search_space.items():
                params[name] = trial.suggest_float(name, low, high)
            return objective_fn(params)

        study = optuna.create_study(
            study_name=self.study_name,
            direction="maximize",
        )
        study.optimize(optuna_objective, n_trials=self.num_trials)

        return TuningResult(
            best_params=study.best_params,
            best_score=study.best_value,
            num_trials=self.num_trials,
            study_name=self.study_name,
        )
