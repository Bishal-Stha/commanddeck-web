# CommandDeck Web

Lightweight full-stack personal Mission Control web app uniting EC2 Loki telemetry, Muse content channels, BSc. CSIT 5th-sem study, and MLOps learning into a single dark-mode editorial interface.

## Tech Stack
- **Backend:** Python FastAPI + SQLite (`PRAGMA journal_mode=WAL;`) + `psutil`
- **Frontend:** Single-page dark-mode editorial UI (`static/index.html` using Tailwind CDN + modular Vanilla JS)
- **Testing:** `pytest` integration test suite

## Core Features
1. **Live Loki & EC2 Telemetry (`GET /api/ops/telemetry`):** Real-time RAM, disk, OmniRoute (port 20128) status, active project repository count, and subagent event log tail.
2. **Muse 3-Channel Content Kanban (`GET/POST/PATCH/DELETE /api/content`):** Manages items across *Aftermath Docs*, *Observer Central*, and *@the12thrhino* across stages (idea, scripting, production, scheduled, published).
3. **Study & MLOps Tracker (`GET/POST/PATCH/DELETE /api/study`):** Tracks Cryptography 5th-sem coursework and MLOps engineering milestones with progress bars.
4. **Adaptive Daily Time-Blocker (`GET/POST/PATCH/DELETE /api/schedule` + `/api/schedule/repack`):** Locks fixed anchors (04:30 AM Morning Run, College Classes) and dynamically repacks unlocked focus blocks.

## Local Development & Testing

1. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt pytest httpx
   ```

2. Run the test suite:
   ```bash
   PYTHONPATH=. pytest -v
   ```

3. Start the FastAPI server:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
   ```
   Open `http://3.107.102.28:8080` (or `http://localhost:8080`) in your browser.
