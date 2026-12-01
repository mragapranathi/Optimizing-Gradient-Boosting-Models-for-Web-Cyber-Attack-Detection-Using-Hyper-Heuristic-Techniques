import React from 'react';
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BarChart3,
  Database,
  ShieldCheck,
  ShieldAlert,
} from 'lucide-react';
import { TrafficSplitChart } from '../charts/NidsCharts';
import type { DashboardData, NavPage, PredictionHistoryEntry } from '../types/nids';

interface DashboardPageProps {
  data: DashboardData | null;
  loading: boolean;
  history: PredictionHistoryEntry[];
  onNavigate: (page: NavPage) => void;
}

export const DashboardPage: React.FC<DashboardPageProps> = ({
  data,
  loading,
  history,
  onNavigate,
}) => {
  const detectedAttacks = history.reduce((acc, item) => acc + item.attackCount, 0);
  const totalInspectedFlows = history.reduce((acc, item) => acc + item.rowCount, 0);

  const classEntries = data
    ? Object.entries(data.dataset.cleaned_class_distribution).sort((a, b) => b[1] - a[1])
    : [];

  return (
    <div className="space-y-6">
      {/* Hero Banner */}
      <section className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 sm:p-8 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
        <div className="space-y-3 max-w-3xl">
          <div className="text-xs font-medium text-cyan-400 flex flex-wrap items-center gap-2">
            <span>CICIDS2017 Multiclass Benchmark</span>
            <span aria-hidden="true" className="text-slate-600">·</span>
            <span>{data ? `${data.total_supported_categories} Traffic Classes` : '15 Traffic Classes'}</span>
            <span aria-hidden="true" className="text-slate-600">·</span>
            <span>{data?.selected_model ?? 'Optimized XGBoost (Hyper-Heuristic)'}</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-50 tracking-tight text-balance">
            {data?.project_title ?? 'Intelligent Network Intrusion Detection System'}
          </h1>
          <p className="text-sm text-slate-300 leading-relaxed">
            Multiclass network flow classifier trained on all 8 CICIDS2017 captures to distinguish
            BENIGN traffic from 14 specific cyberattack categories using Hyper-Heuristic Optimized XGBoost.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3 shrink-0">
          <button
            type="button"
            onClick={() => onNavigate('detect')}
            className="inline-flex items-center gap-2 px-5 py-2.5 bg-cyan-500 hover:bg-cyan-400 text-slate-950 text-sm font-semibold rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            <Activity className="w-4 h-4" />
            <span>Detect Network Traffic</span>
            <ArrowRight className="w-4 h-4" />
          </button>
          <button
            type="button"
            onClick={() => onNavigate('evaluation')}
            className="inline-flex items-center gap-2 px-4 py-2.5 bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-200 text-sm font-medium rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            <BarChart3 className="w-4 h-4 text-teal-400" />
            <span>Model Evaluation</span>
          </button>
        </div>
      </section>

      {/* Primary KPI Grid */}
      <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-5">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Supported Categories</span>
            <Database className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="mt-2.5 text-2xl font-bold font-mono tabular-nums text-slate-50">
            {loading || !data ? '—' : `${data.total_attack_categories} Attacks + Benign`}
          </div>
          <div className="mt-1 text-xs text-slate-400">
            {data ? `${data.dataset.selected_feature_count} active flow features` : 'CICIDS2017 schema'}
          </div>
        </div>

        <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-5">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Training Records</span>
            <ShieldCheck className="w-4 h-4 text-teal-400" />
          </div>
          <div className="mt-2.5 text-2xl font-bold font-mono tabular-nums text-slate-50">
            {loading || !data ? '—' : data.dataset.split_counts.train_rows.toLocaleString()}
          </div>
          <div className="mt-1 text-xs text-slate-400">
            {data
              ? `From ${data.dataset.cleaned_total_rows.toLocaleString()} cleaned corpus rows`
              : 'Stratified 60/20/20 split'}
          </div>
        </div>

        <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-5">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Optimized Macro F1</span>
            <BarChart3 className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="mt-2.5 text-2xl font-bold font-mono tabular-nums text-cyan-300">
            {loading || !data ? '—' : `${(data.optimized_summary.macro_f1 * 100).toFixed(2)}%`}
          </div>
          <div className="mt-1 text-xs text-slate-400">
            {data
              ? `Baseline Macro F1: ${(data.baseline_summary.macro_f1 * 100).toFixed(2)}% · Acc: ${(
                  data.optimized_summary.accuracy * 100
                ).toFixed(2)}%`
              : 'Untouched test evaluation'}
          </div>
        </div>

        <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-5">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Session Detected Attacks</span>
            <ShieldAlert className={`w-4 h-4 ${detectedAttacks > 0 ? 'text-red-400' : 'text-slate-500'}`} />
          </div>
          <div
            className={`mt-2.5 text-2xl font-bold font-mono tabular-nums ${
              detectedAttacks > 0 ? 'text-red-400' : 'text-slate-100'
            }`}
          >
            {detectedAttacks.toLocaleString()}
          </div>
          <div className="mt-1 text-xs text-slate-400">
            {totalInspectedFlows > 0
              ? `Across ${totalInspectedFlows.toLocaleString()} inspected flow(s)`
              : 'Run traffic detection to log alerts'}
          </div>
        </div>
      </section>

      {/* Baseline vs Optimized Summary & Traffic Distribution */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 bg-[#0F172A] border border-slate-800 rounded-xl p-6 flex flex-col justify-between">
          <div>
            <h2 className="text-base font-semibold text-slate-100">
              Benign vs. Malicious Corpus Split
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Working stratified training/evaluation corpus ({data ? data.dataset.working_total_rows.toLocaleString() : '—'} rows across 15 classes).
            </p>
          </div>
          {data ? (
            <TrafficSplitChart
              benign={data.traffic_distribution.working.benign}
              malicious={data.traffic_distribution.working.malicious}
            />
          ) : (
            <div className="h-60 flex items-center justify-center text-xs text-slate-500">
              Loading distribution…
            </div>
          )}
          <div className="grid grid-cols-2 gap-3 pt-2 border-t border-slate-800 text-xs">
            <div>
              <span className="text-slate-400">BENIGN (Working)</span>
              <div className="font-mono font-semibold tabular-nums text-emerald-400 mt-0.5">
                {data ? data.traffic_distribution.working.benign.toLocaleString() : '—'}
              </div>
            </div>
            <div>
              <span className="text-slate-400">ATTACK (14 Types)</span>
              <div className="font-mono font-semibold tabular-nums text-red-400 mt-0.5">
                {data ? data.traffic_distribution.working.malicious.toLocaleString() : '—'}
              </div>
            </div>
          </div>
        </div>

        <div className="lg:col-span-7 bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div>
              <h2 className="text-base font-semibold text-slate-100">
                Baseline vs. Hyper-Heuristic Optimized XGBoost
              </h2>
              <p className="text-xs text-slate-400 mt-0.5">
                Evaluated on the untouched 20% stratified test partition.
              </p>
            </div>
            <button
              type="button"
              onClick={() => onNavigate('evaluation')}
              className="text-xs font-medium text-cyan-400 hover:text-cyan-300 cursor-pointer whitespace-nowrap"
            >
              Full evaluation dashboard →
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-2.5 pr-4">Metric</th>
                  <th className="py-2.5 px-4 text-right">Baseline XGBoost</th>
                  <th className="py-2.5 px-4 text-right">Optimized XGBoost</th>
                  <th className="py-2.5 pl-4 text-right">Delta</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/80 text-xs sm:text-sm">
                {data ? (
                  [
                    ['Accuracy', data.baseline_summary.accuracy, data.optimized_summary.accuracy],
                    ['Macro F1-Score', data.baseline_summary.macro_f1, data.optimized_summary.macro_f1],
                    ['Weighted F1-Score', data.baseline_summary.weighted_f1, data.optimized_summary.weighted_f1],
                    ['Macro Precision', data.baseline_summary.precision_macro, data.optimized_summary.precision_macro],
                    ['Macro Recall', data.baseline_summary.recall_macro, data.optimized_summary.recall_macro],
                  ].map(([label, baseVal, optVal]) => {
                    const b = Number(baseVal);
                    const o = Number(optVal);
                    const diff = o - b;
                    return (
                      <tr key={String(label)}>
                        <td className="py-3 pr-4 font-medium text-slate-200">{label}</td>
                        <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-400">
                          {(b * 100).toFixed(3)}%
                        </td>
                        <td className="py-3 px-4 text-right font-mono tabular-nums font-semibold text-cyan-300">
                          {(o * 100).toFixed(3)}%
                        </td>
                        <td
                          className={`py-3 pl-4 text-right font-mono tabular-nums ${
                            diff >= 0 ? 'text-emerald-400' : 'text-amber-400'
                          }`}
                        >
                          {diff >= 0 ? `+${(diff * 100).toFixed(3)}%` : `${(diff * 100).toFixed(3)}%`}
                        </td>
                      </tr>
                    );
                  })
                ) : (
                  <tr>
                    <td colSpan={4} className="py-8 text-center text-slate-500">
                      Loading model comparison…
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {data && (
            <div className="p-3.5 bg-slate-900/80 border border-slate-800 rounded-lg text-xs text-slate-400 leading-relaxed">
              <span className="font-semibold text-slate-200">Sampling Policy: </span>
              {data.dataset.sampling_policy}
            </div>
          )}
        </div>
      </section>

      {/* Full 15-Class Distribution Table */}
      <section className="bg-[#0F172A] border border-slate-800 rounded-xl overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-slate-100">
              Verified CICIDS2017 15-Class Distribution
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Actual sample counts across all 8 cleaned CICIDS2017 CSV captures and working stratified splits.
            </p>
          </div>
          <button
            type="button"
            onClick={() => onNavigate('detect')}
            className="text-xs font-medium text-cyan-400 hover:text-cyan-300 cursor-pointer whitespace-nowrap"
          >
            Test all 15 classes →
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-xs sm:text-sm text-left">
            <thead className="bg-slate-900/70 text-xs text-slate-400 border-b border-slate-800">
              <tr>
                <th className="py-3 px-6">Class Category</th>
                <th className="py-3 px-6">Traffic Type</th>
                <th className="py-3 px-6 text-right">Full Cleaned Corpus</th>
                <th className="py-3 px-6 text-right">Working Stratified Set</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {classEntries.map(([clsName, cleanedCount]) => {
                const isBenign = clsName === 'BENIGN';
                const workingCount = data?.dataset.working_class_distribution[clsName] ?? 0;
                return (
                  <tr key={clsName} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-2.5 px-6 font-medium text-slate-100">{clsName}</td>
                    <td className="py-2.5 px-6">
                      <span
                        className={`inline-flex items-center gap-1.5 font-mono text-xs font-semibold ${
                          isBenign ? 'text-emerald-400' : 'text-red-400'
                        }`}
                      >
                        {isBenign ? (
                          <ShieldCheck className="w-3.5 h-3.5" />
                        ) : (
                          <AlertTriangle className="w-3.5 h-3.5" />
                        )}
                        {isBenign ? 'BENIGN' : 'ATTACK'}
                      </span>
                    </td>
                    <td className="py-2.5 px-6 text-right font-mono tabular-nums text-slate-300">
                      {cleanedCount.toLocaleString()}
                    </td>
                    <td className="py-2.5 px-6 text-right font-mono tabular-nums text-cyan-300">
                      {workingCount.toLocaleString()}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
};
