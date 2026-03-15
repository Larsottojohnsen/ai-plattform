"""
Grocery Bot Solver — Komplett solver-pipeline for Grocery Bot.

Pipeline:
    Game State → Planner → Task Assignment → Pathfinding → Action Generator

Komponenter:
    - Planner: Velger hvilke items som skal plukkes (prioritering)
    - Assignment: Multi-agent matching via Hungarian Algorithm
    - Pathfinding: A* med Manhattan distance heuristikk
    - Collision Avoidance: Cooperative A* med reservation table
    - Inventory Strategy: Fyll inventar før dropoff
    - Dropoff Strategy: Velg nærmeste dropoff-sone
"""

from .planner import Planner
from .assignment import AssignmentSystem
from .pathfinding import Pathfinder
from .collision import CollisionAvoidance
from .action_generator import ActionGenerator

__all__ = [
    "Planner",
    "AssignmentSystem",
    "Pathfinder",
    "CollisionAvoidance",
    "ActionGenerator",
    "GrocerySolver",
]
