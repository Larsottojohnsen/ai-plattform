/**
 * NM i AI 2026 — Interactive Bot Dashboard
 * WebSocket connection, canvas rendering, solver integration, logging
 */
(function () {
    'use strict';

    // ===== STATE =====
    let ws = null;
    let gameState = null;
    let botRunning = false;
    let solver = new GrocerySolver();
    let scoreHistory = [];
    let logEntries = [];
    let actionDelay = 0;
    let pendingAction = false;
    let scoreChart = null;
    let totalPickups = 0;
    let totalDropoffs = 0;
    let totalMoves = 0;
    let completedOrderCount = 0;
    let prevScore = 0;

    // ===== DOM REFS =====
    const $ = id => document.getElementById(id);
    const wsUrlInput = $('wsUrl');
    const btnConnect = $('btnConnect');
    const btnDisconnect = $('btnDisconnect');
    const btnStartBot = $('btnStartBot');
    const btnStopBot = $('btnStopBot');
    const botModeSelect = $('botMode');
    const speedSlider = $('speedSlider');
    const speedLabel = $('speedLabel');
    const canvas = $('gameCanvas');
    const ctx = canvas.getContext('2d');

    // ===== TAB SWITCHING =====
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            const tabName = tab.dataset.tab;
            document.querySelectorAll('.center-area').forEach(area => area.classList.add('hidden'));
            const target = $('tab' + tabName.charAt(0).toUpperCase() + tabName.slice(1));
            if (target) target.classList.remove('hidden');
        });
    });

    // ===== SPEED SLIDER =====
    speedSlider.addEventListener('input', () => {
        actionDelay = parseInt(speedSlider.value);
        speedLabel.textContent = actionDelay + 'ms delay';
    });

    // ===== CONNECTION =====
    btnConnect.addEventListener('click', () => connect());
    btnDisconnect.addEventListener('click', () => disconnect());

    function setConnectionStatus(status) {
        const dot = document.querySelector('.status-dot');
        const label = document.querySelector('.status-label');
        dot.className = 'status-dot ' + status;
        const labels = { disconnected: 'Frakoblet', connecting: 'Kobler til...', connected: 'Tilkoblet' };
        label.textContent = labels[status] || status;
    }

    function connect() {
        const url = wsUrlInput.value.trim();
        if (!url) { addLog('error', 'Ingen URL angitt'); return; }

        setConnectionStatus('connecting');
        btnConnect.disabled = true;
        addLog('info', 'Kobler til ' + url.substring(0, 60) + '...');

        try {
            ws = new WebSocket(url);
        } catch (e) {
            addLog('error', 'Ugyldig URL: ' + e.message);
            setConnectionStatus('disconnected');
            btnConnect.disabled = false;
            return;
        }

        ws.onopen = () => {
            setConnectionStatus('connected');
            btnConnect.disabled = true;
            btnDisconnect.disabled = false;
            btnStartBot.disabled = false;
            addLog('info', 'Tilkoblet!');
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                handleMessage(data);
            } catch (e) {
                addLog('error', 'Kunne ikke parse melding: ' + e.message);
            }
        };

        ws.onerror = (e) => {
            addLog('error', 'WebSocket-feil');
            setConnectionStatus('disconnected');
        };

        ws.onclose = () => {
            setConnectionStatus('disconnected');
            btnConnect.disabled = false;
            btnDisconnect.disabled = true;
            btnStartBot.disabled = true;
            btnStopBot.disabled = true;
            botRunning = false;
            addLog('info', 'Tilkobling lukket');
        };
    }

    function disconnect() {
        if (ws) { ws.close(); ws = null; }
        botRunning = false;
    }

    // ===== MESSAGE HANDLING =====
    function handleMessage(data) {
        if (data.type === 'game_state') {
            gameState = data;
            updateUI();
            renderGrid();

            // Track score changes
            if (data.score > prevScore) {
                const gained = data.score - prevScore;
                addLog('score', `+${gained} poeng! Total: ${data.score}`);
            }
            prevScore = data.score;

            // Track completed orders
            const completed = (data.orders || []).filter(o => o.complete).length;
            if (completed > completedOrderCount) {
                addLog('score', `Ordre fullfort! (${completed} totalt)`);
            }
            completedOrderCount = completed;

            // Score history for chart
            scoreHistory.push({ round: data.round, score: data.score });

            // Run solver if bot is active
            if (botRunning && data.round <= data.max_rounds) {
                const mode = botModeSelect.value;
                if (mode === 'auto') {
                    if (actionDelay > 0) {
                        if (!pendingAction) {
                            pendingAction = true;
                            setTimeout(() => {
                                runSolver();
                                pendingAction = false;
                            }, actionDelay);
                        }
                    } else {
                        runSolver();
                    }
                }
                // watch mode: do nothing
                // manual mode: handled by keyboard
            }

            // Game over
            if (data.round >= data.max_rounds) {
                addLog('info', `Spillet er over! Endelig score: ${data.score}`);
                botRunning = false;
                btnStartBot.disabled = false;
                btnStopBot.disabled = true;
            }
        } else if (data.type === 'game_over' || data.type === 'error') {
            addLog('error', `Server: ${data.message || data.type}`);
        }
    }

    function runSolver() {
        if (!gameState || !ws || ws.readyState !== WebSocket.OPEN) return;

        // Update solver config from UI
        solver.updateConfig({
            activeOrderWeight: parseFloat($('cfgActiveWeight').value) || 10,
            previewOrderWeight: parseFloat($('cfgPreviewWeight').value) || 4,
            inventoryFillTarget: parseInt($('cfgInvTarget').value) || 3,
        });

        const result = solver.solve(gameState);

        if (result.actions.length > 0) {
            ws.send(JSON.stringify({ type: 'action', actions: result.actions }));
            const action = result.actions[0];
            const logType = action.type === 'move' ? 'move' : action.type === 'pickup' ? 'pickup' : 'dropoff';
            addLog(logType, result.reason);

            // Update stats
            if (action.type === 'move') totalMoves++;
            if (action.type === 'pickup') totalPickups++;
            if (action.type === 'dropoff') totalDropoffs++;
        } else {
            // Send empty action to advance round
            ws.send(JSON.stringify({ type: 'action', actions: [] }));
            addLog('info', result.reason);
        }

        $('statLastAction').textContent = result.reason.substring(0, 30);
    }

    // ===== BOT CONTROLS =====
    btnStartBot.addEventListener('click', () => {
        botRunning = true;
        btnStartBot.disabled = true;
        btnStopBot.disabled = false;
        solver.resetStats();
        totalPickups = 0; totalDropoffs = 0; totalMoves = 0;
        scoreHistory = [];
        completedOrderCount = 0;
        prevScore = 0;
        addLog('info', 'Bot startet (' + botModeSelect.value + ' modus)');
    });

    btnStopBot.addEventListener('click', () => {
        botRunning = false;
        btnStartBot.disabled = false;
        btnStopBot.disabled = true;
        addLog('info', 'Bot stoppet');
    });

    // ===== MANUAL KEYBOARD CONTROL =====
    document.addEventListener('keydown', (e) => {
        if (botModeSelect.value !== 'manual' || !botRunning || !ws || !gameState) return;

        const bot = gameState.bots[0];
        let action = null;

        switch (e.key) {
            case 'ArrowUp': case 'w': action = { bot_id: bot.id, type: 'move', direction: 'up' }; break;
            case 'ArrowDown': case 's': action = { bot_id: bot.id, type: 'move', direction: 'down' }; break;
            case 'ArrowLeft': case 'a': action = { bot_id: bot.id, type: 'move', direction: 'left' }; break;
            case 'ArrowRight': case 'd': action = { bot_id: bot.id, type: 'move', direction: 'right' }; break;
            case ' ': case 'p':
                const itemHere = gameState.items.find(i =>
                    i.position[0] === bot.position[0] && i.position[1] === bot.position[1]
                );
                if (itemHere) {
                    action = { bot_id: bot.id, type: 'pickup', item_id: itemHere.id };
                }
                break;
            case 'Enter': case 'x':
                action = { bot_id: bot.id, type: 'dropoff' };
                break;
        }

        if (action) {
            e.preventDefault();
            ws.send(JSON.stringify({ type: 'action', actions: [action] }));
            addLog('action', `Manuell: ${action.type} ${action.direction || action.item_id || ''}`);
        }
    });

    // ===== CANVAS RENDERING =====
    function renderGrid() {
        if (!gameState) return;

        const grid = gameState.grid;
        const W = grid.width;
        const H = grid.height;

        // Calculate cell size to fit canvas
        const maxW = canvas.parentElement.clientWidth - 20;
        const maxH = canvas.parentElement.clientHeight - 20;
        const cellSize = Math.min(Math.floor(maxW / W), Math.floor(maxH / H), 60);

        canvas.width = W * cellSize;
        canvas.height = H * cellSize;

        const walls = new Set(grid.walls.map(w => `${w[0]},${w[1]}`));
        const neededTypes = getNeededTypesFromOrders();

        // Draw cells
        for (let y = 0; y < H; y++) {
            for (let x = 0; x < W; x++) {
                const px = x * cellSize;
                const py = y * cellSize;

                if (walls.has(`${x},${y}`)) {
                    ctx.fillStyle = '#374151';
                } else {
                    ctx.fillStyle = '#1a1a2e';
                }
                ctx.fillRect(px, py, cellSize, cellSize);

                // Grid lines
                ctx.strokeStyle = 'rgba(255,255,255,0.04)';
                ctx.strokeRect(px, py, cellSize, cellSize);
            }
        }

        // Draw drop-off zone
        if (gameState.drop_off) {
            const doff = gameState.drop_off;
            // drop_off can be a single point or array
            const dropoffs = Array.isArray(doff[0]) ? doff : [doff];
            for (const d of dropoffs) {
                ctx.fillStyle = 'rgba(245,158,11,0.3)';
                ctx.fillRect(d[0] * cellSize, d[1] * cellSize, cellSize, cellSize);
                ctx.strokeStyle = '#f59e0b';
                ctx.lineWidth = 2;
                ctx.strokeRect(d[0] * cellSize + 1, d[1] * cellSize + 1, cellSize - 2, cellSize - 2);
                ctx.lineWidth = 1;

                // D label
                ctx.fillStyle = '#f59e0b';
                ctx.font = `bold ${Math.max(10, cellSize * 0.4)}px var(--mono)`;
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                ctx.fillText('D', d[0] * cellSize + cellSize / 2, d[1] * cellSize + cellSize / 2);
            }
        }

        // Draw solver target path hint
        if (solver.lastTarget && botRunning) {
            const t = solver.lastTarget;
            ctx.fillStyle = 'rgba(239,68,68,0.15)';
            ctx.fillRect(t.position[0] * cellSize, t.position[1] * cellSize, cellSize, cellSize);
            ctx.strokeStyle = 'rgba(239,68,68,0.5)';
            ctx.lineWidth = 2;
            ctx.strokeRect(t.position[0] * cellSize + 1, t.position[1] * cellSize + 1, cellSize - 2, cellSize - 2);
            ctx.lineWidth = 1;
        }

        // Draw items
        const itemEmoji = { milk: '\uD83E\uDD5B', cheese: '\uD83E\uDDC0', butter: '\uD83E\uDDC8', yogurt: '\uD83E\uDD5B' };
        const itemColors = { milk: '#60a5fa', cheese: '#fbbf24', butter: '#fcd34d', yogurt: '#f472b6' };

        for (const item of gameState.items) {
            const ix = item.position[0] * cellSize;
            const iy = item.position[1] * cellSize;
            const isNeeded = neededTypes.has(item.type);

            // Item background
            ctx.fillStyle = isNeeded ? 'rgba(34,197,94,0.2)' : 'rgba(100,116,139,0.15)';
            ctx.beginPath();
            ctx.arc(ix + cellSize / 2, iy + cellSize / 2, cellSize * 0.35, 0, Math.PI * 2);
            ctx.fill();

            // Item border
            ctx.strokeStyle = isNeeded ? '#22c55e' : '#64748b';
            ctx.lineWidth = isNeeded ? 2 : 1;
            ctx.stroke();
            ctx.lineWidth = 1;

            // Item label
            ctx.fillStyle = itemColors[item.type] || '#fff';
            ctx.font = `bold ${Math.max(8, cellSize * 0.28)}px var(--mono)`;
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            const label = item.type.substring(0, 3).toUpperCase();
            ctx.fillText(label, ix + cellSize / 2, iy + cellSize / 2);
        }

        // Draw bots
        for (const bot of gameState.bots) {
            const bx = bot.position[0] * cellSize;
            const by = bot.position[1] * cellSize;

            // Bot glow
            ctx.fillStyle = 'rgba(99,102,241,0.25)';
            ctx.beginPath();
            ctx.arc(bx + cellSize / 2, by + cellSize / 2, cellSize * 0.5, 0, Math.PI * 2);
            ctx.fill();

            // Bot body
            ctx.fillStyle = '#6366f1';
            ctx.beginPath();
            ctx.arc(bx + cellSize / 2, by + cellSize / 2, cellSize * 0.35, 0, Math.PI * 2);
            ctx.fill();

            // Bot border
            ctx.strokeStyle = '#818cf8';
            ctx.lineWidth = 2;
            ctx.stroke();
            ctx.lineWidth = 1;

            // Bot label
            ctx.fillStyle = '#fff';
            ctx.font = `bold ${Math.max(10, cellSize * 0.35)}px var(--font)`;
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText('B', bx + cellSize / 2, by + cellSize / 2);

            // Inventory indicator
            if (bot.inventory && bot.inventory.length > 0) {
                ctx.fillStyle = '#22c55e';
                ctx.font = `bold ${Math.max(8, cellSize * 0.22)}px var(--mono)`;
                ctx.fillText(bot.inventory.length.toString(), bx + cellSize - 6, by + 8);
            }
        }
    }

    function getNeededTypesFromOrders() {
        const needed = new Set();
        if (!gameState || !gameState.orders) return needed;
        for (const order of gameState.orders) {
            if (order.status === 'active' || order.status === 'preview') {
                const remaining = [...order.items_required];
                const delivered = [...(order.items_delivered || [])];
                for (const d of delivered) {
                    const idx = remaining.indexOf(d);
                    if (idx !== -1) remaining.splice(idx, 1);
                }
                remaining.forEach(t => needed.add(t));
            }
        }
        return needed;
    }

    // ===== UI UPDATES =====
    function updateUI() {
        if (!gameState) return;

        // Stats
        $('statRound').textContent = `${gameState.round}/${gameState.max_rounds}`;
        $('statScore').textContent = gameState.score;
        $('roundProgress').textContent = `Runde ${gameState.round}/${gameState.max_rounds}`;
        $('gridSize').textContent = `${gameState.grid.width}x${gameState.grid.height}`;
        $('statActionStatus').textContent = gameState.action_status || '-';

        // Bot info
        const bot = gameState.bots[0];
        if (bot) {
            $('statBotPos').textContent = `(${bot.position[0]}, ${bot.position[1]})`;
            $('statInventory').textContent = bot.inventory && bot.inventory.length > 0
                ? bot.inventory.join(', ') : 'tom';
        }

        // Orders
        const completed = (gameState.orders || []).filter(o => o.complete).length;
        $('statOrders').textContent = `${completed}/${gameState.total_orders}`;

        const activeOrder = gameState.orders.find(o => o.status === 'active');
        $('statActiveOrder').textContent = activeOrder ? activeOrder.id : '-';

        // Orders list
        const ordersList = $('ordersList');
        ordersList.innerHTML = '';
        for (const order of gameState.orders) {
            const card = document.createElement('div');
            card.className = 'order-card ' + order.status;
            const remaining = [...order.items_required];
            const delivered = [...(order.items_delivered || [])];

            card.innerHTML = `
                <div class="order-header">
                    <span class="order-id">${order.id}</span>
                    <span class="order-status ${order.status}">${order.status}</span>
                </div>
                <div class="order-items">
                    ${order.items_required.map((item, i) => {
                        const isDel = i < delivered.length;
                        return `<span class="order-item-tag ${isDel ? 'delivered' : ''}">${item}</span>`;
                    }).join('')}
                </div>
            `;
            ordersList.appendChild(card);
        }

        // Items list
        const itemsList = $('itemsList');
        const neededTypes = getNeededTypesFromOrders();
        itemsList.innerHTML = '';
        const sortedItems = [...gameState.items].sort((a, b) => {
            const aN = neededTypes.has(a.type) ? 0 : 1;
            const bN = neededTypes.has(b.type) ? 0 : 1;
            return aN - bN;
        });
        for (const item of sortedItems.slice(0, 20)) {
            const row = document.createElement('div');
            row.className = 'item-row';
            const isNeeded = neededTypes.has(item.type);
            row.innerHTML = `
                <span class="item-type" style="color:${isNeeded ? '#22c55e' : '#64748b'}">${item.type}</span>
                <span class="item-pos">(${item.position[0]},${item.position[1]})</span>
            `;
            itemsList.appendChild(row);
        }
        if (gameState.items.length > 20) {
            const more = document.createElement('div');
            more.className = 'empty-state';
            more.textContent = `+${gameState.items.length - 20} flere...`;
            itemsList.appendChild(more);
        }

        // Inventory list
        const invList = $('inventoryList');
        invList.innerHTML = '';
        if (bot && bot.inventory && bot.inventory.length > 0) {
            for (const item of bot.inventory) {
                const div = document.createElement('div');
                div.className = 'inv-item';
                div.textContent = item;
                invList.appendChild(div);
            }
        } else {
            invList.innerHTML = '<div class="empty-state">Tom</div>';
        }

        // Stats tab
        $('sTotalScore').textContent = gameState.score;
        $('sCompleted').textContent = completed;
        $('sAvgScore').textContent = gameState.round > 0
            ? (gameState.score / gameState.round).toFixed(2) : '0';
        $('sPickups').textContent = totalPickups;
        $('sDropoffs').textContent = totalDropoffs;
        $('sMoves').textContent = totalMoves;

        // Score chart (simple canvas)
        drawScoreChart();
    }

    // ===== SCORE CHART =====
    function drawScoreChart() {
        const chartCanvas = $('scoreChart');
        if (!chartCanvas || scoreHistory.length < 2) return;

        const cctx = chartCanvas.getContext('2d');
        const w = chartCanvas.parentElement.clientWidth - 32;
        const h = 200;
        chartCanvas.width = w;
        chartCanvas.height = h;

        cctx.clearRect(0, 0, w, h);

        const maxScore = Math.max(...scoreHistory.map(s => s.score), 1);
        const maxRound = Math.max(...scoreHistory.map(s => s.round), 1);

        // Background
        cctx.fillStyle = '#111118';
        cctx.fillRect(0, 0, w, h);

        // Grid lines
        cctx.strokeStyle = 'rgba(255,255,255,0.05)';
        for (let i = 0; i < 5; i++) {
            const y = (h / 5) * i;
            cctx.beginPath();
            cctx.moveTo(0, y);
            cctx.lineTo(w, y);
            cctx.stroke();
        }

        // Draw line
        cctx.beginPath();
        cctx.strokeStyle = '#6366f1';
        cctx.lineWidth = 2;

        for (let i = 0; i < scoreHistory.length; i++) {
            const x = (scoreHistory[i].round / maxRound) * w;
            const y = h - (scoreHistory[i].score / maxScore) * (h - 20) - 10;
            if (i === 0) cctx.moveTo(x, y);
            else cctx.lineTo(x, y);
        }
        cctx.stroke();

        // Fill area
        const lastX = (scoreHistory[scoreHistory.length - 1].round / maxRound) * w;
        const lastY = h - (scoreHistory[scoreHistory.length - 1].score / maxScore) * (h - 20) - 10;
        cctx.lineTo(lastX, h);
        cctx.lineTo(0, h);
        cctx.closePath();
        cctx.fillStyle = 'rgba(99,102,241,0.1)';
        cctx.fill();

        // Labels
        cctx.fillStyle = '#6b6b7b';
        cctx.font = '11px JetBrains Mono';
        cctx.textAlign = 'left';
        cctx.fillText(`Score: ${gameState ? gameState.score : 0}`, 8, 16);
        cctx.textAlign = 'right';
        cctx.fillText(`Runde: ${gameState ? gameState.round : 0}`, w - 8, 16);
    }

    // ===== LOGGING =====
    function addLog(type, msg) {
        const now = new Date();
        const time = now.toLocaleTimeString('no-NO', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
        logEntries.push({ time, type, msg });

        // Keep max 500 entries
        if (logEntries.length > 500) logEntries.shift();

        const container = $('logContainer');
        if (container) {
            const entry = document.createElement('div');
            entry.className = 'log-entry';
            entry.innerHTML = `
                <span class="log-time">${time}</span>
                <span class="log-type ${type}">${type}</span>
                <span class="log-msg">${msg}</span>
            `;
            container.appendChild(entry);
            container.scrollTop = container.scrollHeight;
        }
    }

    $('btnClearLog').addEventListener('click', () => {
        logEntries = [];
        $('logContainer').innerHTML = '';
    });

    // ===== RESIZE HANDLER =====
    window.addEventListener('resize', () => {
        if (gameState) renderGrid();
    });

    // ===== INITIAL RENDER =====
    function drawEmptyGrid() {
        const w = canvas.parentElement.clientWidth - 20;
        const h = canvas.parentElement.clientHeight - 20;
        canvas.width = Math.max(w, 400);
        canvas.height = Math.max(h, 300);

        ctx.fillStyle = '#111118';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.fillStyle = '#2a2a35';
        ctx.font = '16px Inter';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('Koble til en server for aa starte', canvas.width / 2, canvas.height / 2 - 20);
        ctx.font = '12px JetBrains Mono';
        ctx.fillStyle = '#6b6b7b';
        ctx.fillText('Lim inn WebSocket URL og klikk "Koble til"', canvas.width / 2, canvas.height / 2 + 10);
    }

    drawEmptyGrid();
    addLog('info', 'Dashboard klart. Lim inn WebSocket URL for aa starte.');

})();
