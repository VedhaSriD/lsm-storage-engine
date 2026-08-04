# tests/test_memtable.py
import pytest
from storage.memtable import MemTable, MemTableEntry


class TestMemTableEntry:
    def test_entry_creation(self):
        entry = MemTableEntry("key1", "value1", is_tombstone=False)
        assert entry.key == "key1"
        assert entry.value == "value1"
        assert not entry.is_tombstone
    
    def test_tombstone_entry(self):
        entry = MemTableEntry("key1", None, is_tombstone=True)
        assert entry.key == "key1"
        assert entry.value is None
        assert entry.is_tombstone


class TestMemTable:
    @pytest.fixture
    def memtable(self):
        return MemTable(max_size_bytes=10 * 1024 * 1024)
    
    def test_put_and_get(self, memtable):
        memtable.put("key1", "value1")
        result = memtable.get("key1")
        assert result == "value1"
    
    def test_get_nonexistent(self, memtable):
        result = memtable.get("nonexistent")
        assert result is None
    
    def test_multiple_puts(self, memtable):
        memtable.put("alice", "30")
        memtable.put("bob", "25")
        memtable.put("charlie", "35")
        
        assert memtable.get("alice") == "30"
        assert memtable.get("bob") == "25"
        assert memtable.get("charlie") == "35"
    
    def test_update_existing(self, memtable):
        memtable.put("key1", "original")
        assert memtable.get("key1") == "original"
        
        memtable.put("key1", "updated")
        assert memtable.get("key1") == "updated"
    
    def test_delete(self, memtable):
        memtable.put("key1", "value1")
        assert memtable.get("key1") == "value1"
        
        memtable.delete("key1")
        assert memtable.get("key1") is None
    
    def test_delete_nonexistent(self, memtable):
        result = memtable.delete("nonexistent")
        assert result is False
    
    def test_contains(self, memtable):
        memtable.put("key1", "value1")
        
        assert memtable.contains("key1") is True
        assert memtable.contains("nonexistent") is False
    
    def test_sorted_order(self, memtable):
        keys = ["zebra", "apple", "monkey", "banana"]
        for key in keys:
            memtable.put(key, "value")
        
        sorted_records = memtable.get_all_sorted()
        sorted_keys = [key for key, _, _ in sorted_records]
        
        assert sorted_keys == sorted(keys)
    
    def test_empty_check(self, memtable):
        assert memtable.is_empty() is True
        
        memtable.put("key1", "value1")
        assert memtable.is_empty() is False
        
        memtable.clear()
        assert memtable.is_empty() is True
    
    def test_size_tracking(self, memtable):
        assert memtable.size() == 0
        
        memtable.put("key1", "value1")
        size_after = memtable.size()
        assert size_after > 0
    
    def test_flush_preparation(self, memtable):
        memtable.put("key1", "value1")
        memtable.put("key2", "value2")
        memtable.delete("key1")
        
        records = memtable.get_all_sorted()
        
        assert len(records) == 2
        
        assert records[0][0] == "key1"
        assert records[0][2] is True
        assert records[1][0] == "key2"
        assert records[1][2] is False
    
    def test_stats(self, memtable):
        memtable.put("key1", "value1")
        memtable.put("key2", "value2")
        memtable.delete("key1")
        
        stats = memtable.stats()
        assert stats['num_entries'] == 2
        assert stats['active_entries'] == 1
        assert stats['tombstones'] == 1
        assert stats['estimated_size_bytes'] > 0
    
    def test_size_threshold(self):
        small_memtable = MemTable(max_size_bytes=100)
        
        for i in range(20):
            small_memtable.put(f"key_{i:02d}", "x" * 20)
        
        assert small_memtable.is_full() is True