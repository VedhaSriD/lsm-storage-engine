// frontend/src/components/OperationForm.tsx
import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Send, AlertCircle } from 'lucide-react';
import { OperationType } from '../types';

interface OperationFormProps {
  onSubmit: (operation: OperationType, key: string, value?: string) => Promise<void>;
  loading: boolean;
  error: string | null;
}

export const OperationForm: React.FC<OperationFormProps> = ({
  onSubmit,
  loading,
  error
}) => {
  const [operation, setOperation] = useState<OperationType>('PUT');
  const [key, setKey] = useState('');
  const [value, setValue] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!key.trim()) return;

    try {
      await onSubmit(operation, key, value || undefined);
      setKey('');
      setValue('');
    } catch (err) {
      console.error('Submit error:', err);
    }
  };

  const operations: OperationType[] = ['PUT', 'GET', 'DELETE'];
  const operationColors: Record<OperationType, string> = {
    PUT: '#0ea5e9',
    GET: '#10b981',
    DELETE: '#ef4444',
    FLUSH: '#f59e0b',
    COMPACT: '#a78bfa',
    STATUS: '#6366f1'
  };

  return (
    <div className="bg-white rounded-lg border border-gray-100 shadow-sm p-6">
      <h2 className="text-lg font-bold text-gray-900 mb-6">Execute Operation</h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Operation Type */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Operation Type
          </label>
          <div className="grid grid-cols-3 gap-3">
            {operations.map((op) => (
              <motion.button
                key={op}
                type="button"
                onClick={() => setOperation(op)}
                className={`py-2 px-4 rounded-lg font-medium text-sm transition-all ${
                  operation === op
                    ? 'text-white shadow-lg'
                    : 'text-gray-700 bg-gray-50 hover:bg-gray-100'
                }`}
                style={
                  operation === op
                    ? { backgroundColor: operationColors[op] }
                    : {}
                }
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                {op}
              </motion.button>
            ))}
          </div>
        </div>

        {/* Key Input */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Key
          </label>
          <input
            type="text"
            value={key}
            onChange={(e) => setKey(e.target.value)}
            placeholder="Enter key (e.g., user:1001)"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent-blue focus:border-transparent"
            disabled={loading}
          />
        </div>

        {/* Value Input */}
        {operation === 'PUT' && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
          >
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Value
            </label>
            <input
              type="text"
              value={value}
              onChange={(e) => setValue(e.target.value)}
              placeholder="Enter value (e.g., Alice)"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent-blue focus:border-transparent"
              disabled={loading}
            />
          </motion.div>
        )}

        {/* Error Message */}
        {error && (
          <motion.div
            className="flex items-center gap-2 p-3 bg-red-50 border border-red-200 rounded-lg"
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <AlertCircle className="w-4 h-4 text-red-500" />
            <span className="text-sm text-red-700">{error}</span>
          </motion.div>
        )}

        {/* Submit Button */}
        <motion.button
          type="submit"
          disabled={loading || !key.trim() || (operation === 'PUT' && !value.trim())}
          className="w-full py-3 px-4 bg-gradient-to-r from-accent-blue to-secondary-500 text-white font-semibold rounded-lg hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center gap-2"
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
        >
          <Send className="w-4 h-4" />
          {loading ? 'Executing...' : 'Execute'}
        </motion.button>
      </form>
    </div>
  );
};