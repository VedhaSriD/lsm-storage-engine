# benchmarks/benchmark_engine.py
import sys
import os
import time
import tempfile
import shutil
from typing import Dict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from storage.engine import LSMStorageEngine


class LSMBenchmark:
    def __init__(self):
        self.results = {}
    
    def benchmark_puts(self, num_records: int = 10000) -> float:
        print(f"\n--- Benchmark: PUT ({num_records} records) ---")
        
        temp_dir = tempfile.mkdtemp()
        try:
            engine = LSMStorageEngine(temp_dir)
            
            start_time = time.time()
            
            for i in range(num_records):
                key = f"key_{i:07d}"
                value = f"value_{i}"
                engine.put(key, value)
            
            elapsed = time.time() - start_time
            throughput = num_records / elapsed
            
            print(f"  Time: {elapsed:.2f}s")
            print(f"  Throughput: {throughput:.0f} ops/sec")
            
            engine.close()
            return elapsed
        
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def benchmark_gets(self, num_records: int = 10000, 
                       num_lookups: int = 10000) -> float:
        print(f"\n--- Benchmark: GET ({num_lookups} lookups) ---")
        
        temp_dir = tempfile.mkdtemp()
        try:
            engine = LSMStorageEngine(temp_dir)
            
            print(f"  Inserting {num_records} records...")
            for i in range(num_records):
                key = f"key_{i:07d}"
                value = f"value_{i}"
                engine.put(key, value)
            engine.flush()
            
            print(f"  Measuring {num_lookups} lookups...")
            start_time = time.time()
            
            for i in range(num_lookups):
                lookup_idx = i % num_records
                key = f"key_{lookup_idx:07d}"
                value = engine.get(key)
                assert value is not None
            
            elapsed = time.time() - start_time
            avg_latency_ms = (elapsed * 1000) / num_lookups
            throughput = num_lookups / elapsed
            
            print(f"  Total time: {elapsed:.2f}s")
            print(f"  Average latency: {avg_latency_ms:.3f}ms")
            print(f"  Throughput: {throughput:.0f} ops/sec")
            
            engine.close()
            return elapsed
        
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def benchmark_recovery(self, num_records: int = 5000) -> float:
        print(f"\n--- Benchmark: Recovery ({num_records} unflushed records) ---")
        
        temp_dir = tempfile.mkdtemp()
        try:
            engine = LSMStorageEngine(temp_dir)
            
            print(f"  Creating {num_records} records...")
            for i in range(num_records):
                key = f"key_{i:07d}"
                value = f"value_{i}"
                engine.put(key, value)
            
            engine.flush()
            
            for i in range(num_records, num_records + num_records // 2):
                key = f"key_{i:07d}"
                value = f"value_{i}"
                engine.put(key, value)
            
            engine.wal.close()
            engine.memtable = None
            
            print(f"  Measuring recovery time...")
            start_time = time.time()
            
            engine2 = LSMStorageEngine(temp_dir)
            
            elapsed = time.time() - start_time
            
            print(f"  Recovery time: {elapsed:.2f}s")
            
            recovered_count = 0
            for i in range(num_records + num_records // 2):
                key = f"key_{i:07d}"
                if engine2.get(key) is not None:
                    recovered_count += 1
            
            print(f"  Records recovered: {recovered_count}")
            
            engine2.close()
            return elapsed
        
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def benchmark_compaction(self, num_sstables: int = 5, 
                            records_per_table: int = 2000) -> float:
        print(f"\n--- Benchmark: Compaction ({num_sstables} SSTables) ---")
        
        temp_dir = tempfile.mkdtemp()
        try:
            engine = LSMStorageEngine(temp_dir, compaction_trigger=100)
            
            print(f"  Creating {num_sstables} SSTables with {records_per_table} records each...")
            for table_num in range(num_sstables):
                for i in range(records_per_table):
                    key = f"key_{table_num:02d}_{i:05d}"
                    value = f"value_{i}"
                    engine.put(key, value)
                engine.flush()
            
            print(f"  Triggering compaction of {len(engine.sstables)} SSTables...")
            
            start_time = time.time()
            engine.compact()
            elapsed = time.time() - start_time
            
            print(f"  Compaction time: {elapsed:.2f}s")
            print(f"  Result: {len(engine.sstables)} SSTable(s)")
            
            engine.close()
            return elapsed
        
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def benchmark_mixed_workload(self, num_ops: int = 10000) -> Dict[str, float]:
        print(f"\n--- Benchmark: Mixed Workload ({num_ops} operations) ---")
        
        temp_dir = tempfile.mkdtemp()
        try:
            engine = LSMStorageEngine(temp_dir)
            
            put_time = 0.0
            get_time = 0.0
            delete_time = 0.0
            put_count = 0
            get_count = 0
            delete_count = 0
            
            print(f"  Running {num_ops} mixed operations...")
            
            start_total = time.time()
            
            for i in range(num_ops):
                op = i % 10
                key = f"key_{i:07d}"
                
                if op < 6:
                    start = time.time()
                    engine.put(key, f"value_{i}")
                    put_time += time.time() - start
                    put_count += 1
                elif op < 9:
                    start = time.time()
                    engine.get(key)
                    get_time += time.time() - start
                    get_count += 1
                else:
                    start = time.time()
                    engine.delete(key)
                    delete_time += time.time() - start
                    delete_count += 1
            
            total_elapsed = time.time() - start_total
            
            print(f"  Total time: {total_elapsed:.2f}s")
            if put_count > 0:
                print(f"  PUTs ({put_count}): {put_time:.2f}s ({put_count/put_time:.0f} ops/sec)")
            if get_count > 0:
                print(f"  GETs ({get_count}): {get_time:.2f}s ({get_count/get_time:.0f} ops/sec)")
            if delete_count > 0:
                print(f"  DELETEs ({delete_count}): {delete_time:.2f}s ({delete_count/delete_time:.0f} ops/sec)")
            
            engine.close()
            
            return {
                'total_time': total_elapsed,
                'put_time': put_time,
                'get_time': get_time,
                'delete_time': delete_time,
            }
        
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def run_all(self) -> None:
        print("\n" + "="*60)
        print("LSM STORAGE ENGINE - Performance Benchmarks")
        print("="*60)
        
        try:
            self.benchmark_puts(num_records=5000)
            self.benchmark_gets(num_records=5000, num_lookups=5000)
            self.benchmark_recovery(num_records=2000)
            self.benchmark_compaction(num_sstables=4, records_per_table=1000)
            self.benchmark_mixed_workload(num_ops=5000)
            
            print("\n" + "="*60)
            print("All benchmarks completed!")
            print("="*60 + "\n")
        
        except Exception as e:
            print(f"\n✗ Benchmark failed: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    benchmark = LSMBenchmark()
    benchmark.run_all()