// frontend/src/hooks/useEngine.ts
import { useState, useCallback, useEffect, useRef } from 'react';
import axios from 'axios';
import {
  OperationType,
  OperationRequest,
  OperationResponse,
  EngineStatus,
  DataFlowParticle,
  OperationLogEntry
} from '../types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const useEngine = () => {
  const [status, setStatus] = useState<EngineStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [particles, setParticles] = useState<DataFlowParticle[]>([]);
  const particleIdRef = useRef(0);

  // Fetch engine status
  const fetchStatus = useCallback(async () => {
    try {
      setError(null);
      const response = await axios.get<EngineStatus>(`${API_URL}/status`);
      setStatus(response.data);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to fetch status';
      setError(message);
      console.error('Fetch status error:', err);
    }
  }, []);

  // Execute operation
  const executeOperation = useCallback(
    async (operation: OperationType, key: string, value?: string) => {
      try {
        setLoading(true);
        setError(null);

        const request: OperationRequest = {
          operation,
          key,
          value
        };

        // Add particle animation
        const particleId = `${particleIdRef.current++}`;
        setParticles(prev => [...prev, {
          id: particleId,
          key,
          operation,
          position: 0,
          timestamp: Date.now()
        }]);

        const response = await axios.post<OperationResponse>(
          `${API_URL}/operation`,
          request
        );

        // Animate particle across pipeline
        let position = 0;
        const animationInterval = setInterval(() => {
          position += 2;
          if (position >= 100) {
            clearInterval(animationInterval);
            setParticles(prev => prev.filter(p => p.id !== particleId));
          } else {
            setParticles(prev =>
              prev.map(p =>
                p.id === particleId ? { ...p, position } : p
              )
            );
          }
        }, 30);

        // Refresh status
        await fetchStatus();

        setLoading(false);
        return response.data;
      } catch (err) {
        const message = err instanceof Error ? err.message : 'Operation failed';
        setError(message);
        console.error('Operation error:', err);
        setLoading(false);
        throw err;
      }
    },
    [fetchStatus]
  );

  // Flush operation
  const flush = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);

      const response = await axios.post(`${API_URL}/flush`);
      await fetchStatus();
      setLoading(false);
      return response.data;
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Flush failed';
      setError(message);
      setLoading(false);
      throw err;
    }
  }, [fetchStatus]);

  // Compact operation
  const compact = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);

      const response = await axios.post(`${API_URL}/compact`);
      await fetchStatus();
      setLoading(false);
      return response.data;
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Compact failed';
      setError(message);
      setLoading(false);
      throw err;
    }
  }, [fetchStatus]);

  // Initial fetch
  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 2000);
    return () => clearInterval(interval);
  }, [fetchStatus]);

  return {
    status,
    loading,
    error,
    particles,
    executeOperation,
    flush,
    compact,
    refetch: fetchStatus
  };
};