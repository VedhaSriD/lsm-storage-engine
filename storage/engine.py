# storage/engine.py
import os
import json
from typing import Optional, List
from datetime import datetime

from .wal import WriteAheadLog, OperationType
from .memtable import MemTable
from .sstable import SSTable
from .recovery import RecoveryManager
from .compactor import Compactor


class LSMStorageEngine:
    def __init__(self, data_dir: str = "storage_data", 
                 memtable_max_size: int = 1024 * 1024,
                 compaction_trigger: int = 4):
        self.data_dir = data_dir
        self.memtable_max_size = memtable_max_size
        self.compaction_trigger = compaction_trigger
        
        self.wal_path = os.path.join(data_dir, "wal.log")
        self.manifest_path = os.path.join(data_dir, "manifest.json")
        
        self.wal = WriteAheadLog(self.wal_path)
        self.memtable = MemTable(max_size_bytes=memtable_max_size)
        self.sstables: List[SSTable] = []
        self.next_table_id = 1
        self.compactor = Compactor(data_dir)
        
        self.stats_data = {
            'puts': 0,
            'gets': 0,
            'deletes': 0,
            'flushes': 0,
            'compactions': 0,
            'created_at': datetime.utcnow().isoformat(),
            'last_compaction': None,
        }
        
        if not os.path.exists(data_dir):
            os.makedirs(data_dir, exist_ok=True)
        
        self._recover()
    
    def put(self, key: str, value: str) -> None:
        try:
            self.wal.append(OperationType.PUT, key, value)
            
            self.memtable.put(key, value)
            self.stats_data['puts'] += 1
            
            if self.memtable.is_full():
                self.flush()
        
        except Exception as e:
            raise Exception(f"PUT failed for key '{key}': {e}")
    
    def get(self, key: str) -> Optional[str]:
        try:
            self.stats_data['gets'] += 1
            
            value = self.memtable.get(key)
            if value is not None or self.memtable.contains(key):
                return value
            
            for sstable in reversed(self.sstables):
                if sstable.contains(key):
                    value = sstable.read(key)
                    if value is not None:
                        return value
                    return None
            
            return None
        
        except Exception as e:
            raise Exception(f"GET failed for key '{key}': {e}")
    
    def delete(self, key: str) -> None:
        try:
            self.wal.append(OperationType.DELETE, key, None)
            
            self.memtable.delete(key)
            self.stats_data['deletes'] += 1
            
            if self.memtable.is_full():
                self.flush()
        
        except Exception as e:
            raise Exception(f"DELETE failed for key '{key}': {e}")
    
    def flush(self) -> None:
        if self.memtable.is_empty():
            return
        
        try:
            records = self.memtable.get_all_sorted()
            
            sstable = SSTable(self.next_table_id, self.data_dir)
            sstable.write(records)
            self.sstables.append(sstable)
            self.next_table_id += 1
            
            self.memtable.clear()
            
            self.wal.append(OperationType.FLUSH, "MARKER", None)
            self.wal.truncate()
            
            self.stats_data['flushes'] += 1
            
            self._save_manifest()
            
            if len(self.sstables) >= self.compaction_trigger:
                self.compact()
        
        except Exception as e:
            raise Exception(f"FLUSH failed: {e}")
    
    def compact(self) -> None:
        if len(self.sstables) < 2:
            return
        
        try:
            old_sstables = self.sstables.copy()
            
            merged_sstable = self.compactor.compact(old_sstables, self.next_table_id)
            
            self.sstables = [merged_sstable]
            self.next_table_id += 1
            
            self.compactor.cleanup_old_sstables(old_sstables)
            
            self.stats_data['compactions'] += 1
            self.stats_data['last_compaction'] = datetime.utcnow().isoformat()
            
            self._save_manifest()
        
        except Exception as e:
            raise Exception(f"COMPACT failed: {e}")
    
    def status(self) -> None:
        print("\n" + "="*60)
        print("LSM STORAGE ENGINE - STATUS")
        print("="*60)
        
        print("\n--- Engine Stats ---")
        print(f"PUTs: {self.stats_data['puts']}")
        print(f"GETs: {self.stats_data['gets']}")
        print(f"DELETEs: {self.stats_data['deletes']}")
        print(f"Flushes: {self.stats_data['flushes']}")
        print(f"Compactions: {self.stats_data['compactions']}")
        print(f"Created at: {self.stats_data['created_at']}")
        if self.stats_data['last_compaction']:
            print(f"Last compaction: {self.stats_data['last_compaction']}")
        
        print("\n--- MemTable ---")
        mt_stats = self.memtable.stats()
        print(f"Entries: {mt_stats['num_entries']} (active: {mt_stats['active_entries']}, tombstones: {mt_stats['tombstones']})")
        print(f"Size: {mt_stats['estimated_size_bytes']:,} / {mt_stats['max_size_bytes']:,} bytes")
        print(f"Is full: {mt_stats['is_full']}")
        
        print("\n--- SSTables ---")
        print(f"Count: {len(self.sstables)}")
        total_size = 0
        for sstable in self.sstables:
            stats = sstable.stats()
            total_size += stats['file_size_bytes']
            print(f"  Table {stats['table_id']:03d}: {stats['key_count']} keys, {stats['file_size_bytes']:,} bytes")
        print(f"Total SSTable size: {total_size:,} bytes")
        
        print("\n--- WAL ---")
        wal_stats = self.wal.stats()
        print(f"Size: {wal_stats['file_size_bytes']:,} bytes")
        print(f"Entries: {wal_stats['total_entries']} (PUTs: {wal_stats['puts']}, DELETEs: {wal_stats['deletes']})")
        
        print("\n" + "="*60 + "\n")
    
    def _recover(self) -> None:
        recovery_manager = RecoveryManager(self.wal)
        self.memtable = recovery_manager.recover()
        
        self._load_manifest()
        
        recovery_manager.log_recovery_info(recovery_manager.get_stats())
    
    def _save_manifest(self) -> None:
        manifest = {
            'next_table_id': self.next_table_id,
            'sstable_ids': [t.table_id for t in self.sstables],
            'last_updated': datetime.utcnow().isoformat(),
        }
        
        with open(self.manifest_path, 'w') as f:
            json.dump(manifest, f, indent=2)
    
    def _load_manifest(self) -> None:
        if not os.path.exists(self.manifest_path):
            return
        
        try:
            with open(self.manifest_path, 'r') as f:
                manifest = json.load(f)
                self.next_table_id = manifest.get('next_table_id', 1)
                sstable_ids = manifest.get('sstable_ids', [])
                
                for table_id in sorted(sstable_ids):
                    sstable = SSTable(table_id, self.data_dir)
                    if sstable.exists():
                        self.sstables.append(sstable)
        
        except Exception as e:
            print(f"Warning: Failed to load manifest: {e}")
    
    def close(self) -> None:
        try:
            if not self.memtable.is_empty():
                self.flush()
            self.wal.close()
        except Exception as e:
            print(f"Error during close: {e}")
    
    def __del__(self):
        try:
            self.close()
        except:
            pass