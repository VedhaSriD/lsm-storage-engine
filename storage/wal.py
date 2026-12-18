# storage/wal.py
import json
import os
from datetime import datetime, timezone
from typing import List, Optional
from enum import Enum


class OperationType(Enum):
    PUT = "PUT"
    DELETE = "DELETE"
    FLUSH = "FLUSH"


class WALEntry:
    def __init__(self, op_type: OperationType, key: str, value: Optional[str] = None):
        self.op_type = op_type
        self.key = key
        self.value = value
        self.timestamp = datetime.now(timezone.utc).isoformat()
    
    def to_dict(self) -> dict:
        return {
            'timestamp': self.timestamp,
            'op_type': self.op_type.value,
            'key': self.key,
            'value': self.value,
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict())
    
    @staticmethod
    def from_dict(data: dict) -> 'WALEntry':
        entry = WALEntry(
            op_type=OperationType(data['op_type']),
            key=data['key'],
            value=data.get('value')
        )
        entry.timestamp = data.get('timestamp', entry.timestamp)
        return entry
    
    @staticmethod
    def from_json(line: str) -> 'WALEntry':
        data = json.loads(line)
        return WALEntry.from_dict(data)


class WriteAheadLog:
    def __init__(self, log_path: str):
        self.log_path = log_path
        self.file_handle = None
        self._ensure_dir()
        self._open_log()
    
    def _ensure_dir(self) -> None:
        dir_path = os.path.dirname(self.log_path)
        if dir_path and not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)
    
    def _open_log(self) -> None:
        if self.file_handle is None or self.file_handle.closed:
            self.file_handle = open(self.log_path, 'a', buffering=1)
    
    def append(self, op_type: OperationType, key: str, value: Optional[str] = None) -> None:
        self._open_log()
        
        entry = WALEntry(op_type, key, value)
        json_line = entry.to_json()
        
        try:
            self.file_handle.write(json_line + '\n')
            self.file_handle.flush()
            os.fsync(self.file_handle.fileno())
        except IOError as e:
            raise IOError(f"Failed to write to WAL: {e}")
    
    def read_all(self) -> List[WALEntry]:
        entries = []
        
        if not os.path.exists(self.log_path):
            return entries
        
        try:
            with open(self.log_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entry = WALEntry.from_json(line)
                        entries.append(entry)
                    except json.JSONDecodeError as e:
                        print(f"Warning: Corrupted WAL entry at line {line_num}: {e}")
                        continue
        except IOError as e:
            raise IOError(f"Failed to read WAL: {e}")
        
        return entries
    
    def truncate(self) -> None:
        if self.file_handle:
            self.file_handle.close()
            self.file_handle = None
        
        if os.path.exists(self.log_path):
            open(self.log_path, 'w').close()
        
        self._open_log()
    
    def close(self) -> None:
        if self.file_handle and not self.file_handle.closed:
            self.file_handle.close()
    
    def size(self) -> int:
        if not os.path.exists(self.log_path):
            return 0
        return os.path.getsize(self.log_path)
    
    def stats(self) -> dict:
        entries = self.read_all()
        puts = sum(1 for e in entries if e.op_type == OperationType.PUT)
        deletes = sum(1 for e in entries if e.op_type == OperationType.DELETE)
        
        return {
            'log_path': self.log_path,
            'file_size_bytes': self.size(),
            'total_entries': len(entries),
            'puts': puts,
            'deletes': deletes,
        }
    
    def __del__(self):
        self.close()