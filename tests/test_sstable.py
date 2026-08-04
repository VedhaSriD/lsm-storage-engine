# tests/test_sstable.py
import pytest
import os
import tempfile
import shutil
from storage.sstable import SSTable


class TestSSTable:
    @pytest.fixture
    def temp_dir(self):
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    def test_sstable_creation(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        assert sstable.table_id == 1
        assert sstable.data_dir == temp_dir
    
    def test_write_and_read(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        
        records = [
            ("alice", "30", False),
            ("bob", "25", False),
            ("charlie", "35", False),
        ]
        
        sstable.write(records)
        
        assert sstable.read("alice") == "30"
        assert sstable.read("bob") == "25"
        assert sstable.read("charlie") == "35"
    
    def test_read_nonexistent(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        
        records = [("alice", "30", False)]
        sstable.write(records)
        
        result = sstable.read("nonexistent")
        assert result is None
    
    def test_tombstone_handling(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        
        records = [
            ("alice", "30", False),
            ("bob", None, True),
            ("charlie", "35", False),
        ]
        
        sstable.write(records)
        
        assert sstable.read("bob") is None
    
    def test_read_all(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        
        original_records = [
            ("alice", "30", False),
            ("bob", "25", False),
            ("charlie", None, True),
        ]
        
        sstable.write(original_records)
        read_records = sstable.read_all()
        
        assert len(read_records) == 3
        assert read_records[0] == ("alice", "30", False)
        assert read_records[1] == ("bob", "25", False)
        assert read_records[2] == ("charlie", None, True)
    
    def test_bloom_filter(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        
        records = [
            ("alice", "30", False),
            ("bob", "25", False),
        ]
        
        sstable.write(records)
        
        assert sstable.contains("alice") is True
        assert sstable.contains("bob") is True
    
    def test_sparse_index(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        
        records = [(f"key_{i:05d}", f"value_{i}", False) for i in range(100)]
        
        sstable.write(records)
        
        assert sstable.read("key_00050") == "value_50"
        assert sstable.read("key_00099") == "value_99"
    
    def test_persistence(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        
        records = [("key1", "value1", False)]
        sstable.write(records)
        
        assert sstable.exists() is True
        assert os.path.exists(sstable.data_file)
        assert os.path.exists(sstable.metadata_file)
    
    def test_load_metadata(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        
        records = [("key1", "value1", False), ("key2", "value2", False)]
        sstable.write(records)
        
        sstable2 = SSTable(1, temp_dir)
        sstable2._load_metadata()
        
        assert sstable2.read("key1") == "value1"
    
    def test_stats(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        
        records = [
            ("alice", "30", False),
            ("bob", None, True),
        ]
        
        sstable.write(records)
        stats = sstable.stats()
        
        assert stats['table_id'] == 1
        assert stats['key_count'] == 2
        assert stats['has_tombstones'] is True
        assert stats['file_size_bytes'] > 0
    
    def test_large_records(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        
        large_value = "x" * 10000
        records = [("key1", large_value, False)]
        
        sstable.write(records)
        result = sstable.read("key1")
        
        assert result == large_value
        assert len(result) == 10000