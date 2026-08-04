# tests/test_compaction.py
import pytest
import os
import tempfile
import shutil
from storage.sstable import SSTable
from storage.compactor import Compactor
from storage.engine import LSMStorageEngine


class TestCompactor:
    @pytest.fixture
    def temp_dir(self):
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    def test_compact_single_sstable(self, temp_dir):
        sstable = SSTable(1, temp_dir)
        records = [("key1", "value1", False)]
        sstable.write(records)
        
        compactor = Compactor(temp_dir)
        merged = compactor.compact([sstable], 2)
        
        assert merged.read("key1") == "value1"
    
    def test_compact_multiple_sstables(self, temp_dir):
        sstable1 = SSTable(1, temp_dir)
        sstable1.write([
            ("alice", "30", False),
            ("charlie", "35", False),
        ])
        
        sstable2 = SSTable(2, temp_dir)
        sstable2.write([
            ("bob", "25", False),
            ("david", "40", False),
        ])
        
        compactor = Compactor(temp_dir)
        merged = compactor.compact([sstable1, sstable2], 3)
        
        all_records = merged.read_all()
        keys = [rec[0] for rec in all_records]
        
        assert keys == ["alice", "bob", "charlie", "david"]
        assert merged.read("alice") == "30"
        assert merged.read("bob") == "25"
    
    def test_compact_removes_duplicates(self, temp_dir):
        sstable1 = SSTable(1, temp_dir)
        sstable1.write([
            ("key1", "old_value", False),
        ])
        
        sstable2 = SSTable(2, temp_dir)
        sstable2.write([
            ("key1", "new_value", False),
        ])
        
        compactor = Compactor(temp_dir)
        merged = compactor.compact([sstable1, sstable2], 3)
        
        assert merged.read("key1") == "new_value"
    
    def test_compact_removes_tombstones(self, temp_dir):
        sstable1 = SSTable(1, temp_dir)
        sstable1.write([
            ("key1", "value1", False),
            ("key2", "value2", False),
        ])
        
        sstable2 = SSTable(2, temp_dir)
        sstable2.write([
            ("key1", None, True),
        ])
        
        compactor = Compactor(temp_dir)
        merged = compactor.compact([sstable1, sstable2], 3)
        
        assert merged.read("key1") is None
        assert merged.read("key2") == "value2"
    
    def test_compaction_stats(self, temp_dir):
        sstable1 = SSTable(1, temp_dir)
        sstable1.write([("key1", "value1", False)])
        
        sstable2 = SSTable(2, temp_dir)
        sstable2.write([
            ("key1", None, True),
            ("key2", "value2", False),
        ])
        
        compactor = Compactor(temp_dir)
        merged = compactor.compact([sstable1, sstable2], 3)
        
        stats = compactor.get_stats()
        assert stats['sstables_merged'] == 2
        assert stats['records_processed'] == 3
        assert stats['tombstones_removed'] == 1
        assert stats['duplicates_removed'] == 1
    
    def test_compact_cleanup_old_sstables(self, temp_dir):
        sstable1 = SSTable(1, temp_dir)
        sstable1.write([("key1", "value1", False)])
        
        sstable2 = SSTable(2, temp_dir)
        sstable2.write([("key2", "value2", False)])
        
        assert sstable1.exists()
        assert sstable2.exists()
        
        compactor = Compactor(temp_dir)
        merged = compactor.compact([sstable1, sstable2], 3)
        compactor.cleanup_old_sstables([sstable1, sstable2])
        
        assert not sstable1.exists()
        assert not sstable2.exists()
        
        assert merged.exists()
    
    def test_compact_large_key_range(self, temp_dir):
        sstable1 = SSTable(1, temp_dir)
        records1 = [(f"key_{chr(65 + i)}", f"value1_{i}", False) for i in range(13)]
        sstable1.write(records1)
        
        sstable2 = SSTable(2, temp_dir)
        records2 = [(f"key_{chr(65 + i)}", f"value2_{i-7}", False) for i in range(7, 26)]
        sstable2.write(records2)
        
        compactor = Compactor(temp_dir)
        merged = compactor.compact([sstable1, sstable2], 3)
        
        assert merged.read("key_H") == "value2_0"
        assert merged.read("key_A") == "value1_0"
        
        all_records = merged.read_all()
        assert len(all_records) == 26


class TestIntegrationCompaction:
    @pytest.fixture
    def temp_dir(self):
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    def test_automatic_compaction_trigger(self, temp_dir):
        engine = LSMStorageEngine(temp_dir, compaction_trigger=2)
        
        engine.put("key1", "value1")
        engine.flush()
        
        engine.put("key2", "value2")
        engine.flush()
        
        assert engine.stats_data['compactions'] >= 1
        
        assert engine.get("key1") == "value1"
        assert engine.get("key2") == "value2"
        
        engine.close()