# backend/main.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import sys
import os
import time
from datetime import datetime, timezone
from typing import List, Optional
import asyncio
import logging

# Add storage module to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from storage.engine import LSMStorageEngine
from backend.config import config
from backend.models import (
    OperationRequest, OperationResponse, EngineStatus, 
    OperationType, StorageMapState, MemTableState, SSTInfo,
    EngineMetrics, OperationLogEntry
)
from backend.wsocket import connection_manager

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="LSM Storage Engine API",
    description="Real-time API for LSM Storage Engine Dashboard",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global engine instance
engine: Optional[LSMStorageEngine] = None
operation_log: List[OperationLogEntry] = []
start_time = datetime.now(timezone.utc)
operation_metrics = {
    'puts': 0,
    'gets': 0,
    'deletes': 0,
    'put_latencies': [],
    'get_latencies': [],
}


@app.on_event("startup")
async def startup_event():
    """Initialize LSM engine on startup"""
    global engine
    try:
        engine = LSMStorageEngine(
            data_dir=config.DATA_DIR,
            memtable_max_size=config.MEMTABLE_MAX_SIZE,
            compaction_trigger=config.COMPACTION_TRIGGER
        )
        logger.info("LSM Engine initialized successfully")
        
        # Broadcast engine ready
        await connection_manager.broadcast({
            'type': 'engine_ready',
            'message': 'LSM Engine initialized'
        })
    except Exception as e:
        logger.error(f"Failed to initialize engine: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global engine
    if engine:
        engine.close()
        logger.info("LSM Engine closed")


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy" if engine else "initializing",
        "engine_running": engine is not None
    }


@app.post("/operation")
async def execute_operation(request: OperationRequest) -> OperationResponse:
    """Execute a PUT, GET, or DELETE operation"""
    global engine, operation_log
    
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")
    
    start = time.time()
    
    try:
        if request.operation == OperationType.PUT:
            if not request.value:
                raise ValueError("Value required for PUT operation")
            engine.put(request.key, request.value)
            status = "Disk"
            message = f"Key written and logged"
            operation_metrics['puts'] += 1
            
        elif request.operation == OperationType.GET:
            value = engine.get(request.key)
            if value is None:
                status = "Not found"
                message = "Key not found in storage"
            else:
                status = "Found"
                message = "Value retrieved successfully"
                request.value = value
            operation_metrics['gets'] += 1
            
        elif request.operation == OperationType.DELETE:
            engine.delete(request.key)
            status = "Deleted"
            message = "Key marked for deletion (tombstone)"
            operation_metrics['deletes'] += 1
            
        else:
            raise ValueError(f"Unknown operation: {request.operation}")
        
        latency = (time.time() - start) * 1000  # Convert to ms
        
        # Add to log
        log_entry = OperationLogEntry(
            timestamp=datetime.now(timezone.utc).isoformat(),
            operation=request.operation,
            key=request.key,
            value=request.value,
            status=status,
            details=message,
            latency_ms=latency
        )
        operation_log.append(log_entry)
        if len(operation_log) > config.MAX_HISTORY_SIZE:
            operation_log.pop(0)
        
        # Store latency
        if request.operation == OperationType.PUT:
            operation_metrics['put_latencies'].append(latency)
        elif request.operation == OperationType.GET:
            operation_metrics['get_latencies'].append(latency)
        
        response = OperationResponse(
            success=True,
            operation=request.operation,
            key=request.key,
            value=request.value,
            message=message,
            timestamp=datetime.now(timezone.utc).isoformat(),
            latency_ms=latency
        )
        
        # Broadcast update
        await connection_manager.broadcast({
            'type': 'operation_complete',
            'data': response.model_dump()
        })
        
        return response
    
    except Exception as e:
        latency = (time.time() - start) * 1000
        logger.error(f"Operation failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/flush")
