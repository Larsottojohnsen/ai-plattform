"""
Lokal Simulator — Emulerer hele Grocery Bot competition-miljøet.
Brukes for trening og testing uten å bruke opp server-tokens.
"""

from .engine.engine import SimulatorEngine

__all__ = ["SimulatorEngine"]
