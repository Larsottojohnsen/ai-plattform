"""
Grocery Bot Adapter — Oversetter mellom Grocery Bot competition format og intern API.
"""

from typing import Dict, Any, List, Tuple
from adapters import BaseAdapter


class GroceryBotAdapter(BaseAdapter):
    """Adapter for Grocery Bot-oppgaven i NM i AI."""

    def get_task_type(self) -> str:
        return "grocery_bot"

    def parse_state(self, raw_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Oversett rå game state fra competition server.

        Forventet input-format fra server:
        {
            "grid": [[...], ...],
            "bots": [{"id": int, "x": int, "y": int, "inventory": [...]}],
            "items": [{"id": int, "type": str, "x": int, "y": int}],
            "orders": [{"id": int, "items": [...], "status": str}],
            "drop_zones": [{"id": int, "x": int, "y": int}],
            "round": int,
            "score": float
        }
        """
        return {
            "grid": raw_state.get("grid", []),
            "bots": self._parse_bots(raw_state.get("bots", [])),
            "items": self._parse_items(raw_state.get("items", [])),
            "active_orders": [o for o in raw_state.get("orders", [])
                              if o.get("status") == "active"],
            "preview_orders": [o for o in raw_state.get("orders", [])
                               if o.get("status") == "preview"],
            "drop_zones": raw_state.get("drop_zones", []),
            "round": raw_state.get("round", 0),
            "score": raw_state.get("score", 0.0),
        }

    def format_actions(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Oversett interne handlinger til server-format.

        Input: {"bot_actions": [{"bot_id": int, "action": str, "target": (x, y)}]}
        Output: Server-kompatibelt format
        """
        formatted = []
        for action in actions.get("bot_actions", []):
            formatted.append({
                "bot_id": action["bot_id"],
                "action": action["action"],  # "move", "pickup", "dropoff", "idle"
                "direction": action.get("direction"),
                "target_x": action.get("target", (0, 0))[0] if action.get("target") else None,
                "target_y": action.get("target", (0, 0))[1] if action.get("target") else None,
            })
        return {"actions": formatted}

    def _parse_bots(self, bots: List[Dict]) -> List[Dict[str, Any]]:
        """Parse bot-data til internt format."""
        return [
            {
                "id": bot["id"],
                "position": (bot["x"], bot["y"]),
                "inventory": bot.get("inventory", []),
                "inventory_count": len(bot.get("inventory", [])),
            }
            for bot in bots
        ]

    def _parse_items(self, items: List[Dict]) -> List[Dict[str, Any]]:
        """Parse item-data til internt format."""
        return [
            {
                "id": item["id"],
                "type": item["type"],
                "position": (item["x"], item["y"]),
            }
            for item in items
        ]
