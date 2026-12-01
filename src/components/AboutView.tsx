import React from 'react';
import type { ModelInfo } from '../types/nids';
import {
  ConfusionMatrixGrid,
  FeatureImportanceChart,
  OptimizationHistoryChart,
} from './Charts';

interface AboutViewProps {
  modelInfo: ModelInfo | null;
  loading: boolean;
}

export const AboutView: React.FC<AboutViewProps> = ({ modelInfo, loading }) => {
  if (loading || !modelInfo) {
    return (
      <div className="bg-white border border-slate-200 rounded-xl p-10 text-center text-sm text-slate-500">
        Loading model benchmarks and optimization telemetry…
      </div>
    );
  }

  const { baseline, optimized, optimization_history, top_features, dataset } = modelInfo;

  const comparisonRows = [
    {
      metric: 'Accuracy',
      base: baseline.metrics.accuracy,
      opt: optimized.metrics.accuracy,
    },
    {
      metric: 'Precision',
      base: baseline.metrics.precision,
      opt: optimized.metrics.precision,
    },
    {
      metric: 'Recall',
      base: baseline.metrics.recall,
      opt: optimized.metrics.recall,
    },
    {
      metric: 'F1-Score',
      base: baseline.metrics.f1,
      opt: optimized.metrics.f1,
    },
  ];

  return (
    <div className="space-y-8">
      <div className="bg-white border border-slate-200 rounded-xl p-6">
        <h1 className="text-2xl font-bold text-slate-900">
          Model Architecture & Notebook Benchmarks
        </h1>
        <p className="text-sm text-slate-600 mt-1 max-w-3xl">
          Reproduced directly from the CICIDS-2017 Google Colab notebook. The pipeline combines three
          network captures ({dataset.total_rows.toLocaleString()} deduplicated flows), trains a baseline
          XGBoost classifier, and applies a 4-heuristic optimization loop to select production hyperparameters.
        </p>
      </div>

      {/* Baseline vs Hyper-Heuristic Comparison */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl overflow-hidden">
          <div className="px-6 py-4 border-b border-slate-200">
            <h2 className="text-base font-semibold text-slate-900">
              Baseline vs. Hyper-Heuristic XGBoost (Held-Out Test Set)
            </h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-slate-50 text-xs font-medium text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="py-3 px-6">Evaluation Metric</th>
                  <th className="py-3 px-6 text-right">Baseline XGBoost</th>
                  <th className="py-3 px-6 text-right">Hyper-Heuristic XGBoost</th>
                  <th className="py-3 px-6 text-right">Delta</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {comparisonRows.map((r) => {
                  const delta = r.opt - r.base;
                  return (
                    <tr key={r.metric}>
                      <td className="py-3 px-6 font-medium text-slate-900">{r.metric}</td>
                      <td className="py-3 px-6 text-right font-mono tabular-nums text-slate-600">
                        {r.base.toFixed(6)}
                      </td>
                      <td className="py-3 px-6 text-right font-mono tabular-nums font-semibold text-slate-900">
                        {r.opt.toFixed(6)}
                      </td>
                      <td
                        className={`py-3 px-6 text-right font-mono tabular-nums ${
                          delta >= 0 ? 'text-emerald-700' : 'text-amber-700'
                        }`}
                      >
                        {delta >= 0 ? `+${delta.toFixed(6)}` : delta.toFixed(6)}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        <div className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-6 space-y-4">
          <h2 className="text-base font-semibold text-slate-900">
            Selected Hyperparameters
          </h2>
          <p className="text-xs text-slate-500">
            Best validation F1 achieved: <span className="font-mono font-semibold text-slate-900">{optimized.best_validation_f1.toFixed(6)}</span>
          </p>
          <div className="divide-y divide-slate-200 text-sm">
            {Object.entries(optimized.params).map(([k, v]) => (
              <div key={k} className="py-2.5 flex items-center justify-between">
                <span className="font-mono text-xs text-slate-600">{k}</span>
                <span className="font-mono font-semibold tabular-nums text-slate-900">
                  {String(v)}
                </span>
              </div>
            ))}
            <div className="py-2.5 flex items-center justify-between">
              <span className="font-mono text-xs text-slate-600">scale_pos_weight</span>
              <span className="font-mono font-semibold tabular-nums text-slate-900">
                {dataset.scale_pos_weight.toFixed(4)}
              </span>
            </div>
            <div className="py-2.5 flex items-center justify-between">
              <span className="font-mono text-xs text-slate-600">tree_method</span>
              <span className="font-mono font-semibold text-slate-900">hist</span>
            </div>
          </div>
        </div>
      </div>

      {/* Confusion Matrices */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ConfusionMatrixGrid
          title="Baseline XGBoost Confusion Matrix"
          matrix={baseline.metrics.confusion_matrix}
        />
        <ConfusionMatrixGrid
          title="Hyper-Heuristic XGBoost Confusion Matrix"
          matrix={optimized.metrics.confusion_matrix}
        />
      </div>

      {/* Optimization History & Feature Importance */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-6 bg-white border border-slate-200 rounded-xl p-6 space-y-4">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              Hyper-Heuristic Optimization Trajectory
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              10 search iterations across 4 low-level perturbation heuristics (H1: learning rate, H2: tree depth/count, H3: subsampling, H4: full perturbation).
            </p>
          </div>
          <OptimizationHistoryChart history={optimization_history} />

          <div className="overflow-x-auto border-t border-slate-200 pt-3">
            <table className="w-full text-xs text-left">
              <thead className="text-slate-500">
                <tr>
                  <th className="py-1.5">Iter</th>
                  <th className="py-1.5">Heuristic</th>
                  <th className="py-1.5 text-right">Validation F1</th>
                  <th className="py-1.5 text-right">Outcome</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {optimization_history.map((step) => (
                  <tr key={step.iteration}>
                    <td className="py-1.5 font-mono tabular-nums text-slate-700">#{step.iteration}</td>
                    <td className="py-1.5 font-mono text-slate-700">{step.heuristic}</td>
                    <td className="py-1.5 text-right font-mono tabular-nums text-slate-900">
                      {step.f1.toFixed(6)}
                    </td>
                    <td className="py-1.5 text-right font-medium">
                      {step.is_best ? (
                        <span className="text-emerald-700">New Best</span>
                      ) : (
                        <span className="text-slate-400">Retained</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="lg:col-span-6 bg-white border border-slate-200 rounded-xl p-6 space-y-4">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              Top 15 Feature Importances (Gain Weight)
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Packet length distributions (`Fwd Packet Length Max`, `Mean`, `Total Length`) dominate attack separation.
            </p>
          </div>
          <FeatureImportanceChart features={top_features} />
        </div>
      </div>
    </div>
  );
};