async def flush_operation():
    """Manually flush MemTable to SSTable"""
    global engine
    
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")
    
    try:
        start = time.time()
        engine.flush()
        latency = (time.time() - start) * 1000
        
        message = f"MemTable flushed to SSTable ({latency:.2f}ms)"
        
        # Add to log
        log_entry = OperationLogEntry(
            timestamp=datetime.now(timezone.utc).isoformat(),
            operation=OperationType.FLUSH,
            key="-",
            value=None,
            status="Success",
            details=message,
            latency_ms=latency
        )
        operation_log.append(log_entry)
        if len(operation_log) > config.MAX_HISTORY_SIZE:
            operation_log.pop(0)
        
        # Broadcast
        await connection_manager.broadcast({
            'type': 'flush_complete',
            'data': log_entry.model_dump()
        })
        
        return {"success": True, "message": message, "latency_ms": latency}
    
    except Exception as e:
        logger.error(f"Flush failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/compact")
async def compact_operation():
    """Manually trigger compaction"""
    global engine
    
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")
    
    try:
        start = time.time()
        engine.compact()
        latency = (time.time() - start) * 1000
        
        message = f"Compaction completed ({latency:.2f}ms)"
        
        # Add to log
        log_entry = OperationLogEntry(
            timestamp=datetime.now(timezone.utc).isoformat(),
            operation=OperationType.COMPACT,
            key="-",
            value=None,
            status="Success",
            details=message,
            latency_ms=latency
        )
        operation_log.append(log_entry)
        if len(operation_log) > config.MAX_HISTORY_SIZE:
            operation_log.pop(0)
        
        # Broadcast
        await connection_manager.broadcast({
            'type': 'compact_complete',
            'data': log_entry.model_dump()
        })
        
        return {"success": True, "message": message, "latency_ms": latency}
    
    except Exception as e:
        logger.error(f"Compaction failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/status")
async def get_status() -> EngineStatus:
    """Get current engine status"""
    global engine
    
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")
    
    # MemTable state
    mt_stats = engine.memtable.stats()
    memtable_state = MemTableState(
        num_entries=mt_stats['num_entries'],
        active_entries=mt_stats['active_entries'],
        tombstones=mt_stats['tombstones'],
        estimated_size_bytes=mt_stats['estimated_size_bytes'],
        max_size_bytes=mt_stats['max_size_bytes'],
        is_full=mt_stats['is_full'],
        fill_percentage=(mt_stats['estimated_size_bytes'] / mt_stats['max_size_bytes'] * 100) if mt_stats['max_size_bytes'] > 0 else 0
    )
    
    # SSTables
    sstables = [
        SSTInfo(
            table_id=st.table_id,
            key_count=st.key_count,
            file_size_bytes=st.size(),
            has_tombstones=st.has_tombstones
        )
        for st in engine.sstables
    ]
    
    # WAL stats
    wal_stats = engine.wal.stats()
    
    # Storage map
    storage_map = StorageMapState(
        memtable=memtable_state,
        sstables=sstables,
        wal_size_bytes=wal_stats['file_size_bytes'],
        total_disk_bytes=sum(st.file_size_bytes for st in sstables) + wal_stats['file_size_bytes']
    )
    
    # Metrics
    uptime = (datetime.now(timezone.utc) - start_time).total_seconds()
    avg_put_latency = sum(operation_metrics['put_latencies']) / len(operation_metrics['put_latencies']) if operation_metrics['put_latencies'] else 0
    avg_get_latency = sum(operation_metrics['get_latencies']) / len(operation_metrics['get_latencies']) if operation_metrics['get_latencies'] else 0
    
    import psutil
    process = psutil.Process()
    memory_info = process.memory_info()
    
    metrics = EngineMetrics(
        total_puts=engine.stats_data['puts'],
        total_gets=engine.stats_data['gets'],
        total_deletes=engine.stats_data['deletes'],
        total_flushes=engine.stats_data['flushes'],
        total_compactions=engine.stats_data['compactions'],
        avg_put_latency_ms=avg_put_latency,
        avg_get_latency_ms=avg_get_latency,
        memory_used_bytes=memory_info.rss,
        memory_total_bytes=psutil.virtual_memory().total,
        uptime_seconds=uptime
    )
    
    return EngineStatus(
        is_running=True,
        storage_map=storage_map,
        metrics=metrics,
        operation_log=operation_log[-config.MAX_HISTORY_SIZE:],
        last_operation=operation_log[-1] if operation_log else None
    )


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await connection_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming messages if needed
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        connection_manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=config.HOST,
        port=config.PORT,
        log_level="info"
    )