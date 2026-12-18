# storage/memtable.py
from typing import Dict, List, Optional, Tuple
from bisect import bisect_left, insort


class MemTableEntry:
    def __init__(self, key: str, value: Optional[str] = None, is_tombstone: bool = False):
        self.key = key
        self.value = value
        self.is_tombstone = is_tombstone
    
    def __lt__(self, other):
        return self.key < other.key
    
    def __eq__(self, other):
        return self.key == other.key
    
    def __repr__(self):
        marker = "[TOMBSTONE]" if self.is_tombstone else ""
        return f"MemEntry({self.key}={self.value}{marker})"


class MemTable:
    def __init__(self, max_size_bytes: int = 1024 * 1024):
        self.entries: List[MemTableEntry] = []
        self.max_size_bytes = max_size_bytes
        self._estimated_size = 0
    
    def put(self, key: str, value: str) -> None:
        idx = self._find_key_index(key)
        
        if idx >= 0:
            self.entries[idx].value = value
            self.entries[idx].is_tombstone = False
        else:
            entry = MemTableEntry(key, value, is_tombstone=False)
            insort(self.entries, entry)
        
        self._update_size()
    
    def get(self, key: str) -> Optional[str]:
        idx = self._find_key_index(key)
        
        if idx < 0:
            return None
        
        entry = self.entries[idx]
        
        if entry.is_tombstone:
            return None
        
        return entry.value
    
    def delete(self, key: str) -> bool:
        idx = self._find_key_index(key)
        
        if idx < 0:
            entry = MemTableEntry(key, None, is_tombstone=True)
            insort(self.entries, entry)
            self._update_size()
            return False
        
        entry = self.entries[idx]
        entry.value = None
        entry.is_tombstone = True
        self._update_size()
        return True
    
    def contains(self, key: str) -> bool:
        idx = self._find_key_index(key)
        return idx >= 0 and not self.entries[idx].is_tombstone

    def has_entry(self, key: str) -> bool:
        """Return True if key exists in MemTable, including tombstones."""
        return self._find_key_index(key) >= 0
    
    def _find_key_index(self, key: str) -> int:
        dummy = MemTableEntry(key, None)
        idx = bisect_left(self.entries, dummy)
        
        if idx < len(self.entries) and self.entries[idx].key == key:
            return idx
        return -1
    
    def _update_size(self) -> None:
        self._estimated_size = 0
        for entry in self.entries:
            size = len(entry.key) + (len(entry.value) if entry.value else 0) + 50
            self._estimated_size += size
    
    def is_full(self) -> bool:
        return self._estimated_size >= self.max_size_bytes
    
    def get_all_sorted(self) -> List[Tuple[str, Optional[str], bool]]:
        return [(e.key, e.value, e.is_tombstone) for e in self.entries]
    
    def is_empty(self) -> bool:
        return len(self.entries) == 0
    
    def size(self) -> int:
        return self._estimated_size
    
    def clear(self) -> None:
        self.entries.clear()
        self._estimated_size = 0
    
    def stats(self) -> dict:
        tombstones = sum(1 for e in self.entries if e.is_tombstone)
        active = len(self.entries) - tombstones
        
        return {
            'num_entries': len(self.entries),
            'active_entries': active,
            'tombstones': tombstones,
            'estimated_size_bytes': self._estimated_size,
            'max_size_bytes': self.max_size_bytes,
            'is_full': self.is_full(),
        }