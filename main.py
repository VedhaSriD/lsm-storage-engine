# main.py
import sys
import os
from storage.engine import LSMStorageEngine


class LSMEngineCLI:
    def __init__(self, data_dir: str = "storage_data"):
        self.engine = LSMStorageEngine(data_dir)
        self.running = True
        
        print("\n" + "="*60)
        print("LSM STORAGE ENGINE - Interactive Demo")
        print("="*60)
        print("Type 'HELP' for commands or 'EXIT' to quit\n")
    
    def run(self) -> None:
        while self.running:
            try:
                user_input = input("lsm> ").strip()
                
                if not user_input:
                    continue
                
                self.handle_command(user_input)
            
            except KeyboardInterrupt:
                print("\n\nInterrupted by user.")
                self.shutdown()
            except Exception as e:
                print(f"Error: {e}")
    
    def handle_command(self, command: str) -> None:
        parts = command.split(None, 2)
        
        if not parts:
            return
        
        cmd = parts[0].upper()
        
        if cmd == "PUT":
            self.cmd_put(parts)
        elif cmd == "GET":
            self.cmd_get(parts)
        elif cmd == "DELETE":
            self.cmd_delete(parts)
        elif cmd == "STATUS":
            self.cmd_status()
        elif cmd == "FLUSH":
            self.cmd_flush()
        elif cmd == "COMPACT":
            self.cmd_compact()
        elif cmd == "HELP":
            self.cmd_help()
        elif cmd == "EXIT":
            self.cmd_exit()
        else:
            print(f"Unknown command: {cmd}. Type 'HELP' for available commands.")
    
    def cmd_put(self, parts: list) -> None:
        if len(parts) < 3:
            print("Usage: PUT <key> <value>")
            return
        
        key = parts[1]
        value = parts[2]
        
        try:
            self.engine.put(key, value)
            print(f"✓ Wrote: {key} = {value}")
        except Exception as e:
            print(f"✗ PUT failed: {e}")
    
    def cmd_get(self, parts: list) -> None:
        if len(parts) < 2:
            print("Usage: GET <key>")
            return
        
        key = parts[1]
        
        try:
            value = self.engine.get(key)
            if value is not None:
                print(f"✓ {key} = {value}")
            else:
                print(f"✗ Key not found: {key}")
        except Exception as e:
            print(f"✗ GET failed: {e}")
    
    def cmd_delete(self, parts: list) -> None:
        if len(parts) < 2:
            print("Usage: DELETE <key>")
            return
        
        key = parts[1]
        
        try:
            self.engine.delete(key)
            print(f"✓ Deleted: {key}")
        except Exception as e:
            print(f"✗ DELETE failed: {e}")
    
    def cmd_status(self) -> None:
        try:
            self.engine.status()
        except Exception as e:
            print(f"✗ STATUS failed: {e}")
    
    def cmd_flush(self) -> None:
        try:
            self.engine.flush()
            print("✓ MemTable flushed to SSTable")
        except Exception as e:
            print(f"✗ FLUSH failed: {e}")
    
    def cmd_compact(self) -> None:
        try:
            self.engine.compact()
            print("✓ Compaction completed")
        except Exception as e:
            print(f"✗ COMPACT failed: {e}")
    
    def cmd_help(self) -> None:
        print("\n" + "="*60)
        print("Available Commands:")
        print("="*60)
        print("PUT <key> <value>   - Write key-value pair")
        print("GET <key>           - Read value by key")
        print("DELETE <key>        - Delete key (marks with tombstone)")
        print("STATUS              - Print engine statistics")
        print("FLUSH               - Manually flush MemTable to SSTable")
        print("COMPACT             - Manually trigger compaction")
        print("HELP                - Show this help message")
        print("EXIT                - Graceful shutdown and exit")
        print("="*60 + "\n")
    
    def cmd_exit(self) -> None:
        self.shutdown()
    
    def shutdown(self) -> None:
        print("\n\nShutting down...")
        try:
            self.engine.close()
            print("✓ Engine closed gracefully")
        except Exception as e:
            print(f"✗ Shutdown error: {e}")
        finally:
            self.running = False
            print("Goodbye!\n")
            sys.exit(0)


def demo_mode() -> None:
    print("\n" + "="*60)
    print("LSM STORAGE ENGINE - Demo Mode")
    print("="*60 + "\n")
    
    engine = LSMStorageEngine("storage_data")
    
    print("1. Writing sample data...")
    data = [
        ("user:1001", "alice"),
        ("user:1002", "bob"),
        ("user:1003", "charlie"),
        ("user:1004", "david"),
        ("user:1005", "eve"),
    ]
    
    for key, value in data:
        engine.put(key, value)
        print(f"   ✓ {key} = {value}")
    
    print("\n2. Reading data...")
    for key, expected in data:
        result = engine.get(key)
        status = "✓" if result == expected else "✗"
        print(f"   {status} {key} = {result}")
    
    print("\n3. Flushing MemTable to SSTable...")
    engine.flush()
    print("   ✓ Flush complete")
    
    print("\n4. Adding more data...")
    engine.put("user:1006", "frank")
    engine.put("user:1007", "grace")
    print("   ✓ Added 2 more entries")
    
    print("\n5. Deleting data...")
    engine.delete("user:1003")
    print("   ✓ Deleted user:1003")
    
    print("\n6. Verifying deletion...")
    result = engine.get("user:1003")
    print(f"   user:1003 exists: {result is not None} (should be False)")
    
    print("\n7. Engine Status:")
    engine.status()
    
    print("\n8. Manual Compaction...")
    engine.flush()
    engine.compact()
    print("   ✓ Compaction complete")
    
    print("\n9. Final Status:")
    engine.status()
    
    engine.close()
    print("Demo complete!\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo_mode()
    else:
        cli = LSMEngineCLI()
        cli.run()