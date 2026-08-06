// frontend/src/components/StorageMap.tsx
import React from 'react';
import { motion } from 'framer-motion';
import { HardDrive, Database, FileText } from 'lucide-react';
import { StorageMapState } from '../types';

interface StorageMapProps {
  storage: StorageMapState | null;
}

export const StorageMap: React.FC<StorageMapProps> = ({ storage }) => {
  if (!storage) {
    return (
      <div className="bg-white rounded-lg border border-gray-100 shadow-sm p-6 h-full flex items-center justify-center">
        <p className="text-gray-500">Loading storage information...</p>
      </div>
    );
  }

  const formatBytes = (bytes: number): string => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
  };

  return (
    <div className="bg-white rounded-lg border border-gray-100 shadow-sm p-6 h-full">
      <h2 className="text-lg font-bold text-gray-900 mb-6">Storage Map</h2>

      <div className="space-y-6">
        {/* MemTable */}
        <motion.div
          className="p-4 bg-gradient-to-br from-blue-50 to-cyan-50 rounded-lg border border-blue-200"
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <Database className="w-5 h-5 text-blue-600" />
              <h3 className="font-semibold text-gray-900">MemTable (RAM)</h3>
            </div>
            {storage.memtable.is_full && (
              <span className="text-xs px-2 py-1 bg-orange-100 text-orange-700 rounded-full font-medium">
                Full
              </span>
            )}
          </div>

          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span className="text-gray-600">Entries</span>
              <span className="font-semibold text-gray-900">{storage.memtable.num_entries}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-600">Active/Tombstones</span>
              <span className="font-semibold text-gray-900">
                {storage.memtable.active_entries}/{storage.memtable.tombstones}
              </span>
            </div>

            {/* Progress bar */}
            <div className="mt-3">
              <div className="flex justify-between text-xs text-gray-600 mb-1">
                <span>Memory Usage</span>
                <span>{storage.memtable.fill_percentage.toFixed(1)}%</span>
              </div>
              <div className="w-full h-2 bg-gray-200 rounded-full overflow-hidden">
                <motion.div
                  className="h-full bg-gradient-to-r from-accent-blue to-secondary-500"
                  initial={{ width: 0 }}
                  animate={{ width: `${storage.memtable.fill_percentage}%` }}
                  transition={{ duration: 0.5 }}
                />
              </div>
              <div className="text-xs text-gray-500 mt-1">
                {formatBytes(storage.memtable.estimated_size_bytes)} / {formatBytes(storage.memtable.max_size_bytes)}
              </div>
            </div>
          </div>
        </motion.div>

        {/* SSTables */}
        <motion.div
          className="p-4 bg-gradient-to-br from-teal-50 to-green-50 rounded-lg border border-teal-200"
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <HardDrive className="w-5 h-5 text-teal-600" />
              <h3 className="font-semibold text-gray-900">SSTables (Disk)</h3>
            </div>
            <span className="text-xs px-2 py-1 bg-teal-100 text-teal-700 rounded-full font-medium">
              {storage.sstables.length} files
            </span>
          </div>

          <div className="space-y-2">
            {storage.sstables.length === 0 ? (
              <p className="text-sm text-gray-500">No SSTables yet</p>
            ) : (
              storage.sstables.map((sst, idx) => (
                <motion.div
                  key={idx}
                  className="p-2 bg-white rounded border border-gray-200"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: idx * 0.05 }}
                >
                  <div className="flex justify-between text-sm">
                   <span className="font-medium text-gray-900">
  {`SSTable_${String(sst.table_id).padStart(3, "0")}`}
</span>
                    <span className="text-gray-600">{formatBytes(sst.file_size_bytes)}</span>
                  </div>
                  <div className="text-xs text-gray-500 mt-1">
                    {sst.key_count} keys {sst.has_tombstones && '(with tombstones)'}
                  </div>
                </motion.div>
              ))
            )}

            <div className="mt-3 pt-3 border-t border-gray-200">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Total Disk</span>
                <span className="font-semibold text-gray-900">
                  {formatBytes(storage.total_disk_bytes)}
                </span>
              </div>
            </div>
          </div>
        </motion.div>

        {/* WAL */}
        <motion.div
          className="p-4 bg-gradient-to-br from-purple-50 to-indigo-50 rounded-lg border border-purple-200"
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <div className="flex items-center gap-2 mb-3">
            <FileText className="w-5 h-5 text-purple-600" />
            <h3 className="font-semibold text-gray-900">Write-Ahead Log</h3>
          </div>

          <div className="flex justify-between text-sm">
            <span className="text-gray-600">Log Size</span>
            <span className="font-semibold text-gray-900">
              {formatBytes(storage.wal_size_bytes)}
            </span>
          </div>
        </motion.div>
      </div>
    </div>
  );
};