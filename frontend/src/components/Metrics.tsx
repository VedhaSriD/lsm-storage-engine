// frontend/src/components/Metrics.tsx
import React from 'react';
import { motion } from 'framer-motion';
import { BarChart3, Zap, Clock, Database } from 'lucide-react';
import { EngineMetrics } from '../types';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface MetricsProps {
  metrics: EngineMetrics | null;
}

export const Metrics: React.FC<MetricsProps> = ({ metrics }) => {
  if (!metrics) {
    return (
      <div className="bg-white rounded-lg border border-gray-100 shadow-sm p-6 h-full flex items-center justify-center">
        <p className="text-gray-500">Loading metrics...</p>
      </div>
    );
  }

  const formatUptime = (seconds: number): string => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = Math.floor(seconds % 60);
    return `${hours}h ${minutes}m ${secs}s`;
  };

  const formatBytes = (bytes: number): string => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
  };

  const memoryUsagePercent = (metrics.memory_used_bytes / metrics.memory_total_bytes) * 100;

  // Sample data for latency chart
  const latencyData = [
    { name: 'PUT', latency: metrics.avg_put_latency_ms },
    { name: 'GET', latency: metrics.avg_get_latency_ms }
  ];

  return (
    <div className="bg-white rounded-lg border border-gray-100 shadow-sm p-6 h-full">
      <h2 className="text-lg font-bold text-gray-900 mb-6">Real-time Metrics</h2>

      <div className="space-y-6">
        {/* Operation Counter */}
        <motion.div
          className="grid grid-cols-3 gap-3"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          <div className="p-3 bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg border border-blue-200">
            <div className="text-xs text-blue-600 font-medium">PUTs</div>
            <motion.div
              className="text-2xl font-bold text-blue-900"
              key={metrics.total_puts}
              initial={{ scale: 0.8 }}
              animate={{ scale: 1 }}
            >
              {metrics.total_puts.toLocaleString()}
            </motion.div>
          </div>

          <div className="p-3 bg-gradient-to-br from-green-50 to-green-100 rounded-lg border border-green-200">
            <div className="text-xs text-green-600 font-medium">GETs</div>
            <motion.div
              className="text-2xl font-bold text-green-900"
              key={metrics.total_gets}
              initial={{ scale: 0.8 }}
              animate={{ scale: 1 }}
            >
              {metrics.total_gets.toLocaleString()}
            </motion.div>
          </div>

          <div className="p-3 bg-gradient-to-br from-red-50 to-red-100 rounded-lg border border-red-200">
            <div className="text-xs text-red-600 font-medium">DELETEs</div>
            <motion.div
              className="text-2xl font-bold text-red-900"
              key={metrics.total_deletes}
              initial={{ scale: 0.8 }}
              animate={{ scale: 1 }}
            >
              {metrics.total_deletes.toLocaleString()}
            </motion.div>
          </div>
        </motion.div>

        {/* Maintenance Operations */}
        <motion.div
          className="grid grid-cols-2 gap-3"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.1 }}
        >
          <div className="p-3 bg-gradient-to-br from-yellow-50 to-yellow-100 rounded-lg border border-yellow-200">
            <div className="text-xs text-yellow-600 font-medium">FLUSHes</div>
            <motion.div
              className="text-xl font-bold text-yellow-900"
              key={metrics.total_flushes}
              initial={{ scale: 0.8 }}
              animate={{ scale: 1 }}
            >
              {metrics.total_flushes}
            </motion.div>
          </div>

          <div className="p-3 bg-gradient-to-br from-purple-50 to-purple-100 rounded-lg border border-purple-200">
            <div className="text-xs text-purple-600 font-medium">COMPACTs</div>
            <motion.div
              className="text-xl font-bold text-purple-900"
              key={metrics.total_compactions}
              initial={{ scale: 0.8 }}
              animate={{ scale: 1 }}
            >
              {metrics.total_compactions}
            </motion.div>
          </div>
        </motion.div>

        {/* Latency Chart */}
        <motion.div
          className="p-4 bg-gray-50 rounded-lg border border-gray-200"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          <div className="flex items-center gap-2 mb-3">
            <Clock className="w-4 h-4 text-gray-600" />
            <h3 className="text-sm font-semibold text-gray-900">Average Latency (ms)</h3>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">
                {metrics.avg_put_latency_ms.toFixed(2)}
              </div>
              <div className="text-xs text-gray-600">PUT</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">
                {metrics.avg_get_latency_ms.toFixed(2)}
              </div>
              <div className="text-xs text-gray-600">GET</div>
            </div>
          </div>
        </motion.div>

        {/* Memory Usage */}
        <motion.div
          className="p-4 bg-gray-50 rounded-lg border border-gray-200"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
        >
          <div className="flex items-center gap-2 mb-3">
            <Database className="w-4 h-4 text-gray-600" />
            <h3 className="text-sm font-semibold text-gray-900">Memory Usage</h3>
          </div>

          <div className="w-full h-3 bg-gray-300 rounded-full overflow-hidden mb-2">
            <motion.div
              className="h-full bg-gradient-to-r from-accent-blue to-secondary-500"
              initial={{ width: 0 }}
              animate={{ width: `${memoryUsagePercent}%` }}
              transition={{ duration: 0.5 }}
            />
          </div>

          <div className="text-xs text-gray-600">
            {formatBytes(metrics.memory_used_bytes)} / {formatBytes(metrics.memory_total_bytes)} ({memoryUsagePercent.toFixed(1)}%)
          </div>
        </motion.div>

        {/* Uptime */}
        <motion.div
          className="p-4 bg-gray-50 rounded-lg border border-gray-200"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.4 }}
        >
          <div className="flex items-center gap-2 mb-2">
            <Zap className="w-4 h-4 text-gray-600" />
            <h3 className="text-sm font-semibold text-gray-900">Uptime</h3>
          </div>
          <div className="text-lg font-bold text-gray-900">
            {formatUptime(metrics.uptime_seconds)}
          </div>
        </motion.div>
      </div>
    </div>
  );
};