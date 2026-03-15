"""
Grocery Bot Live Client — WebSocket-klient for live competition.

Komponenter:
    websocket, state parser, solver, action sender

Loop:
    receive state → compute actions → send response
"""

import asyncio
import json
from typing import Dict, Any, Optional


class LiveClient:
    """WebSocket-klient for tilkobling til NM i AI competition server."""

    def __init__(
        self,
        server_url: str,
        solver=None,
        adapter=None,
    ):
        self.server_url = server_url
        self.solver = solver
        self.adapter = adapter
        self.running = False

    async def connect_and_play(self) -> Dict[str, Any]:
        """Koble til server og spill en komplett runde."""
        try:
            import websockets
        except ImportError:
            raise ImportError("websockets er påkrevd: pip install websockets")

        results = {"rounds": 0, "final_score": 0}

        async with websockets.connect(self.server_url) as ws:
            self.running = True

            while self.running:
                # Motta tilstand
                raw_message = await ws.recv()
                raw_state = json.loads(raw_message)

                # Sjekk game over
                if raw_state.get("game_over", False):
                    results["final_score"] = raw_state.get("score", 0)
                    results["rounds"] = raw_state.get("round", 0)
                    break

                # Parse tilstand
                if self.adapter:
                    state = self.adapter.parse_state(raw_state)
                else:
                    state = raw_state

                # Beregn handlinger
                if self.solver:
                    actions = self.solver.generate_actions(state)
                    if self.adapter:
                        actions = self.adapter.format_actions(actions)
                else:
                    actions = {"actions": []}

                # Send handlinger
                await ws.send(json.dumps(actions))
                results["rounds"] += 1

        return results

    def stop(self):
        """Stopp klienten."""
        self.running = False
