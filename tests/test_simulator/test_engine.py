"""Tester for SimulatorEngine."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from simulator import SimulatorEngine


def test_simulator_init():
    """Test at simulator kan initialiseres."""
    engine = SimulatorEngine(seed=42)
    state = engine.reset()
    assert "grid" in state
    assert "bots" in state
    assert "items" in state
    assert "orders" in state
    assert "drop_zones" in state
    assert state["round"] == 0


def test_simulator_step():
    """Test at simulator kan ta et steg."""
    engine = SimulatorEngine(seed=42)
    state = engine.reset()

    actions = {"actions": [{"bot_id": 0, "action": "move", "direction": "right"}]}
    new_state = engine.step(actions)
    assert new_state["round"] == 1


def test_simulator_game_over():
    """Test at spillet avsluttes etter max_rounds."""
    engine = SimulatorEngine(seed=42, max_rounds=5)
    state = engine.reset()

    for _ in range(10):
        state = engine.step({"actions": []})

    assert state["game_over"] is True


def test_simulator_deterministic():
    """Test at simulator er deterministisk med samme seed."""
    engine1 = SimulatorEngine(seed=42)
    state1 = engine1.reset()

    engine2 = SimulatorEngine(seed=42)
    state2 = engine2.reset()

    assert state1["grid"] == state2["grid"]
    assert len(state1["bots"]) == len(state2["bots"])


if __name__ == "__main__":
    test_simulator_init()
    test_simulator_step()
    test_simulator_game_over()
    test_simulator_deterministic()
    print("Alle simulator-tester bestått!")
