import { useEffect, useState } from 'react';
import {
  Activity,
  BarChart3,
  FileSearch,
  Info,
  LayoutDashboard,
  Menu,
  Shield,
  X,
} from 'lucide-react';
import {
  fetchDashboard,
  fetchFeatures,
  fetchModelComparison,
  fetchModelMetrics,
  fetchOptimizationResults,
  fetchSamples,
} from './services/api';
import type {
  BatchPredictionResult,
  DashboardData,
  FeatureSchemaItem,
  ModelComparisonResponse,
  ModelMetricsResponse,
  NavPage,
  OptimizationResultsResponse,
  PredictionHistoryEntry,
  SampleFlow,
  SinglePredictionResult,
} from './types/nids';
import { DashboardPage } from './pages/DashboardPage';
import { DetectionPage } from './pages/DetectionPage';
import { ResultsPage } from './pages/ResultsPage';
import { EvaluationPage } from './pages/EvaluationPage';
import { AboutPage } from './pages/AboutPage';

const HISTORY_KEY = 'cybersentinel_multiclass_history_v1';

const NAV_ITEMS: Array<{ id: NavPage; label: string; icon: React.ComponentType<{ className?: string }> }> = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'detect', label: 'Traffic Detection', icon: Activity },
  { id: 'results', label: 'Prediction Results', icon: FileSearch },
  { id: 'evaluation', label: 'Model Evaluation', icon: BarChart3 },
  { id: 'about', label: 'About Project', icon: Info },
];

