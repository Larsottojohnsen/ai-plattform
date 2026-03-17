/**
 * NM i AI 2026 — Grocery Bot Solver (Browser Edition)
 * A* pathfinding + greedy item selection + smart dropoff
 */
class GrocerySolver {
    constructor(config = {}) {
        this.config = {
            activeOrderWeight: config.activeOrderWeight || 10,
            previewOrderWeight: config.previewOrderWeight || 4,
            inventoryFillTarget: config.inventoryFillTarget || 3,
            ...config
        };
        this.pathCache = new Map();
        this.lastTarget = null;
        this.stats = { moves: 0, pickups: 0, dropoffs: 0 };
    }

    updateConfig(cfg) {
        Object.assign(this.config, cfg);
    }

    solve(state) {
        const bot = state.bots[0];
        const actions = [];
        const neededTypes = this._getNeededTypes(state.orders);
        const inventoryTypes = bot.inventory || [];

        // Decision tree
        // 1. If standing on drop_off and have items that match active order -> dropoff
        if (this._atPosition(bot.position, state.drop_off) && inventoryTypes.length > 0) {
            const activeOrder = state.orders.find(o => o.status === 'active');
            if (activeOrder) {
                const remaining = this._getRemainingItems(activeOrder);
                const hasUseful = inventoryTypes.some(t => remaining.includes(t));
                if (hasUseful || inventoryTypes.length >= this.config.inventoryFillTarget) {
                    actions.push({ bot_id: bot.id, type: 'dropoff' });
                    this.stats.dropoffs++;
                    return { actions, reason: 'dropoff: leverer items' };
                }
            }
        }

        // 2. If standing on an item we need -> pickup
        const itemHere = state.items.find(i =>
            i.position[0] === bot.position[0] && i.position[1] === bot.position[1]
        );
        if (itemHere && inventoryTypes.length < this.config.inventoryFillTarget) {
            const isNeeded = neededTypes.has(itemHere.type);
            if (isNeeded) {
                actions.push({ bot_id: bot.id, type: 'pickup', item_id: itemHere.id });
                this.stats.pickups++;
                return { actions, reason: `pickup: ${itemHere.type} (${itemHere.id})` };
            }
        }

        // 3. If inventory full or has enough useful items -> go to drop_off
        if (inventoryTypes.length >= this.config.inventoryFillTarget) {
            const dir = this._getDirection(bot.position, state.drop_off, state);
            if (dir) {
                actions.push({ bot_id: bot.id, type: 'move', direction: dir });
                this.stats.moves++;
                return { actions, reason: `move ${dir}: gaar til drop-off (inventory fullt)` };
            }
        }

        // Check if we should deliver what we have
        const activeOrder = state.orders.find(o => o.status === 'active');
        if (activeOrder && inventoryTypes.length > 0) {
            const remaining = this._getRemainingItems(activeOrder);
            const usefulInInv = inventoryTypes.filter(t => remaining.includes(t));
            // If we have items that complete or nearly complete the order, deliver
            if (usefulInInv.length > 0 && (usefulInInv.length >= remaining.length || inventoryTypes.length >= 2)) {
                const neededOnMap = state.items.filter(i => remaining.includes(i.type));
                // If no more needed items on map, or we have enough, go deliver
                const stillNeededAfterInv = remaining.length - usefulInInv.length;
                if (stillNeededAfterInv === 0 || neededOnMap.length === 0) {
                    const dir = this._getDirection(bot.position, state.drop_off, state);
                    if (dir) {
                        actions.push({ bot_id: bot.id, type: 'move', direction: dir });
                        this.stats.moves++;
                        return { actions, reason: `move ${dir}: leverer (har ${usefulInInv.length} av ${remaining.length} needed)` };
                    }
                }
            }
        }

        // 4. Find best item to go pick up
        const target = this._findBestItem(bot, state, neededTypes);
        if (target) {
            this.lastTarget = target;
            const dir = this._getDirection(bot.position, target.position, state);
            if (dir) {
                actions.push({ bot_id: bot.id, type: 'move', direction: dir });
                this.stats.moves++;
                return { actions, reason: `move ${dir}: henter ${target.type} @ (${target.position})` };
            }
        }

        // 5. If we have any items at all, go deliver
        if (inventoryTypes.length > 0) {
            const dir = this._getDirection(bot.position, state.drop_off, state);
            if (dir) {
                actions.push({ bot_id: bot.id, type: 'move', direction: dir });
                this.stats.moves++;
                return { actions, reason: `move ${dir}: gaar til drop-off (fallback)` };
            }
        }

        // 6. No valid action — wait
        return { actions: [], reason: 'venter (ingen gyldig handling)' };
    }

