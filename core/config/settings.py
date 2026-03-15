"""
Sentralisert konfigurasjon for hele NM i AI-plattformen.
Bruker pydantic-settings for validering og miljøvariabler.
"""

from pydantic import BaseModel, Field
from typing import Optional
import json
from pathlib import Path


class SolverWeights(BaseModel):
    """Vekter brukt av Grocery Bot Planner."""
    active_order_weight: float = Field(default=10.0, description="Vekt for aktive ordrer")
    preview_order_weight: float = Field(default=4.0, description="Vekt for preview-ordrer")
    distance_penalty: float = Field(default=1.0, description="Straff for avstand")
    inventory_fill_target: float = Field(default=3.0, description="Mål for inventar-fylling")
    congestion_penalty: float = Field(default=0.5, description="Straff for trengsel")
    zone_split: float = Field(default=1.0, description="Sone-splitting faktor")


class SimulatorConfig(BaseModel):
    """Konfigurasjon for lokal simulator."""
    grid_size: int = Field(default=20, description="Størrelse på grid (NxN)")
    num_aisles: int = Field(default=5, description="Antall hyller/ganger")
    num_item_types: int = Field(default=15, description="Antall unike vare-typer")
    num_bots: int = Field(default=3, description="Antall bots")
    num_drop_zones: int = Field(default=3, description="Antall leveringssoner")
    max_rounds: int = Field(default=500, description="Maks antall runder")
    inventory_limit: int = Field(default=3, description="Maks items per bot")


class ServerConfig(BaseModel):
    """Konfigurasjon for API-server og WebSocket."""
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    competition_server_url: Optional[str] = Field(
        default=None,
        description="URL til NM i AI competition server (None = bruk lokal simulator)"
    )
    websocket_url: Optional[str] = Field(
        default=None,
        description="WebSocket URL for live competition"
    )


class TrainingConfig(BaseModel):
    """Konfigurasjon for auto-training system."""
    num_trials: int = Field(default=100, description="Antall Optuna trials")
    num_simulations_per_trial: int = Field(default=50, description="Simuleringer per trial")
    baseline_runs: int = Field(default=200, description="Antall baseline-kjøringer")
    promotion_threshold: float = Field(default=0.05, description="Minimum forbedring for promotion")


class PlatformConfig(BaseModel):
    """Hovedkonfigurasjon for hele plattformen."""
    solver_weights: SolverWeights = SolverWeights()
    simulator: SimulatorConfig = SimulatorConfig()
    server: ServerConfig = ServerConfig()
    training: TrainingConfig = TrainingConfig()
    artifacts_dir: str = Field(default="artifacts", description="Mappe for artefakter")
    log_level: str = Field(default="INFO", description="Logging-nivå")

    @classmethod
    def load(cls, path: str = "config.json") -> "PlatformConfig":
        """Last konfigurasjon fra JSON-fil."""
        config_path = Path(path)
        if config_path.exists():
            with open(config_path) as f:
                data = json.load(f)
            return cls(**data)
        return cls()

    def save(self, path: str = "config.json") -> None:
        """Lagre konfigurasjon til JSON-fil."""
        with open(path, "w") as f:
            json.dump(self.model_dump(), f, indent=2)


# Global konfigurasjon
config = PlatformConfig()
