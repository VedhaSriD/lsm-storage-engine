// frontend/src/components/Header.tsx
import React from 'react';
import { Database, Zap } from 'lucide-react';

interface HeaderProps {
  isLive?: boolean;
}

export const Header: React.FC<HeaderProps> = ({ isLive = true }) => {
  return (
    <header className="bg-white border-b border-gray-100 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="py-4 flex items-center justify-between">
          {/* Logo and Title */}
          <div className="flex items-center gap-3">
            <div className="p-2 bg-gradient-to-br from-accent-blue to-secondary-500 rounded-lg">
              <Database className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">LSM Storage Engine</h1>
              <p className="text-sm text-gray-500">Real-time Data Flow Visualizer</p>
            </div>
          </div>

          {/* Live Indicator */}
          <div className="flex items-center gap-2">
            {isLive && (
              <div className="flex items-center gap-2 px-3 py-1 bg-green-50 rounded-full border border-green-200">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-sm font-medium text-green-700">Live</span>
              </div>
            )}
            <div className="flex items-center gap-1 text-gray-600">
              <Zap className="w-4 h-4" />
              <span className="text-sm">Operational</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};