# backend/models.py
from typing import Optional, List
from pydantic import BaseModel
from enum import Enum


class OperationType(str, Enum):
    """Operation types"""
    PUT = "PUT"
    GET = "GET"
    DELETE = "DELETE"
    FLUSH = "FLUSH"
    COMPACT = "COMPACT"
    STATUS = "STATUS"


class OperationRequest(BaseModel):
    """Request for PUT/GET/DELETE operations"""
    operation: OperationType
    key: str
    value: Optional[str] = None


class OperationResponse(BaseModel):
    """Response from operation"""
    success: bool
    operation: OperationType
    key: str
    value: Optional[str] = None
    message: str
    timestamp: str
    latency_ms: float


class MemTableState(BaseModel):
    """Current MemTable state"""
    num_entries: int
    active_entries: int
    tombstones: int
    estimated_size_bytes: int
    max_size_bytes: int
    is_full: bool
    fill_percentage: float


class SSTInfo(BaseModel):
    """Single SSTable info"""
    table_id: int
    key_count: int
    file_size_bytes: int
    has_tombstones: bool


class StorageMapState(BaseModel):
    """Current storage state"""
    memtable: MemTableState
    sstables: List[SSTInfo]
    wal_size_bytes: int
    total_disk_bytes: int


class EngineMetrics(BaseModel):
    """Real-time metrics"""
    total_puts: int
    total_gets: int
    total_deletes: int
    total_flushes: int
    total_compactions: int
    avg_put_latency_ms: float
    avg_get_latency_ms: float
    memory_used_bytes: int
    memory_total_bytes: int
    uptime_seconds: float


class OperationLogEntry(BaseModel):
    """Single operation in log"""
    timestamp: str
    operation: OperationType
    key: str
    value: Optional[str] = None
    status: str  # "Pending", "Mem", "Disk", "Success", "Error"
    details: str
    latency_ms: float


class EngineStatus(BaseModel):
    """Complete engine status"""
    is_running: bool
    storage_map: StorageMapState
    metrics: EngineMetrics
    operation_log: List[OperationLogEntry]
    last_operation: Optional[OperationLogEntry] = None