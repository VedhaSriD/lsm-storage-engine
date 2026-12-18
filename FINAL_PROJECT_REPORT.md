# Final Project Report — LSM Storage Engine

## A. Project Summary
An educational, production-inspired Log-Structured Merge Tree (LSM Tree) storage engine in Python with a FastAPI backend and React/TypeScript/Tailwind dashboard visualizing WAL, MemTable, SSTables, Bloom Filters, Sparse Indexing, Compaction, and Crash Recovery.

## B. What Was Already Built
- Core Python LSM engine (`storage/`): `wal.py`, `memtable.py`, `sstable.py`, `bloom_filter.py`, `sparse_index.py`, `compactor.py`, `recovery.py`, `engine.py`.
- 49 core engine unit/integration tests (`tests/`).
- FastAPI backend (`backend/main.py`, `backend/models.py`, `backend/config.py`, `backend/wsocket.py`).
- React + TypeScript + Vite + Tailwind dashboard (`frontend/`).

## C. What Was Completed
- Added `pytest.ini` so `pytest` runs directly without `python -m pytest`.
- Fixed `.env` `DATA_DIR` from `/data/storage_data` to `storage_data` for Windows/local compatibility.
- Replaced deprecated `.dict()` with `.model_dump()` in `backend/main.py` and `datetime.utcnow()` with `datetime.now(timezone.utc)` across `backend/` and `storage/`.
- Added `tests/test_api.py` (6 backend API tests).
- Reinstalled corrupted `frontend/node_modules`, installed `terser`, added `frontend/src/vite-env.d.ts`, and fixed TypeScript errors in `App.tsx`, `Metrics.tsx`, `OperationLog.tsx`, `Pipeline.tsx`, and `useEngine.ts`.
- Fixed a real LSM tombstone bug in `storage/memtable.py` (`has_entry`) and `storage/engine.py` (`get`) where deleting a key after flushing to an SSTable still returned the old SSTable value.

## D. Errors Encountered and Fixes
| Error | Root cause | Fix | Verification |
|---|---|---|---|
| `pytest` `ModuleNotFoundError: No module named 'storage'` | Root dir not in `sys.path` | Added `pytest.ini` with `pythonpath = .` | `pytest -v` collected 55 tests |
| `tsc` `Cannot find module './_tsc.js'` & missing `@types/*` | Corrupted `frontend/node_modules` | Clean `Remove-Item node_modules; npm install` | `tsc` passed |
| `vite build` `[vite:terser] terser not found` | `terser` missing from `devDependencies` | `npm install -D terser` | `npm run build` succeeded |
| `GET` after `FLUSH` + `DELETE` returned old SSTable value | `MemTable.contains()` returns `False` for tombstones | Added `MemTable.has_entry()` and used it in `LSMStorageEngine.get()` | `test_delete_after_flush_returns_none` PASSED |

## E. Testing Results
- **Automated (`pytest -v`)**: 55 passed, 0 failed.
- **Frontend Build (`npm run build`)**: Passed (`tsc && vite build`).
- **Browser E2E (`http://localhost:5173/`)**: Passed with 0 console/network errors.

## F. Remaining Tasks (Deployment & Git Push)
- **GitHub Sync**: Local `main` (`37b9ad5`) and `origin/main` (`80bdb2e`, `f6cee99`) have diverged; requires `git pull --rebase` (or merge) and `git push` with user's GitHub credentials.
- **Deployment**: Backend (e.g. Render with persistent disk) and Frontend (e.g. Vercel) deployment require user account authentication/credentials.
