# NM i AI 2026 — Modulaer AI-Konkurranseplattform

> En komplett plattform for aa loese Grocery Bot optimalt, trene seg selv kontinuerlig, emulere konkurransemiljoet lokalt, og visualisere alt i sanntid.

**Live Dashboard:** [https://larsottojohnsen.github.io/ai-plattform/](https://larsottojohnsen.github.io/ai-plattform/)

---

## Oversikt

Denne plattformen er bygget for NM i AI 2026-konkurransen. Systemet bestaar av 5 hovedsystemer som jobber sammen:

| System | Beskrivelse |
|--------|-------------|
| **Competition Core** | Konfigurasjon, logging, telemetri, replay-system og evaluering |
| **Environment Adapter** | Oversetter mellom competition-format og intern API |
| **Solver Engine** | Alle solver-implementasjoner (A*, Hungarian Algorithm, Cooperative A*) |
| **Training System** | Automatisk tuning av heuristics med Optuna |
| **Web Interface** | Dashboard for visualisering og overvaakning |

## Hurtigstart

### 1. Klon og installer

```bash
git clone https://github.com/Larsottojohnsen/ai-plattform.git
cd ai-plattform
python -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

### 2. Kjoer lokal simulering

```bash
python scripts/run_simulations.py --difficulty nightmare --runs 1000
```

### 3. Koble til live competition server

```bash
python -m scripts.cli run-live --server wss://competition.nmai.no
```

### 4. Docker (full stack)

```bash
docker-compose up -d
```

## Prosjektstruktur

```
ai-plattform/
|-- core/                    # Sentral kjerne
|   |-- config/              # Konfigurasjon (pydantic)
|   |-- logging/             # Strukturert logging
|   |-- telemetry/           # Kjoretidsmetrikker
|   |-- replay/              # Replay-system (JSONL)
|   |-- evaluation/          # Ytelsesanalyse
|   |-- experiments/         # Policy-administrasjon
|
|-- adapters/                # Environment Adapters
|   |-- grocery_bot/         # Grocery Bot adapter
|   |-- cv_task/             # Computer Vision (stub)
|   |-- ml_task/             # Machine Learning (stub)
|   |-- llm_task/            # Language Model (stub)
|
|-- solvers/                 # Solver Engine
|   |-- grocery_solver/      # Komplett Grocery Bot solver
|   |   |-- planner.py       # Item-prioritering
|   |   |-- assignment.py    # Hungarian Algorithm
|   |   |-- pathfinding.py   # A* med caching
|   |   |-- collision.py     # Cooperative A*
|   |   |-- action_generator.py
|   |-- cv_solver/           # CV solver (stub)
|   |-- ml_solver/           # ML solver (stub)
|   |-- llm_solver/          # LLM solver (stub)
|
|-- simulator/               # Lokal simulator
|   |-- engine/              # Spillmotor
|   |-- generators/          # Map/ordre-generatorer
|   |-- scoring/             # Poengberegning
|   |-- renderer/            # Visualisering
|
|-- training/                # Auto-training system
|   |-- tuner/               # Optuna-optimalisering
|   |-- evaluator/           # Policy-evaluering
|   |-- promotion/           # Policy-promotering
|   |-- replay_analysis/     # Replay-analyse
|
|-- api/                     # Backend API
|   |-- server/              # FastAPI endpoints
|   |-- websocket_client/    # Live competition client
|
|-- dashboard/               # Web Interface
|-- scripts/                 # CLI og verktoy
|-- tests/                   # Test suite
|-- artifacts/               # Replays, modeller, metrikker
|-- docs/                    # Dokumentasjon og GitHub Pages
```

## Solver Pipeline (Grocery Bot)

```
Game State -> Planner -> Task Assignment -> Pathfinding -> Action Generator
```

| Steg | Algoritme | Beskrivelse |
|------|-----------|-------------|
| **Planner** | Priority scoring | `score = priority_weight / distance` |
| **Assignment** | Hungarian Algorithm | Optimal bot-til-item matching |
| **Pathfinding** | A* | Manhattan distance heuristikk med caching |
| **Collision** | Cooperative A* | Reservation table `grid[x, y, time]` |

### Solver-parametere

| Parameter | Default | Range |
|-----------|---------|-------|
| `active_order_weight` | 10.0 | [1.0, 20.0] |
| `preview_order_weight` | 4.0 | [0.5, 10.0] |
| `inventory_fill_target` | 3.0 | [1.0, 3.0] |
| `congestion_penalty` | 0.5 | [0.0, 2.0] |
| `zone_split` | 1.0 | [0.5, 3.0] |

## Lokal Simulator

Simulatoren emulerer hele spillmotoren lokalt, slik at du kan trene ubegrenset uten aa bruke server-tokens.

```bash
# Kjoer 5000 simuleringer paa nightmare-vanskelighetsgrad
python scripts/run_simulations.py --difficulty nightmare --runs 5000

# Resultat:
#   Mean score:      847.32
#   Variance:        124.56
#   Completion rate: 94.2%
#   Avg time/run:    8.5ms
```

## Auto-Training

Kontinuerlig self-training pipeline med Optuna:

```
Replay -> Analysis -> Parameter Search -> Candidate Solver -> Evaluation -> Promotion
```

**Promotion rules:**
- score > baseline_mean
- variance < baseline_variance
- no timeout
- no invalid actions

## API Endpoints

| Metode | Endpoint | Beskrivelse |
|--------|----------|-------------|
| POST | `/simulate` | Kjoer simulering |
| POST | `/train` | Start auto-training |
| GET | `/replays` | Hent replays |
| GET | `/policies` | Hent policies |
| GET | `/metrics` | Hent metrikker |
| WS | `/live_simulation` | Live simulering via WebSocket |

## CLI

```bash
nm-ai simulate --runs 100 --difficulty nightmare
nm-ai train --trials 200
nm-ai replay --file replay_001
nm-ai evaluate
nm-ai run-live --server wss://competition.nmai.no
```

## Milestones

- [x] **Milestone 1:** Grunnleggende plattform (repo, simulator, baseline solver, API, dashboard)
- [ ] **Milestone 2:** Auto-training pipeline (Optuna, policy tuning, experiment manager)
- [ ] **Milestone 3:** Full optimalisering (swarm coordination, nightmare optimization)

## Teknologistack

| Kategori | Teknologier |
|----------|-------------|
| Runtime | Python 3.11, NumPy, SciPy, Numba, NetworkX |
| Web | FastAPI, WebSocket, Next.js, React, Tailwind |
| ML | PyTorch, Optuna, Matplotlib |
| Infra | Docker, GitHub Actions, PostgreSQL, Redis |

## Lisens

MIT License - Lars Otto Johnsen, 2026
