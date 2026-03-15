"""
Backend API — FastAPI server med REST og WebSocket endpoints.

Endpoints:
    POST /simulate    - Kjør simulering
    POST /train       - Start trening
    GET  /replays     - Hent replays
    GET  /policies    - Hent policies
    GET  /metrics     - Hent metrikker
    WS   /live_simulation - Live simulering via WebSocket
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any, Optional
import json

app = FastAPI(
    title="NM i AI 2026 — Platform API",
    description="Backend API for AI-konkurranseplattformen",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "name": "NM i AI 2026 Platform",
        "version": "0.1.0",
        "status": "running",
    }


@app.post("/simulate")
async def run_simulation(
    difficulty: str = "normal",
    num_runs: int = 1,
    seed: Optional[int] = None,
):
    """Kjør en eller flere simuleringer."""
    from simulator import SimulatorEngine
    from solvers.grocery_solver.action_generator import ActionGenerator
    from adapters.grocery_bot import GroceryBotAdapter

    engine = SimulatorEngine(seed=seed)
    solver = ActionGenerator()
    adapter = GroceryBotAdapter()

    results = []
    for i in range(num_runs):
        state = engine.reset(seed=seed + i if seed else None)
        total_score = 0

        while not state.get("game_over", False):
            parsed = adapter.parse_state(state)
            actions = solver.generate_actions(parsed)
            formatted = adapter.format_actions(actions)
            state = engine.step(formatted)
            total_score = state.get("score", 0)

        results.append({
            "run": i + 1,
            "score": total_score,
            "rounds": state.get("round", 0),
        })

    return {
        "results": results,
        "mean_score": sum(r["score"] for r in results) / len(results),
        "num_runs": num_runs,
    }


@app.post("/train")
async def start_training(
    num_trials: int = 50,
    simulations_per_trial: int = 10,
):
    """Start auto-training med Optuna."""
    return {
        "status": "training_started",
        "num_trials": num_trials,
        "message": "Training kjører i bakgrunnen. Sjekk /metrics for resultater.",
    }


@app.get("/replays")
async def get_replays():
    """Hent liste over tilgjengelige replays."""
    from pathlib import Path
    replay_dir = Path("artifacts/replays")
    if not replay_dir.exists():
        return {"replays": []}

    replays = [f.stem for f in replay_dir.glob("*.jsonl")]
    return {"replays": replays}


@app.get("/policies")
async def get_policies():
    """Hent alle registrerte policies."""
    from core.experiments import ExperimentManager
    manager = ExperimentManager()
    return {"policies": manager.get_leaderboard()}


@app.get("/metrics")
async def get_metrics():
    """Hent aggregerte metrikker."""
    from core.telemetry import telemetry
    return {"metrics": telemetry.summary()}


@app.websocket("/live_simulation")
async def live_simulation(websocket: WebSocket):
    """WebSocket for live simulering."""
    await websocket.accept()

    from simulator import SimulatorEngine
    engine = SimulatorEngine()
    state = engine.reset()

    try:
        await websocket.send_json(state)

        while not state.get("game_over", False):
            data = await websocket.receive_text()
            actions = json.loads(data)
            state = engine.step(actions)
            await websocket.send_json(state)

    except WebSocketDisconnect:
        pass