    _getNeededTypes(orders) {
        const needed = new Set();
        for (const order of orders) {
            if (order.status === 'active' || order.status === 'preview') {
                const remaining = this._getRemainingItems(order);
                remaining.forEach(t => needed.add(t));
            }
        }
        return needed;
    }

    _getRemainingItems(order) {
        const required = [...order.items_required];
        const delivered = [...(order.items_delivered || [])];
        for (const d of delivered) {
            const idx = required.indexOf(d);
            if (idx !== -1) required.splice(idx, 1);
        }
        return required;
    }

    _findBestItem(bot, state, neededTypes) {
        let bestItem = null;
        let bestScore = -Infinity;

        const activeOrder = state.orders.find(o => o.status === 'active');
        const previewOrder = state.orders.find(o => o.status === 'preview');
        const activeRemaining = activeOrder ? this._getRemainingItems(activeOrder) : [];
        const previewRemaining = previewOrder ? this._getRemainingItems(previewOrder) : [];

        for (const item of state.items) {
            if (!neededTypes.has(item.type)) continue;

            const dist = this._manhattan(bot.position, item.position);
            if (dist === 0) continue; // we're on it, handled above

            let weight = 0;
            if (activeRemaining.includes(item.type)) {
                weight = this.config.activeOrderWeight;
            } else if (previewRemaining.includes(item.type)) {
                weight = this.config.previewOrderWeight;
            }

            if (weight === 0) continue;

            const score = weight / (dist + 1);
            if (score > bestScore) {
                bestScore = score;
                bestItem = item;
            }
        }

        return bestItem;
    }

    _manhattan(a, b) {
        return Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]);
    }

    _getDirection(from, to, state) {
        // A* pathfinding
        const path = this._astar(from, to, state);
        if (!path || path.length < 2) return null;

        const next = path[1];
        const dx = next[0] - from[0];
        const dy = next[1] - from[1];

        if (dx === 1) return 'right';
        if (dx === -1) return 'left';
        if (dy === 1) return 'down';
        if (dy === -1) return 'up';
        return null;
    }

    _astar(start, goal, state) {
        const grid = state.grid;
        const walls = new Set(grid.walls.map(w => `${w[0]},${w[1]}`));
        const key = (x, y) => `${x},${y}`;

        const openSet = [{ x: start[0], y: start[1], g: 0, f: 0, parent: null }];
        const closed = new Set();

        const goalKey = key(goal[0], goal[1]);

        while (openSet.length > 0) {
            // Find node with lowest f
            let bestIdx = 0;
            for (let i = 1; i < openSet.length; i++) {
                if (openSet[i].f < openSet[bestIdx].f) bestIdx = i;
            }
            const current = openSet.splice(bestIdx, 1)[0];
            const ck = key(current.x, current.y);

            if (ck === goalKey) {
                // Reconstruct path
                const path = [];
                let node = current;
                while (node) {
                    path.unshift([node.x, node.y]);
                    node = node.parent;
                }
                return path;
            }

            closed.add(ck);

            // Neighbors: up, down, left, right
            const neighbors = [
                { x: current.x, y: current.y - 1 },
                { x: current.x, y: current.y + 1 },
                { x: current.x - 1, y: current.y },
                { x: current.x + 1, y: current.y },
            ];

            for (const n of neighbors) {
                if (n.x < 0 || n.x >= grid.width || n.y < 0 || n.y >= grid.height) continue;
                const nk = key(n.x, n.y);
                if (walls.has(nk)) continue;
                if (closed.has(nk)) continue;

                const g = current.g + 1;
                const h = Math.abs(n.x - goal[0]) + Math.abs(n.y - goal[1]);
                const f = g + h;

                const existing = openSet.find(o => key(o.x, o.y) === nk);
                if (existing) {
                    if (g < existing.g) {
                        existing.g = g;
                        existing.f = f;
                        existing.parent = current;
                    }
                } else {
                    openSet.push({ x: n.x, y: n.y, g, f, parent: current });
                }
            }
        }

        return null; // No path found
    }

    resetStats() {
        this.stats = { moves: 0, pickups: 0, dropoffs: 0 };
        this.pathCache.clear();
        this.lastTarget = null;
    }
}

// Export for use in dashboard.js
window.GrocerySolver = GrocerySolver;
