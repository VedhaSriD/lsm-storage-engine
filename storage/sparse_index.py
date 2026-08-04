# storage/sparse_index.py
from typing import List, Tuple
import bisect


class SparseIndexEntry:
    def __init__(self, key: str, byte_offset: int):
        self.key = key
        self.byte_offset = byte_offset
    
    def __lt__(self, other):
        return self.key < other.key
    
    def __eq__(self, other):
        return self.key == other.key
    
    def __repr__(self):
        return f"IndexEntry({self.key}@{self.byte_offset})"


class SparseIndex:
    def __init__(self, index_interval: int = 16):
        self.index_interval = index_interval
        self.entries: List[SparseIndexEntry] = []
    
    def add_entry(self, key: str, byte_offset: int) -> None:
        entry = SparseIndexEntry(key, byte_offset)
        self.entries.append(entry)
    
    def finalize(self) -> None:
        self.entries.sort(key=lambda e: e.key)
    
    def search(self, key: str) -> Tuple[int, int]:
        if not self.entries:
            return (0, -1)
        
        idx = bisect.bisect_right(self.entries, SparseIndexEntry(key, 0)) - 1
        
        if idx < 0:
            start_offset = 0
            end_offset = self.entries[0].byte_offset if self.entries else -1
        elif idx < len(self.entries) - 1:
            start_offset = self.entries[idx].byte_offset
            end_offset = self.entries[idx + 1].byte_offset
        else:
            start_offset = self.entries[idx].byte_offset
            end_offset = -1
        
        return (start_offset, end_offset)
    
    def get_all_keys(self) -> List[str]:
        return [e.key for e in self.entries]
    
    def serialize(self) -> List[Tuple[str, int]]:
        return [(e.key, e.byte_offset) for e in self.entries]
    
    @staticmethod
    def deserialize(data: List[Tuple[str, int]], index_interval: int) -> 'SparseIndex':
        idx = SparseIndex(index_interval)
        for key, offset in data:
            idx.add_entry(key, offset)
        idx.finalize()
        return idx
    
    def stats(self) -> dict:
        return {
            'num_entries': len(self.entries),
            'index_interval': self.index_interval,
            'keys': self.get_all_keys(),
        }