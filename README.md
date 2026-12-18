# LSM Storage Engine

<p align="center">
<img width="1602" height="701" alt="LSM Storage Engine Dashboard" src="https://github.com/user-attachments/assets/82a7df8b-3936-4ff5-b609-79dc5ad744d1" />
<img width="1693" height="867" alt="LSM Storage Engine Architecture" src="https://github.com/user-attachments/assets/1a8232a1-f79f-4440-a596-d19f5e7c10af" />
</p>

## Live Demo

- **Frontend (Vercel):** https://lsm-storage-engine-one.vercel.app/
- **Backend (Render):** https://lsm-storage-engine-api.onrender.com/
- **Swagger API Docs:** https://lsm-storage-engine-api.onrender.com/docs
- **Health Check:** https://lsm-storage-engine-api.onrender.com/health

> **Note on Persistence:** The live backend is deployed on Render's **Free** tier, which uses an ephemeral filesystem. Data does not persist across Render instance restarts or spin-downs. For durable cloud persistence, deploy with a persistent disk (see `render.yaml`).

---

## Overview

**LSM Storage Engine** is an educational, production-inspired **Log-Structured Merge Tree (LSM Tree)** storage engine built with Python, exposed via a **FastAPI** backend, and visualized through an interactive **React + TypeScript + Vite** dashboard.

It demonstrates how modern write-heavy storage systems (such as LevelDB, RocksDB, Cassandra, and HBase) buffer writes in memory, persist them sequentially, and merge them on disk.

---

## Architecture

```text
React + TypeScript Dashboard (Vercel)
        │  REST (HTTPS) + WebSocket
        ▼
FastAPI Backend (Render, single-worker Uvicorn)
        │
        ▼
LSMStorageEngine (storage/engine.py)
  ├── Write-Ahead Log (storage/wal.py)
  ├── MemTable (storage/memtable.py)
  ├── SSTables + Bloom Filters + Sparse Index (storage/sstable.py, bloom_filter.py, sparse_index.py)
  ├── Compactor (storage/compactor.py)
  └── Recovery Manager (storage/recovery.py)
```

---

## Key Features

- **Write-Ahead Logging (WAL):** Every `PUT` and `DELETE` is logged before updating memory for crash durability.
- **MemTable:** In-memory sorted buffer with size-threshold flushing and tombstone tracking.
- **SSTables:** Immutable, sorted disk files with **Bloom Filters** (fast negative lookups) and **Sparse Indexes** (efficient key-offset lookups).
- **Compaction:** Merges multiple SSTables, resolves duplicate keys, and purges tombstones.
- **Crash Recovery:** Replays the WAL on startup to restore uncommitted in-memory state.
- **Interactive Dashboard:** Real-time visualization of the data-flow pipeline, MemTable/SSTable/WAL storage map, latency/throughput metrics, and operation history.

---

## Technology Stack

- **Core Engine:** Python 3.13, `pytest`
- **Backend:** FastAPI, Uvicorn, Pydantic v2, WebSockets, `psutil`
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, Lucide React, Axios

---

## Project Structure

- `storage/` — Core LSM Tree engine (`wal.py`, `memtable.py`, `sstable.py`, `bloom_filter.py`, `sparse_index.py`, `compactor.py`, `recovery.py`, `engine.py`)
- `backend/` — FastAPI server (`main.py`, `models.py`, `config.py`, `wsocket.py`, `requirements.txt`)
- `frontend/` — React + TypeScript + Vite dashboard (`src/`, `package.json`)
- `tests/` — Automated unit, integration, and API tests (`test_wal.py`, `test_memtable.py`, `test_sstable.py`, `test_compaction.py`, `test_recovery.py`, `test_api.py`)
- `benchmarks/` — Performance measurement scripts
- `render.yaml` — Render deployment configuration
- `pytest.ini` — Pytest configuration

---

## Local Setup & Running

### 1. Backend
```powershell
pip install -r requirements.txt
pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
API docs will be available at `http://127.0.0.1:8000/docs`.

### 2. Frontend
```powershell
cd frontend
npm install
npm run dev -- --port 5173
```
Dashboard will be available at `http://localhost:5173/`.

---

## Testing

### Core Engine & Backend API Tests
```powershell
pytest -v
```
Current suite: **55 passed** (49 core engine tests + 6 FastAPI integration tests).

### Frontend Type-Check & Production Build
```powershell
cd frontend
npm run build
```

---

## Deployment Details

- **Frontend (Vercel):** Deployed from `frontend/` using Vite (`npm run build`, output `dist/`), connected to the Render backend via `VITE_API_URL` and `VITE_WS_URL`.
- **Backend (Render):** Deployed as a single-worker Uvicorn service (`uvicorn backend.main:app --host 0.0.0.0 --port $PORT --workers 1`) with `CORS_ORIGINS` configured for the Vercel production domain.
