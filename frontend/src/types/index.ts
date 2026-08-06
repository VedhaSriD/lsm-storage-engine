// frontend/src/types/index.ts
export type OperationType = 'PUT' | 'GET' | 'DELETE' | 'FLUSH' | 'COMPACT' | 'STATUS';

export interface OperationRequest {
  operation: OperationType;
  key: string;
  value?: string;
}

export interface OperationResponse {
  success: boolean;
  operation: OperationType;
  key: string;
  value?: string;
  message: string;
  timestamp: string;
  latency_ms: number;
}

export interface MemTableState {
  num_entries: number;
  active_entries: number;
  tombstones: number;
  estimated_size_bytes: number;
  max_size_bytes: number;
  is_full: boolean;
  fill_percentage: number;
}

export interface SSTInfo {
  table_id: number;
  key_count: number;
  file_size_bytes: number;
  has_tombstones: boolean;
}

export interface StorageMapState {
  memtable: MemTableState;
  sstables: SSTInfo[];
  wal_size_bytes: number;
  total_disk_bytes: number;
}

export interface EngineMetrics {
  total_puts: number;
  total_gets: number;
  total_deletes: number;
  total_flushes: number;
  total_compactions: number;
  avg_put_latency_ms: number;
  avg_get_latency_ms: number;
  memory_used_bytes: number;
  memory_total_bytes: number;
  uptime_seconds: number;
}

export interface OperationLogEntry {
  timestamp: string;
  operation: OperationType;
  key: string;
  value?: string;
  status: string;
  details: string;
  latency_ms: number;
}

export interface EngineStatus {
  is_running: boolean;
  storage_map: StorageMapState;
  metrics: EngineMetrics;
  operation_log: OperationLogEntry[];
  last_operation?: OperationLogEntry;
}

export interface DataFlowParticle {
  id: string;
  key: string;
  operation: OperationType;
  position: number; // 0-100%
  timestamp: number;
}

export const OPERATION_COLORS: Record<OperationType, string> = {
  PUT: '#0ea5e9',     // Blue
  GET: '#10b981',     // Green
  DELETE: '#ef4444',  // Red
  FLUSH: '#f59e0b',   // Yellow
  COMPACT: '#a78bfa', // Purple
  STATUS: '#6366f1'   // Indigo
};

export const OPERATION_LABELS: Record<OperationType, string> = {
  PUT: 'Write',
  GET: 'Read',
  DELETE: 'Delete',
  FLUSH: 'Flush',
  COMPACT: 'Compact',
  STATUS: 'Status'
};