# storage/compactor.py
import heapq
from typing import List, Tuple, Optional
from .sstable import SSTable


class CompactionEntry:
    def __init__(self, key: str, value: Optional[str], is_tombstone: bool, 
                 sstable_id: int, sequence: int):
        self.key = key
        self.value = value
        self.is_tombstone = is_tombstone
        self.sstable_id = sstable_id
        self.sequence = sequence
    
    def __lt__(self, other):
        if self.key != other.key:
            return self.key < other.key
        return self.sequence > other.sequence
    
    def __repr__(self):
        return f"Entry({self.key}@{self.sstable_id}#{self.sequence})"


class Compactor:
    def __init__(self, data_dir: str = "storage_data"):
        self.data_dir = data_dir
        self.compaction_stats = {
            'sstables_merged': 0,
            'records_processed': 0,
            'records_output': 0,
            'tombstones_removed': 0,
            'duplicates_removed': 0,
        }
    
    def compact(self, sstables: List[SSTable], new_table_id: int) -> SSTable:
        if not sstables:
            raise ValueError("Must provide at least one SSTable to compact")
        
        self.compaction_stats = {
            'sstables_merged': len(sstables),
            'records_processed': 0,
            'records_output': 0,
            'tombstones_removed': 0,
            'duplicates_removed': 0,
        }
        
        merged_records = self._merge_sstables(sstables)
        
        new_sstable = SSTable(new_table_id, self.data_dir)
        new_sstable.write(merged_records)
        
        return new_sstable
    
    def _merge_sstables(self, sstables: List[SSTable]) -> List[Tuple[str, Optional[str], bool]]:
        heap = []
        iterators = []
        
        for sstable_idx, sstable in enumerate(sstables):
            records = sstable.read_all()
            
            if records:
                record_iter = iter(records)
                try:
                    key, value, is_tombstone = next(record_iter)
                    entry = CompactionEntry(key, value, is_tombstone, sstable_idx, sstable_idx)
                    heapq.heappush(heap, entry)
                    iterators.append(record_iter)
                except StopIteration:
                    pass
        
        merged = []
        last_key = None
        
        while heap:
            entry = heapq.heappop(heap)
            self.compaction_stats['records_processed'] += 1
            
            if entry.key == last_key:
                self.compaction_stats['duplicates_removed'] += 1
            else:
                if not entry.is_tombstone:
                    merged.append((entry.key, entry.value, entry.is_tombstone))
                    self.compaction_stats['records_output'] += 1
                else:
                    self.compaction_stats['tombstones_removed'] += 1
                
                last_key = entry.key
            
            sstable_id = entry.sstable_id
            if sstable_id < len(iterators):
                try:
                    key, value, is_tombstone = next(iterators[sstable_id])
                    new_entry = CompactionEntry(key, value, is_tombstone, sstable_id, sstable_id)
                    heapq.heappush(heap, new_entry)
                except StopIteration:
                    pass
        
        return merged
    
    def cleanup_old_sstables(self, sstables: List[SSTable]) -> None:
        for sstable in sstables:
            try:
                sstable.delete_files()
            except Exception as e:
                print(f"Warning: Failed to delete SSTable {sstable.table_id}: {e}")
    
    def get_stats(self) -> dict:
        return self.compaction_stats.copy()
    
    @staticmethod
    def log_compaction_info(stats: dict) -> None:
        print("\n=== Compaction Stats ===")
        print(f"SSTables merged: {stats['sstables_merged']}")
        print(f"Records processed: {stats['records_processed']}")
        print(f"Records output: {stats['records_output']}")
        print(f"Tombstones removed: {stats['tombstones_removed']}")
        print(f"Duplicates removed: {stats['duplicates_removed']}")
        print("========================\n")