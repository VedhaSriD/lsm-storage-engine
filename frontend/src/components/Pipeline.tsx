// frontend/src/components/Pipeline.tsx
import React from 'react';
import { motion } from 'framer-motion';
import { ArrowRight } from 'lucide-react';
import { DataFlowParticle, OPERATION_COLORS } from '../types';

interface PipelineProps {
  particles: DataFlowParticle[];
}

export const Pipeline: React.FC<PipelineProps> = ({ particles }) => {
  const stages = [
    { name: 'User Input', description: 'Data Entry', color: '#1e293b' },
    { name: 'WAL', description: 'Write Ahead Log', color: '#0ea5e9' },
    { name: 'MemTable', description: 'In-Memory Buffer', color: '#06b6d4' },
    { name: 'SSTable', description: 'Disk Storage', color: '#14b8a6' }
  ];

  return (
    <div className="bg-white rounded-lg border border-gray-100 shadow-sm p-8">
      <h2 className="text-xl font-bold text-gray-900 mb-6">Data Flow Pipeline</h2>

      {/* Pipeline visualization */}
      <div className="relative">
        <div className="flex items-center justify-between mb-8">
          {stages.map((stage, idx) => (
            <div key={idx} className="flex flex-col items-center flex-1">
              {/* Stage node */}
              <motion.div
                className="w-20 h-20 rounded-lg border-2 flex items-center justify-center relative cursor-pointer hover:shadow-lg transition-shadow"
                style={{
                  borderColor: stage.color,
                  backgroundColor: `${stage.color}10`
                }}
                whileHover={{ scale: 1.05 }}
              >
                <div className="text-center">
                  <div className="text-xs font-bold text-gray-900">{stage.name}</div>
                  <div className="text-xs text-gray-600">{stage.description}</div>
                </div>
              </motion.div>

              {/* Arrow */}
              {idx < stages.length - 1 && (
                <div className="flex-1 h-1 bg-gradient-to-r from-accent-blue via-secondary-500 to-accent-teal mx-2 mt-8" />
              )}
            </div>
          ))}
        </div>

        {/* Data particles */}
        <div className="relative h-32 bg-gradient-to-r from-blue-50 via-cyan-50 to-teal-50 rounded-lg border-2 border-dashed border-gray-200 p-4 overflow-hidden">
          <div className="absolute inset-0 flex items-center">
            {particles.map((particle) => (
              <motion.div
                key={particle.id}
                className="absolute w-8 h-8 rounded-full flex items-center justify-center text-white text-xs font-bold shadow-lg"
                style={{
                  backgroundColor: OPERATION_COLORS[particle.operation],
                  left: `${particle.position}%`
                }}
                initial={{ left: '0%', opacity: 0 }}
                animate={{ left: `${particle.position}%`, opacity: 1 }}
                exit={{ opacity: 0 }}
                transition={{ duration: 0.1 }}
              >
                {particle.operation[0]}
              </motion.div>
            ))}
          </div>

          <div className="relative h-full flex items-center justify-between text-xs text-gray-600 font-medium px-2">
            <span>Input</span>
            <span>WAL</span>
            <span>Memory</span>
            <span>Disk</span>
          </div>
        </div>

        {/* Legend */}
        <div className="mt-4 grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#0ea5e9' }}></div>
            <span className="text-xs text-gray-600">PUT (Blue)</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#10b981' }}></div>
            <span className="text-xs text-gray-600">GET (Green)</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#ef4444' }}></div>
            <span className="text-xs text-gray-600">DELETE (Red)</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#f59e0b' }}></div>
            <span className="text-xs text-gray-600">FLUSH (Yellow)</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#a78bfa' }}></div>
            <span className="text-xs text-gray-600">COMPACT (Purple)</span>
          </div>
        </div>
      </div>
    </div>
  );
};