# LSM Storage Engine

<p align="center">
<img width="1602" height="701" alt="Screenshot 2026-08-04 134055" src="https://github.com/user-attachments/assets/82a7df8b-3936-4ff5-b609-79dc5ad744d1" />
<img width="1693" height="867" alt="Screenshot 2026-08-04 134106" src="https://github.com/user-attachments/assets/1a8232a1-f79f-4440-a596-d19f5e7c10af" />
</p>

## Overview

LSM Storage Engine is an educational Python project that demonstrates how a modern **Log-Structured Merge Tree (LSM Tree)** storage engine works internally.

It is designed to show the core principles behind high-performance storage systems such as LevelDB, RocksDB, Cassandra, and HBase. The project focuses on understanding how data is written, stored, recovered, and compacted efficiently.

***

## What This Project Demonstrates

This project models the internal behavior of a storage engine with the following concepts:

- **Write-Ahead Logging** for durability and crash recovery.
- **MemTable** for fast in-memory buffering.
- **SSTables** for persistent sorted disk storage.
- **Bloom Filters** to reduce unnecessary disk reads.
- **Sparse Indexing** to locate records efficiently.
- **Compaction** to merge files and remove outdated data.
- **Recovery Management** to rebuild state after a crash.

***

## Why This Project Is Important

Modern applications such as logging systems, monitoring platforms, messaging apps, IoT systems, and databases generate massive write workloads.

Traditional storage engines that update data in place can become inefficient under heavy write pressure. LSM Trees solve this by buffering writes in memory first, writing sequentially to disk, and merging data later in the background.

This project helps explain that design in a simple and visual way.

***

## Key Features

- Durable write path using Write-Ahead Logging.
- Fast in-memory writes using MemTable.
- Sorted and immutable disk storage using SSTables.
- Fast negative lookups using Bloom Filters.
- Efficient key location using Sparse Indexing.
- Automatic compaction of SSTables.
- Crash recovery through WAL replay.
- Command-line interface for manual testing.
- Visual dashboard concept for future interaction.

***

## How It Works

### Write Flow
A write operation is first logged in the Write-Ahead Log, then inserted into the MemTable. Once memory reaches a threshold, the contents are flushed into an SSTable on disk.

### Read Flow
A read operation checks the MemTable first. If the key is not found, the engine checks SSTables from newest to oldest using Bloom Filters and Sparse Indexes to reduce unnecessary disk access.

### Delete Flow
A delete operation does not immediately remove data from disk. Instead, a tombstone marker is written so that the key can be safely removed later during compaction.

### Recovery Flow
If the system crashes, the Write-Ahead Log is replayed on startup to restore the MemTable and recover recent changes.

***

## Project Structure

The project is organized into a clean modular structure:

- **storage/** — Core engine components
- **tests/** — Automated test suite
- **benchmarks/** — Performance measurement scripts
- **main.py** — CLI entry point
- **requirements.txt** — Python dependencies

***

## Core Modules

### Write-Ahead Log
Stores every write before it is applied, ensuring durability and recovery.

### MemTable
Holds recent writes in memory for fast access.

### SSTable
Stores sorted, immutable records on disk.

### Bloom Filter
Helps quickly determine whether a key is definitely not present.

### Sparse Index
Stores sampled key positions for faster lookups.

### Compactor
Merges SSTables, removes duplicates, and clears tombstones.

### Recovery Manager
Replays log entries and restores engine state after a crash.

### Engine
Coordinates all storage components and exposes the main public operations.

***

## Testing

The project includes a full test suite covering:

- WAL behavior
- MemTable operations
- SSTable writing and reading
- Recovery behavior
- Compaction logic

This ensures the engine behaves consistently and demonstrates the intended LSM Tree workflow.

***

## Learning Outcomes

By studying this project, you can understand:

- How LSM Trees work internally
- Why write-heavy databases use sequential logging
- How durability is preserved after crashes
- How immutable storage improves consistency
- How compaction keeps storage efficient
- How modern storage engines reduce disk reads

***

## Technologies Used

- Python
- Pytest
- File-based storage
- Write-Ahead Logging
- LSM Tree architecture

***

## Future Improvements

Possible next steps for the project include:

- A full visual dashboard
- Animated data flow visualization
- REST API support
- Range query support
- Compression and checksum features
- More advanced compaction strategies

***

## Notes

This project is intentionally educational and simplified. It is not meant to be a production database, but rather a practical way to understand how storage engines work at a deeper level.

***

## Author

Built as a learning project for storage systems, data structures, and backend engineering.
