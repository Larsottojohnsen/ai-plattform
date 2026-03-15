"""
Simulator Engine — Lokal emulering av Grocery Bot competition.

Støtter hele spillmotoren:
    grid, walls, items, orders, drop zones, bots,
    collision, inventory, rounds, scoring
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
import random
import copy


@dataclass
class Bot:
    id: int
    x: int
    y: int
    inventory: List[Dict[str, Any]] = field(default_factory=list)

    @property
    def position(self) -> Tuple[int, int]:
        return (self.x, self.y)

    def to_dict(self) -> Dict[str, Any]:
        return {"id": self.id, "x": self.x, "y": self.y, "inventory": self.inventory}


@dataclass
class Item:
    id: int
    item_type: str
    x: int
    y: int
    picked: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {"id": self.id, "type": self.item_type, "x": self.x, "y": self.y}


@dataclass
class Order:
    id: int
    items: List[str]
    status: str = "active"  # "active", "preview", "completed"
    delivered: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "items": [{"type": t} for t in self.items],
            "status": self.status,
            "delivered": self.delivered,
        }

    def is_complete(self) -> bool:
        return set(self.delivered) >= set(self.items)


class SimulatorEngine:
    """Komplett lokal simulator for Grocery Bot."""

    def __init__(
        self,
        grid_size: int = 20,
        num_bots: int = 3,
        num_item_types: int = 15,
        num_drop_zones: int = 3,
        max_rounds: int = 500,
        inventory_limit: int = 3,
        seed: Optional[int] = None,
    ):
        self.grid_size = grid_size
        self.num_bots = num_bots
        self.num_item_types = num_item_types
        self.num_drop_zones = num_drop_zones
        self.max_rounds = max_rounds
        self.inventory_limit = inventory_limit
        self.rng = random.Random(seed)

        self.grid: List[List[int]] = []
        self.bots: List[Bot] = []
        self.items: List[Item] = []
        self.orders: List[Order] = []
        self.drop_zones: List[Dict[str, int]] = []
        self.current_round: int = 0
        self.score: float = 0.0
        self.game_over: bool = False

        self._item_counter = 0
        self._order_counter = 0

    def reset(self, seed: Optional[int] = None) -> Dict[str, Any]:
        """Nullstill simulatoren og generer nytt kart."""
        if seed is not None:
            self.rng = random.Random(seed)

        self.current_round = 0
        self.score = 0.0
        self.game_over = False
        self._item_counter = 0
        self._order_counter = 0

        self._generate_grid()
        self._spawn_bots()
        self._generate_drop_zones()
        self._generate_items()
        self._generate_orders()

        return self.get_state()

    def step(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        """Utfør et steg i simuleringen."""
        if self.game_over:
            return self.get_state()

        self.current_round += 1

        # Prosesser handlinger
        for action in actions.get("actions", []):
            self._process_action(action)

        # Sjekk ordrer
        self._check_orders()

        # Generer nye items og ordrer
        if self.current_round % 10 == 0:
            self._generate_items(count=3)
        if self.current_round % 20 == 0:
            self._generate_orders(count=1)

        # Sjekk game over
        if self.current_round >= self.max_rounds:
            self.game_over = True

        return self.get_state()

    def get_state(self) -> Dict[str, Any]:
        """Returner nåværende game state."""
        return {
            "grid": copy.deepcopy(self.grid),
            "bots": [b.to_dict() for b in self.bots],
            "items": [i.to_dict() for i in self.items if not i.picked],
            "orders": [o.to_dict() for o in self.orders if o.status != "completed"],
            "drop_zones": self.drop_zones,
            "round": self.current_round,
            "score": self.score,
            "game_over": self.game_over,
        }

    def _generate_grid(self) -> None:
        """Generer grid med vegger (aisles-mønster)."""
        self.grid = [[0] * self.grid_size for _ in range(self.grid_size)]

        # Legg til vegger i aisle-mønster
        for row in range(2, self.grid_size - 2, 3):
            for col in range(1, self.grid_size - 1):
                if col % 4 != 0:  # La noen åpninger
                    self.grid[row][col] = 1

    def _spawn_bots(self) -> None:
        """Plasser bots på startposisjoner."""
        self.bots = []
        for i in range(self.num_bots):
            x = 1 + i * 2
            y = 0
            self.bots.append(Bot(id=i, x=x, y=y))

    def _generate_drop_zones(self) -> None:
        """Generer dropoff-soner."""
        self.drop_zones = []
        for i in range(self.num_drop_zones):
            x = self.grid_size - 1
            y = 2 + i * (self.grid_size // self.num_drop_zones)
            self.drop_zones.append({"id": i, "x": x, "y": y})

    def _generate_items(self, count: int = 10) -> None:
        """Generer items på tilfeldige åpne posisjoner."""
        item_types = [f"item_{i}" for i in range(self.num_item_types)]
        open_positions = [
            (x, y)
            for y in range(self.grid_size)
            for x in range(self.grid_size)
            if self.grid[y][x] == 0
        ]

        for _ in range(count):
            if not open_positions:
                break
            pos = self.rng.choice(open_positions)
            item_type = self.rng.choice(item_types)
            self.items.append(Item(
                id=self._item_counter,
                item_type=item_type,
                x=pos[0],
                y=pos[1],
            ))
            self._item_counter += 1

    def _generate_orders(self, count: int = 2) -> None:
        """Generer ordrer."""
        item_types = [f"item_{i}" for i in range(self.num_item_types)]
        for _ in range(count):
            num_items = self.rng.randint(1, 4)
            items = [self.rng.choice(item_types) for _ in range(num_items)]
            status = self.rng.choice(["active", "preview"])
            self.orders.append(Order(
                id=self._order_counter,
                items=items,
                status=status,
            ))
            self._order_counter += 1

    def _process_action(self, action: Dict[str, Any]) -> None:
        """Prosesser en enkelt handling."""
        bot_id = action.get("bot_id")
        action_type = action.get("action")

        bot = next((b for b in self.bots if b.id == bot_id), None)
        if not bot:
            return

        if action_type == "move":
            self._move_bot(bot, action.get("direction", ""))
        elif action_type == "pickup":
            self._pickup_item(bot)
        elif action_type == "dropoff":
            self._dropoff_items(bot)

    def _move_bot(self, bot: Bot, direction: str) -> None:
        """Flytt en bot i en retning."""
        dx, dy = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}.get(direction, (0, 0))
        new_x, new_y = bot.x + dx, bot.y + dy

        # Sjekk grenser og vegger
        if 0 <= new_x < self.grid_size and 0 <= new_y < self.grid_size:
            if self.grid[new_y][new_x] == 0:
                # Sjekk kollisjon med andre bots
                if not any(b.x == new_x and b.y == new_y for b in self.bots if b.id != bot.id):
                    bot.x = new_x
                    bot.y = new_y

    def _pickup_item(self, bot: Bot) -> None:
        """Plukk opp et item."""
        if len(bot.inventory) >= self.inventory_limit:
            return

        for item in self.items:
            if not item.picked and item.x == bot.x and item.y == bot.y:
                item.picked = True
                bot.inventory.append({"type": item.item_type, "id": item.id})
                break

    def _dropoff_items(self, bot: Bot) -> None:
        """Lever items i en dropoff-sone."""
        at_zone = any(z["x"] == bot.x and z["y"] == bot.y for z in self.drop_zones)
        if not at_zone or not bot.inventory:
            return

        for item_data in bot.inventory:
            item_type = item_data["type"]
            for order in self.orders:
                if order.status == "active" and item_type in order.items:
                    order.delivered.append(item_type)
                    self.score += 10
                    break

        bot.inventory.clear()

    def _check_orders(self) -> None:
        """Sjekk og oppdater ordrestatus."""
        for order in self.orders:
            if order.status == "active" and order.is_complete():
                order.status = "completed"
                self.score += 50  # Bonus for komplett ordre

            # Promoter preview til active
            if order.status == "preview" and self.rng.random() < 0.1:
                order.status = "active"
