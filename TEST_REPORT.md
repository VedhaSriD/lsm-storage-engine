# Test Report — LSM Storage Engine

## Automated Tests (`pytest -v`)
- **Command**: `pytest -v`
- **Result**: **55 passed, 0 failed** (2.87s)
  - `tests/test_api.py`: 6 passed (`/health`, `/status`, PUT/GET/UPDATE/DELETE flow, PUT without value validation, `/flush` + `/compact`, `test_delete_after_flush_returns_none` regression test)
  - `tests/test_compaction.py`: 8 passed
  - `tests/test_memtable.py`: 14 passed
  - `tests/test_recovery.py`: 7 passed
  - `tests/test_sstable.py`: 11 passed
  - `tests/test_wal.py`: 9 passed

## Frontend Build (`npm run build`)
- **Command**: `cd frontend; npm run build` (`tsc && vite build`)
- **Result**: **PASS** (0 TypeScript errors, Vite production bundle built in `frontend/dist/`)

## Browser End-to-End Tests (`http://localhost:5173/`)
| Test | Expected result | Actual result | Status | Fix applied |
|---|---|---|---|---|
| Page load | Dashboard loads with 0 console/network errors | 0 console errors, all requests 200/304 | PASS | None |
| PUT `e2e_key1` = `e2e_val1` | Logged in OperationLog, MemTable & WAL updated | Logged, MemTable 1 entry, WAL 109 B | PASS | None |
| GET `e2e_key1` | Returns `e2e_val1`, status Found | Logged Found (`0.06 ms`) | PASS | None |
| Update `e2e_key1` = `e2e_val2` | Updates value in MemTable & WAL | Logged, GET returned Found (`0.03 ms`) | PASS | None |
| FLUSH MemTable | Creates new SSTable on disk, resets MemTable/WAL | SSTables 2 -> 3 (`SSTable_005`), MemTable/WAL reset | PASS | None |
| DELETE `e2e_key1` + GET | Tombstone hides SSTable value | Initially returned Found from SSTable | PASS (after fix) | Added `MemTable.has_entry()` and updated `LSMStorageEngine.get()` + added `test_delete_after_flush_returns_none` |
| COMPACT SSTables | Merges SSTables into 1 | Merged 3 SSTables into `SSTable_006` | PASS | None |
