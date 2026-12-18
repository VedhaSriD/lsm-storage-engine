// frontend/src/App.tsx
import { Header } from './components/Header';
import { Pipeline } from './components/Pipeline';
import { OperationForm } from './components/OperationsForm';
import { StorageMap } from './components/StorageMap';
import { Metrics } from './components/Metrics';
import { OperationLog } from './components/OperationLog';
import { useEngine } from './hooks/useEngine';

function App() {
  const {
    status,
    loading,
    error,
    particles,
    executeOperation,
    flush,
    compact
  } = useEngine();

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-cyan-50">
      <Header isLive={true} />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Pipeline Section */}
        <div className="mb-8">
          <Pipeline particles={particles} />
        </div>

        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
          {/* Left: Form */}
          <div className="lg:col-span-1">
            <OperationForm
              onSubmit={async (op, key, val) => { await executeOperation(op, key, val); }}
              loading={loading}
              error={error}
            />

            {/* Action Buttons */}
            <div className="mt-4 space-y-2">
              <button
                onClick={flush}
                disabled={loading}
                className="w-full py-2 px-4 bg-gradient-to-r from-yellow-400 to-yellow-500 text-white font-semibold rounded-lg hover:shadow-lg disabled:opacity-50 transition-all"
              >
                FLUSH MemTable
              </button>
              <button
                onClick={compact}
                disabled={loading}
                className="w-full py-2 px-4 bg-gradient-to-r from-purple-400 to-purple-500 text-white font-semibold rounded-lg hover:shadow-lg disabled:opacity-50 transition-all"
              >
                COMPACT SSTables
              </button>
            </div>
          </div>

          {/* Center: Storage Map */}
          <div className="lg:col-span-1">
            <StorageMap storage={status?.storage_map || null} />
          </div>

          {/* Right: Metrics */}
          <div className="lg:col-span-1">
            <Metrics metrics={status?.metrics || null} />
          </div>
        </div>

        {/* Operation Log */}
        <div>
          <OperationLog logs={status?.operation_log || []} />
        </div>
      </main>
    </div>
  );
}

export default App;