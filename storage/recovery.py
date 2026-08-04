# storage/recovery.py
from typing import Tuple, Optional
from .wal import WriteAheadLog, OperationType
from .memtable import MemTable


class RecoveryManager:
    def __init__(self, wal: WriteAheadLog):
        self.wal = wal
        self.recovery_stats = {
            'entries_read': 0,
            'puts_replayed': 0,
            'deletes_replayed': 0,
            'flushes_found': 0,
        }
    
    def recover(self) -> MemTable:
        memtable = MemTable()
        
        entries = self.wal.read_all()
        self.recovery_stats['entries_read'] = len(entries)
        
        if not entries:
            return memtable
        
        last_flush_idx = -1
        for idx, entry in enumerate(entries):
            if entry.op_type == OperationType.FLUSH:
                last_flush_idx = idx
                self.recovery_stats['flushes_found'] += 1
        
        start_idx = last_flush_idx + 1
        
        for idx in range(start_idx, len(entries)):
            entry = entries[idx]
            
            if entry.op_type == OperationType.PUT:
                memtable.put(entry.key, entry.value)
                self.recovery_stats['puts_replayed'] += 1
            
            elif entry.op_type == OperationType.DELETE:
                memtable.delete(entry.key)
                self.recovery_stats['deletes_replayed'] += 1
        
        return memtable
    
    def get_stats(self) -> dict:
        return self.recovery_stats.copy()
    
    @staticmethod
    def log_recovery_info(stats: dict) -> None:
        print("\n=== Recovery Manager ===")
        print(f"Total WAL entries read: {stats['entries_read']}")
        print(f"FLUSH markers found: {stats['flushes_found']}")
        print(f"PUTs replayed: {stats['puts_replayed']}")
        print(f"DELETEs replayed: {stats['deletes_replayed']}")
        print("========================\n")