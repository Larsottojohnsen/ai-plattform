"""
Action Generator — Genererer handlinger basert på solver-pipeline.

Kombinerer Planner, Assignment, Pathfinding og Collision Avoidance
til en komplett solver-pipeline.
"""

from typing import Dict, Any, List, Tuple
from .planner import Planner
from .assignment import AssignmentSystem
from .pathfinding import Pathfinder
from .collision import CollisionAvoidance


class ActionGenerator:
    """Genererer handlinger for alle bots basert på game state."""

    def __init__(
        self,
        active_order_weight: float = 10.0,
        preview_order_weight: float = 4.0,
        distance_penalty: float = 1.0,
        inventory_limit: int = 3,
    ):
        self.planner = Planner(active_order_weight, preview_order_weight, distance_penalty)
        self.assignment = AssignmentSystem()
        self.pathfinder = Pathfinder()
        self.collision = CollisionAvoidance()
        self.inventory_limit = inventory_limit

    def generate_actions(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generer handlinger for alle bots.

        Pipeline:
            1. Planner velger target-items
            2. Assignment tildeler items til bots
            3. Pathfinding finner stier
            4. Collision avoidance sikrer kollisjonsfri bevegelse
            5. Action generator produserer handlinger
        """
        bots = state.get("bots", [])
        grid = state.get("grid", [])
        drop_zones = state.get("drop_zones", [])
        current_round = state.get("round", 0)

        # Nullstill collision avoidance for ny runde
        self.collision.clear()

        bot_actions = []
        for bot in bots:
            action = self._decide_bot_action(bot, state, grid, drop_zones, current_round)
            bot_actions.append(action)

        return {"bot_actions": bot_actions}

    def _decide_bot_action(
        self,
        bot: Dict[str, Any],
        state: Dict[str, Any],
        grid: List[List[int]],
        drop_zones: List[Dict],
        current_round: int,
    ) -> Dict[str, Any]:
        """Bestem handling for en enkelt bot."""
        bot_id = bot["id"]
        bot_pos = bot["position"]
        inventory = bot.get("inventory", [])
        inventory_count = len(inventory)

        # Strategi: Hvis inventar er fullt, lever til nærmeste drop zone
        if inventory_count >= self.inventory_limit:
            return self._go_to_dropoff(bot_id, bot_pos, drop_zones, grid)

        # Strategi: Sjekk om ordre er nesten komplett → lever
        if self._should_deliver(bot, state):
            return self._go_to_dropoff(bot_id, bot_pos, drop_zones, grid)

        # Velg targets og tildel
        targets = self.planner.select_targets(state)
        if not targets:
            return {"bot_id": bot_id, "action": "idle", "target": None}

        # Finn nærmeste target
        best_target = min(
            targets,
            key=lambda t: abs(t["position"][0] - bot_pos[0]) + abs(t["position"][1] - bot_pos[1])
        )

        # Finn sti
        path = self.pathfinder.find_path(bot_pos, best_target["position"], grid)
        if len(path) > 1:
            next_pos = path[1]
            direction = self._get_direction(bot_pos, next_pos)
            return {
                "bot_id": bot_id,
                "action": "move",
                "direction": direction,
                "target": next_pos,
            }

        # Vi er på target → pickup
        return {"bot_id": bot_id, "action": "pickup", "target": bot_pos}

    def _go_to_dropoff(
        self,
        bot_id: int,
        bot_pos: Tuple[int, int],
        drop_zones: List[Dict],
        grid: List[List[int]],
    ) -> Dict[str, Any]:
        """Naviger til nærmeste dropoff-sone."""
        if not drop_zones:
            return {"bot_id": bot_id, "action": "idle", "target": None}

        # Velg nærmeste drop zone: argmin(distance(bot → zone))
        nearest_zone = min(
            drop_zones,
            key=lambda z: abs(z["x"] - bot_pos[0]) + abs(z["y"] - bot_pos[1])
        )
        zone_pos = (nearest_zone["x"], nearest_zone["y"])

        if bot_pos == zone_pos:
            return {"bot_id": bot_id, "action": "dropoff", "target": bot_pos}

        path = self.pathfinder.find_path(bot_pos, zone_pos, grid)
        if len(path) > 1:
            next_pos = path[1]
            direction = self._get_direction(bot_pos, next_pos)
            return {
                "bot_id": bot_id,
                "action": "move",
                "direction": direction,
                "target": next_pos,
            }

        return {"bot_id": bot_id, "action": "idle", "target": None}

    def _should_deliver(self, bot: Dict[str, Any], state: Dict[str, Any]) -> bool:
        """Sjekk om boten bør levere (ordre nesten komplett)."""
        inventory = bot.get("inventory", [])
        if not inventory:
            return False

        active_orders = state.get("active_orders", [])
        for order in active_orders:
            order_items = set(i.get("type") for i in order.get("items", []))
            bot_items = set(i.get("type") for i in inventory if isinstance(i, dict))
            if order_items and bot_items and order_items.issubset(bot_items):
                return True

        return False

    def _get_direction(
        self, from_pos: Tuple[int, int], to_pos: Tuple[int, int]
    ) -> str:
        """Beregn retning fra en posisjon til en annen."""
        dx = to_pos[0] - from_pos[0]
        dy = to_pos[1] - from_pos[1]

        if dx > 0:
            return "right"
        elif dx < 0:
            return "left"
        elif dy > 0:
            return "down"
        elif dy < 0:
            return "up"
        return "idle"

    def update_parameters(self, params: Dict[str, float]) -> None:
        """Oppdater solver-parametere for tuning."""
        if "active_order_weight" in params:
            self.planner.active_order_weight = params["active_order_weight"]
        if "preview_order_weight" in params:
            self.planner.preview_order_weight = params["preview_order_weight"]
        if "distance_penalty" in params:
            self.planner.distance_penalty = params["distance_penalty"]
