#!/usr/bin/env python3
"""
NM i AI 2026 — Command Line Interface

Kommandoer:
    nm-ai simulate   - Kjør simulering lokalt
    nm-ai train      - Start auto-training
    nm-ai replay     - Vis replay
    nm-ai evaluate   - Evaluer policy
    nm-ai run-live   - Koble til live competition server
"""

import argparse
import sys
import json
from pathlib import Path


def cmd_simulate(args):
    """Kjør lokal simulering."""
    from simulator import SimulatorEngine
    from solvers.grocery_solver.action_generator import ActionGenerator
    from adapters.grocery_bot import GroceryBotAdapter

    print(f"Kjører {args.runs} simuleringer (difficulty: {args.difficulty})...")

    engine = SimulatorEngine(seed=args.seed)
    solver = ActionGenerator()
    adapter = GroceryBotAdapter()

    scores = []
    for i in range(args.runs):
        state = engine.reset(seed=(args.seed or 0) + i)

        while not state.get("game_over", False):
            parsed = adapter.parse_state(state)
            actions = solver.generate_actions(parsed)
            formatted = adapter.format_actions(actions)
            state = engine.step(formatted)

        score = state.get("score", 0)
        scores.append(score)
        if args.verbose:
            print(f"  Run {i+1}: score={score:.1f}, rounds={state.get('round', 0)}")

    mean = sum(scores) / len(scores)
    variance = sum((s - mean)**2 for s in scores) / len(scores)
    print(f"\nResultater:")
    print(f"  Mean score:      {mean:.2f}")
    print(f"  Variance:        {variance:.2f}")
    print(f"  Completion rate: {sum(1 for s in scores if s > 0) / len(scores):.1%}")


def cmd_train(args):
    """Start auto-training."""
    print(f"Starter training med {args.trials} trials...")
    print("TODO: Implementer full training pipeline")


def cmd_replay(args):
    """Vis replay."""
    from core.replay import Replay

    if not args.file:
        # List tilgjengelige replays
        replay_dir = Path("artifacts/replays")
        if replay_dir.exists():
            replays = list(replay_dir.glob("*.jsonl"))
            for r in replays:
                print(f"  {r.stem}")
        else:
            print("Ingen replays funnet.")
        return

    replay = Replay.load(args.file)
    print(f"Replay: {replay.replay_id}")
    print(f"Frames: {len(replay.frames)}")
    if replay.frames:
        print(f"Final score: {replay.frames[-1].score}")


def cmd_evaluate(args):
    """Evaluer en policy."""
    print("Evaluerer policy...")
    print("TODO: Implementer evaluering")


def cmd_run_live(args):
    """Koble til live competition server."""
    import asyncio
    from api.websocket_client import LiveClient
    from solvers.grocery_solver.action_generator import ActionGenerator
    from adapters.grocery_bot import GroceryBotAdapter

    print(f"Kobler til {args.server}...")

    client = LiveClient(
        server_url=args.server,
        solver=ActionGenerator(),
        adapter=GroceryBotAdapter(),
    )

    result = asyncio.run(client.connect_and_play())
    print(f"Resultat: score={result['final_score']}, rounds={result['rounds']}")


def main():
    parser = argparse.ArgumentParser(
        prog="nm-ai",
        description="NM i AI 2026 — Platform CLI",
    )
    subparsers = parser.add_subparsers(dest="command")

    # simulate
    sim_parser = subparsers.add_parser("simulate", help="Kjør lokal simulering")
    sim_parser.add_argument("--difficulty", default="normal", choices=["easy", "normal", "nightmare"])
    sim_parser.add_argument("--runs", type=int, default=10)
    sim_parser.add_argument("--seed", type=int, default=None)
    sim_parser.add_argument("--verbose", "-v", action="store_true")

    # train
    train_parser = subparsers.add_parser("train", help="Start auto-training")
    train_parser.add_argument("--trials", type=int, default=100)

    # replay
    replay_parser = subparsers.add_parser("replay", help="Vis replay")
    replay_parser.add_argument("--file", type=str, default=None)

    # evaluate
    eval_parser = subparsers.add_parser("evaluate", help="Evaluer policy")

    # run-live
    live_parser = subparsers.add_parser("run-live", help="Koble til live server")
    live_parser.add_argument("--server", required=True, help="WebSocket URL")

    args = parser.parse_args()

    if args.command == "simulate":
        cmd_simulate(args)
    elif args.command == "train":
        cmd_train(args)
    elif args.command == "replay":
        cmd_replay(args)
    elif args.command == "evaluate":
        cmd_evaluate(args)
    elif args.command == "run-live":
        cmd_run_live(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
