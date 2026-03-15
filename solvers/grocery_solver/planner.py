"""
Planner — Velger hvilke items som skal plukkes basert på prioritering.

Prioritet:
    1. Active order items (vekt: 10)
    2. Preview order items (vekt: 4)
    3. Inventory optimization

Score: value = priority_weight / distance
"""

from typing import Dict, Any, List, Tuple
import math


class Planner:
    """Planlegger som prioriterer items basert på ordrer og avstand."""

    def __init__(
        self,
        active_order_weight: float = 10.0,
        preview_order_weight: float = 4.0,
        distance_penalty: float = 1.0,
    ):
        self.active_order_weight = active_order_weight
        self.preview_order_weight = preview_order_weight
        self.distance_penalty = distance_penalty

    def score_item(
        self,
        item: Dict[str, Any],
        bot_position: Tuple[int, int],
        active_orders: List[Dict],
        preview_orders: List[Dict],
    ) -> float:
        """
        Beregn score for et item basert på prioritet og avstand.
        Høyere score = høyere prioritet.
        """
        item_type = item.get("type")
        item_pos = item.get("position", (0, 0))

        # Beregn Manhattan-avstand
        distance = abs(item_pos[0] - bot_position[0]) + abs(item_pos[1] - bot_position[1])
        distance = max(distance, 1)  # Unngå divisjon med 0

        # Sjekk om item er i aktiv ordre
        weight = 0.0
        for order in active_orders:
            if item_type in [i.get("type") for i in order.get("items", [])]:
                weight = self.active_order_weight
                break

        # Sjekk om item er i preview-ordre
        if weight == 0.0:
            for order in preview_orders:
                if item_type in [i.get("type") for i in order.get("items", [])]:
                    weight = self.preview_order_weight
                    break

        if weight == 0.0:
            return 0.0

        return weight / (distance * self.distance_penalty)

    def select_targets(
        self,
        state: Dict[str, Any],
        max_targets: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Velg de beste target-items for alle bots.
        Returnerer en sortert liste av items med scores.
        """
        items = state.get("items", [])
        active_orders = state.get("active_orders", [])
        preview_orders = state.get("preview_orders", [])
        bots = state.get("bots", [])

        if not bots or not items:
            return []

        # Bruk gjennomsnittlig bot-posisjon for initial scoring
        avg_x = sum(b["position"][0] for b in bots) / len(bots)
        avg_y = sum(b["position"][1] for b in bots) / len(bots)
        avg_pos = (int(avg_x), int(avg_y))

        scored_items = []
        for item in items:
            score = self.score_item(item, avg_pos, active_orders, preview_orders)
            if score > 0:
                scored_items.append({**item, "score": score})

        # Sorter etter score (høyest først)
        scored_items.sort(key=lambda x: x["score"], reverse=True)
        return scored_items[:max_targets]
