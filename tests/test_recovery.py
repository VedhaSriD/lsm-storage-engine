# tests/test_recovery.py
import pytest
import os
import tempfile
import shutil
from storage.wal import WriteAheadLog, OperationType
from storage.recovery import RecoveryManager
from storage.engine import LSMStorageEngine


class TestRecoveryManager:
    @pytest.fixture
    def temp_dir(self):
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    def test_recover_from_puts(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        
        wal = WriteAheadLog(wal_path)
        wal.append(OperationType.PUT, "key1", "value1")
        wal.append(OperationType.PUT, "key2", "value2")
        wal.close()
        
        wal2 = WriteAheadLog(wal_path)
        recovery = RecoveryManager(wal2)
        memtable = recovery.recover()
        wal2.close()
        
        assert memtable.get("key1") == "value1"
        assert memtable.get("key2") == "value2"
    
    def test_recover_with_deletes(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        
        wal = WriteAheadLog(wal_path)
        wal.append(OperationType.PUT, "key1", "value1")
        wal.append(OperationType.PUT, "key2", "value2")
        wal.append(OperationType.DELETE, "key1", None)
        wal.close()
        
        wal2 = WriteAheadLog(wal_path)
        recovery = RecoveryManager(wal2)
        memtable = recovery.recover()
        wal2.close()
        
        assert memtable.get("key1") is None
        assert memtable.get("key2") == "value2"
    
    def test_recover_skips_old_flush(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        
        wal = WriteAheadLog(wal_path)
        wal.append(OperationType.PUT, "key1", "value1")
        wal.append(OperationType.FLUSH, "MARKER", None)
        wal.append(OperationType.PUT, "key2", "value2")
        wal.close()
        
        wal2 = WriteAheadLog(wal_path)
        recovery = RecoveryManager(wal2)
        memtable = recovery.recover()
        wal2.close()
        
        assert memtable.get("key1") is None
        assert memtable.get("key2") == "value2"
    
    def test_recovery_stats(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        
        wal = WriteAheadLog(wal_path)
        wal.append(OperationType.PUT, "key1", "value1")
        wal.append(OperationType.PUT, "key2", "value2")
        wal.append(OperationType.DELETE, "key1", None)
        wal.close()
        
        wal2 = WriteAheadLog(wal_path)
        recovery = RecoveryManager(wal2)
        recovery.recover()
        stats = recovery.get_stats()
        wal2.close()
        
        assert stats['entries_read'] == 3
        assert stats['puts_replayed'] == 2
        assert stats['deletes_replayed'] == 1


class TestEngineCrashRecovery:
    @pytest.fixture
    def temp_dir(self):
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    def test_engine_recovery_after_crash(self, temp_dir):
        engine = LSMStorageEngine(temp_dir)
        engine.put("user:1", "alice")
        engine.put("user:2", "bob")
        
        engine.close()
        
        engine2 = LSMStorageEngine(temp_dir)
        
        assert engine2.get("user:1") == "alice"
        assert engine2.get("user:2") == "bob"
        
        engine2.close()
    
    def test_engine_recovery_after_partial_flush(self, temp_dir):
        engine = LSMStorageEngine(temp_dir)
        
        engine.put("key1", "value1")
        engine.put("key2", "value2")
        engine.flush()
        
        engine.put("key3", "value3")
        engine.put("key4", "value4")
        
        engine.close()
        
        engine2 = LSMStorageEngine(temp_dir)
        
        assert engine2.get("key1") == "value1"
        assert engine2.get("key2") == "value2"
        assert engine2.get("key3") == "value3"
        assert engine2.get("key4") == "value4"
        
        engine2.close()
    
    def test_recovery_handles_corrupted_wal_entry(self, temp_dir):
        wal_path = os.path.join(temp_dir, "wal.log")
        
        wal = WriteAheadLog(wal_path)
        wal.append(OperationType.PUT, "key1", "value1")
        wal.close()
        
        with open(wal_path, 'a') as f:
            f.write("{ invalid json\n")
            
            wal2 = WriteAheadLog(wal_path)
            wal2.append(OperationType.PUT, "key2", "value2")
            wal2.close()
        
        wal3 = WriteAheadLog(wal_path)
        recovery = RecoveryManager(wal3)
        memtable = recovery.recover()
        wal3.close()
        
        assert memtable.get("key1") == "value1"
        assert memtable.get("key2") == "value2"