export default function App() {
  const [page, setPage] = useState<NavPage>('dashboard');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [features, setFeatures] = useState<FeatureSchemaItem[]>([]);
  const [samples, setSamples] = useState<SampleFlow[]>([]);
  const [metrics, setMetrics] = useState<ModelMetricsResponse | null>(null);
  const [comparison, setComparison] = useState<ModelComparisonResponse | null>(null);
  const [optimization, setOptimization] = useState<OptimizationResultsResponse | null>(null);

  const [loading, setLoading] = useState(true);
  const [backendError, setBackendError] = useState<string | null>(null);

  const [history, setHistory] = useState<PredictionHistoryEntry[]>(() => {
    try {
      const raw = localStorage.getItem(HISTORY_KEY);
      return raw ? (JSON.parse(raw) as PredictionHistoryEntry[]) : [];
    } catch {
      return [];
    }
  });
  const [activeEntryId, setActiveEntryId] = useState<string | null>(() => {
    try {
      const raw = localStorage.getItem(HISTORY_KEY);
      const parsed = raw ? (JSON.parse(raw) as PredictionHistoryEntry[]) : [];
      return parsed[0]?.id ?? null;
    } catch {
      return null;
    }
  });

  useEffect(() => {
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(history.slice(0, 30)));
    } catch {
      // Ignore storage limit
    }
  }, [history]);

  useEffect(() => {
    let active = true;
    async function loadAll() {
      setLoading(true);
      setBackendError(null);
      try {
        const [dashRes, featRes, sampRes, metRes, cmpRes, optRes] = await Promise.all([
          fetchDashboard(),
          fetchFeatures(),
          fetchSamples(),
          fetchModelMetrics(),
          fetchModelComparison(),
          fetchOptimizationResults(),
        ]);
        if (!active) return;
        setDashboard(dashRes);
        setFeatures(featRes.features);
        setSamples(sampRes.samples);
        setMetrics(metRes);
        setComparison(cmpRes);
        setOptimization(optRes);
      } catch (err) {
        if (!active) return;
        setBackendError(
          err instanceof Error ? err.message : 'Failed to connect to FastAPI backend.'
        );
      } finally {
        if (active) setLoading(false);
      }
    }
    loadAll();
    return () => {
      active = false;
    };
  }, []);

  const navigate = (next: NavPage) => {
    setPage(next);
    setSidebarOpen(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSinglePrediction = (result: SinglePredictionResult, label: string) => {
    const entry: PredictionHistoryEntry = {
      id: `${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
      timestamp: new Date().toISOString(),
      mode: 'single',
      label,
      predictedClass: result.predicted_class,
      isAttack: result.is_attack,
      confidence: result.confidence,
      rowCount: 1,
      attackCount: result.is_attack ? 1 : 0,
      benignCount: result.is_attack ? 0 : 1,
      modelUsed: result.model_used,
      singleResult: result,
    };
    setHistory((prev) => [entry, ...prev].slice(0, 30));
    setActiveEntryId(entry.id);
    navigate('results');
  };

  const handleBatchPrediction = (result: BatchPredictionResult) => {
    const entry: PredictionHistoryEntry = {
      id: `${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
      timestamp: new Date().toISOString(),
      mode: 'batch',
      label: result.filename,
      predictedClass:
        result.summary.attack_count > 0
          ? `${result.summary.attack_count} ATTACKS`
          : 'ALL BENIGN',
      isAttack: result.summary.attack_count > 0,
      confidence: 1 - result.summary.attack_rate,
      rowCount: result.summary.valid_rows,
      attackCount: result.summary.attack_count,
      benignCount: result.summary.benign_count,
      modelUsed: result.model_used,
      batchResult: result,
    };
    setHistory((prev) => [entry, ...prev].slice(0, 30));
    setActiveEntryId(entry.id);
    navigate('results');
  };

  const currentNavLabel = NAV_ITEMS.find((n) => n.id === page)?.label ?? 'Dashboard';

  return (
    <div className="min-h-screen bg-[#070B14] text-slate-100 flex">
      {/* Sidebar Navigation (Desktop) */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-col lg:fixed lg:inset-y-0 bg-[#0B1120] border-r border-slate-800/90 z-30">
        <div className="h-16 px-6 flex items-center gap-3 border-b border-slate-800/90">
          <Shield className="w-5 h-5 text-cyan-400 shrink-0" />
          <span className="font-display font-bold text-base tracking-tight text-slate-50 whitespace-nowrap">
            CyberSentinel IDS
          </span>
        </div>

        <nav className="flex-1 px-3 py-5 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = page === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => navigate(item.id)}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium transition-colors whitespace-nowrap cursor-pointer ${
                  active
                    ? 'bg-cyan-500/15 text-cyan-300 border border-cyan-500/30'
                    : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60 border border-transparent'
                }`}
              >
                <Icon className={`w-4 h-4 shrink-0 ${active ? 'text-cyan-400' : 'text-slate-500'}`} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="p-4 border-t border-slate-800/90 text-xs text-slate-400 space-y-1">
          <div className="font-medium text-slate-300">CICIDS2017 · 15 Classes</div>
          <div>XGBoost + H1–H4 Search</div>
          <a
            href="/docs"
            target="_blank"
            rel="noreferrer"
            className="inline-block text-cyan-400 hover:text-cyan-300 pt-1"
          >
            FastAPI Swagger Docs →
          </a>
        </div>
      </aside>

      {/* Mobile Sidebar Overlay */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-40 lg:hidden flex">
          <div
            className="fixed inset-0 bg-black/60"
            onClick={() => setSidebarOpen(false)}
          />
          <aside className="relative w-64 max-w-[80vw] bg-[#0B1120] border-r border-slate-800 flex flex-col z-50">
            <div className="h-16 px-5 flex items-center justify-between border-b border-slate-800">
              <div className="flex items-center gap-2.5">
                <Shield className="w-5 h-5 text-cyan-400" />
                <span className="font-display font-bold text-base text-slate-50">
                  CyberSentinel IDS
                </span>
              </div>
              <button
                type="button"
                onClick={() => setSidebarOpen(false)}
                className="p-1.5 text-slate-400 hover:text-slate-100 cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <nav className="flex-1 p-3 space-y-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const active = page === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => navigate(item.id)}
                    className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium ${
                      active
                        ? 'bg-cyan-500/15 text-cyan-300'
                        : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60'
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </nav>
          </aside>
        </div>
      )}

      {/* Main Content Shell */}
      <div className="flex-1 lg:pl-64 flex flex-col min-w-0">
        {/* Top Breadcrumb Bar */}
        <header className="sticky top-0 z-20 h-16 bg-[#070B14]/90 backdrop-blur border-b border-slate-800/90 px-4 sm:px-8 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open navigation menu"
              className="lg:hidden p-2 text-slate-300 hover:bg-slate-800 rounded-lg cursor-pointer"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="flex items-center gap-2 text-sm truncate">
              <span className="text-slate-500 hidden sm:inline">CyberSentinel IDS</span>
              <span className="text-slate-600 hidden sm:inline">/</span>
              <span className="font-semibold text-slate-100 truncate">{currentNavLabel}</span>
            </div>
          </div>

          <button
            type="button"
            onClick={() => navigate('detect')}
            className="px-4 py-2 bg-cyan-500 hover:bg-cyan-400 text-slate-950 text-xs font-semibold rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            Classify Traffic
          </button>
        </header>

        <main className="flex-1 px-4 sm:px-8 py-6 max-w-[1400px] w-full mx-auto">
          {backendError && (
            <div
              role="alert"
              className="mb-6 p-4 bg-red-950/60 border border-red-800 rounded-xl text-sm text-red-200"
            >
              Backend connection error: {backendError}
            </div>
          )}

          {page === 'dashboard' && (
            <DashboardPage
              data={dashboard}
              loading={loading}
              history={history}
              onNavigate={navigate}
            />
          )}

          {page === 'detect' && (
            <DetectionPage
              features={features}
              samples={samples}
              onSinglePrediction={handleSinglePrediction}
              onBatchPrediction={handleBatchPrediction}
            />
          )}

          {page === 'results' && (
            <ResultsPage
              history={history}
              activeEntryId={activeEntryId}
              onSelectEntry={(id) => setActiveEntryId(id)}
              onClearHistory={() => {
                setHistory([]);
                setActiveEntryId(null);
              }}
              onNavigate={navigate}
            />
          )}

          {page === 'evaluation' && (
            <EvaluationPage
              metrics={metrics}
              comparison={comparison}
              optimization={optimization}
              loading={loading}
            />
          )}

          {page === 'about' && <AboutPage />}
        </main>
      </div>
    </div>
  );
}
