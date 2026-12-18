# storage/sstable.py
import json
import os
from typing import Optional, List, Tuple
from datetime import datetime, timezone

from .bloom_filter import BloomFilter
from .sparse_index import SparseIndex


class SSTable:
    def __init__(self, table_id: int, data_dir: str = "storage_data"):
        self.table_id = table_id
        self.data_dir = data_dir
        self.data_file = os.path.join(data_dir, f"sstable_{table_id:03d}.dat")
        self.metadata_file = os.path.join(data_dir, f"sstable_{table_id:03d}.meta")
        
        self.key_count = 0
        self.has_tombstones = False
        self.created_at = None
        self.bloom_filter: Optional[BloomFilter] = None
        self.sparse_index: Optional[SparseIndex] = None
        
        self._ensure_dir()
    
    def _ensure_dir(self) -> None:
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir, exist_ok=True)
    
    def write(self, records: List[Tuple[str, Optional[str], bool]]) -> None:
        if not records:
            return
        
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.key_count = len(records)
        self.has_tombstones = any(is_tomb for _, _, is_tomb in records)
        
        self.bloom_filter = BloomFilter(size_bits=len(records) * 10, num_hash_functions=3)
        self.sparse_index = SparseIndex(index_interval=16)
        
        try:
            with open(self.data_file, 'wb') as f:
                header = {
                    'table_id': self.table_id,
                    'key_count': self.key_count,
                    'has_tombstones': self.has_tombstones,
                    'created_at': self.created_at,
                }
                header_json = json.dumps(header).encode('utf-8')
                f.write(len(header_json).to_bytes(4, 'big'))
                f.write(header_json)
                
                data_block_start = f.tell()
                
                for idx, (key, value, is_tombstone) in enumerate(records):
                    self.bloom_filter.add(key)
                    
                    if idx % self.sparse_index.index_interval == 0:
                        offset = f.tell() - data_block_start
                        self.sparse_index.add_entry(key, offset)
                    
                    record_data = self._serialize_record(key, value, is_tombstone)
                    f.write(record_data)
            
            self.sparse_index.finalize()
            self._write_metadata()
        
        except IOError as e:
            raise IOError(f"Failed to write SSTable {self.table_id}: {e}")
    
    def read(self, key: str) -> Optional[str]:
        if not self._has_bloom_filter():
            self._load_metadata()
        
        if not self.bloom_filter or not self.bloom_filter.contains(key):
            return None
        
        try:
            value, is_tombstone = self._read_record(key)
            
            if is_tombstone:
                return None
            
            return value
        except Exception:
            return None
    
    def contains(self, key: str) -> bool:
        if not self._has_bloom_filter():
            self._load_metadata()
        
        return self.bloom_filter and self.bloom_filter.contains(key)
    
    def read_all(self) -> List[Tuple[str, Optional[str], bool]]:
        if not os.path.exists(self.data_file):
            return []
        
        records = []
        try:
            with open(self.data_file, 'rb') as f:
                header_len_bytes = f.read(4)
                if len(header_len_bytes) < 4:
                    return records
                header_len = int.from_bytes(header_len_bytes, 'big')
                f.read(header_len)
                
                while True:
                    record_data = self._read_record_bytes(f)
                    if record_data is None:
                        break
                    key, value, is_tombstone = self._deserialize_record(record_data)
                    records.append((key, value, is_tombstone))
        except Exception as e:
            print(f"Error reading SSTable {self.table_id}: {e}")
        
        return records
    
    def _serialize_record(self, key: str, value: Optional[str], is_tombstone: bool) -> bytes:
        key_bytes = key.encode('utf-8')
        value_bytes = (value.encode('utf-8') if value else b'')
        
        data = bytearray()
        data.extend(len(key_bytes).to_bytes(2, 'big'))
        data.extend(key_bytes)
        data.extend(len(value_bytes).to_bytes(4, 'big'))
        data.extend(value_bytes)
        data.extend((1 if is_tombstone else 0).to_bytes(1, 'big'))
        
        return bytes(data)
    
    def _deserialize_record(self, data: bytes) -> Tuple[str, Optional[str], bool]:
        offset = 0
        
        key_len = int.from_bytes(data[offset:offset+2], 'big')
        offset += 2
        key = data[offset:offset+key_len].decode('utf-8')
        offset += key_len
        
        value_len = int.from_bytes(data[offset:offset+4], 'big')
        offset += 4
        value = data[offset:offset+value_len].decode('utf-8') if value_len > 0 else None
        offset += value_len
        
        is_tombstone = bool(data[offset])
        
        return key, value, is_tombstone
    
    def _read_record_bytes(self, f) -> Optional[bytes]:
        key_len_bytes = f.read(2)
        if len(key_len_bytes) < 2:
            return None
        key_len = int.from_bytes(key_len_bytes, 'big')
        
        key = f.read(key_len)
        
        value_len_bytes = f.read(4)
        if len(value_len_bytes) < 4:
            return None
        value_len = int.from_bytes(value_len_bytes, 'big')
        
        value = f.read(value_len)
        
        tombstone_bytes = f.read(1)
        if len(tombstone_bytes) < 1:
            return None
        
        return key_len_bytes + key + value_len_bytes + value + tombstone_bytes
    
    def _read_record(self, key: str) -> Tuple[Optional[str], bool]:
        if not self.sparse_index:
            self._load_metadata()
        
        start_offset, end_offset = self.sparse_index.search(key)
        
        try:
            with open(self.data_file, 'rb') as f:
                header_len_bytes = f.read(4)
                header_len = int.from_bytes(header_len_bytes, 'big')
                f.read(header_len)
                
                data_block_start = f.tell()
                
                f.seek(data_block_start + start_offset)
                
                while True:
                    if end_offset > 0 and (f.tell() - data_block_start) >= end_offset:
                        break
                    
                    record_data = self._read_record_bytes(f)
                    if record_data is None:
                        break
                    
                    rec_key, rec_value, rec_is_tombstone = self._deserialize_record(record_data)
                    
                    if rec_key == key:
                        return rec_value, rec_is_tombstone
                    elif rec_key > key:
                        break
        except Exception:
            pass
        
        return None, False
    
    def _write_metadata(self) -> None:
        metadata = {
            'table_id': self.table_id,
            'key_count': self.key_count,
            'has_tombstones': self.has_tombstones,
            'created_at': self.created_at,
            'bloom_filter': self.bloom_filter.serialize() if self.bloom_filter else [],
            'sparse_index': self.sparse_index.serialize() if self.sparse_index else [],
        }
        
        with open(self.metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def _load_metadata(self) -> None:
        if not os.path.exists(self.metadata_file):
            return
        
        try:
            with open(self.metadata_file, 'r') as f:
                metadata = json.load(f)
                self.key_count = metadata.get('key_count', 0)
                self.has_tombstones = metadata.get('has_tombstones', False)
                self.created_at = metadata.get('created_at')
                
                bf_data = metadata.get('bloom_filter', [])
                if bf_data:
                    self.bloom_filter = BloomFilter.deserialize(bf_data, num_hash_functions=3)
                
                idx_data = metadata.get('sparse_index', [])
                if idx_data:
                    self.sparse_index = SparseIndex.deserialize(idx_data, index_interval=16)
        except Exception as e:
            print(f"Failed to load metadata for SSTable {self.table_id}: {e}")
    
    def _has_bloom_filter(self) -> bool:
        return self.bloom_filter is not None
    
    def delete_files(self) -> None:
        for f in [self.data_file, self.metadata_file]:
            if os.path.exists(f):
                os.remove(f)
    
    def exists(self) -> bool:
        return os.path.exists(self.data_file)
    
    def size(self) -> int:
        if not os.path.exists(self.data_file):
            return 0
        return os.path.getsize(self.data_file)
    
    def stats(self) -> dict:
        if not self._has_bloom_filter():
            self._load_metadata()
        
        return {
            'table_id': self.table_id,
            'key_count': self.key_count,
            'has_tombstones': self.has_tombstones,
            'created_at': self.created_at,
            'file_size_bytes': self.size(),
            'bloom_filter': self.bloom_filter.stats() if self.bloom_filter else {},
            'sparse_index': self.sparse_index.stats() if self.sparse_index else {},
        }