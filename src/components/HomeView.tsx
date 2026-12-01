import React, { useState } from 'react';
import { ArrowRight, ShieldCheck, Activity, Layers, Database } from 'lucide-react';
import type { AppPage, ModelInfo } from '../types/nids';

interface HomeViewProps {
  modelInfo: ModelInfo | null;
  loading: boolean;
  onNavigate: (page: AppPage) => void;
}

export const HomeView: React.FC<HomeViewProps> = ({
  modelInfo,
  loading,
  onNavigate,
}) => {
  const [imgError, setImgError] = useState(false);

  const acc = modelInfo ? (modelInfo.optimized.metrics.accuracy * 100).toFixed(2) : '99.94';
  const rec = modelInfo ? (modelInfo.optimized.metrics.recall * 100).toFixed(2) : '99.96';
  const f1 = modelInfo ? (modelInfo.optimized.metrics.f1 * 100).toFixed(2) : '99.87';
  const totalFlows = modelInfo ? modelInfo.dataset.total_rows.toLocaleString() : '565,018';

  const labelEntries = modelInfo
    ? Object.entries(modelInfo.dataset.label_distribution).sort((a, b) => b[1] - a[1])
    : [];

  return (
    <div className="space-y-12">
      {/* Hero Split */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-stretch">
        <div className="lg:col-span-6 flex flex-col justify-between bg-white border border-slate-200 rounded-xl p-8">
          <div className="space-y-5">
            <div className="text-xs font-medium text-slate-500 flex flex-wrap items-center gap-2">
              <span>CICIDS-2017 Benchmark</span>
              <span aria-hidden="true">·</span>
              <span>78 Traffic Flow Features</span>
              <span aria-hidden="true">·</span>
              <span>Hyper-Heuristic XGBoost</span>
            </div>

            <h1 className="text-3xl sm:text-4xl font-bold tracking-tight text-slate-900 leading-[1.15] text-balance">
              High-precision network intrusion detection across DDoS, Botnet, and Web Attacks.
            </h1>

            <p className="text-base text-slate-600 leading-relaxed max-w-xl">
              FlowSentry IDS runs the trained Hyper-Heuristic Optimized XGBoost classifier
              from the CICIDS-2017 pipeline. Inspect individual 78-feature flow records or upload
              packet-capture CSV exports to score traffic with calibrated attack probabilities.
            </p>
          </div>

          <div className="pt-8 flex flex-wrap items-center gap-4">
            <button
              type="button"
              onClick={() => onNavigate('analyze')}
              className="inline-flex items-center gap-2 px-5 py-2.5 bg-blue-700 hover:bg-blue-800 text-white text-sm font-medium rounded-lg transition-colors cursor-pointer whitespace-nowrap shrink-0"
            >
              <span>Analyze Network Traffic</span>
              <ArrowRight className="w-4 h-4" />
            </button>

            <button
              type="button"
              onClick={() => onNavigate('about')}
              className="inline-flex items-center gap-2 px-4 py-2.5 bg-white border border-slate-300 hover:bg-slate-50 text-slate-800 text-sm font-medium rounded-lg transition-colors cursor-pointer whitespace-nowrap shrink-0"
            >
              <span>Inspect Model Architecture</span>
            </button>
          </div>
        </div>

        <div className="lg:col-span-6 bg-white border border-slate-200 rounded-xl overflow-hidden min-h-[280px]">
          {!imgError ? (
            <img
              src="/src/assets/images/network_flow_inspection_hero_1796138842697.jpg"
              alt="Isometric enterprise network traffic flow inspection architecture"
              referrerPolicy="no-referrer"
              onError={() => setImgError(true)}
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full min-h-[280px] bg-gradient-to-br from-slate-100 via-blue-50 to-slate-200 flex flex-col items-center justify-center p-8 text-center">
              <ShieldCheck className="w-12 h-12 text-blue-700 mb-3" />
              <p className="text-sm font-semibold text-slate-800">
                Enterprise Flow Inspection Gateway
              </p>
              <p className="text-xs text-slate-500 mt-1">
                78-feature CICIDS-2017 packet telemetry classifier
              </p>
            </div>
          )}
        </div>
      </section>

      {/* 4-Column KPI Strip */}
      <section className="grid grid-cols-2 lg:grid-cols-4 bg-white border border-slate-200 rounded-xl divide-y lg:divide-y-0 lg:divide-x divide-slate-200">
        <div className="p-6">
          <div className="text-xs font-medium text-slate-500">Test Accuracy</div>
          <div className="mt-2 text-2xl sm:text-3xl font-semibold font-mono tabular-nums text-slate-900">
            {loading ? '—' : `${acc}%`}
          </div>
          <div className="mt-1 text-xs text-slate-500">113,004 held-out flows</div>
        </div>
        <div className="p-6">
          <div className="text-xs font-medium text-slate-500">Attack Recall</div>
          <div className="mt-2 text-2xl sm:text-3xl font-semibold font-mono tabular-nums text-emerald-700">
            {loading ? '—' : `${rec}%`}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            {modelInfo
              ? `${(modelInfo.optimized.metrics.confusion_matrix[1]?.[1] ?? 0).toLocaleString()} of ${(
                  (modelInfo.optimized.metrics.confusion_matrix[1]?.[0] ?? 0) +
                  (modelInfo.optimized.metrics.confusion_matrix[1]?.[1] ?? 0)
                ).toLocaleString()} detected`
              : 'Held-out attack detection rate'}
          </div>
        </div>
        <div className="p-6">
          <div className="text-xs font-medium text-slate-500">Attack F1-Score</div>
          <div className="mt-2 text-2xl sm:text-3xl font-semibold font-mono tabular-nums text-slate-900">
            {loading ? '—' : `${f1}%`}
          </div>
          <div className="mt-1 text-xs text-slate-500">Hyper-heuristic tuned</div>
        </div>
        <div className="p-6">
          <div className="text-xs font-medium text-slate-500">Training Corpus</div>
          <div className="mt-2 text-2xl sm:text-3xl font-semibold font-mono tabular-nums text-slate-900">
            {loading ? '—' : totalFlows}
          </div>
          <div className="mt-1 text-xs text-slate-500">Deduplicated CICIDS-2017 rows</div>
        </div>
      </section>

      {/* Pipeline Workflow */}
      <section className="space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
          <div>
            <h2 className="text-xl font-semibold text-slate-900">
              Verified Notebook-to-Production Pipeline
            </h2>
            <p className="text-sm text-slate-600 mt-1">
              Every prediction uses the exact preprocessing, feature ordering, and joblib model artifact from the source notebook.
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-semibold text-blue-700">01</span>
              <Database className="w-4 h-4 text-slate-400" />
            </div>
            <h3 className="text-base font-semibold text-slate-900">
              Exact Flow Sanitization
            </h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              Column headers are stripped of whitespace, infinite rates are converted to NaN and
              filtered, and all 78 numeric CICIDS-2017 flow attributes are aligned in strict training order.
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-semibold text-blue-700">02</span>
              <Layers className="w-4 h-4 text-slate-400" />
            </div>
            <h3 className="text-base font-semibold text-slate-900">
              Hyper-Heuristic XGBoost
            </h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              Four low-level heuristics tune tree depth, learning rate, estimator count, and feature
              subsampling with class-imbalance compensation (<span className="font-mono">scale_pos_weight = 3.28</span>).
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-semibold text-blue-700">03</span>
              <Activity className="w-4 h-4 text-slate-400" />
            </div>
            <h3 className="text-base font-semibold text-slate-900">
              Actionable Threat Reporting
            </h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              Outputs binary classification (<span className="font-mono">BENIGN</span> / <span className="font-mono">ATTACK</span>),
              calibrated probabilities, feature deviation signals, and exportable CSV/JSON audit logs.
            </p>
          </div>
        </div>
      </section>

      {/* Dataset Composition Table */}
      <section className="bg-white border border-slate-200 rounded-xl overflow-hidden">
        <div className="px-6 py-5 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">
              CICIDS-2017 Multi-Capture Corpus Composition
            </h2>
            <p className="text-sm text-slate-600 mt-0.5">
              Combined from Thursday WebAttacks, Friday Afternoon DDoS, and Friday Morning Botnet captures.
            </p>
          </div>
          <button
            type="button"
            onClick={() => onNavigate('analyze')}
            className="text-sm font-medium text-blue-700 hover:text-blue-800 whitespace-nowrap shrink-0 cursor-pointer"
          >
            Test with held-out samples →
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 text-xs font-medium text-slate-500 border-b border-slate-200">
              <tr>
                <th className="py-3 px-6">Traffic Class</th>
                <th className="py-3 px-6">Binary Target</th>
                <th className="py-3 px-6 text-right">Cleaned Records</th>
                <th className="py-3 px-6 text-right">Share of Dataset</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {loading ? (
                <tr>
                  <td colSpan={4} className="py-8 text-center text-slate-500">
                    Loading dataset composition from backend…
                  </td>
                </tr>
              ) : (
                labelEntries.map(([label, count]) => {
                  const cleanLabel = label.replace(/ï¿½/g, '-');
                  const isBenign = cleanLabel === 'BENIGN';
                  const share = modelInfo
                    ? ((count / modelInfo.dataset.total_rows) * 100).toFixed(2)
                    : '0.00';
                  return (
                    <tr key={label} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3 px-6 font-medium text-slate-900">{cleanLabel}</td>
                      <td className="py-3 px-6">
                        <span
                          className={`text-xs font-mono font-semibold ${
                            isBenign ? 'text-emerald-700' : 'text-red-700'
                          }`}
                        >
                          {isBenign ? '0 · BENIGN' : '1 · ATTACK'}
                        </span>
                      </td>
                      <td className="py-3 px-6 text-right font-mono tabular-nums text-slate-700">
                        {count.toLocaleString()}
                      </td>
                      <td className="py-3 px-6 text-right font-mono tabular-nums text-slate-600">
                        {share}%
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
};
