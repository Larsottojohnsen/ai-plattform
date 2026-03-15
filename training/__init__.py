"""
Auto-Training System — Automatisk tuning av heuristics med Optuna.

Training loop:
    simulate → evaluate → tune parameters → test candidate → compare baseline → promote best

Search space:
    active_order_weight, preview_order_weight, inventory_fill_target,
    congestion_penalty, zone_split
"""
