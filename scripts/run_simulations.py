#!/usr/bin/env python3
"""
Batch Simulation Runner

Eksempel:
    python run_simulations.py --difficulty nightmare --runs 5000

Output:
    mean score, variance, completion rate
"""

import argparse
import sys
import time
from pathlib import Path

# Legg til prosjektrot i path
sys.path.insert(0, str(Path(__file__).parent.parent))

from simulator import SimulatorEngine
from solvers.grocery_solver.action_generator import ActionGenerator
from adapters.grocery_bot import GroceryBotAdapter
from core.telemetry import telemetry, SimulationMetrics


def run_batch(difficulty: str, num_runs: int, seed: int = 42):
    """Kjør batch-simulering."""
    config_map = {
        "easy": {"grid_size": 15, "max_rounds": 300},
        "normal": {"grid_size": 20, "max_rounds": 500},
        "nightmare": {"grid_size": 25, "max_rounds": 700, "num_bots": 5},
    }

    config = config_map.get(difficulty, config_map["normal"])
    engine = SimulatorEngine(seed=seed, **config)
    solver = ActionGenerator()
    adapter = GroceryBotAdapter()

    print(f"Running {num_runs} simulations (difficulty: {difficulty})")
    print(f"Config: {config}")
    print("-" * 50)

    start_time = time.time()
    scores = []

    for i in range(num_runs):
        state = engine.reset(seed=seed + i)
        round_count = 0

        while not state.get("game_over", False):
            parsed = adapter.parse_state(state)
            actions = solver.generate_actions(parsed)
            formatted = adapter.format_actions(actions)
            state = engine.step(formatted)
            round_count += 1

        score = state.get("score", 0)
        scores.append(score)

        metrics = SimulationMetrics(
            total_score=score,
            total_rounds=round_count,
        )
        telemetry.record(metrics)

        if (i + 1) % max(1, num_runs // 10) == 0:
            elapsed = time.time() - start_time
            print(f"  Progress: {i+1}/{num_runs} ({elapsed:.1f}s)")

    # Resultater
    elapsed = time.time() - start_time
    mean_score = sum(scores) / len(scores)
    variance = sum((s - mean_score)**2 for s in scores) / len(scores)
    completion_rate = sum(1 for s in scores if s > 0) / len(scores)

    print(f"\n{'='*50}")
    print(f"RESULTATER ({difficulty})")
    print(f"{'='*50}")
    print(f"  Runs:            {num_runs}")
    print(f"  Mean score:      {mean_score:.2f}")
    print(f"  Variance:        {variance:.2f}")
    print(f"  Std dev:         {variance**0.5:.2f}")
    print(f"  Min score:       {min(scores):.2f}")
    print(f"  Max score:       {max(scores):.2f}")
    print(f"  Completion rate: {completion_rate:.1%}")
    print(f"  Total time:      {elapsed:.1f}s")
    print(f"  Avg time/run:    {elapsed/num_runs*1000:.1f}ms")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch Simulation Runner")
    parser.add_argument("--difficulty", default="normal", choices=["easy", "normal", "nightmare"])
    parser.add_argument("--runs", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    run_batch(args.difficulty, args.runs, args.seed)
