LSM Storage Engine
<p align="center">
<img src="https://img.shields.io/badge/Python-3.11%2B-blue?style=for-the-badge" />
<img src="https://img.shields.io/badge/Status-Educational%20Project-green?style=for-the-badge" />
<img src="https://img.shields.io/badge/Architecture-LSM%20Tree-orange?style=for-the-badge" />
<img src="https://img.shields.io/badge/Tests-Pytest-purple?style=for-the-badge" />
</p>

A lightweight LSM Tree (Log-Structured Merge Tree) key-value storage engine built in Python to demonstrate how modern write-optimized databases work internally.

This project is designed as a learning and portfolio project, not as a production database. It demonstrates the core ideas behind systems like LevelDB, RocksDB, Cassandra, and HBase.

Overview
This storage engine supports:

PUT(key, value)

GET(key)

DELETE(key)

Write-Ahead Logging

MemTable buffering

SSTable persistence

Bloom filter lookup

Sparse index search

Crash recovery

Compaction

CLI interaction

The main goal is to understand how data moves through a storage engine and how durability, performance, and recovery are handled.

Why This Project
Modern applications generate a huge number of writes every second. Traditional in-place update systems can become inefficient under heavy write loads.

An LSM-based design solves this by:

buffering writes in memory,

writing sequentially to disk,

keeping SSTables immutable,

and compacting files in the background.

This project shows that process in a clean, educational, and modular way.

Architecture
text
User
  |
  v
PUT / GET / DELETE
  |
  v
LSM Storage Engine
  |
  +-- Write-Ahead Log (WAL)
  +-- MemTable
  +-- SSTable Manager
  +-- Bloom Filter
  +-- Sparse Index
  +-- Compaction Engine
  +-- Recovery Manager
  |
  v
Disk Storage
Write Flow
User sends a PUT or DELETE.

The operation is first written to the WAL.

The record is inserted into the MemTable.

When MemTable reaches capacity, it is flushed to an SSTable.

Background compaction merges SSTables later.

Read Flow
Check MemTable first.

If not found, check SSTables from newest to oldest.

Use Bloom filter to skip files that definitely do not contain the key.

Use Sparse index to narrow search location.

Read the record from disk if present.

Recovery Flow
On startup, read the WAL.

Replay unfinished operations.

Restore MemTable state.

Continue normal operation.

Core Modules
storage/wal.py
Handles append-only logging for durability and recovery.

storage/memtable.py
Stores recent writes in memory using a sorted structure.

storage/sstable.py
Writes immutable sorted data files to disk.

storage/bloom_filter.py
Speeds up negative lookups with probabilistic membership testing.

storage/sparse_index.py
Helps locate approximate positions in SSTables.

storage/compactor.py
Merges SSTables and removes duplicates or tombstones.

storage/recovery.py
Replays WAL records after a crash.

storage/engine.py
Main orchestrator for all storage components.

Folder Structure
text
lsm-storage-engine/
├── storage/
│   ├── __init__.py
│   ├── engine.py
│   ├── wal.py
│   ├── memtable.py
│   ├── sstable.py
│   ├── bloom_filter.py
│   ├── sparse_index.py
│   ├── compactor.py
│   └── recovery.py
├── tests/
│   ├── test_wal.py
│   ├── test_memtable.py
│   ├── test_sstable.py
│   ├── test_recovery.py
│   └── test_compaction.py
├── benchmarks/
│   └── benchmark_engine.py
├── main.py
├── requirements.txt
└── README.md
Features
Durable writes with Write-Ahead Logging.

Fast in-memory inserts and lookups using MemTable.

Persistent sorted storage using SSTables.

Reduced disk reads using Bloom filters.

Faster file search using sparse indexes.

Recovery after crashes by replaying WAL.

Background compaction for cleaning old versions and tombstones.

Simple CLI for interactive use.

Benchmark script for measuring performance.

Getting Started
Install dependencies
bash
pip install -r requirements.txt
Run the engine
bash
python main.py
Run tests
bash
pytest -v
Run benchmarks
bash
python benchmarks/benchmark_engine.py
Example Usage
python
from storage.engine import LSMStorageEngine

engine = LSMStorageEngine(data_dir="storage_data")

engine.put("student001", "Vedha")
print(engine.get("student001"))

engine.delete("student001")
print(engine.get("student001"))
Learning Outcomes
This project demonstrates understanding of:

LSM Tree architecture

Write-Ahead Logging

crash recovery

in-memory buffering

SSTable file organization

Bloom filters

sparse indexing

compaction

modular system design

Python file I/O

Future Improvements
Add a visual dashboard

Add a REST API

Add better benchmark reporting

Add range queries

Add compression and checksum support

Add advanced compaction strategies

Tech Stack
Python

pytest

binary file storage

LSM Tree design

write-ahead logging

Note
This is an educational project built to explain how modern storage engines work internally. It is intentionally simple, modular, and easy to study.

Author
Built as a learning project in storage-engine design and backend systems.
