# tests/test_wal.py
import pytest
import os
import tempfile
import shutil
from storage.wal import WriteAheadLog, OperationType, WALEntry


class TestWALEntry:
    def test_entry_creation(self):
        entry = WALEntry(OperationType.PUT, "key1", "value1")
        assert entry.op_type == OperationType.PUT
        assert entry.key == "key1"
        assert entry.value == "value1"
    
    def test_entry_serialization(self):
        entry = WALEntry(OperationType.DELETE, "key2", None)
        json_str = entry.to_json()
        
        entry2 = WALEntry.from_json(json_str)
        assert entry2.op_type == OperationType.DELETE
        assert entry2.key == "key2"
        assert entry2.value is None


class TestWriteAheadLog:
    @pytest.fixture
    def temp_dir(self):
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    def test_wal_creation(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        wal = WriteAheadLog(wal_path)
        
        assert os.path.exists(wal_path)
        wal.close()
    
    def test_wal_append(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        wal = WriteAheadLog(wal_path)
        
        wal.append(OperationType.PUT, "user1", "alice")
        wal.append(OperationType.PUT, "user2", "bob")
        wal.append(OperationType.DELETE, "user1", None)
        
        wal.close()
        
        assert os.path.getsize(wal_path) > 0
    
    def test_wal_read_all(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        wal = WriteAheadLog(wal_path)
        
        wal.append(OperationType.PUT, "key1", "val1")
        wal.append(OperationType.PUT, "key2", "val2")
        wal.append(OperationType.DELETE, "key1", None)
        wal.close()
        
        wal2 = WriteAheadLog(wal_path)
        entries = wal2.read_all()
        wal2.close()
        
        assert len(entries) == 3
        assert entries[0].op_type == OperationType.PUT
        assert entries[0].key == "key1"
        assert entries[1].key == "key2"
        assert entries[2].op_type == OperationType.DELETE
    
    def test_wal_truncate(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        wal = WriteAheadLog(wal_path)
        
        wal.append(OperationType.PUT, "key1", "val1")
        wal.append(OperationType.PUT, "key2", "val2")
        wal.close()
        
        wal2 = WriteAheadLog(wal_path)
        wal2.truncate()
        entries = wal2.read_all()
        wal2.close()
        
        assert len(entries) == 0
    
    def test_wal_append_after_crash(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        
        wal = WriteAheadLog(wal_path)
        wal.append(OperationType.PUT, "key1", "val1")
        wal.close()
        
        wal2 = WriteAheadLog(wal_path)
        wal2.append(OperationType.PUT, "key2", "val2")
        entries = wal2.read_all()
        wal2.close()
        
        assert len(entries) == 2
        assert entries[0].key == "key1"
        assert entries[1].key == "key2"
    
    def test_wal_stats(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        wal = WriteAheadLog(wal_path)
        
        wal.append(OperationType.PUT, "key1", "val1")
        wal.append(OperationType.DELETE, "key2", None)
        wal.close()
        
        wal2 = WriteAheadLog(wal_path)
        stats = wal2.stats()
        wal2.close()
        
        assert stats['total_entries'] == 2
        assert stats['puts'] == 1
        assert stats['deletes'] == 1
        assert stats['file_size_bytes'] > 0