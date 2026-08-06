// frontend/src/components/OperationLog.tsx
import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Check, AlertCircle, Clock, Trash2 } from 'lucide-react';
import { OperationLogEntry, OPERATION_COLORS } from '../types';

interface OperationLogProps {
  logs: OperationLogEntry[];
}

export const OperationLog: React.FC<OperationLogProps> = ({ logs }) => {
  const getStatusIcon = (status: string) => {
    if (status.includes('Success') || status === 'Found' || status === 'Deleted') {
      return <Check className="w-4 h-4 text-green-600" />;
    }
    if (status.includes('Error')) {
      return <AlertCircle className="w-4 h-4 text-red-600" />;
    }
    return <Clock className="w-4 h-4 text-blue-600" />;
  };

  const formatTime = (isoString: string): string => {
    try {
      const date = new Date(isoString);
      return date.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        hour12: true
      });
    } catch {
      return isoString;
    }
  };

  return (
    <div className="bg-white rounded-lg border border-gray-100 shadow-sm p-6">
      <h2 className="text-lg font-bold text-gray-900 mb-4">Operation History</h2>

      <div className="space-y-2 max-h-96 overflow-y-auto">
        <AnimatePresence>
          {logs.length === 0 ? (
            <p className="text-center text-gray-500 py-8">No operations yet</p>
          ) : (
            logs
              .slice()
              .reverse()
              .map((log, idx) => (
                <motion.div
                  key={`${log.timestamp}-${idx}`}
                  className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg border border-gray-200 hover:shadow-md transition-shadow"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  transition={{ duration: 0.3 }}
                >
                  {/* Status Icon */}
                  <div className="mt-1">
                    {getStatusIcon(log.status)}
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between gap-2 mb-1">
                      <div className="flex items-center gap-2">
                        <span
                          className="inline-block w-2 h-2 rounded-full"
                          style={{ backgroundColor: OPERATION_COLORS[log.operation] }}
                        ></span>
                        <span className="font-semibold text-gray-900 text-sm">
                          {log.operation}
                        </span>
                        {log.key !== '-' && (
                          <code className="text-xs bg-gray-200 px-2 py-0.5 rounded text-gray-700">
                            {log.key}
                          </code>
                        )}
                      </div>
                      <span className="text-xs text-gray-500">
                        {formatTime(log.timestamp)}
                      </span>
                    </div>

                    <p className="text-xs text-gray-600 mb-1">{log.details}</p>

                    <div className="flex items-center justify-between">
                      <span className="text-xs text-gray-500 bg-white px-2 py-1 rounded">
                        {log.status}
                      </span>
                      <span className="text-xs font-medium text-blue-600">
                        {log.latency_ms.toFixed(2)}ms
                      </span>
                    </div>
                  </div>
                </motion.div>
              ))
          )}
        </AnimatePresence>
      </div>

      {logs.length > 0 && (
        <div className="mt-4 pt-4 border-t border-gray-200 text-xs text-gray-500 text-center">
          Showing last {Math.min(logs.length, 100)} operations
        </div>
      )}
    </div>
  );
};