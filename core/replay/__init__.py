"""
Replay-system for lagring og avspilling av simuleringer.
Format: JSONL (en JSON-linje per runde).
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class ReplayFrame:
    """En enkelt runde i en replay."""
    round: int
    bots: List[Dict[str, Any]]
    items: List[Dict[str, Any]]
    orders: List[Dict[str, Any]]
    actions: List[Dict[str, Any]]
    score: float


@dataclass
class Replay:
    """Komplett replay av en simulering."""
    replay_id: str
    difficulty: str = "normal"
    frames: List[ReplayFrame] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_frame(self, frame: ReplayFrame) -> None:
        """Legg til en runde i replay."""
        self.frames.append(frame)

    def save(self, directory: str = "artifacts/replays") -> str:
        """Lagre replay til JSONL-fil."""
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        filepath = path / f"{self.replay_id}.jsonl"

        with open(filepath, "w") as f:
            # Skriv metadata som første linje
            f.write(json.dumps({"type": "metadata", "replay_id": self.replay_id,
                                "difficulty": self.difficulty, **self.metadata}) + "\n")
            for frame in self.frames:
                f.write(json.dumps({"type": "frame", **asdict(frame)}) + "\n")

        return str(filepath)

    @classmethod
    def load(cls, filepath: str) -> "Replay":
        """Last replay fra JSONL-fil."""
        frames = []
        metadata = {}
        replay_id = ""
        difficulty = "normal"

        with open(filepath) as f:
            for line in f:
                data = json.loads(line.strip())
                if data.get("type") == "metadata":
                    replay_id = data.get("replay_id", "")
                    difficulty = data.get("difficulty", "normal")
                    metadata = {k: v for k, v in data.items()
                                if k not in ("type", "replay_id", "difficulty")}
                elif data.get("type") == "frame":
                    data.pop("type")
                    frames.append(ReplayFrame(**data))

        replay = cls(replay_id=replay_id, difficulty=difficulty, metadata=metadata)
        replay.frames = frames
        return replay
